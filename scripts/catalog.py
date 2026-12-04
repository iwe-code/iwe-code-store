"""Validate versioned package records and generate the public QIWE Code catalog."""
import argparse
import hashlib
import json
import re
import sys
from graphlib import TopologicalSorter
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ID = r"[a-z][a-z0-9-]{0,63}"
NUMBER = r"(?:0|[1-9][0-9]*)"
PRE = rf"(?:{NUMBER}|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
SEMVER = rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-{PRE}(?:\.{PRE})*)?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
REPO = r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+"
COMPONENT = r"[A-Za-z0-9._+-]+"
COMPOSER_PART = r"[a-z0-9][a-z0-9_.-]*"
PACKAGE_MARKER = rf"(?:(?:@[\w.-]+/)?[\w.-]+|{COMPOSER_PART}/{COMPOSER_PART})"
TARGETS = {
    "macos-aarch64", "macos-x86_64", "linux-x86_64", "linux-x86",
    "linux-aarch64", "windows-x86_64", "windows-x86", "windows-aarch64",
}
KINDS = {"theme": ".json", "module": ".qiwe-module", "language": ".qiwe-language"}
LIMITS = {"theme": 256 * 1024, "module": 128 << 20, "language": 128 << 20}
FIELDS = {
    "id", "kind", "name", "description", "author", "version", "source", "license",
    "minAppVersion", "platforms", "dependencies", "url", "sha256",
}
GITHUB_HOSTS = {"github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"}


def object_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate field {key}")
        result[key] = value
    return result


def matches(value, expression):
    return isinstance(value, str) and re.fullmatch(expression, value) is not None


def localized(value):
    return isinstance(value, dict) and set(value) == {"en", "ru", "es"} and all(
        isinstance(text, str) and 0 < len(text.strip()) <= 1024 for text in value.values()
    )


def validate(entry):
    if not isinstance(entry, dict) or set(entry) - {"detect"} != FIELDS:
        raise ValueError("Unexpected or missing package fields")
    for key, pattern in (("id", ID), ("version", SEMVER), ("minAppVersion", SEMVER),
                         ("source", REPO), ("sha256", r"[a-f0-9]{64}")):
        if not matches(entry[key], pattern):
            raise ValueError(f"Invalid {key}")
    for key in ("name", "description"):
        if not localized(entry[key]):
            raise ValueError(f"Supply English, Russian and Spanish text for {key}")
    for key in ("license", "author"):
        if not isinstance(entry[key], str) or not 0 < len(entry[key].strip()) <= 256:
            raise ValueError(f"Invalid {key}")
    kind = entry["kind"]
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("Unknown package kind")
    if "detect" in entry:
        detection = entry["detect"]
        if kind != "language" or not isinstance(detection, dict) or not detection:
            raise ValueError("Project detection requires a language package")
        for field, markers in detection.items():
            if field not in ("rootFiles", "requiresPackages", "extensions"):
                raise ValueError("Unknown project detection field")
            pattern = PACKAGE_MARKER if field == "requiresPackages" else r"[a-zA-Z0-9_.-]+"
            if not isinstance(markers, list) or len(markers) > 64 or not all(
                matches(marker, pattern) and marker not in (".", "..") and len(marker) <= 128
                for marker in markers
            ):
                raise ValueError(f"Invalid detection markers for {field}")
    targets = entry["platforms"]
    if targets != ["all"] and (
        not isinstance(targets, list) or not targets
        or not all(isinstance(target, str) and target in TARGETS for target in targets)
        or len(set(targets)) != len(targets)
    ):
        raise ValueError("Invalid platforms")
    deps = entry["dependencies"]
    if not isinstance(deps, dict) or not all(
        matches(key, ID) and matches(version, SEMVER) for key, version in deps.items()
    ):
        raise ValueError("Dependencies require a package ID and an exact version")
    prefix = entry["source"] + "/releases/download/"
    url = entry["url"]
    if not isinstance(url, str) or not url.startswith(prefix):
        raise ValueError("Use an asset from a tagged release in the source repository")
    parts = url[len(prefix):].split("/")
    if len(parts) != 2 or not all(matches(part, COMPONENT) and part not in (".", "..") for part in parts):
        raise ValueError("Invalid release tag or asset name")
    if parts[0] == "latest" or not parts[1].endswith(KINDS[kind]):
        raise ValueError("Unexpected release tag or asset format")


class GitHubRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parts = urlsplit(newurl)
        if parts.scheme != "https" or parts.netloc not in GITHUB_HOSTS:
            raise ValueError("Unexpected release download host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def verify_asset(entry):
    request = Request(entry["url"], headers={"User-Agent": "qiwe-code-store"})
    hasher = hashlib.sha256()
    size = 0
    with build_opener(GitHubRedirect()).open(request, timeout=30) as response:
        while block := response.read(1 << 20):
            size += len(block)
            if size > LIMITS[entry["kind"]]:
                raise ValueError(f"{entry['id']}: asset exceeds its size limit")
            hasher.update(block)
    if not size or hasher.hexdigest() != entry["sha256"]:
        raise ValueError(f"{entry['id']}: empty asset or SHA-256 mismatch")


def ordered_packages(entries):
    index = {}
    for entry in entries:
        validate(entry)
        identifier = entry["id"]
        if identifier in index:
            raise ValueError(f"Duplicate package {identifier}")
        index[identifier] = entry
    # Process the dependency graph iteratively to support long dependency chains.
    graph = TopologicalSorter()
    for identifier, entry in index.items():
        for dependency, version in entry["dependencies"].items():
            target = index.get(dependency)
            if target is None or target["version"] != version:
                raise ValueError(f"{identifier} requires {dependency} {version}")
            targets = set(TARGETS if entry["platforms"] == ["all"] else entry["platforms"])
            supported = set(TARGETS if target["platforms"] == ["all"] else target["platforms"])
            if not targets <= supported:
                raise ValueError(f"{dependency} does not support every platform of {identifier}")
        graph.add(identifier, *entry["dependencies"])
    tuple(graph.static_order())
    return [index[key] for key in sorted(index)]


def build(records, output, verify):
    entries = []
    for path in sorted(records.glob("*.json")):
        if path.stat().st_size > 64 * 1024:
            raise ValueError(f"{path}: record exceeds 64 KiB")
        try:
            entry = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=object_fields)
            validate(entry)
            if entry["id"] != path.stem:
                raise ValueError("The record filename must match the package ID")
        except ValueError as error:
            raise ValueError(f"{path}: {error}") from error
        entries.append(entry)
    if not entries:
        raise ValueError("No package records found")
    packages = ordered_packages(entries)
    if verify:
        for entry in packages:
            verify_asset(entry)
    catalog = json.dumps({"schemaVersion": 1, "packages": packages}, ensure_ascii=False, indent=2) + "\n"
    if len(catalog.encode("utf-8")) > 2 << 20:
        raise ValueError("Catalog exceeds 2 MiB")
    output.mkdir(parents=True, exist_ok=True)
    (output / "catalog.json").write_text(catalog, encoding="utf-8")
    (output / ".nojekyll").touch()
    print(f"Prepared {len(packages)} packages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", default=Path("entries"), type=Path)
    parser.add_argument("--out", default=Path("public"), type=Path)
    parser.add_argument("--verify-assets", action="store_true")
    args = parser.parse_args()
    try:
        build(args.records, args.out, args.verify_assets)
    except (ValueError, OSError) as problem:
        sys.exit(str(problem))
