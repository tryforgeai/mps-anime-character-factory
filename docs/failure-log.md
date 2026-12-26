# Failure log (real incidents, written as recipes)

| # | Incident | Symptom | Root cause | Recipe |
|---|---|---|---|---|
| 1 | 19GB pinned memory | every generation process hangs silently, nothing in logs | one VRAM spike killed a process; Metal pinned the dead process's memory as wired; each retry leaked more | stop at the FIRST silent kill; check `vm_stat` wired pages; >8GB wired or <20% free = no new GPU jobs, reboot is the only cure |
| 2 | training vanishes | process gone at step 139/2000, zero traceback | long job parented to a dead session, reaped with it | long jobs live under a LIVE session (persistent background) |
| 3 | six renders, wrong face | hair/eyes/colors drifted across a whole grid | LoRA variable defined but never wired into the graph; ran bare-base | structural wiring in the graph builder + `assert_wiring` pre-flight + mflux receipt |
| 4 | batch grade cold or murky yellow | blue-teal wash on night scenes; soy-sauce dimming on warm scenes | bare base + warm accent used as key light | palette constitution: base light ≠ highlight; high-key chain |
| 5 | two bags in one hand's worth of scene | character holds two different bags | ambiguous "holding bag" prompt | singular object + explicit second-hand action ("hand in pocket") |
| 6 | garbage separator line becomes a prompt | one wasted render, faceless output | `--- seed line` comment shipped inside a batch prompt file | lint every prompt file: no non-tag lines |
| 7 | renderer progress bar lies | bar says 2%, checkpoints prove 12% | trainer caches the bar; live progress elsewhere | trust checkpoint timestamps, not the bar |

# Apple-silicon hardware notes (undocumented behavior)

1. Unified memory: training and local LLM inference cannot co-exist on 32GB — evict the LLM first.
2. When a GPU process dies, its Metal memory gets pinned as `wired` and nothing can free it. This is why "reboot fixes everything".
3. `pgrep -f` fails silently on very long command lines (the gateway-style launches). Use `ps aux | grep` when scripting checks.
4. Process count checks must look at ALL python processes — your workload may run under a renamed entrypoint (e.g. `main.py --port 8188`) that keyword greps miss.
5. MPS inference writes the final PNG slowly on some stacks (minutes, not seconds). It's slowness, not a hang — do not kill on save.
