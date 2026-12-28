"""Resolve the AMD card again after a reinstall or PCI bus change."""
from pathlib import Path
def gpu_path():
    devices=[]
    for p in Path('/sys/class/hwmon').glob('hwmon*/name'):
        if p.read_text().strip()=='amdgpu':
            devices.append((p.parent/'device').resolve())
    if len(devices)!=1:
        raise RuntimeError('Genau eine AMD-GPU erforderlich / Exactly one AMD GPU required')
    return devices[0]
