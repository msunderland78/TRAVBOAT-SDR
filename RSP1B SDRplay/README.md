# SDRplay reference material

Owner-supplied files, saved here on 2026-12-07. On 2026-12-09 the owner said
they are for an optional, different SDR in the future and can otherwise be
ignored. They are preserved unchanged.

**This folder is not a decision.** No SDRplay hardware is selected, installed or
tested. The receiver in this project remains the RTL-SDR Blog V3 with the pinned
`librtlsdr` driver. Do not run the installer or deploy SDRconnect on BOATPI5 or
a workstation as routine work; that needs an owner-selected task.

| File | Bytes | What the file name and document title say |
| --- | --- | --- |
| `NodeRed_Module_Example.pdf` | 712,953 | PDF, 4 pages, titled "NodeRedModuleExample" |
| `RSPdxR2_Datasheet.pdf` | 241,597 | PDF, 2 pages |
| `SDRconnect_WebSocket_API.pdf` | 179,018 | PDF, 7 pages, titled "SDRconnect WebSocket API" |
| `SDRplay-nRSP1b-Marketing-Flier-R1P2.pdf` | 4,884,520 | PDF, 2 pages, titled "SDRplay nRSP1b Marketing Flier R1P2" |
| `SDRplay_API_Specification_v3.15.pdf` | 723,382 | PDF, 41 pages |
| `SDRplay_RSP_API-Linux-3.15.2.run` | 511,429 | Vendor installer, a self-extracting shell archive. Not executed |
| `sdrconnect-linux-arm64-files.tar.gz` | 159,156,095 | Vendor software archive. **Local only, Git-ignored** |

At the owner's direction the SDRconnect archive stays on the workstation and is
excluded by `.gitignore`. It is larger than GitHub's 100 MB per-file limit, so
committing it would stop the Gitea-to-GitHub mirror. Its size and SHA-256 are in
[the reference manifest](../docs/reference-manifest.json) with the other six
files, so a fresh download can be checked against this copy.

Notes for future work:

- The file names refer to more than one SDRplay model: the folder is named for
  the RSP1B, one datasheet for the RSPdx-R2 and the flier for the nRSP1b. Which
  model, if any, would be used is not decided.
- The contents were not reviewed for the 2026-12-09 design review. Before
  publishing, the files were scanned for credentials and private network details
  only; none were found.
- This is vendor material. It was not written by Claude or Codex, and SDRplay's
  redistribution terms were not checked.
