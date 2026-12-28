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
test='--test' in sys.argv
folder=Path(__file__).resolve().parent
if test: folder=folder.parent/'work'
with (folder/time.strftime('Sensoren-%Y%m%d-%H%M%S.csv')).open('x') as f:
    w=csv.writer(f)
    w.writerow(['Zeit','GPU_C','Hotspot_C','VRAM_C','CPU_C','GPU_W','GPU_RPM','GPU_Last_Prozent','GPU_MHz','Offset_mV','Limit_W'])
    for i in range(2 if test else 7200):
        w.writerow([datetime.datetime.now().astimezone().isoformat(timespec='seconds'),*[read(hw/f'temp{j}_input',1000) for j in (1,2,3)],read(cpu,1000),read(hw/'power1_average',1e6),read(hw/'fan1_input'),read(gpu/'gpu_busy_percent'),read(hw/'freq1_input',1e6),offset(),read(hw/'power1_cap',1e6)])
        f.flush()
        time.sleep(1)
