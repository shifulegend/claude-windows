# Mistake Log
<!-- DYNAMIC FILE — updated immediately by AI agents when any mistake is identified -->
<!-- Newest entries first. Read this FIRST at the start of every session. -->

## Entry Template
```
### [TIMESTAMP] — <Short Title>
- **Summary**: What went wrong
- **Root Cause**: Why it happened
- **Affected Files/Modules**: 
- **Detection Method**: How it was found
- **Correction**: What was done to fix it
- **Prevention Rule**: Rule to avoid recurrence
```

---

### [2026-12-23 UTC] — `net` reported failure after succeeding
- **Summary**: Setting the clock inside the setup script dropped the WinRM connection.
- **Root Cause**: An 8 hour clock jump breaks the session that makes it.
- **Affected Files/Modules**: `.claude/skills/summon-windows/vm.py`
- **Detection Method**: Live test on a fresh disk.
- **Correction**: Set the clock in a separate last call that expects the disconnect.
- **Prevention Rule**: Make clock changes the final, separate step.


### [2026-12-23 UTC] — First VM boot hung
- **Summary**: First VM boot hung.
- **Root Cause**: QEMU `-cpu max` with 4 emulated cores stopped making disk progress.
- **Affected Files/Modules**: `.claude/skills/summon-windows/`
- **Detection Method**: Live test in a cloud container.
- **Correction**: Use `qemu64` plus SSE4/POPCNT with 2 cores.
- **Prevention Rule**: Watch disk growth, not only the screen, to tell slow from hung.


### [2026-12-23 UTC] — Fresh Windows rejected HTTPS certificates behind the proxy
- **Summary**: Fresh Windows rejected HTTPS certificates behind the proxy.
- **Root Cause**: Windows fetches certificate authorities on demand, which the proxy-only network blocks.
- **Affected Files/Modules**: `.claude/skills/summon-windows/`
- **Detection Method**: Live test in a cloud container.
- **Correction**: `net` copies the container's trusted certificate list into Windows.
- **Prevention Rule**: Test HTTPS from inside the guest, not only from the host.


### [2026-10-30 IST] — CI workflow rejected before any job ran
- **Summary**: Every push to the template and to repos created from it failed CI with "workflow file issue".
- **Root Cause**: Stub steps `run: echo "TODO: npm ..."` are unquoted YAML scalars containing `: `, which YAML rejects.
- **Affected Files/Modules**: `.github/workflows/ci.yml`
- **Detection Method**: First push of `shifulegend/diagram-explainer-videos` (created from this template) failed; `yaml.safe_load` pointed to line 43; the template's own recent runs fail the same way.
- **Correction**: Single-quoted the five stub `run:` values; added a header comment explaining the rule.
- **Prevention Rule**: Parse workflow YAML locally (`python3 -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml'))"`) before pushing any workflow change.

