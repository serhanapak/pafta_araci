# SignPath Foundation application text — preparation only

Status: not submitted by this work; no acceptance, certificate or signing service
has been granted. Confirm every statement against the final public repository
and release before submitting. The public application page uses an embedded
form whose field labels were not accessible in this review; the text below is
organised by topic, not presented as a transcription of its current fields.

## Project details

- Project: **Structural CAD Analyzer (SCA)**
- Repository and project home: https://github.com/serhanapak/pafta_araci
- Licence: MIT for project code; redistributed components retain their licences.
- Maintainer: https://github.com/serhanapak
- Existing Windows prerelease: https://github.com/serhanapak/pafta_araci/releases/tag/v0.2.0-windows-rc.1
- Code signing policy draft: `CODE_SIGNING_POLICY.md` in the prepared working tree.
  The intended public URL is
  https://github.com/serhanapak/pafta_araci/blob/main/CODE_SIGNING_POLICY.md;
  do not submit that URL as available until the document has been approved and published.

## Short project description

Structural CAD Analyzer (SCA) is an MIT-licensed desktop application for reviewing
structural floor-plan drawings in DXF and DWG formats. It identifies candidate
columns, shear walls, beams and grid axes, preserves source references, and
highlights uncertain results for human review. It is a drawing-review aid, not
a structural design or safety-certification system.

## Detailed project description

Structural CAD Analyzer (SCA) helps engineers review the CAD drawings exchanged
by structural offices. It reads DXF files directly and DWG files through a local
ACadSharp-based helper. The application examines drawn geometry and annotations
to report candidate columns, shear walls, beams and grid axes, retaining source
entity references so users can inspect individual findings. Scope and unit
checks prevent unsupported physical interpretations, and uncertain associations
remain visible for review.

The desktop interface supports Turkish, English, German, French, Italian,
Spanish and Swedish. The project also provides command-line and Python
interfaces. Project code is MIT licensed; Qt/PySide6 and the other redistributed
open-source components retain their respective licences and notices. Drawings
are processed locally. Private engineering drawings and customer data are not
part of the public release or signing inputs.

SCA already has an unsigned Windows x64 prerelease. The project is actively
maintained, with synthetic regression tests and separately held private-drawing
validation. Existing validation is limited and does not establish general
engineering accuracy. SCA is not a replacement for independent engineering
judgement or a structural safety assessment.

## Why code signing is requested

We are preparing an application for the free SignPath Foundation open-source
programme to give Windows users verifiable publisher and build provenance for
our downloadable application. The current Windows prerelease is unsigned.
We do not claim that we have been accepted or that signing will eliminate every
SmartScreen or antivirus warning. We intend to use reviewed GitHub-hosted builds,
restricted artifact selection and explicit manual approval for every signing
request. No signing credentials or private key will be distributed with SCA.

## Build and binary-composition disclosure

The Windows application is packaged with PyInstaller in one-folder mode. It
includes Python, Qt/PySide6 and other open-source runtime dependencies. The DWG
helper is built from our C# entry point with vendored ACadSharp and CSUtilities,
and is currently published with a self-contained .NET runtime.

We propose signing only `SCA.exe` initially, subject to your review of its
PyInstaller bootloader and embedded dependencies. We will not blanket-sign
upstream libraries. Please confirm the permitted scope and whether our DWG
helper or its packaging requires a separate configuration. The helper currently
has different product/version metadata; it is excluded from the signing draft
until its scope and metadata requirements have been resolved.

## Maintainer confirmation before sending

Confirm contact email privately in the application form; no email is invented
here. Confirm MFA, author/reviewer/approver identities, repository controls,
public policy availability, redistribution notices and an approved dependency
inventory. Do not describe planned controls as already enabled. This young
project's reputation and suitability remain subject to Foundation review.
