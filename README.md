# mps-anime-character-factory

Train a consistent anime character **entirely on Apple Silicon — $0 cloud, no API tokens** — and control her pose with a 3D mannequin instead of prompt roulette.

**TL;DR**: identity and pose are two decoupled systems. A small LoRA (trained locally with mflux, ~250MB adapter, 14.4GB peak memory on a 32GB unified-memory Mac) pins the face; a mannequin skeleton feeds the pose controlnet; tags and a palette constitution pin the style. Everything ships with the tests that keep it honest.

## Why

General models can't draw the same person twice. Prompt-only pose control also doesn't work: asking the model to "put the tram on the right" fails three times out of three. This repo documents the full applied-engineering loop — including the failures — that fixes both.

## The method in one page

**Identity (tags + a structurally-wired LoRA)**
- Trigger word + mandatory tag chain (`blunt bangs`, eye color, expression) in every prompt — the trigger alone drifts.
- Age anchor (`(young woman:1.3), adult, mature female`) — pinned by an A/B ladder, not by feel.
- Palette constitution: base light vs highlight vs accent vs shadow hue. Using the warm accent as the key light turns every render murky — it's banned by `forbid_keylight_abuse()`.
- `pipeline_lib.build_grid_graph()` wires the LoRA structurally; `assert_wiring()` is gate #12: a defined-but-unwired variable once shipped six bare-base renders that looked nothing like the character.
- Seed grids (same prompt, 6 seeds, one contact sheet) — a single render is one sample of a distribution; judge the recipe, not the seed.

**Pose (mannequin + controlnet)**
- Pose the character in a 3D editor, export the skeleton reference, feed it to a controlnet. The skeleton owns the pose; the tag chain owns the face.

## Failure table (the most useful section)

| Incident | Symptom | Root cause | Fix |
|---|---|---|---|
| 19GB pinned memory | every generation process hangs silently | one VRAM spike killed a process; Metal pins the dead process's memory as wired; retries leaked more | stop at the FIRST silent kill, check wired pages, reboot past the threshold |
| training vanishes at step 139 | process gone, no traceback | long job parented to a dead session, reaped with it | long jobs must live under a live session |
| six renders, wrong face everywhere | hair, eyes, colors all drifted | LoRA variable defined but never wired into the graph; ran bare-base | structural wiring + pre-flight assert + mflux receipt |
| whole batch grade too cold / murky yellow | blue-teal wash; soy-sauce dimming | bare base + warm accent used as key light | palette constitution + high-key chain |

## What's in the repo

```
scripts/pipeline_lib.py     graph builder + wiring assert + identity/tone lints (100% test coverage)
scripts/test_pipeline.py    18 unit tests (any python 3.10+)
scripts/generate_one.sh     single-image template with an EDIT-ME config block
scripts/scan_watermark.py   corner edge-density triage for watermarks (heuristic, not OCR)
scripts/audit_captions.py   caption audit against your canon list
scripts/make_sheet.py       contact-sheet builder
docs/                       failure log + Apple-silicon hardware notes
prompts/                    example prompt template (edit to your character)
```

Not included (and never committed): model weights, datasets, outputs. Check your base model's license before you do anything public — the anime base used in the original write-up is non-commercial; generated images were usable commercially under its terms, but verify for the base you pick.

## Quick start

```bash
python3 -m venv .venv && .venv/bin/pip install mflux
# put your base model into ./models/split_files/{diffusion_models,text_encoders,vae}
python3 scripts/test_pipeline.py
# edit the CONFIG block in scripts/generate_one.sh, then:
bash scripts/generate_one.sh
```

Hardware used for the numbers in this repo: MacBook Air (M5, 32GB unified memory). Training: 1698 steps, ~6.6s/step measured (vendor benchmark claims 0.5s/step — treat the gap as an open TODO; likely resolution/checkpointing config). Inference: 30 steps ≈ 2 minutes end-to-end. Peak memory 14.4GB.

## Governance

- `AC.md` — the 12-line acceptance gate every deliverable must pass (wiring check, canary pair, receipts, budget).
- Tests gate commits: run them, and gate on the real exit code, not a pipe tail.

## License

MIT for the code and docs. Your weights, datasets, and outputs are yours — mind the base model's license.
