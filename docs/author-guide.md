# Publish a package in the QIWE Code Store

[Русский](author-guide.ru.md) · [Store overview](../README.md)

Keep your source and release files in your own public GitHub repository.
The store accepts a small JSON record pointing to an exact release file.
After publication, users can find the package in **Settings → Store**.

## Choose what to publish

| What you built | What to distribute | Working example |
| --- | --- | --- |
| Colors, fonts, icons or editor appearance | A theme JSON file with light and dark variants | [Tide](https://github.com/qiwe-code/qiwe-code-packages/tree/main/packages/iwe-tide) |
| A workspace panel with buttons or actions | An executable module using the QIWE Code module protocol | [Counter source](https://github.com/qiwe-code/qiwe-code-packages/tree/main/crates/counter) |
| Completion, definitions, diagnostics or framework navigation | A language profile and, optionally, a native adapter | [Vue profile](https://github.com/qiwe-code/qiwe-code-packages/blob/main/packages/vue/language.json) |
| A regular app, library, starter or example project | A normal GitHub repository or release | [Vue project opened in QIWE Code](https://github.com/qiwe-code/qiwe-code-packages/tree/main/tests/projects/vue) |

Share an ordinary project directly. Users clone it and open its directory in QIWE Code.
To expose its functionality inside QIWE Code, package the panel or language integration separately.
A GitHub repository alone does not provide an installable store package.

The commands below use a POSIX shell. Windows users can run them in Git Bash.

## Prepare the package

Choose a unique lowercase ID and a package version such as `1.0.0`.
Keep the ID across updates. Record the minimum compatible editor version, publisher, license, and three translations.
The official examples keep these fields together in `packages/<id>/release.json`. [Tide metadata](https://github.com/qiwe-code/qiwe-code-packages/blob/main/packages/iwe-tide/release.json)

**Theme.** Copy Tide's `theme.json` into your repository. Set your own `id`, display `name`, dark palette and light palette.
Keep `version: 1` in this file. It identifies the theme format. The release record carries the package version.
Import the file in **Settings → General → Import theme**. Check both appearances.
Publish this JSON file directly. The limit is 256 KiB. [Theme format](https://github.com/qiwe-code/qiwe-code/blob/main/docs/themes.md)

For a theme named `my-theme` at version `1.0.0`, prepare the release file in your repository:

```sh
mkdir -p dist
cp theme.json dist/my-theme-1.0.0.json
```

**Module.** Implement the version 1 protocol. Counter receives JSON lines on standard input and sends panel updates on standard output.
Compile for every advertised target. Build a gzip-compressed tar archive with these paths:

```text
manifest.json
binaries/<target>/<executable>
```

Set `api: 1`, the ID, package version and minimum editor version in the manifest.
Include translated names and descriptions, panel placement and permissions.
Its `entry` object maps each target to its executable filename. Use the `.exe` filename on Windows.
Declare the permissions the module uses. Test its panel actions, disable it, enable it again, then remove it.
Use the module guide for the full manifest and protocol messages. [Module development guide](https://qiwe-code.ru/docs/module-development/)

**Language package.** Start with a profile for an external language server or add a native adapter.
The signed archive contains `manifest.json` and `assets/language.json`.
Both files identify the same package and version. The manifest also declares `minAppVersion`.
A profile uses `schema: 1`. Its routes map extensions to language IDs and select the server and its arguments.
A profile using an external program can have an empty manifest `entry`.
For a bundled adapter, include `binaries/<target>/<executable>` and list each target in `entry`.
Test with the real server, project dependencies and a small project containing a known definition.
For Vue, open `src/App.vue` and follow `UserCard` with ⌘B on macOS or Ctrl+B on Windows and Linux.
Document the required server versions and installation steps. [Vue fixture](https://github.com/qiwe-code/qiwe-code-packages/tree/main/tests/projects/vue) · [Tool versions](https://github.com/qiwe-code/qiwe-code-packages/blob/main/TOOLS.md) · [Archive format](https://github.com/qiwe-code/qiwe-code/blob/main/docs/package-store.md)

### Reproduce the examples locally

Clone the official examples with Git. Run the following commands from the repository root using Python 3.11+. [Official packages](https://github.com/qiwe-code/qiwe-code-packages)
The native example uses Rust and an Apple Silicon Mac. Use the matching toolchain and target for other systems.

```sh
python3 tools/package.py qiwe-tide
python3 tools/package.py vue --unsigned
cargo build --workspace --release --locked
python3 tools/assemble.py macos-aarch64 target/release
python3 tools/package.py qiwe-counter --target macos-aarch64 --unsigned
```

The packager accepts `qiwe-tide` and `qiwe-counter` as aliases for the existing package IDs.
The Tide example produces `dist/qiwe-tide-0.1.1.json` and `dist/iwe-tide-v0.1.1.catalog.json`.
Unsigned examples produce local `.unsigned` archives without catalog records.
The official releases include signed archives and their catalog records. [Counter 0.1.0](https://github.com/qiwe-code/qiwe-code-packages/releases/tag/iwe-counter-v0.1.0) · [Vue 0.1.0](https://github.com/qiwe-code/qiwe-code-packages/releases/tag/vue-v0.1.0)
The reference packager uses specific executable names for Counter and the framework adapter.
Supply your own build and packaging steps for other executable names. [Reference packager](https://github.com/qiwe-code/qiwe-code-packages/blob/main/tools/package.py)

### Package your own executable or language profile

Create `stage/manifest.json` with your package metadata. Put your compiled binaries or language profile under `stage/`.
These examples assume you already prepared the named files. Run only the command for your package kind.
For a module built for Apple Silicon, set `entry` to `{"macos-aarch64":"my-panel"}` in its manifest.
Use the same archive for additional targets by adding their executable paths and manifest entries.

```sh
mkdir -p dist
tar -czf dist/my-panel-1.0.0.qiwe-module.unsigned -C stage manifest.json binaries/macos-aarch64/my-panel
```

For a portable profile, use an empty `entry` and put the language profile in `stage/assets/language.json`.
The signer will add the payload digests and signature.

```sh
mkdir -p dist
tar -czf dist/my-language-1.0.0.qiwe-language.unsigned -C stage manifest.json assets/language.json
```

## Obtain the QIWE Code signature

Every module and language package needs a trusted QIWE Code Ed25519 signature, including profiles without executables.
Request maintainer review with your source commit, build instructions, declared permissions, targets and candidate archive.
You can start the discussion in the store repository. Only the maintainer needs the signing credential. [Store issues](https://github.com/qiwe-code/qiwe-code-store/issues)

The maintainer runs the signer from editor release v1.6.8 or a later reviewed version in the protected signing environment.
Here, `../qiwe` contains the editor checkout for the reviewed release tag.
Set `minAppVersion` to `1.6.8` or later in new signed packages and their catalog records.
For example, this command takes an author-built Counter archive and writes a separate signed asset:

```sh
python3 ../qiwe/.github/scripts/sign-module.py dist/qiwe-counter-0.1.0.qiwe-module.unsigned \
  --out dist/qiwe-counter-0.1.0.qiwe-module
```

The v1.6.8 signer reads `IWE_MODULE_SIGNING_KEY` and checks its public key against `assets/module-release-public-key.bin`.
It writes the signature to `manifest.sig`. QIWE Code also retains `assets/module-public-key.bin` for packages signed with its previous key.
It signs the manifest, including SHA-256 digests of the payload files. Language archives use the same signer.
For official packages, the protected workflow builds the signed asset and its record together.
Download verification keys from the editor release you trust. [v1.6.8 public key](https://github.com/qiwe-code/qiwe-code/blob/v1.6.8/assets/module-release-public-key.bin) · [v1.6.8 signer](https://github.com/qiwe-code/qiwe-code/blob/v1.6.8/.github/scripts/sign-module.py) · [Official workflow](https://github.com/qiwe-code/qiwe-code-packages/blob/main/.github/workflows/packages.yml)

Open **Settings → Modules → Install from file** and select the signed archive.

## Publish a versioned GitHub Release

Use this example from your package repository. Replace the repository, ID, version and extension with your values.
Place the final theme or signed archive at the asset path. Commit the corresponding source before tagging it.

```sh
REPOSITORY=OWNER/REPO
PACKAGE_ID=my-theme
VERSION=1.0.0
TAG="${PACKAGE_ID}-v${VERSION}"
ASSET="dist/${PACKAGE_ID}-${VERSION}.json"

git tag "$TAG"
git push origin "$TAG"
gh release create "$TAG" "$ASSET" --repo "$REPOSITORY" --verify-tag \
  --title "$PACKAGE_ID $VERSION" --generate-notes
```

Use `.json`, `.qiwe-module` or `.qiwe-language` for assets in the shared catalog.
Existing editor versions validate every catalog URL before displaying packages.
Calculate the digest **after signing** using the final release bytes.
To check the public copy, download the asset into a new directory and compare it:

```sh
VERIFY_DIR=$(mktemp -d)
gh release download "$TAG" --repo "$REPOSITORY" --pattern "${ASSET##*/}" --dir "$VERIFY_DIR"
cmp "$ASSET" "$VERIFY_DIR/${ASSET##*/}"
```

## Create the store record

Use the packager's generated `<tag>.catalog.json` when available.
Otherwise start with your `release.json`, following the metadata example above.
The following script adds the release location, target list and SHA-256 digest.
It accepts a portable theme by default. Set `PLATFORMS` to comma-separated target names for native packages.

```sh
PLATFORMS=all
python3 - "$REPOSITORY" "$TAG" "$ASSET" "$PLATFORMS" <<'PY'
import hashlib, json, sys
from pathlib import Path

repo, tag, asset_name, platforms = sys.argv[1:]
asset = Path(asset_name)
record = json.loads(Path("release.json").read_text(encoding="utf-8"))
source = f"https://github.com/{repo}"
record.update(source=source, url=f"{source}/releases/download/{tag}/{asset.name}",
              platforms=platforms.split(","), sha256=hashlib.sha256(asset.read_bytes()).hexdigest())
output = asset.parent / f"{tag}.catalog.json"
output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(output, record["sha256"])
PY
```

| Record fields | What to provide |
| --- | --- |
| `id`, `kind` | A unique ID starting with a lowercase letter, followed by lowercase letters, digits or hyphens. Maximum 64 characters. Choose `theme`, `module` or `language`. |
| `name`, `description` | Each field contains `en`, `ru` and `es` text. |
| `author`, `license`, `source` | Publisher, distribution license, and the public HTTPS GitHub repository owning the release. |
| `version`, `minAppVersion` | Exact semantic versions for the package and the earliest compatible QIWE Code, respectively. |
| `url`, `sha256` | Tagged asset URL under the source repository and 64 lowercase hexadecimal characters. |
| `platforms` | Use `["all"]` for portable files. Otherwise list the targets actually supported by this asset. |
| `dependencies` | Use `{}` or map store package IDs to exact versions. Vue's record requires `{"typescript":"0.1.0"}`. |
| `detect` | Optional for language packages. Use `rootFiles`, `requiresPackages` and/or `extensions` to suggest support when opening a project. |

In `requiresPackages`, specify a project dependency such as `typescript`, `@angular/core`, or `symfony/framework-bundle`.

Store dependencies and external tools are separate. The Vue store dependency installs the TypeScript package.
Users still need the compatible Vue server and project libraries.
Every store dependency must support all platforms listed by its dependent.
The validator rejects missing dependencies, version conflicts, cycles and duplicate IDs.
List target names from the validator. [Vue metadata](https://github.com/qiwe-code/qiwe-code-packages/blob/main/packages/vue/release.json) · [Validator](../scripts/catalog.py) · [Published Tide record](../entries/iwe-tide.json)

## Validate and submit the pull request

Fork the store. In a local checkout of **your store fork**, create a branch.
Copy the final record as `entries/<id>.json`. Supply the absolute path to your package checkout below.

```sh
SOURCE_DIR=/absolute/path/to/your-package
git switch -c "package-${PACKAGE_ID}-${VERSION}"
cp "$SOURCE_DIR/dist/$TAG.catalog.json" "entries/$PACKAGE_ID.json"
python3 -m unittest discover -s scripts -v
python3 scripts/catalog.py
python3 scripts/catalog.py --verify-assets
git add "entries/$PACKAGE_ID.json"
git commit -m "Publish $PACKAGE_ID $VERSION"
git push -u origin HEAD
gh pr create --repo qiwe-code/qiwe-code-store --base main --web
```

Set the variables again if you open a new shell. Include the release URL, supported systems and test results in the PR.
The online check downloads all referenced assets and verifies their sizes and hashes.
QIWE Code also checks the signature during installation. Test the exact release file with a compatible editor.
After merge, the Catalog workflow validates the records and deploys GitHub Pages.
Refresh **Settings → Store**, install the package, and check its behavior. [Catalog workflow](https://github.com/qiwe-code/qiwe-code-store/actions/workflows/catalog.yml) · [Public catalog](https://qiwe-code.github.io/qiwe-code-store/catalog.json)

## Update a published package

Keep the package ID. Increase its version and update the profile or manifest where applicable.
Publish a new tagged release with the new asset. Recalculate its SHA-256 digest.
Replace the same `entries/<id>.json` and update any records pinning the old dependency version in the same PR.
Declare the minimum editor version and supported targets for the new release. Keep previous release files available.
After catalog deployment, verify **Update** from the previous installed version. [Tide update](https://github.com/qiwe-code/qiwe-code-store/commit/dd63003)
