#!/usr/bin/env python3
"""Windows Server 2022 evaluation VM under QEMU.

vm.py install | start | stop | status
vm.py snapshot               save the running VM
vm.py restore                start from the snapshot (discards later disk changes)
vm.py screenshot            -> prints the PNG path
vm.py key KEY...            (QEMU names: ret tab esc alt-a ctrl-alt-delete)
vm.py type-password         types the Administrator password into the VM
vm.py run 'POWERSHELL'      needs a signed-in-once, booted VM
vm.py net                    once per disk: point Windows at the container's proxy
"""
import os, secrets, shutil, socket, subprocess, sys, time
from pathlib import Path
from urllib.parse import urlparse

D = Path(os.environ.get('WINVM_DIR', Path.home() / '.cache/winvm')).resolve()
URL = 'https://go.microsoft.com/fwlink/p/?LinkID=2195166&clcid=0x409&culture=en-us&country=US'
VHD, BASE, DISK, MON, PID, PWFILE = (D / n for n in
    ('win2022.vhd', 'base.qcow2', 'disk.qcow2', 'mon.sock', 'qemu.pid', 'admin-password.txt'))

def sh(*a): subprocess.run([str(x) for x in a], check=True)

def proxy():
    """(host, port) from HTTPS_PROXY, or None on a machine without one."""
    u = urlparse(os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy') or '')
    return (u.hostname, u.port) if u.hostname and u.port else None

def roots():
    """The container's trusted certificate list, including any proxy certificate."""
    return Path(os.environ.get('SSL_CERT_FILE', '/etc/ssl/certs/ca-certificates.crt'))

def nic():
    base = 'user,model=e1000,hostfwd=tcp:127.0.0.1:5985-:5985'
    if os.environ.get('WINVM_OFFLINE'): return base + ',restrict=on'
    if not proxy(): return base + ',restrict=off'
    host, port = proxy()  # the proxy is then the VM's only way out: 10.0.2.100:3128
    shutil.copyfile(roots(), D / 'roots.pem')  # served to the VM at 10.0.2.101:80
    return (base + f',restrict=on,guestfwd=tcp:10.0.2.100:3128-cmd:nc {host} {port}'
            f',guestfwd=tcp:10.0.2.101:80-cmd:cat {D}/roots.pem')

def net_script():
    return r"""
$pem = (New-Object IO.StreamReader((New-Object Net.Sockets.TcpClient('10.0.2.101', 80)).GetStream())).ReadToEnd()
$store = New-Object Security.Cryptography.X509Certificates.X509Store('Root', 'LocalMachine')
$store.Open('ReadWrite'); $n = 0
foreach ($m in [regex]::Matches($pem, '-----BEGIN CERTIFICATE-----([^-]+)-----END CERTIFICATE-----')) {
  $der = [Convert]::FromBase64String($m.Groups[1].Value)
  $store.Add((New-Object Security.Cryptography.X509Certificates.X509Certificate2(,$der))); $n++
}
$store.Close()
Set-TimeZone -Id UTC   # the VM clock runs in UTC
netsh winhttp set proxy 10.0.2.100:3128 | Out-Null
$k = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings'
Set-ItemProperty $k ProxyEnable 1; Set-ItemProperty $k ProxyServer '10.0.2.100:3128'
[Environment]::SetEnvironmentVariable('HTTPS_PROXY', 'http://10.0.2.100:3128', 'Machine')
"proxy configured, $n certificates trusted"
"""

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
    if not shutil.which('nc'):
        sh('apt-get', 'install', '-y', '-qq', 'netcat-openbsd')
    if not (D / 'venv/bin/python').exists():
        sh(sys.executable, '-m', 'venv', D / 'venv')
    sh(D / 'venv/bin/pip', 'install', '-q', 'pywinrm')
    if not DISK.exists():
        if not BASE.exists():
            if not VHD.exists():
                part = D / 'win2022.vhd.part'
                sh('curl', '-fsSL', '--retry', '5', '-C', '-', '-o', part, URL)
                part.rename(VHD)
            # QEMU cannot snapshot a VM whose disk chain includes a VHD
            sh('qemu-img', 'convert', '-O', 'qcow2', VHD, D / 'base.part')
            (D / 'base.part').rename(BASE); VHD.unlink()
        sh('qemu-img', 'create', '-q', '-f', 'qcow2', '-b', BASE, '-F', 'qcow2', DISK)
    if not PWFILE.exists():
        PWFILE.write_text(f'Vm-{secrets.token_hex(6)}!\n'); PWFILE.chmod(0o600)
    print('installed in', D)

def monitor_wait(cmd):
    """Send a monitor command and return its output once it has finished."""
    with socket.socket(socket.AF_UNIX) as s:
        s.connect(str(MON)); s.settimeout(600)
        def reply():
            b = b''
            while not b.endswith(b'(qemu) '):
                chunk = s.recv(4096)
                if not chunk: break
                b += chunk
            return b.decode(errors='replace')
        reply(); s.sendall((cmd + '\n').encode()); return reply()

def snapshot():
    out = monitor_wait('savevm ready')
    if 'Error' in out: sys.exit(out[out.index('Error'):].split('\n')[0])
    print('snapshot saved; vm.py restore goes back to this point')

def restore():
    if running(): sys.exit('the VM is running: run vm.py stop first')
    info = subprocess.run(['qemu-img', 'snapshot', '-l', str(DISK)], capture_output=True, text=True).stdout
    if ' ready ' not in info: sys.exit('no snapshot yet: start the VM, then run vm.py snapshot')
    start('-loadvm', 'ready')
    sh(D / 'venv/bin/python', __file__, 'clock')  # the clock resumes at the snapshot's time
    print('restored')

def start(*extra):
    if running(): return print('already running')
    MON.unlink(missing_ok=True)
    sh('qemu-system-x86_64', '-M', 'pc', 
       # -cpu max with 4 cores hung during first boot; this combination boots
       '-accel', 'tcg,thread=multi,tb-size=2048', '-cpu', 'qemu64,+ssse3,+sse4.1,+sse4.2,+popcnt',
       '-smp', '2', '-m', os.environ.get('WINVM_MEM', '8G'),
       '-drive', f'file={DISK},if=ide,cache=unsafe',
       '-nic', nic(), *extra,
       '-vga', 'std', '-display', 'none', '-usb', '-device', 'usb-tablet',
       '-monitor', f'unix:{MON},server,nowait', '-daemonize', '-pidfile', PID)

def session(timeout=280):
    import winrm
    return winrm.Session('http://127.0.0.1:5985/wsman', auth=('Administrator', PWFILE.read_text().strip()),
                         transport='ntlm', proxy=None, operation_timeout_sec=timeout,
                         read_timeout_sec=timeout + 20)

def run(script):
    try:
        r = session().run_ps(script)
    except Exception as e:
        sys.exit(f'Windows did not answer ({type(e).__name__}). It may still be booting, or first-time '
                 'setup is not finished; check with vm.py screenshot and retry.')
    sys.stdout.write(r.std_out.decode(errors='replace'))
    if r.status_code: sys.stderr.write(r.std_err.decode(errors='replace'))
    return r.status_code

def set_clock():
    s = session(90)
    epoch = '[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()'
    try:
        guest = int(s.run_ps(epoch).std_out)
        # a call spends its time starting up and runs at the end, so compare with "now"
        offset = int(time.time() - guest)
        s.run_ps(f'Set-Date -Adjust ([TimeSpan]::FromSeconds({offset})) | Out-Null')
    except Exception:
        pass  # a large clock jump drops the connection after the time has been set

def main(cmd, *args):
    live = ('screenshot', 'key', 'type-password', 'run', 'net')
    live += ('snapshot', 'clock')
    if cmd in (*live, 'start', 'restore') and not DISK.exists():
        sys.exit('not installed yet: run vm.py install first')
    if cmd in live and not running():
        sys.exit('the VM is not running: run vm.py start')
    if cmd == 'run' and len(args) != 1: sys.exit(__doc__)
    if cmd == 'install': install()
    elif cmd == 'start': start()
    elif cmd == 'snapshot': snapshot()
    elif cmd == 'restore': restore()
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
    elif cmd in ('run', 'net', 'clock'):
        if cmd == 'net' and not proxy(): return print('no proxy here; the VM already uses NAT')
        venv = str(D / 'venv/bin/python')
        if sys.prefix != str(D / 'venv'):
            os.execv(venv, [venv, __file__, cmd, *args])
        if cmd == 'clock': return set_clock()
        code = run(net_script() if cmd == 'net' else args[0])
        if cmd == 'net' and not code: set_clock()
        sys.exit(code)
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
