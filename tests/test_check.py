import sys
import unittest
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check  # noqa: E402

SCHEMA = check.load(ROOT / "moocp-plugins.schema.json")
ENTRY = {"shortName": "beispiel", "repository": "beispiel-org/moocp-beispiel"}


def listing(*plugins):
    return {"format": 1, "plugins": list(plugins)}


class ListTest(unittest.TestCase):
    def test_published_list_is_valid(self):
        self.assertEqual(check.check_list(check.load(ROOT / "moocp-plugins.json"), SCHEMA), [])

    def test_full_entry_is_valid(self):
        entry = ENTRY | {
            "audiences": ["Sek I", "BBS"],
            "discontinued": {"reason": "Wird nicht mehr gepflegt."},
            "recalls": [
                {"versions": ["1.0.0", "1.1.0"], "reason": "Sicherheitslücke."},
                {"reason": "Schadcode."},
            ],
        }
        self.assertEqual(check.check_list(listing(entry), SCHEMA), [])

    def test_invalid_entries(self):
        for bad in (
            {"shortName": "beispiel"},
            ENTRY | {"shortName": "Zu-Lang-Und-Gross"},
            ENTRY | {"repository": "https://github.com/beispiel-org/x"},
            ENTRY | {"repository": "beispiel-org/.."},
            ENTRY | {"audiences": ["Kita"]},
            ENTRY | {"audiences": []},
            ENTRY | {"discontinued": {"reason": " "}},
            ENTRY | {"recalls": [{"versions": ["v1.0.0"], "reason": "x"}]},
            ENTRY | {"recall": [{"reason": "typo"}]},
        ):
            with self.subTest(bad=bad):
                self.assertNotEqual(check.check_list(listing(bad), SCHEMA), [])

    def test_duplicates(self):
        other = {"shortName": "beispiel", "repository": "Beispiel-Org/moocp-Beispiel"}
        errors = check.check_list(listing(ENTRY, other), SCHEMA)
        self.assertEqual(len(errors), 2)


class SelectionTest(unittest.TestCase):
    def test_new_and_changed_entries(self):
        self.assertEqual(check.entries_to_verify(listing(ENTRY), {}), [ENTRY])
        self.assertEqual(check.entries_to_verify(listing(ENTRY), listing(ENTRY)), [])
        changed = ENTRY | {"audiences": ["BBS"]}
        self.assertEqual(check.entries_to_verify(listing(changed), listing(ENTRY)), [changed])

    def test_recall_of_known_plugin_needs_no_repository(self):
        recalled = ENTRY | {"recalls": [{"reason": "Schadcode."}]}
        self.assertEqual(check.entries_to_verify(listing(recalled), listing(ENTRY)), [])
        self.assertEqual(check.entries_to_verify(listing(recalled), {}), [recalled])


class RepositoryTest(unittest.TestCase):
    def fetch(self, repo=None, reporting=True, assets=None, short_name="beispiel", schema=None):
        repo = {"private": False, "license": {"key": "mit"}, "has_issues": True} | (repo or {})
        if assets is None:
            assets = ["beispiel_linux_x64_1.0.0.moocp", "beispiel_linux_x64_1.0.0.moocp.sha256", "plugin.json"]

        def fake(url):
            if url.endswith("/private-vulnerability-reporting"):
                return {"enabled": reporting}
            if url.endswith("/releases/latest"):
                return {"assets": [{"name": n, "browser_download_url": f"dl/{n}"} for n in assets]}
            if url == "dl/plugin.json":
                return {"shortName": short_name}
            if url == check.PLUGIN_SCHEMA:
                return schema or {"required": ["shortName"]}
            return repo

        return check.check_repository(ENTRY, fake)

    def test_good_repository(self):
        self.assertEqual(self.fetch(), [])

    def test_each_problem_is_reported(self):
        for case in (
            {"repo": {"private": True}},
            {"repo": {"license": None}},
            {"repo": {"has_issues": False}},
            {"reporting": False},
            {"assets": ["plugin.json"]},
            {"assets": ["beispiel_linux_x64_1.0.0.moocp", "plugin.json"]},
            {"assets": ["beispiel_linux_x64_1.0.0.moocp", "beispiel_linux_x64_1.0.0.moocp.sha256"]},
            {"short_name": "anders"},
        ):
            with self.subTest(case=case):
                self.assertEqual(len(self.fetch(**case)), 1)

    def test_one_archive_for_all_systems(self):
        archive = "beispiel_1.0.0.moocp"
        self.assertEqual(self.fetch(assets=[archive, f"{archive}.sha256", "plugin.json"]), [])

    def test_archive_of_another_name(self):
        for archive in ("anders_1.0.0.moocp", "beispiel_linux_1.0.0.moocp"):
            with self.subTest(archive=archive):
                self.assertEqual(len(self.fetch(assets=[archive, f"{archive}.sha256", "plugin.json"])), 1)

    def test_plugin_json_against_the_schema(self):
        self.assertIn("plugin.json", self.fetch(short_name=None, schema={"properties": {"shortName": {"type": "string"}}})[0])

    def test_missing_release(self):
        def fake(url):
            if url.endswith("/releases/latest"):
                raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
            return {"license": {"key": "mit"}, "has_issues": True, "enabled": True}

        self.assertIn("404", check.check_repository(ENTRY, fake)[0])


if __name__ == "__main__":
    unittest.main()
