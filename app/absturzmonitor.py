"""Local UE reports and selected system messages for two Steam titles."""
import os, re, sys, time, subprocess, datetime, traceback
import xml.etree.ElementTree as ET
from pathlib import Path
home=Path.home()
steam=home/'.local/share/Steam'
games={'2101960':('Cronos',home/'.config/Epic/Cronos/Saved/Crashes'),
       '1636440':('Townfall',steam/'steamapps/compatdata/1636440/pfx/drive_c/users/steamuser/AppData/Local/Townfall/Saved/Crashes')}
out=Path(sys.argv[1]) if __name__=='__main__' else None
log=steam/'logs/gameprocess_log.txt'
def date(t):
    return datetime.datetime.fromtimestamp(t).astimezone().strftime('%d.%m.%Y %H:%M:%S %z')
def clean(s):
    return re.sub(r'(/var)?/home/[^/\s]+','~',s.replace('\x00',''))[:20000]
def journal(t):
    pattern=r'(?i)(amdgpu.*(fault|reset|timeout|CRB Config|error|hang)|ring .*timeout|GPU (reset|fault|hang)|hardware error|oom-kill|Out of memory: Killed|VK_ERROR_|DXGI_ERROR_|device lost|signal 11 caught|segfault at|segmentation fault|fatal error|unhandled exception|assertion failed|gamescope.*(error|failed|assert|crash)|(?:cronos|townfall).*(signal|dumped|segv|abnormal))'
    args=['journalctl','--no-pager','-q','-o','short-iso-precise','--since',f'@{int(t)-120}','--until',f'@{int(t)+16}','--grep',pattern,'-n','100']
    try:r=subprocess.run(args,capture_output=True,text=True,errors='replace',timeout=15)
    except subprocess.TimeoutExpired:return 'Journalabfrage abgebrochen (Zeitlimit).'
    if r.returncode not in (0,1) or r.stderr.strip():return 'Journalabfrage prüfen. '+clean(r.stderr[:240])
    lines=[clean(l[:400]) for l in r.stdout.splitlines() if not re.search('command line|LD_PRELOAD|token=|password=|https?://',l,re.I)]
    if not lines:
        available=subprocess.run(args[:-4]+['-n','1'],capture_output=True,timeout=10)
        return 'Keine passenden Einträge im verfügbaren Journal.' if available.stdout else 'Für dieses Zeitfenster sind keine Journaleinträge verfügbar.'
    return '\n'.join(lines)
def filename(kind,title,t,tag):
    return out/(time.strftime('%Y%m%d-%H%M%S',time.localtime(t))+f'_{title}_{kind}_{tag}.txt')
def store(path,lines):
    temp=path.with_suffix('.tmp')
    temp.write_text('\n'.join(lines)+'\n')
    temp.replace(path)
def details(p):
    tree=ET.parse(p)
    def val(k):
        return clean((tree.findtext('.//'+k) or '').strip())
    lines=[]
    for field,name in [('CrashType','Unreal-Ereignis'),('ErrorMessage','Fehlermeldung'),('IsRequestingExit','Beenden angefordert'),('SecondsSinceStart','Laufzeit in Sekunden'),('EngineVersion','Unreal Engine'),('BuildVersion','Build'),('PlatformName','Plattform'),('RHI.RHIName','Grafikschnittstelle'),('RHI.UserDriverVersion','Grafiktreiber'),('MemoryStats.bIsOOM','Speichermangel gemeldet')]:
        v=val(field)
        if v:
            if field in ('IsRequestingExit','MemoryStats.bIsOOM'):v={'true':'ja','false':'nein','1':'ja','0':'nein'}.get(v,v)
            lines.append(f'{name}    {v}')
    d=p.with_name('Diagnostics.txt')
    if d.exists():
        lines+=['','Diagnose und Aufrufliste',clean(d.read_text(errors='replace'))]
    else:lines+=['','Aufrufliste',val('PCallStack') or val('CallStack') or 'Nicht verfügbar']
    return lines
def endings():
    events=[]
    if not log.exists():return events
    with log.open('rb') as f:
        f.seek(max(0,log.stat().st_size-524288))
        for line in f:
            m=re.match(rb'^\[([0-9: -]+)\] AppID (2101960|1636440) no longer tracking PID (\d+), exit code (-?\d+)',line)
            if not m or m[4]==b'-1':continue
            t=datetime.datetime.strptime(m[1].decode(),'%Y-%m-%d %H:%M:%S').timestamp()
            events.append((t,m[2].decode(),m[3].decode(),m[4].decode()))
    return events
def scan():
    events=[]
    for app,(title,folder) in games.items():
        for p in folder.glob('*/CrashContext.runtime-xml'):
            try:t=p.stat().st_mtime
            except FileNotFoundError:continue
            tag=re.sub('[^0-9A-Za-z]','',p.parent.name)[-14:]
            events.append((t,app,filename('Unreal',title,t,tag),p))
    events=sorted(events,key=lambda e:e[0])[-20:]
    ends=endings()
    for t,app,pid,code in ends[-10:]:
        events.append((t,app,filename('Spielende',games[app][0],t,pid),None))
    for kind,limit in [('Unreal',20),('Spielende',10)]:
        existing={f for f in out.glob('*_'+kind+'_*.txt') if re.fullmatch(r'\d{8}-\d{6}_(Cronos|Townfall)_(Unreal|Spielende)_[a-zA-Z0-9]+\.txt',f.name)}
        desired=sorted(existing | {e[2] for e in events if '_'+kind+'_' in e[2].name},reverse=True)[:limit]
        events=[e for e in events if '_'+kind+'_' not in e[2].name or e[2] in desired]

    for t,app,dest,src in events:
        age=time.time()-t
        if age<0 and age>-5:continue
        if dest.exists() and dest.stat().st_mtime>=t+16:
            if not src or age>900 or dest.stat().st_mtime>=t+900:continue
            if not any(t<=e[0]<=t+900 and e[1]==app and e[0]>dest.stat().st_mtime for e in ends):continue
        if dest.exists() and age<16:continue
        lines=[games[app][0]+'    '+date(t),'']
        if src:
            try:lines+=details(src)
            except (ET.ParseError,OSError):continue
            lines+=['','Quelle    '+str(src.relative_to(home))]
            end=next((e for e in ends if e[1]==app and t-1<=e[0]<=t+900),None)
            if end:lines+=['Nächstes Steam-Prozessende    '+date(end[0])+'   Exit-Code '+end[3]]
        else:
            codes=[e[3] for e in ends if e[0]==t and e[1]==app]
            lines+=['Steam-Prozessende (allein kein Absturznachweis)','Exit-Code    '+', '.join(codes)]
        lines+=['','Systemjournal    120 Sekunden davor bis 15 Sekunden danach',journal(t)]
        store(dest,lines)
    for kind,limit in [('Unreal',20),('Spielende',10)]:
        files=sorted(f for f in out.glob('*_'+kind+'_*.txt') if re.fullmatch(r'\d{8}-\d{6}_(Cronos|Townfall)_(Unreal|Spielende)_[a-zA-Z0-9]+\.txt',f.name))
        for old in files[:-limit]:old.unlink(missing_ok=True)
def main():
    os.umask(0o077);out.mkdir(mode=0o700,parents=True,exist_ok=True)
    last=None;refresh=0
    while True:
        try:
            sig=[(p,p.stat().st_mtime_ns) for _,d in games.values() for p in d.glob('*/CrashContext.runtime-xml')]
            if log.exists():sig.append(log.stat().st_mtime_ns)
            if sig!=last or time.monotonic()>=refresh:
                scan();last=sig;refresh=time.monotonic()+18
        except Exception:traceback.print_exc()
        if '--once' in sys.argv:break
        time.sleep(4)
if __name__=='__main__':main()
