# Claude Windows

A Claude Code skill that boots Windows Server 2022 inside a Linux cloud container and runs PowerShell in it.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Sponsor](https://img.shields.io/github/sponsors/shifulegend?label=Sponsor&logo=github&color=ea4aaa)](https://github.com/sponsors/shifulegend)

```mermaid
flowchart LR
  A[You ask Claude] --> B[summon-windows skill] --> C[QEMU in the container] --> D["Windows Server 2022 (evaluation)"]
```

## Why

Cloud sessions run Linux with no hardware virtualization. This skill emulates the machine with QEMU so Claude can still try something on real Windows.

## Use it

Ask Claude, for example: "Spin up Windows and check this PowerShell script."

Or give it a task directly:

```text
/summon-windows do "open PowerShell and report the Windows version"
```

Or run it yourself:

```bash
python3 .claude/skills/summon-windows/vm.py install
python3 .claude/skills/summon-windows/vm.py start
python3 .claude/skills/summon-windows/vm.py snapshot   # once set up; next time use `restore`
```

## Things to try

**"It works on my Linux box, but a user says it breaks on Windows."**

```text
/summon-windows do "install Python, clone my repo over HTTPS, run the tests and explain every Windows-only failure"
```

Path separators, CRLF line endings, file locking and case-insensitive names show up here and nowhere on Linux.

**Ship an install one-liner you have actually run.**

```text
/summon-windows do "run the PowerShell install command from my README on this clean machine and fix what breaks"
```

**Check an installer leaves no mess.**

```text
/summon-windows do "install my MSI silently, list the files, services and registry keys it added, uninstall it and show what is left"
```

**Automate a server chore before touching a real server.**

```text
/summon-windows do "write a scheduled task that rotates logs nightly, run it now and prove it worked"
```

**Rehearse an IIS deployment.**

```text
/summon-windows do "enable IIS, deploy the site in ./public and fetch the home page"
```

## Install

Copy the skill to your personal skills folder to use it in any project:

```bash
mkdir -p ~/.claude/skills && cp -r .claude/skills/summon-windows ~/.claude/skills/
```

The commands in `SKILL.md` assume the skill sits in the project; adjust the path if you copy it.

## Requirements

About 22 GB free disk, 10 GB free RAM, root with apt, access to Microsoft, apt and PyPI hosts.

Commands and first-time steps: [SKILL.md](.claude/skills/summon-windows/SKILL.md).

## Status

First boot about 9 minutes, later boots about 3 (about 1.5 when restoring a snapshot), a command up to a minute.

Internet: HTTPS through the container's proxy after running `net` once per disk (NAT where there is no proxy).

## Support Claude Windows

Claude Windows is free and MIT-licensed. Sponsorships fund testing on more Windows versions and setups, and ongoing maintenance.

- **Individuals:** [Sponsor on GitHub](https://github.com/sponsors/shifulegend) (monthly or one-time)
- **Companies:** logo placement and maintenance sponsorship tiers are available on [GitHub Sponsors](https://github.com/sponsors/shifulegend).

## Licence

This repository is [MIT](LICENSE). Windows is downloaded from Microsoft at install time and is covered by Microsoft's evaluation license (aka.ms/useterms). It is not part of this repository.
