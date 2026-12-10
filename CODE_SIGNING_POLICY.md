# Code signing policy

**Preparation draft — 8 December 2026. SCA has not been accepted into the
SignPath Foundation programme. No Foundation certificate or signing entitlement
has been granted, and no SCA release has been signed through this integration.**
This policy must be reviewed and adopted by the maintainer before activation.

## Project and scope

[Structural CAD Analyzer (SCA)](https://github.com/serhanapak/pafta_araci) is an
MIT-licensed desktop tool for reviewing structural CAD drawings. Published
source, build scripts and dependencies must be traceable to the release commit.
A signature establishes publisher/build provenance; it does not certify the
engineering correctness, safety or malware-free status of a drawing or result.

The proposed initial scope is the project's Windows entry executable `SCA.exe`.
PyInstaller embeds an upstream bootloader and packaged Python modules, so this
scope still requires SignPath's approval of the actual binary composition.
The bundled DWG reader contains upstream ACadSharp, CSUtilities and .NET runtime
code; its signing eligibility must be resolved separately with SignPath.
Qt, Python, NumPy, Microsoft runtime files and other upstream binaries must not
be selected for blanket re-signing using the project's signing policy. Their
existing signatures and applicable licence notices must be preserved.

## Responsibilities and access

The proposed author, reviewer and release approver is the repository maintainer
[@serhanapak](https://github.com/serhanapak). This role assignment is a proposal,
not evidence of configured SignPath accounts or repository permissions. The
maintainer must confirm the named roles and appoint additional reviewers if
required. Contributions from other authors require maintainer review, with
particular attention to build scripts, workflows and dependency changes.

Every signing request must receive explicit human approval in the SignPath
signing policy. GitHub environment approval is an additional control and does
not replace SignPath approval. Everyone with repository write access or a
SignPath role must enable MFA. MFA and approval configuration have not yet been
independently verified.

## Proposed release controls

- Build from a reviewed commit on the approved release branch using
  GitHub-hosted runners. Do not accept locally uploaded replacement executables.
- Run the required tests and packaged-application checks before submission.
  Upload the unsigned output as a GitHub Actions artifact and submit its
  artifact ID so SignPath can verify its origin.
- Restrict the SignPath artifact configuration to exact approved paths, product
  name and version metadata. Review the dependency inventory and licences for
  each build. No customer drawings, screenshots or private test data may enter
  the build or signing artifacts.
- Protect signing credentials with a restricted GitHub environment. Do not
  expose them to fork pull requests, unreviewed workflow changes or logs.
  Pin reviewed third-party actions to immutable commit IDs before activation.
- Verify the returned Authenticode signature, trusted chain, approved signer,
  timestamp and unchanged file metadata on Windows. Preserve hashes of other
  package files and reject unexpected modifications. Create the final ZIP and
  its SHA-256 file only after successful verification.
- Publish only after release approval; retain the source commit, workflow run,
  artifact hashes, signing request ID and verification evidence. A failed or
  unavailable signing service must never produce a release labelled signed.

## Privacy and installation

The application processes drawings locally. Inspection of the current Python
application source found no drawing-upload, telemetry or automatic-update
client. Logs, preferences and optional review decisions are local. User-requested
support sharing and browsing are separate actions. This observation is not a
complete network audit of every redistributed native library.

Signing sends the approved software build and associated build metadata to
GitHub Actions and SignPath. It must never send users' CAD drawings or private
test results. These developer services have their own
[GitHub privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)
and [SignPath privacy policy](https://signpath.io/privacy-policy).

The Windows package is portable. Optional shortcut installation must be
user-initiated and documented. Removal instructions, including optional shortcuts
and local settings, must accompany releases; see the
[application preparation audit](docs/signpath_basvuru_hazirligi_20261208.md).
Do not disable SmartScreen, Defender or script execution protections.

## Attribution after acceptance

The following attribution is reserved for **after** Foundation acceptance and
activation. It is not a claim about the present unsigned releases:

> Free code signing provided by [SignPath.io](https://signpath.io/), certificate by
> [SignPath Foundation](https://signpath.org/).

Upon activation, update this status, publish the approved team roles and place
a **Code signing policy** link on the project home page and signed release pages.
Acceptance and signatures do not guarantee that all Windows reputation warnings
will immediately disappear.

## References

- [Foundation eligibility and conditions](https://signpath.org/terms.html)
- [Foundation application](https://signpath.org/apply)
- [GitHub trusted-build integration](https://docs.signpath.io/trusted-build-systems/github)
- [Metadata restrictions](https://docs.signpath.io/artifact-configuration/reference#metadata-restrictions)
