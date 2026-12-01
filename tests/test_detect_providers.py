"""Tests for the setup skill's detector.

Run: python3 -m unittest discover -s tests -v
"""

import importlib.util
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent
REPO = PLUGIN.parent.parent
SCRIPT = PLUGIN / "skills" / "setup" / "scripts" / "detect_providers.py"
FIXTURES = HERE / "fixtures"

spec = importlib.util.spec_from_file_location("detect_providers", SCRIPT)
detect = importlib.util.module_from_spec(spec)
spec.loader.exec_module(detect)


def run(fixture: str) -> dict:
    out = subprocess.run([sys.executable, "-I", str(SCRIPT), str(FIXTURES / fixture)], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


class AndroidMixpanelStatsig(unittest.TestCase):
    """Mixpanel for events and identity, Statsig for flags, Crashlytics for crashes."""

    @classmethod
    def setUpClass(cls):
        cls.r = run("android-mixpanel-statsig")

    def test_platform(self):
        self.assertEqual(self.r["platforms"], ["android"])

    def test_finds_catalog_dependencies(self):
        self.assertIn("mixpanel", self.r["providers"])
        self.assertIn("statsig", self.r["providers"])
        self.assertIn("crashlytics", self.r["providers"])

    def test_one_tool_per_job(self):
        jobs = self.r["jobs"]
        self.assertEqual(jobs["events"]["intended"], "mixpanel")
        self.assertEqual(jobs["identity"]["intended"], "mixpanel")
        self.assertEqual(jobs["flags"]["intended"], "statsig")
        self.assertEqual(jobs["experiments"]["intended"], "statsig")

    def test_mixpanel_without_flag_calls_is_not_a_flags_candidate(self):
        self.assertEqual([c["provider"] for c in self.r["jobs"]["flags"]["candidates"]], ["statsig"])

    def test_binding_needed_where_order_picks_the_wrong_tool(self):
        flags = self.r["jobs"]["flags"]
        self.assertEqual(flags["nalya_default"], "mixpanel")
        self.assertTrue(flags["binding_needed"])
        self.assertFalse(self.r["jobs"]["events"]["binding_needed"])

    def test_crashlytics_is_reported_but_not_connected(self):
        self.assertEqual(self.r["jobs"]["errors"]["status"], "covered-once-nalya-sdk-added")
        self.assertEqual(self.r["connect"], ["mixpanel", "statsig"])

    def test_sdk_fits(self):
        self.assertTrue(self.r["nalya_sdk"]["available"])
        self.assertIn("android", self.r["nalya_sdk"]["packages"])

    def test_usage_hints_point_at_code(self):
        self.assertTrue(self.r["providers"]["statsig"]["usage"]["flags"][0].startswith("app/src/main/java/"))


class IosPosthogAmplitudeExperiment(unittest.TestCase):
    """PostHog for events and identity, Amplitude Experiment for flags (Swift packages in the Xcode project)."""

    @classmethod
    def setUpClass(cls):
        cls.r = run("ios-posthog-amplitude")

    def test_platform(self):
        self.assertEqual(self.r["platforms"], ["ios"])

    def test_jobs(self):
        jobs = self.r["jobs"]
        self.assertEqual(jobs["events"]["intended"], "posthog")
        self.assertEqual(jobs["identity"]["intended"], "posthog")
        self.assertEqual(jobs["flags"]["intended"], "amplitude")

    def test_posthog_would_shadow_amplitude_for_flags(self):
        self.assertEqual(self.r["jobs"]["flags"]["nalya_default"], "posthog")
        self.assertTrue(self.r["jobs"]["flags"]["binding_needed"])

    def test_amplitude_experiment_module_only(self):
        self.assertEqual(list(self.r["providers"]["amplitude"]["modules"]), ["experiment"])


class ReactNativeSegment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = run("rn-segment")

    def test_no_sdk_for_stack(self):
        self.assertEqual(self.r["platforms"], ["react-native"])
        self.assertFalse(self.r["nalya_sdk"]["available"])

    def test_router_flagged(self):
        self.assertEqual(self.r["routers"], ["segment"])

    def test_sentry_reported_not_connected(self):
        self.assertIn("sentry", self.r["providers"])
        self.assertNotIn("sentry", self.r["connect"])


class KmpWithNalya(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = run("kmp-posthog-nalya")

    def test_kmp_package(self):
        self.assertIn("kmp", self.r["platforms"])
        self.assertIn("io.nalya:nalya", self.r["nalya_sdk"]["package"])

    def test_existing_nalya_sdk_found(self):
        self.assertIn("nalya", self.r["providers"])
        self.assertEqual(self.r["jobs"]["errors"]["status"], "merge")  # PostHog errors + the Nalya SDK

    def test_posthog_without_flag_calls(self):
        self.assertEqual(self.r["jobs"]["flags"]["candidates"], [])


def provider_kinds():
    """ProviderKind's const name -> value (registry.ts keys its tables by the consts)."""
    src = (REPO / "web/src/lib/data-providers/types.ts").read_text()
    block = re.search(r"export const ProviderKind\s*=\s*\{(.*?)\}", src, re.S).group(1)
    return dict(re.findall(r'(\w+):\s*"(\w+)"', block))


def kinds_in(block):
    """Provider ids in a registry.ts block, in order, as ProviderKind.X or "x"."""
    names = provider_kinds()
    return [names[m[0]] if m[0] else m[1] for m in re.findall(r'ProviderKind\.(\w+)|"(\w+)"', block)]


@unittest.skipUnless((REPO / "web").is_dir(), "needs the Nalya server source next to the plugin")
class StaysInSyncWithNalya(unittest.TestCase):
    """The skill's tables must match the server. These fail when an adapter
    lands or the SDK version moves, so the skill gets updated with it."""

    def test_live_providers_match_registry_loaders(self):
        src = (REPO / "web/src/lib/data-providers/registry.ts").read_text()
        block = re.search(r"const LOADERS[^{]*\{(.*?)\};", src, re.S).group(1)
        loaders = set(kinds_in(block))
        live = {p for p, jobs in detect.READS.items() if "live" in jobs.values()}
        self.assertEqual(live, loaders, "update READS in detect_providers.py and reference/providers.md")

    def test_provider_order_matches_registry(self):
        src = (REPO / "web/src/lib/data-providers/registry.ts").read_text()
        block = re.search(r"PROVIDER_ORDER[^=]*=\s*\[(.*?)\]", src, re.S).group(1)
        self.assertEqual(tuple(kinds_in(block)), detect.PROVIDER_ORDER)

    def test_sdk_versions_match_install_sdk_tool(self):
        tools = (REPO / "web/src/lib/mcp/tools.ts").read_text()
        kotlin = re.search(r'NALYA_SDK_VERSION = "([^"]+)"', tools).group(1)
        swift = re.search(r'NALYA_SWIFT_VERSION = "([^"]+)"', tools).group(1)
        doc = (PLUGIN / "skills/setup/reference/sdk.md").read_text()
        self.assertIn(f"io.nalya:nalya-android:{kotlin}", doc)
        self.assertIn(f"**{swift}**", doc)


if __name__ == "__main__":
    unittest.main()
