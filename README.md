# Claude Windows

A Claude Code skill that boots Windows Server 2022 inside a Linux cloud container and runs PowerShell in it.

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

```mermaid
flowchart LR
  A[You ask Claude] --> B[summon-windows skill] --> C[QEMU in the container] --> D["Windows Server 2022 (evaluation)"]
```

## Why

Cloud sessions run Linux and often have no hardware virtualization. This skill emulates the machine with QEMU so Claude can still try something on real Windows.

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
```

## Install

Copy the skill to your personal skills folder to use it in any project:

```bash
mkdir -p ~/.claude/skills && cp -r .claude/skills/summon-windows ~/.claude/skills/
```

The commands in `SKILL.md` assume the skill sits in the project; adjust the path if you copy it.

## Requirements

About 12 GB free disk, 10 GB free RAM, root with apt, access to Microsoft, apt and PyPI hosts.

Commands and first-time steps: [SKILL.md](.claude/skills/summon-windows/SKILL.md).

## Status

Beta. Without hardware virtualization: first boot about 9 minutes, later boots about 2, a command up to a minute. The hardware-virtualization path is untested.

Internet: HTTPS through the container's proxy after running `net` once per disk (NAT where there is no proxy).

## Licence

This repository is [MIT](LICENSE). Windows is downloaded from Microsoft at install time and is covered by Microsoft's evaluation license (aka.ms/useterms). It is not part of this repository.
