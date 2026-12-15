# Beta 3 distribution audit (Windows, macOS) — static review

Date 2026-12-16, branch `beta3/dagitim`. **Static review of the recipes only.** No Windows
machine was available: nothing here was tested on Windows. The install/run/uninstall
checks exist as CI jobs (`windows-kurulum.yml` → `kurulum_dogrula.ps1`) and have to be
run there; a GitHub runner is not a clean desktop either.

## 1. Windows (`paketleme/windows/sca_kurulum.iss`, `.github/workflows/windows-kurulum.yml`)

| Item | Finding |
|---|---|
| Install scope | `PrivilegesRequired=lowest`, `DefaultDirName={autopf}\SCA` → `%LOCALAPPDATA%\Programs\SCA`, per-user only. The command-line override to an all-users install was removed (lead, after this audit), so the user-data paths removed on request are always the installing user's own. Guarded by `testler/test_kurulum_betigi.py`. |
| Identity | Fixed `AppId`; Apps list name `SCA · Structural CAD Analyzer 0.2.2-beta.3`; Start-menu group `SCA` with the program, *Sample plans* (`{app}\demo`), quick start guide, evaluation form and uninstall shortcuts (names localised to the setup language). |
| Update over an older install | Same AppId → installs over it. `[InstallDelete]` removes only `{app}\_internal` first (stale modules), inside the app folder. `CloseApplications=yes` asks to close a running SCA. Over the beta.1/beta.2 **ZIP** packages there is nothing to update: they were never installed; the old extracted folder stays where the user put it. |
| Uninstall — files | Inno removes the files it installed; `[UninstallDelete]` has only `dirifempty {app}`. Field-test result folders (`test-result-*`, written next to `SCA.exe` by the packaged field-test script) are the tester's evidence and are kept: the program folder stays when they exist (changed by the lead after this audit; the audit had found them deleted without a question). Guarded by `testler/test_kurulum_betigi.py`. |
| Uninstall — user data | `[Code]` deletes, only if the user answers **Yes** (default button **No**) or a silent uninstall is given `/PURGEUSERDATA`: registry key `HKCU\Software\SCA\Structural CAD Analyzer` (+ empty `HKCU\Software\SCA`), `%LOCALAPPDATA%\Structural CAD Analyzer` and `%APPDATA%\Structural CAD Analyzer`. These are exactly the folders the program writes (`QStandardPaths.AppLocalDataLocation` with no organisation name, fallback `%APPDATA%` in `gui/kontrol.py`; logs under `…\gunluk`). No other path is deleted; drawings and exported results (saved where the user chooses, default the home folder) are never touched. |
| Registry at install | One value, `arayuz/dil` = setup language, `createvalueifdoesntexist` (an existing choice is kept). |
| Signing | Neither `SCA.exe` nor the setup program is code-signed (`CODE_SIGNING_POLICY.md`). Testers will see **SmartScreen: "Windows protected your PC" → More info → Run anyway**, and possibly a browser warning "not commonly downloaded". Some offices block unsigned programs by policy (AppLocker/WDAC); then SCA cannot be tested there. |
| Antivirus | PyInstaller bootloaders are sometimes flagged heuristically; unsigned increases the chance. Not measured. |
| Missing-file risks | The workflow builds `docs/beta3/*.md` into `belgeler/*.html` (four files; now present on this branch) and copies `demo_*.dxf`, the field-test script and a synthetic DWG; the shortcut targets exist only if those steps ran. The DWG reader is optional in the spec (warning only); `paket.yml` checks it is present, `windows-kurulum.yml` relies on the sample test. |
| Two Windows forms | `windows-release.yml` still makes `SCA-v0.2.2-beta.3-win-x64.zip`; `windows-kurulum.yml` makes the setup program. Owner decision: publish one or both (documents now describe the setup program). |
| SHA-256 | Setup step writes `<setup>.sha256`; new steps write and check `SHA256SUMS.txt` and the install job verifies the downloaded setup against it before installing. |

## 2. macOS (`paketleme/sca.spec` BUNDLE, `.github/workflows/paket.yml`)

| Item | Finding |
|---|---|
| Form | `Structural CAD Analyzer.app` (arm64 only), archived with `ditto` to `SCA-macos-arm64.zip`. No Intel build, no DMG/installer. |
| Signing | Ad-hoc signature only; **not Developer ID signed, not notarized**. Gatekeeper on macOS 15+ shows "Apple could not verify … is free of malware"; the user must go to System Settings → Privacy & Security → *Open Anyway* (the right-click → Open bypass no longer works on macOS 15). Do not tell testers to run `xattr -d com.apple.quarantine` or disable Gatekeeper. |
| Install / update / uninstall | Drag-and-drop by the user; update = replace the app; uninstall = delete the app. User data in `~/Library/Application Support/Structural CAD Analyzer` and the preferences plist stay; nothing deletes user files. |
| Bundle | `bundle_identifier=tr.sca.structural-cad-analyzer`; the DWG reader is a separate self-contained executable inside the bundle — with ad-hoc signing it is quarantined together with the app. |
| SHA-256 | New step writes `SHA256SUMS-macos-arm64.txt` and checks it with `shasum -a 256 -c`; uploaded as a separate artifact so the app artifact layout is unchanged. |

## 3. Package size (local measurement)

A local macOS build from 2026-12-09 (`dist/SCA` in the main checkout; older than this
branch) is **187 MB** unpacked: DWG reader (self-contained .NET single file) **84 MB**,
PySide6 58 MB (Qt libraries 34 MB of it; Qt translations 6.9 MB), numpy 6.9 MB, Python
runtime ~13 MB, OpenSSL 5.7 MB, ezdxf 1.7 MB.

| Reduction | Estimated saving (unpacked) | Risk | Status |
|---|---|---|---|
| Keep only `qtbase_{tr,de,fr,it,es,sv}.qm` of the Qt translations (the program loads nothing else) | ~5.7 MB (6.9 → 1.2 MB) | Low | **Done in `sca.spec`, needs a CI build to confirm** |
| Exclude `PySide6.QtNetwork` (+ its tls/networkinformation plugins); SCA imports only QtCore/QtGui/QtWidgets and has no network code | ~4 MB | Low | **Done in `sca.spec`, needs a CI build to confirm** (if a Qt plugin still pulls it in, the build log shows it) |
| .NET reader: `EnableCompressionInSingleFile=true` | ~40–50 % of 84 MB on disk | Medium (start-up time, AV heuristics) | Proposed only |
| .NET reader: `InvariantGlobalization=true` (drops ICU) | ~30 MB on Linux/macOS where ICU is bundled | Medium (code-page/text handling in ACadSharp must be checked with Turkish/Nordic DWGs) | Proposed only |
| .NET reader: trimming (`PublishTrimmed`) | large | **High** (ACadSharp uses reflection) | Not recommended for Beta 3 |
| Drop `_ssl`/OpenSSL from the Python runtime | ~6 MB | Medium (hashlib falls back to built-ins; must be verified) | Proposed only |
| Exclude QtDBus on macOS/Windows | <1 MB | Low–medium | Not worth it now |

The setup program is LZMA2-compressed, so installer-size savings are smaller than the
unpacked numbers.

## 4. Licence compliance summary

Bundled at run time: SCA (MIT); PySide6-Essentials + shiboken6 6.12 (LGPL-3.0 chosen;
shipped as separate unmodified shared libraries in a folder build → replaceable; LGPL and
GPL texts, source links in `lisanslar/THIRD_PARTY_NOTICES.md`); ezdxf (MIT); numpy
(BSD-3 + 0BSD/MIT/Zlib/CC0 for bundled parts, dist-info licences copied); fontTools
(MIT), pyparsing (MIT), typing_extensions (PSF-2.0); CPython (PSF) and its bundled
libraries — OpenSSL 3 is Apache-2.0 and was **not** listed in the macOS Python licence
file, so a notice row and `lisanslar/Apache-2.0.txt` were added; PyInstaller bootloader
(GPL-2.0+ with bootloader exception, `COPYING.txt` shipped); ACadSharp + CSUtilities
(MIT); .NET runtime (MIT + its ThirdPartyNotices). Build-only, not shipped: PyInstaller
(analysis part), altgraph, macholib, pip, setuptools, pytest, Pygments, packaging.

Obligations met by the recipe: licence texts in `lisanslar/` and `*.dist-info/licenses`
in the package; Qt kept as replaceable shared libraries. Open: the Windows Inno Setup
program itself (Inno Setup licence permits free use; no notice needed in the product);
a statement of the exact Qt source version (6.12.0) is in the notices.

**Vulnerability scan (pending owner approval — sends the dependency list to an external
service):**

```sh
python -m venv /tmp/audit && /tmp/audit/bin/pip install pip-audit   # separate venv
/tmp/audit/bin/pip-audit --strict --desc -r <(.venv/bin/python -m pip freeze --exclude-editable)
# or, OSV only:  pip-audit -s osv ...
dotnet list pafta/dwg_sidecar/PaftaDwgReader.csproj package --vulnerable --include-transitive
```
