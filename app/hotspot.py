"""Common transparent Gamescope window. Alerts are handled by osd.py."""
import os,time
from pathlib import Path
from Xlib import X,Xatom,display
from Xlib.ext import shape
import cairo

def find_screen():
    for proc in Path('/proc').glob('[0-9]*'):
        try:
            if proc.stat().st_uid!=os.getuid() or (proc/'comm').read_text().strip() not in ('mangoapp','steam'):continue
            env=dict(x.split(b'=',1) for x in (proc/'environ').read_bytes().split(b'\0') if x.startswith((b'DISPLAY=',b'GAMESCOPE_WAYLAND_DISPLAY=',b'XAUTHORITY=')))
            if not env.get(b'GAMESCOPE_WAYLAND_DISPLAY') or not env.get(b'DISPLAY'):continue
            if env.get(b'XAUTHORITY'):os.environ['XAUTHORITY']=os.fsdecode(env[b'XAUTHORITY'])
            return os.fsdecode(env[b'DISPLAY'])
        except OSError:pass

class Overlay:
    def __init__(self,name):
        self.d=d=display.Display(name);s=d.screen()
        self.w=s.width_in_pixels;self.h=s.height_in_pixels
        visual=next(v.visual_id for depth in s.allowed_depths if depth.depth==32 for v in depth.visuals if v.visual_class==X.TrueColor)
        cmap=s.root.create_colormap(visual,X.AllocNone)
        self.win=w=s.root.create_window(0,0,self.w,self.h,0,32,X.InputOutput,visual,colormap=cmap,background_pixel=0,border_pixel=0,override_redirect=True)
        w.set_wm_name('Sensorverlauf Hotspot')
        w.change_property(d.intern_atom('GAMESCOPE_EXTERNAL_OVERLAY'),Xatom.CARDINAL,32,[1])
        w.change_property(d.intern_atom('_NET_WM_WINDOW_OPACITY'),Xatom.CARDINAL,32,[0xffffffff])
        w.shape_rectangles(shape.SO.Set,shape.SK.Input,X.Unsorted,0,0,[])
        self.gc=w.create_gc();self.last=None
    def close(self):
        self.win.destroy();self.d.sync();self.d.close()
