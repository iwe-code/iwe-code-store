import hashlib
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import catalog


def record(identifier="ocean", **updates):
    label = {"en": "Ocean", "ru": "Океан", "es": "Océano"}
    source = "https://github.com/example/themes"
    return dict({
        "id": identifier, "kind": "theme", "name": label, "description": label,
        "source": source, "version": "1.0.0", "minAppVersion": "1.6.7",
        "license": "MIT", "author": "Example", "platforms": ["all"],
        "dependencies": {}, "url": source + "/releases/download/v1.0.0/ocean.json",
        "sha256": hashlib.sha256(b"theme").hexdigest(),
    }, **updates)


class CatalogTests(unittest.TestCase):
    def test_project_detection_accepts_composer_and_npm_dependencies(self):
        entry = record(kind="language")
        entry["url"] = entry["url"].replace("ocean.json", "ocean.qiwe-language")
        for value in ("symfony/framework-bundle", "@angular/core", "typescript"):
            with self.subTest(value=value):
                catalog.validate(dict(entry, detect={"requiresPackages": [value]}))
        for value in ("../framework", "symfony/..", "symfony//framework", "a/b/c", "/core"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                catalog.validate(dict(entry, detect={"requiresPackages": [value]}))

    def test_builds_localized_catalog_in_id_order(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            for identifier in ("ocean", "amber"):
                (path / f"{identifier}.json").write_text(json.dumps(record(identifier)))
            catalog.build(path, path / "output", False)
            result = json.loads((path / "output/catalog.json").read_text())
            self.assertEqual(result["schemaVersion"], 1)
            self.assertEqual([p["id"] for p in result["packages"]], ["amber", "ocean"])
            self.assertEqual(result["packages"][0]["name"]["es"], "Océano")

    def test_rejects_ambiguous_and_unavailable_dependencies(self):
        base = record()
        for records in (
            [base, base],
            [record(dependencies={"absent": "1.0.0"})],
            [base, record("other", dependencies={"ocean": "1.0.1"})],
            [record(dependencies={"other": "1.0.0"}), record("other", dependencies={"ocean": "1.0.0"})],
            [record(platforms=["macos-aarch64"]), record("other", dependencies={"ocean": "1.0.0"})],
        ):
            with self.subTest(records=records), self.assertRaises(ValueError):
                catalog.ordered_packages(records)

    def test_rejects_invalid_metadata(self):
        base = record()
        for changes in (
            {"sha256": "123"}, {"version": "1.01.0"}, {"kind": "tool"},
            {"url": base["source"] + "/releases/latest/download/theme.json"},
            {"url": base["url"].replace("example", "someone")},
            {"url": base["url"] + "?token=x"}, {"platforms": ["all", "linux-x86_64"]},
            {"name": {"en": "Ocean"}}, {"dependencies": {"ocean": "*"}},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                catalog.validate(dict(base, **changes))
        with self.assertRaises(ValueError):
            json.loads('{"id":"one","id":"two"}', object_pairs_hook=catalog.object_fields)

    def test_canonical_catalog_requires_current_file_extensions(self):
        for kind in ("language", "module"):
            entry = record(kind=kind)
            base = entry["source"] + "/releases/download/v1.0.0/ocean."
            entry["url"] = base + "qiwe-" + kind
            catalog.validate(entry)
            entry["url"] = base + "iwe-" + kind
            with self.assertRaisesRegex(ValueError, "asset format"):
                catalog.validate(entry)

    def test_wrong_file_never_replaces_previous_catalog(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            target = path / "output"
            (path / "ocean.json").write_text(json.dumps(record()))
            with patch("catalog.build_opener") as opener:
                opener.return_value.open.return_value = io.BytesIO(b"theme")
                catalog.build(path, target, True)
                saved = (target / "catalog.json").read_bytes()
                opener.return_value.open.return_value = io.BytesIO(b"bad")
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    catalog.build(path, target, True)
                self.assertEqual((target / "catalog.json").read_bytes(), saved)
                opener.return_value.open.return_value = io.BytesIO(b"theme")
                catalog.build(path, target, True)

    def test_restricts_redirects(self):
        policy = catalog.GitHubRedirect()
        for location in ("http://github.com/asset", "https://github.com.evil.invalid/asset",
                         "https://github.com@127.0.0.1/asset"):
            with self.subTest(location=location), self.assertRaises(ValueError):
                policy.redirect_request(None, None, 302, "", {}, location)
