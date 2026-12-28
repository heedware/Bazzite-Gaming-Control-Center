"""Opt-in stable GitHub releases. Only replace files tracked by our installer."""
import hashlib
import io
import json
import os
import re
import tempfile
import threading
import urllib.request
import zipfile
from pathlib import Path

VERSION = '1.3.0'
PROJECT = 'Couch-Sensors-for-Bazzite-Gamescope'
REPO = 'heedware/' + PROJECT
API = 'https://api.github.com/repos/' + REPO
REPO_ID = 1514976588
HOME = Path.home()
MANIFEST = Path('.local/share/couch-sensors/manifest.json')

def manifest_path(home):
    # Updaters shipped before 1.3 store their integrity records here.
    previous = home/'.local/share/bazzite-gaming-control-center/manifest.json'
    current = home/MANIFEST
    return previous if not current.exists() and previous.is_file() else current
LIMIT = 16 * 1024 * 1024

def version(v):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', v):
        raise ValueError('Invalid version')
    return tuple(map(int, v.split('.')))

def fetch(url, limit=1024*1024):
    req = urllib.request.Request(url, headers={'User-Agent': PROJECT+'/'+VERSION})
    with urllib.request.urlopen(req,timeout=12) as res:
        if not res.url.startswith('https://'):
            raise ValueError('Expected HTTPS')
        data=res.read(limit+1)
        if len(data)>limit:
            raise ValueError('Download too large')
        return data

def latest():
    repo=json.loads(fetch(API))
    if repo['id']!=REPO_ID or repo['full_name']!=REPO:
        raise ValueError('Unexpected repository')
    release=json.loads(fetch(API+'/releases/latest'))
    tag=release['tag_name']
    if not tag.startswith('v') or release['draft'] or release['prerelease']:
        raise ValueError('Invalid release')
    if version(tag[1:])<=version(VERSION):
        return None
    filename=f'{PROJECT}-{tag}.zip'
    asset=next(a for a in release['assets'] if a['name']==filename)
    url=f'https://github.com/{REPO}/releases/download/{tag}/{filename}'
    if asset['browser_download_url']!=url or not re.fullmatch('sha256:[a-f0-9]{64}',asset.get('digest') or ''):
        raise ValueError('Missing GitHub digest')
    return tag,url,asset['digest']

def atomic(path,data,mode):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
        os.fchmod(f.fileno(),mode)
    os.replace(f.name,path)

def apply(release,data,home=HOME):
    tag,_,digest=release
    if not tag.startswith('v') or version(tag[1:])<=version(VERSION):
        raise ValueError('Expected a newer version')
    if 'sha256:'+hashlib.sha256(data).hexdigest()!=digest:
        raise ValueError('Checksum mismatch')
    state=manifest_path(home)
    if state.is_symlink() or not state.resolve().is_relative_to(home.resolve()):
        raise ValueError('Invalid manifest')
    meta=json.loads(state.read_text())
    if meta['version']!=VERSION:
        raise ValueError('Restart the application')
    prefix=f'{PROJECT}-{tag}/'
    roots={'app':'.local/share/sensorverlauf','services':'.config/systemd/user'}
    if meta.get('chatgpt'):roots['chatgpt']='.local/share/chatgpt-steam'
    plan={}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if sum(f.file_size for f in z.infolist())>4*LIMIT:
            raise ValueError('Archive too large')
        if z.read(prefix+'VERSION').decode().strip()!=tag[1:]:
            raise ValueError('Version mismatch')
        for f in z.infolist():
            if f.is_dir() or not f.filename.startswith(prefix):continue
            bits=f.filename[len(prefix):].split('/')
            if bits[0] not in roots:continue
            if len(bits)!=2 or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*',bits[1]):
                raise ValueError('Use manual installer for new structure')
            rel=roots[bits[0]]+'/'+bits[1]
            if rel not in meta['files'] or rel in plan:
                raise ValueError('New components require manual install')
            p=home/rel
            if p.is_symlink() or not p.resolve().is_relative_to(home.resolve()):
                raise ValueError('Unexpected path')
            previous=p.read_bytes()
            if hashlib.sha256(previous).hexdigest()!=meta['files'][rel]:
                raise ValueError('Local file changed')
            new=z.read(f)
            plan[rel]=(previous,new,p.stat().st_mode & 0o777)
        expected={k for k in meta['files'] if not k.endswith('.desktop')}
        if set(plan)!=expected:raise ValueError('Incomplete release')
    written=[]
    try:
        for rel,(prev,new,mode) in plan.items():
            if prev!=new:
                atomic(home/rel,new,mode)
                written.append(rel)
                meta['files'][rel]=hashlib.sha256(new).hexdigest()
        meta['version']=tag[1:]
        atomic(state,json.dumps(meta,indent=2).encode(),0o600)
    except Exception:
        for rel in reversed(written):
            prev,_,mode=plan[rel]
            atomic(home/rel,prev,mode)
        raise

class Update:
    def __init__(self):
        self.state='idle'
        self.release=None
    def start(self):
        if self.state in ('checking','installing','done'):return
        install=self.state=='confirm'
        self.state='installing' if install else 'checking'
        def task():
            try:
                if install:
                    apply(self.release,fetch(self.release[1],LIMIT))
                    self.state='done'
                else:
                    self.release=latest()
                    self.state='ready' if self.release else 'current'
            except Exception as exc:
                print('Update:',str(exc)[:160],flush=True)
                self.state='install_error' if install else 'offline'
        threading.Thread(target=task,daemon=not install).start()
