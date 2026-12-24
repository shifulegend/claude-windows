# Change Trace
<!-- DYNAMIC FILE — updated by AI agents after each meaningful implementation sub-step -->
<!-- Newest entries first -->

## Entry Template
```
### [TIMESTAMP] — <Change Title>
- **What Changed**: 
- **Why**: 
- **Affected Areas**: 
- **Related Commit**: 
- **Risks / Follow-ups**: 
```

---

### [2026-12-24 UTC] — Snapshot and restore
- **What Changed**: Added `vm.py snapshot` and `vm.py restore`; the base disk is now converted to qcow2.
- **Why**: Skip the cold boot. Suggested by Everyday15532 on Reddit.
- **Affected Areas**: .claude/skills/summon-windows, README
- **Related Commit**: see `git log`
- **Risks / Follow-ups**: `restore` discards disk changes made after the snapshot.


### [2026-12-23 UTC] — Full Windows test on a fresh disk
- **What Changed**: Clear messages before install and when the VM is stopped or booting; quiet download; `net` sets the clock.
- **Why**: Commands failed with raw Python errors, and the clock stayed 8 hours ahead until a reboot.
- **Affected Areas**: .claude/skills/summon-windows, README
- **Related Commit**: see `git log`
- **Risks / Follow-ups**: none


### [2026-12-23 UTC] — Internet access and `do` instruction
- **What Changed**: Added `/summon-windows do "<task>"`. Internet: HTTPS through the container's proxy after running `net` once per disk (NAT where there is no proxy).
- **Why**: Owner asked for plain-language tasks and internet in the emulated system.
- **Affected Areas**: .claude/skills/summon-windows, README
- **Related Commit**: see `git log`
- **Risks / Follow-ups**: Only HTTPS works behind a proxy.


### [2026-12-23 UTC] — Add the summon-windows skill
- **What Changed**: Added `.claude/skills/summon-windows/`, a project README and project overview.
- **Why**: Owner asked for a skill that runs Windows Server 2022 (evaluation) in a cloud container.
- **Affected Areas**: .claude/skills, README, docs/ai
- **Related Commit**: see `git log`
- **Risks / Follow-ups**: none

### [2026-10-30 IST] — Fix CI YAML and embed the README standard
- **What Changed**: Quoted the CI stub `run:` values (the workflow was invalid YAML). Added `docs/ai/readme-guidance.md` and `docs/README.template.md`; added README Standard pointers to `CLAUDE.md`, `AGENTS.md`, `gemini/GEMINI.md`, `.github/copilot-instructions.md`, and a bullet to each docs rule file; updated `tool-sync-policy.md` and the template README.
- **Why**: CI failed on every push for this template and its children; owner asked to embed the readme-guidance playbook.
- **Affected Areas**: CI, docs/ai, tool adapters, README
- **Related Commit**: see `git log`
- **Risks / Follow-ups**: Repos already created from the template keep the broken CI until patched (diagram-explainer-videos already fixed).

### [2026-07-11 03:05 IST] — Token minimization rules embedded (search, repo-map, compression, caching)
- **What Changed**: Added `docs/ai/context-efficiency.md` as a new, purely additive canonical
  file defining four token-minimization practices: (1) structural code search via ripgrep first,
  ast-grep/tree-sitter for precision, semantic search as last resort — never speculative
  directory listing or whole-file reads; (2) a maintained, script-generated
  `docs/ai/repo-map.md` (pattern from Aider's repo-map) for instant codebase orientation
  without re-scanning; (3) compressing/filtering large terminal, log, and JSON tool output
  before it enters context, rather than pasting raw output; (4) static-first, dynamic-last
  prompt ordering to maximize prompt-cache hit rates (per Anthropic's official prompt-caching
  docs — cached tokens cost ~10% of standard input rate, with published case studies showing
  90% cost reduction from reordering alone, no model change). Added a scaffold script
  `scripts/generate-repo-map.js` implementing the repo-map generation pattern (tree-sitter-based,
  to be wired to the repo's actual language parser). Wired lightweight one-paragraph pointers
  into all 4 top-level tool entrypoints (`.github/copilot-instructions.md`, `CLAUDE.md`,
  `gemini/GEMINI.md`, `AGENTS.md`), `docs/ai/tool-sync-policy.md`, and `README.md`'s file index
  — no existing file content was rewritten or removed, this is purely additive.
- **Why**: User researched and proposed embedding token-minimization practices used by leading
  AI coding tools (Aider's repo-map, ast-grep's structural search, Anthropic's prompt-caching
  guidance, MCP-based output compression) into the golden template, without losing any existing
  intelligence or rules.
- **Affected Areas**: docs/ai/, scripts/, .github/copilot-instructions.md, CLAUDE.md,
  gemini/GEMINI.md, AGENTS.md, README.md, docs/ai/tool-sync-policy.md
- **Related Commit**: docs(context-efficiency): add token minimization rules (search, repo-map, compression, caching)
- **Compliance Impact**: None — process/tooling standard only, no rule content removed.
- **Risks / Follow-ups**: `scripts/generate-repo-map.js` is a scaffold — `extractSymbols()` uses
  a naive regex placeholder and must be wired to an actual tree-sitter parser (or ast-grep) for
  the specific language(s) used once a real project is built from this template.

<!-- No entries yet. First change will be logged here. -->
