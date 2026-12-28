import language
from language import tr
"""Shared preferences and LACT 0.10.2 local socket client."""
import json, os, re, socket, time
from pathlib import Path
base=Path.home()/'.local/share/sensorverlauf'
prefs=base/'osd.json'
flag=base/'hotspot-aus'
# Default, minimum, maximum, increment
fields={'cpu':(80,60,95,1),'hot':(90,65,110,1),'mem':(0,0,110,1),'seconds':(5,2,20,1),
        'size':(72.25,45,120,5),'opacity':(86,45,100,2)}
keys=('',*(f'F{i}' for i in range(1,13)),'INSERT','HOME','END','PAUSE','SCROLLLOCK')
fields['keyboard']=(0,0,len(keys)-1,1)
metrics=('fps','cpu','cpuw','gpu','gpuw','hot','mem','fan')
fields.update(xbox=(0,0,1,1),corner=(0,0,3,1),margin=(18,0,120,2),compact=(0,0,1,1),
              shift=(0,0,1,1),animate=(1,0,1,1),graph=(1,0,1,1),
              gpu=(0,0,110,1),pause=(0,0,300,5),palette=(1,0,2,1),critical=(5,1,20,1))
fields.update({'show_'+k:(1,0,1,1) for k in metrics})
def settings():
    try:
        values=json.loads(prefs.read_text())
        if not isinstance(values,dict):values={}
    except (ValueError,OSError):values={}
    result={}
    for key,(default,lo,hi,step) in fields.items():
        v=values.get(key)
        result[key]=v if type(v) in (float,int) and lo<=v<=hi else default
    for k in result:
        if k!='size' and type(result[k]) is not int:result[k]=fields[k][0]
    for k in ('gpu','mem'):
        if result[k]<60:result[k]=0
    if not any(result['show_'+k] for k in metrics):result['show_fps']=1
    return result
def save(values):
    base.mkdir(exist_ok=True,parents=True)
    tmp=prefs.with_suffix('.tmp')
    tmp.write_text(json.dumps(values));tmp.replace(prefs)
def toggle():
    base.mkdir(exist_ok=True,parents=True)
    if flag.exists():flag.unlink()
    else:flag.touch()

from hardware_path import gpu_path
gpu=gpu_path()
def hardware():
    hw=next((gpu/'hwmon').glob('hwmon*'))
    od=(gpu/'pp_od_clk_voltage').read_text()
    offset=int(re.search(r'OD_VDDGFX_OFFSET:\s*(-?\d+)mV',od,re.I)[1])
    limits=tuple(map(int,re.search(r'VDDGFX_OFFSET:\s*(-?\d+)mv\s+(-?\d+)mv',od,re.I).groups()))
    def watts(s=''):return round(int((hw/('power1_cap'+s)).read_text())/1e6)
    return (offset,watts()),(limits,(watts('_min'),watts('_max'))),(0,watts('_default'))
def request(cmd,args=None):
    msg={'command':cmd}
    if args is not None:msg['args']=args
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(4)
        s.connect('/run/lactd.sock')
        s.sendall(json.dumps(msg).encode()+b'\n')
        with s.makefile('rb') as f:reply=json.loads(f.readline(1048576))
    if reply.get('status')!='ok':
        raise RuntimeError(tr('LACT error. ','LACT meldet einen Fehler. ')+str(reply.get('data',''))[:100])
    return reply['data']
def config():
    card=next((d for d in request('list_devices') if d['id'].endswith('-'+gpu.name)),None)
    if not card:raise RuntimeError(tr('LACT cannot find this card.','LACT erkennt die Grafikkarte nicht.'))
    cfg=request('get_gpu_config',{'id':card['id']}) or {}
    return card,cfg
def zero_rpm():
    try:
        raw=(gpu/'gpu_od/fan_ctrl/fan_zero_rpm_enable').read_text()
    except OSError:return None
    match=re.search(r'FAN_ZERO_RPM_ENABLE:\s*([01])\b',raw)
    return match[1]=='1' if match else None

def zero_available(cfg,value):
    mode=(cfg.get('fan_control_settings') or {}).get('mode')
    static=cfg.get('fan_control_enabled') and str(mode).lower()!='curve'
    return not static and value is not None and (cfg.get('pmfw_options') or {}).get('zero_rpm') is value

def matches(draft):
    return hardware()[0]==tuple(draft[:2]) and (draft[2] is None or zero_rpm() is draft[2])

def apply(old,new):
    current,ranges,defaults=hardware()
    if tuple(old[:2])!=current:raise RuntimeError(tr('Values changed. Reopen GPU settings.','Werte haben sich geändert. GPU-Menü erneut öffnen.'))
    if not all(type(v)==int and lo<=v<=hi for v,(lo,hi) in zip(new,ranges)):raise ValueError(tr('Outside the driver range.','Außerhalb des Treiberbereichs.'))
    card,cfg=config()
    if (cfg.get('voltage_offset') or 0,cfg.get('power_cap') or defaults[1])!=current:
        raise RuntimeError(tr('LACT and the driver disagree. Check LACT.','LACT und Treiber melden unterschiedliche Werte. Bitte LACT prüfen.'))
    if old[2] is not None or new[2] is not None:
        if type(new[2]) is not bool or zero_rpm() is not old[2] or not zero_available(cfg,old[2]):
            raise RuntimeError(tr('Check Zero RPM in LACT and reopen this tab.','Zero RPM in LACT prüfen und Reiter neu öffnen.'))
        if new[2]!=old[2]:cfg['pmfw_options']['zero_rpm']=new[2]
    if new[0]!=old[0]:
        if new[0]==0:cfg.pop('voltage_offset',None)
        else:cfg['voltage_offset']=new[0]
    if new[1]!=old[1]:
        if new[1]==defaults[1]:cfg.pop('power_cap',None)
        else:cfg['power_cap']=new[1]
    duration=request('set_gpu_config',{'id':card['id'],'config':cfg})
    return time.monotonic()+max(0,min(20,int(duration)-1))
def finish(keep):
    return request('confirm_pending_config',{'command':'confirm' if keep else 'revert'})
