#!/usr/bin/env python3
"""Find which analytics, flag and crash tools an app uses, and map them to Nalya's jobs.

Run from anywhere:  python3 detect_providers.py <app-root>   (default: current directory)
Prints one JSON document on stdout. Standard library only; reads files, never writes.

What it reads: Gradle build files and version catalogs, Podfile / Podfile.lock,
Package.swift / Package.resolved, Xcode project files, Cartfile, package.json and
pubspec.yaml. It finds SDKs by their published coordinates, so it reports what
the app *depends on*. Whether the app really uses a tool for a job (for example
PostHog for flags, not only events) is confirmed by the call-site hints in
"usage", and in the end by the developer.

Nalya's five jobs (web/src/lib/data-providers/types.ts, DataCapability):
  events       adoption by version, event catalog, funnels, suggestion evidence
  errors       Issues (Nalya merges every source it can read)
  flags        feature flags
  experiments  A/B experiments and their results
  identity     who bought: matching a store purchase to a person

READS below is what Nalya can read from each tool, per job:
  "live"     an adapter is merged and serves the job today
  "coming"   planned and being built; connect it once Nalya lists it in Settings
  "partial"  planned with a reduced mode (the vendor's API only allows part of the job)
  "no"       Nalya can't read this job from this tool (no usable API)
Keep "live" in sync with LOADERS in web/src/lib/data-providers/registry.ts; the
plugin tests fail when they drift.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

JOBS = ("events", "errors", "flags", "experiments", "identity")

# Nalya picks this order when nothing is bound (registry.ts PROVIDER_ORDER).
PROVIDER_ORDER = ("posthog", "amplitude", "mixpanel", "statsig", "firebase", "segment", "mparticle", "appmetrica")

# What Nalya can read from each tool, per job. Tools Nalya has no connection
# kind for (sentry, crashlytics, launchdarkly) are listed so the owner hears
# about them, never told to connect them.
READS: dict[str, dict[str, str]] = {
    "posthog": {"events": "live", "errors": "live", "flags": "live", "experiments": "live", "identity": "live"},
    "amplitude": {"events": "live", "errors": "no", "flags": "live", "experiments": "live", "identity": "live"},
    "mixpanel": {"events": "live", "errors": "no", "flags": "live", "experiments": "live", "identity": "live"},
    "statsig": {"events": "no", "errors": "no", "flags": "live", "experiments": "live", "identity": "no"},
    "firebase": {"events": "live", "errors": "no", "flags": "live", "experiments": "no", "identity": "no"},
    "segment": {"events": "partial", "errors": "no", "flags": "no", "experiments": "no", "identity": "live"},
    "mparticle": {"events": "no", "errors": "no", "flags": "no", "experiments": "no", "identity": "live"},
    "appmetrica": {"events": "live", "errors": "no", "flags": "no", "experiments": "no", "identity": "no"},
    "sentry": {"events": "no", "errors": "no", "flags": "no", "experiments": "no", "identity": "no"},
    "crashlytics": {"events": "no", "errors": "no", "flags": "no", "experiments": "no", "identity": "no"},
    "launchdarkly": {"events": "no", "errors": "no", "flags": "no", "experiments": "no", "identity": "no"},
}

NAMES = {
    "posthog": "PostHog",
    "amplitude": "Amplitude",
    "mixpanel": "Mixpanel",
    "statsig": "Statsig",
    "firebase": "Firebase (Google Analytics, Remote Config)",
    "segment": "Segment",
    "mparticle": "mParticle",
    "appmetrica": "AppMetrica",
    "sentry": "Sentry",
    "crashlytics": "Firebase Crashlytics",
    "launchdarkly": "LaunchDarkly",
    "nalya": "Nalya SDK",
}

# Tools that route events to other tools rather than store them. When one is
# present, the events may really live in a destination the code never names.
ROUTERS = {"segment", "mparticle"}

# ── SDK signatures ────────────────────────────────────────────────────────────
# (provider, module, jobs this module is used for, regex). A module says which
# jobs the app *can* use the tool for: Amplitude's analytics SDK is events and
# identity; its Experiment SDK is flags and experiments.

E, ER, F, X, I = "events", "errors", "flags", "experiments", "identity"

SIGNATURES: list[tuple[str, str, tuple[str, ...], str]] = [
    # PostHog: one SDK, every job (flags/experiments confirmed by usage hints).
    ("posthog", "posthog", (E, I, ER, F, X),
     r"com\.posthog(\.android)?:posthog|posthog-android|\bpod\s+['\"]PostHog['\"]|PostHog/posthog-ios|posthog-ios|posthog-react-native|posthog_flutter|\"posthog\"\s*:\s*\{[^}]*posthog-ios"),
    # Amplitude
    ("amplitude", "analytics", (E, I),
     r"com\.amplitude:(analytics-android|android-sdk)|['\"]Amplitude(Swift)?['\"]|amplitude/Amplitude-(Swift|iOS)|@amplitude/analytics-react-native|@amplitude/react-native|amplitude_flutter"),
    ("amplitude", "experiment", (F, X),
     r"com\.amplitude:experiment-android-client|['\"]AmplitudeExperiment['\"]|amplitude/experiment-ios-client|@amplitude/experiment-react-native-client|amplitude_experiment"),
    # Mixpanel
    ("mixpanel", "mixpanel", (E, I, F, X),
     r"com\.mixpanel\.android:mixpanel-android|['\"]Mixpanel(-swift)?['\"]|mixpanel/mixpanel-(swift|iphone)|mixpanel-react-native|mixpanel_flutter"),
    # Statsig
    ("statsig", "statsig", (F, X),
     r"com\.statsig:android-(sdk|local-eval)|\bpod\s+['\"]Statsig['\"]|statsig-io/statsig-kit|statsig-io/ios-sdk|@statsig/(react-native|expo)-bindings|statsig-react-native|\bstatsig:\s"),
    # Firebase: analytics, remote config, crashlytics are separate modules.
    ("firebase", "analytics", (E,),
     r"firebase-analytics|['\"]FirebaseAnalytics['\"]|Firebase/Analytics|productName\s*=\s*FirebaseAnalytics|@react-native-firebase/analytics|firebase_analytics"),
    ("firebase", "remote-config", (F,),
     r"firebase-config|['\"]FirebaseRemoteConfig['\"]|Firebase/RemoteConfig|productName\s*=\s*FirebaseRemoteConfig|@react-native-firebase/remote-config|firebase_remote_config"),
    ("crashlytics", "crashlytics", (ER,),
     r"firebase-crashlytics|com\.google\.firebase\.crashlytics|['\"]FirebaseCrashlytics['\"]|Firebase/Crashlytics|productName\s*=\s*FirebaseCrashlytics|@react-native-firebase/crashlytics|firebase_crashlytics"),
    # Segment / mParticle (routers)
    ("segment", "segment", (E, I),
     r"com\.segment\.analytics\.(kotlin|android)|segmentio/analytics-(swift|ios)|\bpod\s+['\"](Segment|Analytics)['\"]|@segment/analytics-react-native|segment_analytics"),
    ("mparticle", "mparticle", (E, I),
     r"com\.mparticle:android-core|mParticle-Apple-SDK|mparticle-apple-sdk|react-native-mparticle|mparticle_flutter_sdk"),
    # Destinations wired through a router (Segment destination plugins,
    # mParticle kits): the events land in that tool without its own SDK.
    ("amplitude", "via-router", (E, I),
     r"analytics-kotlin-amplitude|destinations:amplitude|analytics-swift-amplitude|plugin-amplitude-session|android-amplitude-kit|mParticle-Amplitude"),
    ("mixpanel", "via-router", (E, I),
     r"analytics-kotlin-mixpanel|destinations:mixpanel|analytics-swift-mixpanel|plugin-mixpanel|android-mixpanel-kit|mParticle-Mixpanel"),
    ("firebase", "via-router", (E,),
     r"analytics-kotlin-firebase|destinations:firebase|analytics-swift-firebase|plugin-firebase|android-(google-analytics-)?firebase(-ga4)?-kit|mParticle-Google-Analytics-Firebase"),
    ("appmetrica", "via-router", (E, I),
     r"android-appmetrica-kit|mParticle-AppMetrica"),
    # AppMetrica
    ("appmetrica", "appmetrica", (E, ER, I),
     r"io\.appmetrica\.analytics:analytics|com\.yandex\.android:mobmetricalib|AppMetricaAnalytics|YandexMobileMetrica|appmetrica-sdk-ios|@appmetrica/react-native-analytics|appmetrica_plugin"),
    # Sentry / LaunchDarkly (Nalya can't read them yet)
    ("sentry", "sentry", (ER,),
     r"io\.sentry:sentry-android|io\.sentry\.android\.gradle|\bpod\s+['\"]Sentry['\"]|getsentry/sentry-cocoa|@sentry/react-native|sentry_flutter"),
    ("launchdarkly", "launchdarkly", (F, X),
     r"com\.launchdarkly:launchdarkly-android-client-sdk|\bpod\s+['\"]LaunchDarkly['\"]|launchdarkly/ios-client-sdk|launchdarkly-react-native-client-sdk|@launchdarkly/react-native-client-sdk|launchdarkly_flutter_client_sdk"),
    # Nalya itself
    ("nalya", "sdk", (ER,),
     r"io\.nalya:nalya(-android)?|(?:tapet-app|nalya-io)/nalya-swift|io\.verqu:verqu-android|\bimport\s+NalyaSDK\b"),
]

# Call sites that show a tool is really used for flags or experiments, or who
# the signed-in user is (which id Nalya should use as the buyer ref).
USAGE: dict[str, list[tuple[str, str]]] = {
    "posthog": [
        (F, r"\b(isFeatureEnabled|getFeatureFlag|getFeatureFlagPayload|useFeatureFlag|reloadFeatureFlags)\b"),
        (I, r"\b(PostHog|posthog)\S*\.identify\s*\("),
    ],
    "amplitude": [
        (F, r"\bExperiment(Client)?\b.*\b(fetch|variant)\s*\(|\.variant\s*\(\s*['\"]"),
        (I, r"\b(amplitude|Amplitude)\S*\.(setUserId|userId\s*=)"),
    ],
    "mixpanel": [
        (F, r"\b(getVariant|isEnabled|loadFlags|areFlagsReady)\s*\(|\.flags\."),
        (I, r"\b(mixpanel|Mixpanel)\S*\.identify\s*\("),
    ],
    "statsig": [
        (F, r"\b(checkGate|getFeatureGate|useGate|getExperiment|useExperiment|getDynamicConfig)\s*\("),
        (I, r"\bStatsig\S*\.(updateUser|initialize)\s*\("),
    ],
    "firebase": [
        (F, r"\b(remoteConfig|RemoteConfig|FirebaseRemoteConfig)\b.*\b(fetchAndActivate|getBoolean|getString|configValue|\[)"),
        (I, r"\bsetUserId\s*\("),
    ],
    "segment": [(I, r"\b(analytics|Analytics)\S*\.identify\s*\(")],
    "mparticle": [(I, r"\b(MParticle|mParticle)\S*\.(identity|Identity)\b")],
    "appmetrica": [(I, r"\b(AppMetrica|YandexMetrica|YMMYandexMetrica)\S*\.(setUserProfileID|setUserProfileId)\b")],
    "launchdarkly": [(F, r"\b(boolVariation|stringVariation|jsonVariation|variation)\s*\(")],
}

MANIFEST_NAMES = {
    "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts", "libs.versions.toml",
    "Podfile", "Podfile.lock", "Package.swift", "Package.resolved", "Cartfile", "Cartfile.resolved",
    "project.pbxproj", "package.json", "pubspec.yaml", "Info.plist", "app.json", "app.config.js", "app.config.ts",
}
SOURCE_EXT = {".kt", ".kts", ".java", ".swift", ".m", ".mm", ".ts", ".tsx", ".js", ".jsx", ".dart", ".cs"}
SKIP_DIRS = {
    ".git", "node_modules", "build", ".gradle", "Pods", "DerivedData", ".build", ".dart_tool", "ios/Pods",
    ".idea", ".next", "dist", "out", "Carthage", ".expo", "vendor", ".venv", "venv", "__pycache__",
}
MAX_FILE = 2_000_000
MAX_SOURCES = 20_000


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".xcassets")]
        for f in filenames:
            yield Path(dirpath) / f


def read(p: Path) -> str:
    try:
        if p.stat().st_size > MAX_FILE:
            return ""
        return p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def catalog_coordinates(text: str) -> str:
    """A version catalog spells coordinates as group = "a", name = "b" (or
    module = "a:b"). Rewrite each library line so it also reads "a:b", keeping
    line numbers, so the signatures match catalogs and build files alike."""
    out = []
    for line in text.splitlines():
        g = re.search(r"group\s*=\s*\"([^\"]+)\"", line)
        n = re.search(r"\bname\s*=\s*\"([^\"]+)\"", line)
        if g and n:
            line = f"{line}  # {g.group(1)}:{n.group(1)}"
        out.append(line)
    return "\n".join(out)


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def detect_platforms(manifests: dict[Path, str], root: Path) -> list[str]:
    found: set[str] = set()
    for p, text in manifests.items():
        n = p.name
        if n in ("build.gradle", "build.gradle.kts") and re.search(r"com\.android\.application|androidApplication|android\.application", text):
            found.add("android")
        if n in ("build.gradle", "build.gradle.kts", "libs.versions.toml") and re.search(r"kotlin\(\s*\"multiplatform\"\s*\)|org\.jetbrains\.kotlin\.multiplatform|kotlinMultiplatform", text):
            found.add("kmp")
        if n == "project.pbxproj" or n == "Podfile":
            found.add("ios")
        if n == "package.json":
            try:
                pkg = json.loads(text)
            except ValueError:
                pkg = {}
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            if "expo" in deps:
                found.add("expo")
            if "react-native" in deps:
                found.add("react-native")
        if n == "pubspec.yaml" and re.search(r"^\s*flutter:\s*$", text, re.M) and re.search(r"sdk:\s*flutter", text):
            found.add("flutter")
    if (root / "ProjectSettings" / "ProjectVersion.txt").exists():
        found.add("unity")
    order = ["kmp", "android", "ios", "react-native", "expo", "flutter", "unity"]
    return [x for x in order if x in found]


def nalya_sdk_for(platforms: list[str]) -> dict:
    """Which Nalya SDK fits this stack (sdk/kotlin/README.md, install_sdk MCP tool)."""
    p = set(platforms)
    if p & {"react-native", "expo", "flutter", "unity"}:
        return {
            "available": False,
            "reason": "Nalya has no SDK for this stack yet (React Native, Expo, Flutter and Unity are planned). "
            "Nalya still reads every connected tool; subscriptions still arrive from the stores' server notifications.",
        }
    if "kmp" in p:
        return {"available": True, "package": "io.nalya:nalya (Kotlin Multiplatform, commonMain)", "platforms": ["android", "ios"]}
    out = {"available": bool(p & {"android", "ios"}), "packages": {}}
    if "android" in p:
        out["packages"]["android"] = "io.nalya:nalya-android (Maven Central)"
    if "ios" in p:
        out["packages"]["ios"] = "NalyaSDK Swift package, https://github.com/nalya-io/nalya-swift"
    if not out["available"]:
        out["reason"] = "No Android or iOS app found here. Run this from the app's root."
    return out


def scan(root: Path) -> dict:
    manifests: dict[Path, str] = {}
    sources: list[Path] = []
    for p in walk(root):
        if p.name in MANIFEST_NAMES or p.suffix == ".pbxproj":
            text = read(p)
            manifests[p] = catalog_coordinates(text) if p.suffix == ".toml" else text
        elif p.suffix in SOURCE_EXT and len(sources) < MAX_SOURCES:
            sources.append(p)

    providers: dict[str, dict] = {}
    for prov, module, jobs, rx in SIGNATURES:
        pat = re.compile(rx)
        for p, text in manifests.items():
            if p.name == "Info.plist":
                continue
            m = pat.search(text)
            if not m:
                continue
            entry = providers.setdefault(prov, {"name": NAMES[prov], "modules": {}, "evidence": [], "usage": {}})
            entry["modules"].setdefault(module, sorted(set(jobs), key=JOBS.index))
            ev = f"{p.relative_to(root)}:{line_of(text, m.start())}"
            if ev not in entry["evidence"] and len(entry["evidence"]) < 5:
                entry["evidence"].append(ev)

    # Imports in code count too (an SDK vendored or added another way).
    import_rx = {
        "nalya": r"\bimport\s+(io\.nalya\.sdk|NalyaSDK)\b",
    }
    for prov, rx in import_rx.items():
        pat = re.compile(rx)
        for p in sources:
            text = read(p)
            m = pat.search(text)
            if m:
                entry = providers.setdefault(prov, {"name": NAMES[prov], "modules": {"sdk": ["errors"]}, "evidence": [], "usage": {}})
                ev = f"{p.relative_to(root)}:{line_of(text, m.start())}"
                if ev not in entry["evidence"] and len(entry["evidence"]) < 5:
                    entry["evidence"].append(ev)
                break

    # Usage hints, only for tools the app depends on.
    wanted = {k: [(j, re.compile(r)) for j, r in v] for k, v in USAGE.items() if k in providers}
    if wanted:
        for p in sources:
            text = read(p)
            if not text:
                continue
            for prov, pats in wanted.items():
                for job, pat in pats:
                    hits = providers[prov]["usage"].setdefault(job, [])
                    if len(hits) >= 3:
                        continue
                    m = pat.search(text)
                    if m:
                        hits.append(f"{p.relative_to(root)}:{line_of(text, m.start())}")
        for prov in providers.values():
            prov["usage"] = {k: v for k, v in prov["usage"].items() if v}

    platforms = detect_platforms(manifests, root)
    return {"root": str(root), "platforms": platforms, "providers": providers, "nalya_sdk": nalya_sdk_for(platforms)}


def plan_jobs(result: dict) -> dict:
    """Per job: which detected tools are candidates, which Nalya can read, and the call to make."""
    providers = result["providers"]
    jobs: dict[str, dict] = {}
    for job in JOBS:
        candidates = []
        for prov, entry in providers.items():
            if prov == "nalya":
                continue
            module_jobs = {j for js in entry["modules"].values() for j in js}
            if job not in module_jobs:
                continue
            # A multi-job SDK only counts for flags/experiments when the code
            # shows it, so an app that uses PostHog for events and Statsig for
            # flags isn't told PostHog is a flags candidate.
            used = bool(entry["usage"].get(job))
            if job in (F, X) and prov in ("posthog", "mixpanel") and not entry["usage"].get(F):
                continue
            candidates.append({
                "provider": prov,
                "reads": READS.get(prov, {}).get(job, "no"),
                "used_in_code": used,
            })
        readable = [c for c in candidates if c["reads"] in ("live", "coming", "partial")]
        if job == ER:
            nalya_has = "nalya" in providers
            status = "covered-by-nalya-sdk" if nalya_has else ("covered-once-nalya-sdk-added" if result["nalya_sdk"].get("available") else "none")
            if any(c["reads"] == "live" for c in candidates):
                status = "merge"  # Issues merges every source it can read
            jobs[job] = {"candidates": candidates, "status": status}
            continue
        if not candidates:
            status = "none"
        elif not readable:
            status = "not-readable"
        elif len(readable) == 1:
            status = "one"
        else:
            status = "several"
        jobs[job] = {"candidates": candidates, "status": status}
    # The connections to make: every tool Nalya can (or soon will) read a job from.
    connect = sorted(
        {c["provider"] for j in jobs.values() for c in j["candidates"] if c["reads"] in ("live", "coming", "partial")},
        key=order,
    )
    # Without a binding, Nalya serves a job from the FIRST connected tool in
    # PROVIDER_ORDER that can do it (registry.ts pickProviders). Once several
    # tools are connected, that can be a tool the app doesn't use for the job,
    # e.g. Mixpanel (events) shadowing Statsig (flags).
    for job, j in jobs.items():
        if job == ER:
            continue
        readable = [c["provider"] for c in j["candidates"] if c["reads"] in ("live", "coming", "partial")]
        servers = [p for p in connect if READS.get(p, {}).get(job) in ("live", "coming", "partial")]
        j["nalya_default"] = servers[0] if servers else None
        if j["status"] == "one":
            intended = readable[0]
            j["intended"] = intended
            j["binding_needed"] = bool(servers) and servers[0] != intended
        elif j["status"] == "several":
            j["intended"] = None  # the owner decides
            j["binding_needed"] = True
        else:
            j["binding_needed"] = False
    routers = [p for p in providers if p in ROUTERS]
    return {"jobs": jobs, "connect": connect, "routers": routers}


def order(p: str) -> int:
    return PROVIDER_ORDER.index(p) if p in PROVIDER_ORDER else len(PROVIDER_ORDER)


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not root.is_dir():
        print(json.dumps({"error": f"not a directory: {root}"}))
        return 2
    result = scan(root)
    result.update(plan_jobs(result))
    print(json.dumps(result, indent=2, sort_keys=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
