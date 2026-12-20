"""One-click local launch, with no npm or pip install required."""
from pathlib import Path
import asyncio
import os, sys, shutil, threading, webbrowser, socket, argparse, ssl, subprocess, sqlite3, atexit
from datetime import datetime
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
if not (ROOT/'.env').exists(): shutil.copyfile(ROOT/'.env.example', ROOT/'.env')
os.environ['FQ_PORTABLE']='1'
sys.path.insert(0,str(ROOT/'server'))
from portable import load_dotenv,build_server,private_lan_ip
load_dotenv(ROOT/'.env')
# The runtime uses secure cookies for HTTPS and non-secure cookies for local HTTP.
os.environ['COOKIE_SECURE']='0'
# Invalid copied Markdown URLs otherwise interfere with auto fallback.
if os.environ.get('OLLAMA_URL','').startswith('['):os.environ['OLLAMA_URL']='http://127.0.0.1:11434'
# Disable optional AI features if their Python packages were not installed.
import importlib.util
for flag,module in [('HF_WHISPER','faster_whisper'),('HF_SEMANTIC','sentence_transformers'),('HF_KOKORO','kokoro')]:
    if os.environ.get(flag)=='1' and importlib.util.find_spec(module) is None:
        print(f'{flag}: optional package missing; using built-in alternative.',flush=True);os.environ[flag]='0'

DATA = Path(os.environ.get('STUD_PLAY_DATA_DIR', ROOT/'data')).resolve()

def claim_instance():
    data=DATA;data.mkdir(parents=True,exist_ok=True)
    handle=(data/'launcher.lock').open('a+b')
    try:
        if os.name=='nt':
            import msvcrt
            if handle.tell()==0:handle.write(b'0');handle.flush()
            handle.seek(0);msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError:
        handle.close();raise SystemExit("Stud'n Play is already running from this folder. Close its server window before starting again or resetting passwords.")
    atexit.register(handle.close)
    return handle


def backup_database():
    source=DATA/'fluentquest.sqlite'
    if not source.is_file():return
    folder=source.parent/'backups';folder.mkdir(exist_ok=True)
    dest=folder/('before-launch-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.sqlite')
    try:
        from contextlib import closing
        with closing(sqlite3.connect(source.as_uri()+'?mode=ro', uri=True, timeout=4)) as src:
            with closing(sqlite3.connect(dest)) as dst:
                src.backup(dst)
                if dst.execute('PRAGMA quick_check(1)').fetchone()[0] != 'ok':
                    raise sqlite3.DatabaseError('Backup failed its integrity check')
        for old in sorted(folder.glob('before-launch-*.sqlite'),reverse=True)[3:]:old.unlink()
    except (OSError,sqlite3.Error) as exc:
        dest.unlink(missing_ok=True)
        print('Database backup failed:',type(exc).__name__,'; keep a manual copy of data before updating.',flush=True)


def lan_addresses():
    """Discover private IPv4 interfaces without an internet connection."""
    candidates = set()
    if os.name == 'nt':
        try:
            command = "Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.AddressState -eq 'Preferred'} | Select-Object -ExpandProperty IPAddress"
            result = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],
                                    capture_output=True,text=True,timeout=8,check=True,
                                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            candidates.update(result.stdout.split())
        except (OSError, subprocess.SubprocessError):
            pass
    try:
        candidates.update(item[4][0] for item in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET))
    except OSError:
        pass
    # UDP connect selects the route locally; no packets are sent.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(('192.0.2.1', 9))
            candidates.add(probe.getsockname()[0])
    except OSError:
        pass
    return sorted(ip for ip in candidates if private_lan_ip(ip))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--no-browser',action='store_true')
    parser.add_argument('--port',type=int,default=3000)
    parser.add_argument('--reset-admin',action='store_true')
    parser.add_argument('--reset-demo',action='store_true')
    parser.add_argument('--lan',action='store_true',help='Allow connections from a trusted private IPv4 LAN.')
    parser.add_argument('--local',action='store_true',help='Force loopback only, even when --lan is present.')
    parser.add_argument('--lan-ip',action='append',default=[],help='Add a private IPv4 address from ipconfig.')
    parser.add_argument('--https',action='store_true',help='Use an existing trusted PEM certificate and key in certs/.')
    args=parser.parse_args()
    instance=claim_instance()
    backup_database()
    from main import app
    from admin_bootstrap import setup
    from demo_bootstrap import seed_demo_users
    if args.reset_admin:setup(reset=True);return
    if args.reset_demo:seed_demo_users(reset_passwords=True);return
    if not 1 <= args.port <= 65516:parser.error('Choose a port between 1 and 65516.')
    lan=args.lan and not args.local
    if any(not private_lan_ip(ip) for ip in args.lan_ip):parser.error('--lan-ip must be a private IPv4 address.')
    addresses=sorted(set(lan_addresses()+args.lan_ip)) if lan else []
    if lan and not addresses:
        print('No private IPv4 address detected. Connect to Wi-Fi, or use ipconfig and --lan-ip YOUR_IP. Local access still works.',flush=True)
    tls=None
    if args.https:
        cert,key=ROOT/'certs'/'lan.pem',ROOT/'certs'/'lan-key.pem'
        if not cert.is_file() or not key.is_file():parser.error('HTTPS requires certs/lan.pem and certs/lan-key.pem. See LAN_SETUP.txt.')
        tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.minimum_version=ssl.TLSVersion.TLSv1_2
        tls.load_cert_chain(cert,key)
    # main.py is imported above; update the constant used by new_cookie.
    import main as api_main
    api_main.SECURE_COOKIE=bool(tls)
    os.environ['COOKIE_SECURE']='1' if tls else '0'
    print("\nSTUD'N PLAY — 5.1 ADVANCED INTELLIGENCE EDITION\n",flush=True)
    for port in range(args.port,args.port+20):
        try:server=build_server(app,ROOT/'web'/'standalone',port,lan=lan,addresses=addresses,tls_context=tls);break
        except OSError:continue
    else:raise RuntimeError('No free port found. Close other local servers and retry.')
    if port != args.port:
        print(f'Port {args.port} is in use. Using port {port}.', flush=True)
    try:
        setup()
        seed_demo_users()
    except BaseException:
        server.server_close()
        raise
    scheme='https' if tls else 'http'
    url=f'{scheme}://127.0.0.1:{port}'
    print(f'\nREADY ON THIS PC: {url}',flush=True)
    if lan:
        print('\nOTHER DEVICES ON THE SAME TRUSTED NETWORK:',flush=True)
        for ip in addresses:print(f'  {scheme}://{ip}:{port}',flush=True)
        print(f'Windows Firewall: allow inbound TCP {port} on Private networks / LocalSubnet only.',flush=True)
        if not tls:print('HTTP is unencrypted; use demo accounts only. Remote microphone access generally requires trusted HTTPS (LAN_SETUP.txt).',flush=True)
        print('Do not port-forward or expose this prototype to the Internet.',flush=True)
    print('\nKeep this window open. Press Ctrl+C to stop.\n',flush=True)
    if (DATA/'ADMIN_FIRST_LOGIN.txt').exists():print('Hamza administrator password: data/ADMIN_FIRST_LOGIN.txt',flush=True)
    if (DATA/'DEMO_LOGINS.txt').exists():print('Five demo student passwords: data/DEMO_LOGINS.txt',flush=True)
    if any(os.getenv(flag, '0') == '1' for flag in ('HF_WHISPER', 'HF_KOKORO', 'HF_SEMANTIC')):
        threading.Thread(target=lambda: asyncio.run(api_main.warm_local_speech()),
                         name='local-ai-prewarm', daemon=True).start()
    if not args.no_browser:threading.Timer(.3,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=='__main__':main()
