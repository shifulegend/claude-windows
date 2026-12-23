---
name: summon-windows
description: Download, install and use a Windows Server 2022 evaluation VM inside a Linux cloud container with QEMU. Use when asked to run, set up or test something on Windows and no Windows machine is available.
---

# Windows VM in a Linux cloud container

## Check first
- About 12 GB free disk for the download and VM, and 10 GB free RAM.
- Network access to `go.microsoft.com`, `software-download.microsoft.com`, apt and PyPI.
- `ls /dev/kvm`: without it QEMU emulates the CPU. It works but is very slow.
  For plain Windows CI, a GitHub Actions `windows-latest` runner is much faster; say so.
- Installing means accepting Microsoft's evaluation license (aka.ms/useterms).
  Tell the user before accepting it. The evaluation is time-limited.

## Install and boot
```bash
V=.claude/skills/summon-windows/vm.py
python3 $V install   # 10 GB download; give it a 10 minute timeout or run in background
python3 $V start
```
Files go to `~/.cache/winvm` (override with `WINVM_DIR`). Never commit them.

## First-time setup (once per disk)
Run `python3 $V screenshot`, Read the PNG, and check the screen before each step.
Without KVM, expect minutes between screens (first boot was about 9 minutes).

| Screen | Command |
|---|---|
| "Hi there" (region) | `python3 $V key ret` |
| "License terms" | `python3 $V key alt-a` |
| "Customize settings" (password) | `python3 $V type-password`, `key tab`, `type-password`, `key ret` |
| Lock screen | `python3 $V key ctrl-alt-delete` |
| Sign-in password box | `python3 $V type-password`, `key ret` |
| Desktop | done |

## Use
```bash
python3 $V run 'Get-ComputerInfo | Select-Object OsName, OsVersion'
python3 $V stop      # clean shutdown, disk is kept
```
`run` uses WinRM and can take about a minute per call without KVM.
After `start`, a later boot takes about 2 minutes; wait and retry `run` if the connection is refused or reset.
The VM has no outbound network. Change `restrict=on` in `vm.py` only if the user wants that.

## Limits
- Do not run this at the same time as another emulator: on a 16 GB container the kernel killed this VM.
- The KVM branch in `vm.py` is untested.
- The container is temporary: the VM is lost when it is reclaimed.
- If the screen stays black with a spinner and `disk.qcow2` stops growing for
  10 minutes, the boot has hung: kill QEMU, delete `disk.qcow2`, run `install` again.
