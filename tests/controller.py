"""Run the SDL loop with a virtual controller and no display or GPU writes."""
import ctypes as C
import os, runpy, sys, tempfile
from pathlib import Path
os.environ.update(SDL_VIDEODRIVER='x11' if os.getenv('COUCH_SENSORS_TEST_SCREEN') else 'dummy',SDL_RENDER_DRIVER='software',SDL_JOYSTICK_HIDAPI='0',SDL_JOYSTICK_DEVICE='/dev/null')
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'app'
sys.path.insert(0,str(src))
import tv_backend as backend
s=C.CDLL('libSDL2-2.0.so.0')
assert s.SDL_Init(0x2020)==0
idx=s.SDL_JoystickAttachVirtual(1,6,15,0)
assert idx>=0 and s.SDL_IsGameController(idx)
s.SDL_JoystickOpen.restype=C.c_void_p
pad=C.c_void_p(s.SDL_JoystickOpen(idx))
assert pad.value
with tempfile.TemporaryDirectory() as tmp:
    backend.base=Path(tmp)
    backend.flag=backend.base/'hotspot-aus'
    backend.prefs=backend.base/'osd.json'
    backend.config=lambda:({'name':'Demo'}, {})
    def forbidden(*args):raise AssertionError('No LACT writes')
    backend.request=forbidden
    g=runpy.run_path(str(src/'Sensorverlauf-TV.py'))['main'].__globals__
    g.update(data=backend.base/'sitzungen',reportdir=backend.base/'berichte')
    events=iter([10,10,105,105,104,104,10,10,10]+[9]*5+[1])
    sections=[]
    seen=[]
    def tick(delay):
        if len(seen)%2==0:
            tick.key=next(events)
            down=1
        else:down=0
        seen.append(g['tab']);sections.append(g['section'])
        if tick.key>=100:
            assert s.SDL_JoystickSetVirtualAxis(pad,tick.key-100,32767 if down else -32768)==0
        else:assert s.SDL_JoystickSetVirtualButton(pad,tick.key,down)==0
        s.SDL_JoystickUpdate()
    from types import SimpleNamespace
    import time
    g['time']=SimpleNamespace(sleep=tick,monotonic=time.monotonic,time=time.time)
    g['main']()
    assert seen[::2]==[0,1,2,2,2,2,2,3,4,0,4,3,2,1,0],seen
    assert sections[::2][2:7]==[0,1,2,1,0],sections
    if os.getenv('COUCH_SENSORS_TEST_SCREEN'):
        actual=f"{g['surface'].get_width()}x{g['surface'].get_height()}"
        assert actual==os.environ['COUCH_SENSORS_TEST_SCREEN'],actual
        print(actual)
    print('SDL R1/L1, R2/L2 and exit OK')
