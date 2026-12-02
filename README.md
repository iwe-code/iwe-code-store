# QIWE Code Store

This repository publishes package records for the QIWE Code settings window.
Authors keep source code and release files in their own GitHub repositories.
The migration preserves package IDs, versions, signatures and SHA-256 digests.
Catalog records point to byte-identical downloads under their current QIWE filenames.
Editors through version 1.6.8 use the previous store address. Update the editor to access the current catalog.
The application reads the [public catalog](https://qiwe-code.github.io/qiwe-code-store/catalog.json).

## Publish a package

Follow the author guide to build a theme, module, or language package and submit its release to the store.
Choose [English](docs/author-guide.md) or [Русский](docs/author-guide.ru.md).

1. Choose a stable package ID and an exact semantic version.
2. Build your release file. Themes use JSON. Modules use `.qiwe-module`. Language packages use `.qiwe-language`.
3. Obtain a QIWE Code maintainer signature for every module and language package before publishing its release file.
4. Attach the final file to a versioned GitHub release and calculate its SHA-256 digest.
5. Add `entries/<id>.json` and open a pull request. Use the record format below.
6. Run `python3 -m unittest discover -s scripts -v` and `python3 scripts/catalog.py --verify-assets` with Python 3.11 or newer.

| Field | Meaning |
| --- | --- |
| id, kind | Stable lowercase ID and one of `module`, `theme`, or `language` |
| name, description | Objects containing English, Russian and Spanish text under `en`, `ru`, and `es` |
| author, license | Publisher name and distribution license |
| version, minAppVersion | Exact package version and earliest compatible QIWE Code version |
| source | HTTPS GitHub repository URL |
| url, sha256 | Tagged release asset URL and lowercase SHA-256 digest of its final bytes |
| platforms | List of supported targets, or `["all"]` for a portable package |
| dependencies | Object mapping package IDs to exact versions, or an empty object |
| detect | Optional language project markers under `rootFiles`, `requiresPackages`, and `extensions` |

List one current version per ID. Update dependent records together when a shared dependency changes.
Keep released files immutable. Publish a new tag for every change.
Use named targets from `scripts/catalog.py` for platform-specific builds.

## Maintain the catalog

Enable GitHub Actions as the repository's Pages source and allow deployments from `main`.
Pull requests check records, dependencies, release availability and downloaded file digests.
The main workflow runs these checks again before publishing the catalog.

For recovery, revert the affected catalog records and run the Catalog workflow.
The workflow publishes an artifact only after successful validation.
Keep earlier package releases available to existing installations.
