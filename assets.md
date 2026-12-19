# Assets — local-only inventory

Skill text and code in this repository are MIT-licensed (see `LICENSE`).
The assets below are **not** covered by that licence and are **not
committed** to this repository until their licences are confirmed
(approved default, 2026-12-19). Keep them local; describe them here so a
build can be reproduced on a machine that has them.

| Asset | Used by | Source | Licence | Where it lives locally |
|---|---|---|---|---|
| Presenter pose PNGs (6 poses) | `editorial-explainer-short` | To confirm | Unconfirmed — local only | `public/poses/` in the local Remotion project |
| Micro-SFX | `editorial-explainer-short` | To confirm | Unconfirmed — local only | Local Remotion project `public/` |
| Kokoro model files (`kokoro-v1.0.onnx`, `voices-v1.0.bin`) | All skills | kokoro-onnx GitHub release | Per upstream release | `~/voices/` |
| Inter font | All skills | Inter project | SIL Open Font License | System fonts |
| Playfair Display (hinge words) | `editorial-explainer-short` | Playfair Display project | SIL Open Font License | System fonts / local project |

Rules (from `shared/CORE.md` §3.8): no asset without a licence line ships
in a build; original characters only, never known or look-alike
characters; logos and screenshots only when the video is about that
product and the use is nominative. Per-build manifests go in each build
folder's own `assets.md`.
