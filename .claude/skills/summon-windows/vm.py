#!/usr/bin/env python3
"""Windows Server 2022 evaluation VM under QEMU.

vm.py install | start | stop | status
vm.py screenshot            -> prints the PNG path
vm.py key KEY...            (QEMU names: ret tab esc alt-a ctrl-alt-delete)
vm.py type-password         types the Administrator password into the VM
vm.py run 'POWERSHELL'      needs a signed-in-once, booted VM
"""
import os, secrets, shutil, socket, subprocess, sys, time
from pathlib import Path

D = Path(os.environ.get('WINVM_DIR', Path.home() / '.cache/winvm')).resolve()
URL = 'https://go.microsoft.com/fwlink/p/?LinkID=2195166&clcid=0x409&culture=en-us&country=US'
VHD, DISK, MON, PID, PWFILE = (D / n for n in
    ('win2022.vhd', 'disk.qcow2', 'mon.sock', 'qemu.pid', 'admin-password.txt'))

def sh(*a): subprocess.run([str(x) for x in a], check=True)

def running():
    try:
        return 'qemu' in Path(f'/proc/{int(PID.read_text())}/comm').read_text()
    except (OSError, ValueError):
        return False

def monitor(cmd):
    with socket.socket(socket.AF_UNIX) as s:
        s.connect(str(MON)); s.sendall((cmd + '\n').encode()); time.sleep(1.5)

def install():
    D.mkdir(parents=True, exist_ok=True); D.chmod(0o700)
    if not shutil.which('qemu-system-x86_64'):
        sh('apt-get', 'update', '-qq')
        sh('apt-get', 'install', '-y', '-qq', 'qemu-system-x86', 'qemu-utils', 'python3-venv')
    if not (D / 'venv/bin/python').exists():
        sh(sys.executable, '-m', 'venv', D / 'venv')
    sh(D / 'venv/bin/pip', 'install', '-q', 'pywinrm')
    if not VHD.exists():
        part = D / 'win2022.vhd.part'
        sh('curl', '-fSL', '--retry', '5', '-C', '-', '-o', part, URL)
        part.rename(VHD)
    if not DISK.exists():
        sh('qemu-img', 'create', '-q', '-f', 'qcow2', '-b', VHD, '-F', 'vpc', DISK)
    if not PWFILE.exists():
        PWFILE.write_text(f'Vm-{secrets.token_hex(6)}!\n'); PWFILE.chmod(0o600)
    print('installed in', D)

def start():
    if running(): return print('already running')
    MON.unlink(missing_ok=True)
    if os.access('/dev/kvm', os.W_OK):
        cpu = ['-accel', 'kvm', '-cpu', 'host', '-smp', '4']
    else:  # -cpu max with 4 cores hung during first boot; this combination booted
        cpu = ['-accel', 'tcg,thread=multi,tb-size=2048',
               '-cpu', 'qemu64,+ssse3,+sse4.1,+sse4.2,+popcnt', '-smp', '2']
    sh('qemu-system-x86_64', '-M', 'pc', *cpu, '-m', os.environ.get('WINVM_MEM', '8G'),
       '-drive', f'file={DISK},if=ide,cache=unsafe',
       # NAT networking; WINVM_OFFLINE=1 cuts the VM off. WinRM is forwarded on loopback only.
       '-nic', f"user,model=e1000,restrict={'on' if os.environ.get('WINVM_OFFLINE') else 'off'},hostfwd=tcp:127.0.0.1:5985-:5985",
       '-vga', 'std', '-display', 'none', '-usb', '-device', 'usb-tablet',
       '-monitor', f'unix:{MON},server,nowait', '-daemonize', '-pidfile', PID)

def run(script):
    import winrm
    s = winrm.Session('http://127.0.0.1:5985/wsman', auth=('Administrator', PWFILE.read_text().strip()),
                      transport='ntlm', proxy=None, operation_timeout_sec=280, read_timeout_sec=300)
    r = s.run_ps(script)
    sys.stdout.write(r.std_out.decode(errors='replace'))
    if r.status_code: sys.stderr.write(r.std_err.decode(errors='replace'))
    sys.exit(r.status_code)

def main(cmd, *args):
    if cmd == 'install': install()
    elif cmd == 'start': start()
    elif cmd == 'status': print('running' if running() else 'stopped')
    elif cmd == 'screenshot':
        png = D / 'screen.png'; png.unlink(missing_ok=True)
        monitor(f'screendump {png} -f png'); time.sleep(3); print(png)
    elif cmd == 'key':
        for k in args: monitor(f'sendkey {k}')
    elif cmd == 'type-password':
        for c in PWFILE.read_text().strip():
            k = {'!': 'shift-1', '-': 'minus'}.get(c, f'shift-{c.lower()}' if c.isupper() else c)
            monitor(f'sendkey {k}')
    elif cmd == 'run':
        venv = str(D / 'venv/bin/python')
        if sys.prefix != str(D / 'venv'):
            os.execv(venv, [venv, __file__, cmd, *args])
        run(args[0])
    elif cmd == 'stop':
        if not running(): return print('not running')
        monitor('system_powerdown')
        for _ in range(120):
            if not running(): return print('shut down')
            time.sleep(5)
        monitor('quit'); print('forced off after 10 minutes')
    else: sys.exit(__doc__)

if __name__ == '__main__':
    main(*sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
