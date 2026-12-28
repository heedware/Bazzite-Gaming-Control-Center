#!/usr/bin/env python3
import csv, datetime, re, time, sys
from pathlib import Path
from hardware_path import gpu_path
gpu=gpu_path()
hw=next((gpu/'hwmon').glob('hwmon*'))
cpu=next((p.parent/'temp1_input' for p in Path('/sys/class/hwmon').glob('*/name') if p.read_text().strip()=='k10temp'),None)
def read(p,d=1):
    try: return round(int(p.read_text())/d,2) if p else ''
    except (OSError,ValueError): return ''
def offset():
    try: return re.search(r'OD_VDDGFX_OFFSET:\s*([+-]?\d+)',(gpu/'pp_od_clk_voltage').read_text())[1]
    except (OSError,TypeError): return ''
import os
steam=Path.home()/'.local/share/Steam'
log=steam/'logs/gameprocess_log.txt'
folder=Path.home()/'.local/share/sensorverlauf/sitzungen'
header=['Zeit','GPU_C','Hotspot_C','VRAM_C','CPU_C','GPU_W','GPU_RPM','GPU_Last_Prozent','GPU_MHz','Offset_mV','Limit_W']
def sample():
    return [datetime.datetime.now().astimezone().isoformat(timespec='seconds'),*[read(hw/f'temp{j}_input',1000) for j in (1,2,3)],read(cpu,1000),read(hw/'power1_average',1e6),read(hw/'fan1_input'),read(gpu/'gpu_busy_percent'),read(hw/'freq1_input',1e6),offset(),read(hw/'power1_cap',1e6)]
def title(app):
    files=[steam/'steamapps']
    try:files.extend(Path(k)/'steamapps' for k in re.findall(r'"path"\s+"([^"]+)"',(files[0]/'libraryfolders.vdf').read_text()))
    except OSError:pass
    for d in files:
        try:
            name=re.search(r'"name"\s+"([^"]+)"',(d/f'appmanifest_{app}.acf').read_text(errors='replace'))[1]
            return re.sub(r'[^\w .()+-]','',name)[:54]
        except (OSError,TypeError):pass
    return 'Steam '+app
tools=('/sensorverlauf/spiel','/chatgpt-steam/start','/usr/bin/bazzite-updater','/usr/bin/boot-windows')
def tool_ids():
    ids=set()
    for path in (steam/'userdata').glob('*/config/shortcuts.vdf'):
        try:raw=path.read_bytes()
        except OSError:continue
        for match in re.finditer(rb'(?is)\x02appid\x00(.{4})\x01appname\x00[^\0]*\x00\x01exe\x00([^\0]*)',raw):
            if any(name.encode() in match[2] for name in tools):
                n=int.from_bytes(match[1],'little')
                ids.update((str(n),str((n<<32)|0x2000000)))
    return ids
def game_files(directory):
    ignored=tool_ids()
    return sorted(p for p in directory.glob('*.csv')
                  if (m:=re.fullmatch(r'\d{8}-\d{6}-\d{6}_(\d+)_.*\.csv',p.name)) and m[1] not in ignored)
def start(app):
    folder.mkdir(parents=True,exist_ok=True)
    file=folder/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f_')+app+'_'+title(app)+'.csv')
    with file.open('x') as f:csv.writer(f).writerows([header,sample()])
    files=game_files(folder)
    for old in files[:-10]:old.unlink(missing_ok=True)
    return file
def events(lines,active):
    ignored=None
    for line in lines:
        m=re.match(r'^\[[^]]+\] AppID (\d+) adding PID (\d+) as a tracked process',line)
        if m:
            app,pid=m.groups()
            if ignored is None and int(app)>=2**31:ignored=tool_ids()
            if any(name in line for name in tools) or (ignored and app in ignored):
                active[app]=[False,set()]
            if app in active and active[app][0] is False:continue
            if app not in active:active[app]=[None,set()]
            active[app][1].add(pid)
        m=re.match(r'^\[[^]]+\] AppID (\d+) no longer tracking PID (\d+)',line)
        if m and m[1] in active:active[m[1]][1].discard(m[2])
        m=re.match(r'^\[[^]]+\] Remove (\d+) from running list',line)
        if m:active.pop(m[1],None)
def main():
    active={};pos=0;inode=None;first=True;deadline=0
    while True:
        try:
            with log.open('rb') as f:
                stat=os.fstat(f.fileno())
                if stat.st_ino!=inode or stat.st_size<pos:pos=0
                inode=stat.st_ino
                f.seek(pos);data=f.read();n=data.rfind(b'\n')+1;pos+=n
                events(data[:n].decode(errors='replace').splitlines(),active)
        except FileNotFoundError:pass
        now=time.monotonic()
        for app,(path,pids) in list(active.items()):
            if path is False:continue
            if not any((Path('/proc')/pid).exists() for pid in pids):
                del active[app];continue
            if first and not any(live(pid,app) for pid in pids):
                del active[app];continue
            if path is None:active[app][0]=start(app)
            elif now>=deadline and path.exists():
                with path.open('a') as f:csv.writer(f).writerow(sample())
        first=False
        if now>=deadline:deadline=now+3
        time.sleep(1)
def live(pid,app):
    try:return ('SteamAppId='+app).encode() in (Path('/proc')/pid/'environ').read_bytes().split(b'\0')
    except OSError:return False
if __name__=='__main__':main()
