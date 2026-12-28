"""Register desktop shortcuts through Steam. Never edit shortcuts.vdf."""
from pathlib import Path
import subprocess,sys,time,shutil,struct,os
root=Path(__file__).resolve().parents[1]
share=Path.home()/'.local/share'
configs=list((share/'Steam/userdata').glob('[0-9]*/config'))
if len(configs)!=1:sys.exit('Multiple or missing Steam profiles. Use Add a Non-Steam Game manually.')
folder=configs[0]
if subprocess.run(['pgrep','-x','steam'],stdout=subprocess.DEVNULL).returncode:sys.exit('Start Steam first.')
def find(exe):
    file=folder/'shortcuts.vdf'
    if not file.exists():return None
    for block in file.read_bytes().split(b'\x02appid\0')[1:]:
        if os.fsencode(exe)+b'"' in block or os.fsencode(exe)+b'\0' in block:
            return struct.unpack('<I',block[:4])[0]
for name,desktop,command in [('sensors','sensorverlauf/Sensorverlauf.desktop','sensorverlauf/spiel'),('chat','chatgpt-steam/ChatGPT.desktop','chatgpt-steam/start')]:
    path=share/desktop
    if not path.exists():continue
    appid=find(share/command)
    if not appid:
        subprocess.run(['steamos-add-to-steam',str(path)],check=True)
        for _ in range(20):
            time.sleep(1);appid=find(share/command)
            if appid:break
    if not appid:sys.exit('Check Steam and retry after the shortcut is saved.')
    if name=='chat' and Path('/usr/lib/chatgpt/resources/icon-chatgpt.png').exists():
        subprocess.run([sys.executable,str(root/'tools/chat_art.py')],check=True)
    grid=folder/'grid';grid.mkdir(exist_ok=True)
    for suffix in ('','p','_hero'):
        image=root/'art'/f'{name}{suffix}.png';dest=grid/f'{appid}{suffix}.png'
        if image.exists() and not dest.exists():
            with dest.open('xb') as f:f.write(image.read_bytes())
    print(name,appid)
