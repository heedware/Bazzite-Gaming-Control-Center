"""Install only project-owned files. No system-wide changes or Steam database writes."""
import argparse, ctypes, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
src=Path(__file__).resolve().parents[1]
def run(*args,check=True):
    return subprocess.run(args,check=check)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def check():
    import gi,cairo,dbus,evdev,Xlib
    gi.require_version('Gtk','4.0')
    from gi.repository import Gtk
    gi.require_foreign('cairo')
    ctypes.CDLL('libSDL2-2.0.so.0')
    sys.path.insert(0,str(src/'app'))
    import tv_backend
    values=tv_backend.hardware()
    if not any(n.read_text().strip()=='k10temp' for n in Path('/sys/class/hwmon').glob('hwmon*/name')):
        raise SystemExit('k10temp fehlt / missing')
    print('GPU mV, W:',values[0])
    try:print('LACT:',tv_backend.config()[0]['name'])
    except Exception as e:print('Optional LACT:',e)
    print('Python + SDL + GTK OK')
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['install','update','remove','check'])
    parser.add_argument('--chatgpt',action='store_true')
    parser.add_argument('--stage',type=Path,help='Isolated test home, no live services')
    args=parser.parse_args()
    if args.action=='check':check();return
    live=args.stage is None
    if live and os.geteuid()==0:raise SystemExit('Run as your desktop user.')
    home=Path.home() if live else args.stage.resolve()
    if not live and (home==Path.home() or not (home/'.test-home').is_file()):raise SystemExit('Use an empty test directory with .test-home')
    if live and args.action!='remove':check()
    share=home/'.local/share'
    app=share/'sensorverlauf';chat=share/'chatgpt-steam'
    units=home/'.config/systemd/user'
    sys.path.insert(0,str(src/'app'))
    from updater import manifest_path
    state=manifest_path(home)
    if state.is_symlink() or not state.resolve().is_relative_to(home.resolve()):raise SystemExit('Invalid manifest')
    old=json.loads(state.read_text()) if state.exists() else {}
    if args.action!='install' and not old:raise SystemExit('No managed installation. See README.')
    if args.action=='install' and old:raise SystemExit('Use update.sh')
    include=args.chatgpt or old.get('chatgpt',False)
    files={}
    for folder,target in [('app',app),('services',units)]+([('chatgpt',chat)] if include else []):
        for p in (src/folder).iterdir():
            if p.is_file() and p.suffix in ('','.py','.service','.png','.svg'):files[target/p.name]=p.read_bytes()
    def entry(target,name,exe,icon,category):
        files[target]=('[Desktop Entry]\nType=Application\nName='+('Couch Sensors' if name=='Sensorverlauf' else name)+'\nExec='+exe+'\nIcon='+str(icon)+'\nTerminal=false\nCategories='+category+';\n').encode()
    entry(share/'applications/Sensorverlauf.desktop','Sensorverlauf',f'/usr/bin/python3 "{app}/Sensorverlauf.py"',app/'Sensorverlauf.svg','System')
    entry(app/'Sensorverlauf.desktop','Sensorverlauf',f'"{app}/spiel"',app/'icon.png','Game')
    if include:entry(chat/'ChatGPT.desktop','ChatGPT',f'"{chat}/start"','/usr/lib/chatgpt/resources/icon-chatgpt.png','Utility')
    manifest={str(p.relative_to(home)):hashlib.sha256(b).hexdigest() for p,b in files.items()}
    managed=old.get('files',{})
    for k in set(managed)|set(manifest):
        p=home/k
        if p.is_symlink() or not p.resolve().is_relative_to(home.resolve()):raise SystemExit('Unexpected path: '+str(p))
        if p.exists() and (k not in managed or digest(p)!=managed[k]):raise SystemExit('Local file protected: '+str(p))
    services=sorted(p.name for p in files if p.suffix=='.service')
    if live and old:run('systemctl','--user','disable','--now',*old['units'])
    for k in set(managed)-(set() if args.action=='remove' else set(manifest)):
        (home/k).unlink(missing_ok=True)
    if args.action=='remove':
        state.unlink()
        if live:run('systemctl','--user','daemon-reload')
        print('Removed. Data preserved. Remove shortcuts in Steam.');return
    for p,b in files.items():
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(b);p.chmod(0o755 if p.name in ('start','spiel') else 0o644)
    for d in ['berichte','sitzungen']:(app/d).mkdir(mode=0o700,exist_ok=True)
    state.parent.mkdir(parents=True,exist_ok=True)
    state.write_text(json.dumps(dict(version=(src/'VERSION').read_text().strip(),chatgpt=include,files=manifest,units=services),indent=2))
    if live:
        run('systemctl','--user','daemon-reload')
        run('systemctl','--user','enable',*services)
        run('systemctl','--user','start','spiel-absturzmonitor.service')
    print('Installed:',app,' · Start a new Gamescope session.')
if __name__=='__main__':main()
