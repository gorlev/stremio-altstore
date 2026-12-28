#!/usr/bin/env python3
"""
test_prune_dead.py — the safety gates on the one script that deletes data

prune_dead.py removes versions from a published source, and a push reaches
users within minutes. Its value is entirely in what it *refuses* to do, and
those refusals are invisible in normal operation — nothing would look wrong
until the day a CDN blip quietly deleted good releases.

Every gate gets a test here: only 404/410 counts as gone, a flaky URL is
retried before being condemned, a missing newest build or a mass failure
stops the run outright, and an app whose builds are all gone is flagged for a
human rather than silently emptied.

Run:
    python3 scripts/test_prune_dead.py
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
import ipa_plist  # noqa: E402
import prune_dead  # noqa: E402

IOS = "stremio-ios.json"


def version(ver: str, build: str, url: str) -> dict:
    return {
        "version": ver, "buildVersion": build, "date": "2026-07-22",
        "localizedDescription": f"Stremio {ver} (build {build}).",
        "downloadURL": url, "size": 75000000, "minOSVersion": "13.0",
    }


def source(apps: list[dict]) -> dict:
    return {
        "name": "Stremio iOS", "identifier": "com.gorlev.stremio-ios",
        "sourceURL": "https://gorlev.github.io/stremio-altstore/stremio-ios.json",
        "apps": apps,
    }


def app(name: str, bundle: str, versions: list[dict]) -> dict:
    return {"name": name, "bundleIdentifier": bundle, "versions": versions}


def url(tag: str) -> str:
    return f"https://dl.strem.io/apple/{tag}/ios/stremio_iOS.ipa"


class PruneCase(unittest.TestCase):
    """Runs prune_dead against a temp source with a scripted CDN."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self._orig = (prune_dead.REPO, prune_dead.SOURCES, prune_dead.http_request)
        prune_dead.REPO = self.dir
        prune_dead.SOURCES = [IOS]

    def tearDown(self):
        prune_dead.REPO, prune_dead.SOURCES, prune_dead.http_request = self._orig
        self._tmp.cleanup()

    def write(self, doc: dict) -> None:
        (self.dir / IOS).write_text(json.dumps(doc, indent=2), encoding="utf-8")

    def read(self) -> dict:
        return json.loads((self.dir / IOS).read_text(encoding="utf-8"))

    def serve(self, statuses: dict[str, object]) -> None:
        """statuses maps a URL substring to a status, or to a list of statuses
        returned in order (to model a flaky endpoint)."""
        state = {k: list(v) if isinstance(v, list) else None for k, v in statuses.items()}

        def fake(u, *, method="GET", headers=None, timeout=15):
            for frag, val in statuses.items():
                if frag in u:
                    if state[frag] is not None:
                        code = state[frag].pop(0) if state[frag] else val[-1]
                    else:
                        code = val
                    return ipa_plist.HttpResp(code, {}, None)
            return ipa_plist.HttpResp(200, {}, None)

        prune_dead.http_request = fake

    def run_prune(self, *argv) -> tuple[int, str]:
        out = io.StringIO()
        old = sys.argv
        sys.argv = ["prune_dead.py", *argv]
        try:
            with contextlib.redirect_stdout(out):
                rc = prune_dead.main()
        finally:
            sys.argv = old
        return rc, out.getvalue()


class HealthyAndMechanical(PruneCase):
    def test_all_live_changes_nothing(self):
        doc = source([app("Stremio", "com.stremio.pal",
                          [version("2.0.6", "21", url("2.0.6b21")),
                           version("2.0.5", "20", url("2.0.5b20"))])])
        self.write(copy.deepcopy(doc))
        self.serve({})
        rc, out = self.run_prune()
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.read(), doc)

    def test_report_mode_never_writes(self):
        doc = source([app("Stremio", "com.stremio.pal",
                          [version("2.0.6", "21", url("2.0.6b21")),
                           version("2.0.0", "11", url("2.0.0b11"))])])
        self.write(copy.deepcopy(doc))
        self.serve({"2.0.0b11": 404})
        rc, out = self.run_prune()
        self.assertEqual(rc, 1, out)
        self.assertEqual(self.read(), doc, "report mode must leave the file untouched")

    def test_apply_removes_only_the_dead_build(self):
        self.write(source([app("Stremio", "com.stremio.pal",
                               [version("2.0.6", "21", url("2.0.6b21")),
                                version("2.0.0", "11", url("2.0.0b11"))])]))
        self.serve({"2.0.0b11": 404})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 0, out)
        left = [v["version"] for v in self.read()["apps"][0]["versions"]]
        self.assertEqual(left, ["2.0.6"])


class MirrorRescue(PruneCase):
    """A pulled build keeps working if the mirror has the very same bytes."""

    SHA = "a" * 64
    MIRROR = "https://github.com/gorlev/stremio-altstore/releases/download/v2.0.0b11/stremio_iOS.ipa"

    def setUp(self):
        super().setUp()
        self._hash = prune_dead._hash_url
        self.hash_result = {"ok": True, "sha256": self.SHA, "bytes": 1}
        prune_dead._hash_url = lambda u: self.hash_result
        dead = {**version("2.0.0", "11", url("2.0.0b11")), "sha256": self.SHA}
        self.doc = source([app("Stremio", "com.stremio.pal",
                               [version("2.0.6", "21", url("2.0.6b21")), dead])])
        self.write(self.doc)

    def tearDown(self):
        prune_dead._hash_url = self._hash
        super().tearDown()

    def urls(self) -> list[str]:
        return [v["downloadURL"] for v in self.read()["apps"][0]["versions"]]

    def test_verified_copy_replaces_the_dead_url(self):
        self.serve({"/2.0.0b11/": 404})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.urls(), [url("2.0.6b21"), self.MIRROR])

    def test_report_mode_does_not_repoint(self):
        self.serve({"/2.0.0b11/": 404})
        rc, out = self.run_prune()
        self.assertEqual(rc, 1, out)
        self.assertEqual(self.read(), self.doc)

    def test_missing_copy_is_pruned(self):
        self.serve({"/2.0.0b11/": 404, "github.com": 404})
        self.run_prune("--apply")
        self.assertEqual(self.urls(), [url("2.0.6b21")])

    def test_wrong_bytes_are_never_used(self):
        self.serve({"/2.0.0b11/": 404})
        self.hash_result = {"ok": True, "sha256": "b" * 64, "bytes": 1}
        self.run_prune("--apply")
        self.assertEqual(self.urls(), [url("2.0.6b21")])

    def test_unreachable_mirror_leaves_the_entry_for_next_time(self):
        self.serve({"/2.0.0b11/": 404, "github.com": 503})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.read(), self.doc)

    def test_interrupted_mirror_download_leaves_the_entry(self):
        self.serve({"/2.0.0b11/": 404})
        self.hash_result = {"ok": False, "error": "timed out"}
        self.run_prune("--apply")
        self.assertEqual(self.read(), self.doc)

    def test_last_build_of_an_app_is_rescued_too(self):
        self.doc["apps"].append(app("Lite", "com.stremio.ios",
                                    [self.doc["apps"][0]["versions"].pop()]))
        self.write(self.doc)
        self.serve({"/2.0.0b11/": 404})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.read()["apps"][1]["versions"][0]["downloadURL"], self.MIRROR)


class NeverPrunedWithoutProof(PruneCase):
    def test_timeout_is_never_treated_as_dead(self):
        # A network error must not delete a perfectly good release.
        doc = source([app("Stremio", "com.stremio.pal",
                          [version("2.0.6", "21", url("2.0.6b21")),
                           version("2.0.0", "11", url("2.0.0b11"))])])
        self.write(copy.deepcopy(doc))
        self.serve({"2.0.0b11": None})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 0, out)
        self.assertIn("Unreachable", out)
        self.assertEqual(self.read(), doc)

    def test_server_error_is_never_treated_as_dead(self):
        doc = source([app("Stremio", "com.stremio.pal",
                          [version("2.0.6", "21", url("2.0.6b21")),
                           version("2.0.0", "11", url("2.0.0b11"))])])
        self.write(copy.deepcopy(doc))
        self.serve({"2.0.0b11": 503})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.read(), doc)

    def test_flaky_404_that_recovers_is_kept(self):
        # One bad response out of three must not condemn a build.
        doc = source([app("Stremio", "com.stremio.pal",
                          [version("2.0.6", "21", url("2.0.6b21")),
                           version("2.0.0", "11", url("2.0.0b11"))])])
        self.write(copy.deepcopy(doc))
        self.serve({"2.0.0b11": [404, 200, 200]})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.read(), doc, "a recovered URL must not be pruned")


class GlobalGates(PruneCase):
    def test_newest_build_gone_stops_everything(self):
        # Looks CDN-wide: prune nothing, even the other dead build.
        doc = source([app("Stremio", "com.stremio.pal",
                          [version("2.0.6", "21", url("2.0.6b21")),
                           version("2.0.5", "20", url("2.0.5b20")),
                           version("2.0.0", "11", url("2.0.0b11"))])])
        self.write(copy.deepcopy(doc))
        self.serve({"2.0.6b21": 404, "2.0.0b11": 404})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 2, out)
        self.assertIn("CDN-wide", out)
        self.assertEqual(self.read(), doc)

    def test_mass_failure_exceeds_cap_and_prunes_nothing(self):
        versions = [version("2.0.6", "21", url("2.0.6b21"))] + [
            version(f"2.0.{i}", str(i), url(f"2.0.{i}b{i}")) for i in range(1, 6)
        ]
        doc = source([app("Stremio", "com.stremio.pal", versions)])
        self.write(copy.deepcopy(doc))
        self.serve({f"2.0.{i}b{i}": 404 for i in range(1, 6)})
        rc, out = self.run_prune("--apply", "--max-prune", "3")
        self.assertEqual(rc, 2, out)
        self.assertIn("safety cap", out)
        self.assertEqual(self.read(), doc)


class ShippedDefaults(unittest.TestCase):
    """The rails only protect anyone at the values we actually ship.

    Found by mutation testing: the cap test passes --max-prune explicitly, so
    it verifies the mechanism but would not notice the default being loosened.
    """

    def test_only_definite_gone_statuses_count(self):
        self.assertEqual(prune_dead.GONE_STATUSES, {404, 410},
                         "a transient status must never mean 'delete this release'")

    def test_a_suspected_404_is_rechecked(self):
        self.assertGreaterEqual(prune_dead.DEFAULT_RETRIES, 1)

    def test_default_cap_stays_conservative(self):
        self.assertLessEqual(prune_dead.DEFAULT_MAX_PRUNE, 5,
                             "a high cap lets one CDN change wipe the source")


class DefaultCapInAction(PruneCase):
    def test_mass_failure_is_refused_using_the_shipped_default(self):
        # Same scenario as the cap test above, but without passing --max-prune,
        # so a loosened default would fail here.
        versions = [version("2.0.6", "21", url("2.0.6b21"))] + [
            version(f"2.0.{i}", str(i), url(f"2.0.{i}b{i}")) for i in range(1, 7)
        ]
        doc = source([app("Stremio", "com.stremio.pal", versions)])
        self.write(copy.deepcopy(doc))
        self.serve({f"2.0.{i}b{i}": 404 for i in range(1, 7)})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 2, out)
        self.assertIn("safety cap", out)
        self.assertEqual(self.read(), doc)


class OrphanedApps(PruneCase):
    def test_app_with_no_surviving_versions_is_flagged_not_emptied(self):
        doc = source([
            app("Stremio", "com.stremio.pal", [version("2.0.6", "21", url("2.0.6b21"))]),
            app("Stremio Lite", "com.stremio.ios", [version("1.3.6", "7", url("1.3.6b7"))]),
        ])
        self.write(copy.deepcopy(doc))
        self.serve({"1.3.6b7": 404})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 2, out)
        self.assertIn("ACTION NEEDED", out)
        # The app keeps its version rather than becoming an empty shell.
        self.assertEqual(self.read(), doc)

    def test_orphan_is_flagged_while_a_sibling_app_is_still_pruned(self):
        doc = source([
            app("Stremio", "com.stremio.pal",
                [version("2.0.6", "21", url("2.0.6b21")),
                 version("2.0.0", "11", url("2.0.0b11"))]),
            app("Stremio Lite", "com.stremio.ios", [version("1.3.6", "7", url("1.3.6b7"))]),
        ])
        self.write(copy.deepcopy(doc))
        self.serve({"2.0.0b11": 404, "1.3.6b7": 404})
        rc, out = self.run_prune("--apply")
        self.assertEqual(rc, 2, out)
        after = self.read()
        pal = [a for a in after["apps"] if a["bundleIdentifier"] == "com.stremio.pal"][0]
        lite = [a for a in after["apps"] if a["bundleIdentifier"] == "com.stremio.ios"][0]
        self.assertEqual([v["version"] for v in pal["versions"]], ["2.0.6"],
                         "the safe removal should still happen")
        self.assertEqual(len(lite["versions"]), 1, "the orphan must be left alone")


if __name__ == "__main__":
    unittest.main(verbosity=2)
