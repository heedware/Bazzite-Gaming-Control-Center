import language
from language import tr
"""Small Gamescope dashboard, independent of the desktop and Steam overlay."""
import math, os, time, select, stat, re
from collections import deque
from pathlib import Path
import cairo, evdev
from evdev import ecodes as E
from Xlib import X
import tv_backend as backend
from hotspot import Overlay,find_screen

def panel(values,history,scale=1):
    w,h=320,288
    surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,math.ceil(w*scale),math.ceil(h*scale))
    c=cairo.Context(surface);c.scale(scale,scale)
    white='#FAFBFF'; purple='#C299FF';muted='#D3D7E4'
    def ink(k,a=1):c.set_source_rgba(*(int(k[i:i+2],16)/255 for i in [1,3,5]),a)
    def line(x,y,x2,y2,k,width=1,a=1):
        c.new_path();c.move_to(x,y);c.line_to(x2,y2);ink(k,a);c.set_line_width(width);c.stroke()
    def txt(x,y,msg,size,k=white,right=False,bold=True):
        c.select_font_face('Noto Sans',0,int(bold));c.set_font_size(size)
        c.move_to(x-(c.text_extents(msg).x_advance if right else 0),y);ink(k);c.show_text(msg)
    def value(key,suffix):
        v=values.get(key)
        if v is None:return '–'
        if key in ('cpu','hot') and v>LIMITS[key]:return str(math.ceil(v*10)/10).removesuffix('.0').replace('.',tr('.',','))+suffix
        return str(round(v))+suffix
    c.new_path()
    for i,(x,y) in enumerate([(301,19),(301,269),(19,269),(19,19)]):
        c.arc(x,y,17,(i-1)*math.pi/2,i*math.pi/2)
    c.close_path();ink('#090B14',OPTIONS['opacity']/100);c.fill_preserve();ink('#B996FF',.55);c.set_line_width(1.5);c.stroke()
    txt(20,54,value('fps',''),42)
    txt(22,76,'FPS',15,purple)
    if len(history)>1:
        lo=min(history);span=max(15,max(history)-lo)
        pts=[(300-(len(history)-1-i)*180/29,61-31*(v-lo)/span) for i,v in enumerate(history)]
        c.new_path()
        for x,y in pts:c.line_to(x,y)
        ink('#B98BFF');c.set_line_width(2.4);c.stroke_preserve()
        c.line_to(300,78);c.line_to(pts[0][0],78);c.close_path()
        g=cairo.LinearGradient(0,27,0,78);g.add_color_stop_rgba(0,.65,.38,1,.4);g.add_color_stop_rgba(1,.65,.38,1,0);c.set_source(g);c.fill()
    for y in (90,177,236):line(20,y,300,y,white,1,.18)
    def highlight(x,y):
        ink('#FF6A33',.23);c.rectangle(x,y,94,30);c.fill()
    if (values.get('cpu') or 0)>LIMITS['cpu']:highlight(106,100)
    if (values.get('hot') or 0)>LIMITS['hot']:highlight(14,202)
    for y,key in [(123,'cpu'),(162,'gpu')]:
        line(21,y-15,21,y+1,purple,3)
        txt(32,y,key.upper(),19)
        txt(193,y,value(key,' °C'),21,'#FFAC59' if key=='cpu' and (values.get(key) or 0)>LIMITS['cpu'] else purple,True)
        txt(299,y,value(key+'w',' W'),20,white,True)
    txt(20,199,'Hotspot',15,muted);txt(180,199,'VRAM',15,muted)
    txt(20,225,value('hot',' °C'),21,'#FFAC59' if (values.get('hot') or 0)>LIMITS['hot'] else white)
    txt(180,225,value('mem',' °C'),21)
    line(160,189,160,224,white,1,.2)
    c.save();c.translate(33,260);ink(purple)
    for i in range(5):
        c.rotate(math.pi*2/5);c.new_path();c.move_to(1,-3);c.curve_to(10,-11,2,-17,-3,-9);c.line_to(-1,-3);c.fill()
    c.arc(0,0,2,0,6.284);c.fill();c.restore()
    txt(55,267,tr('GPU fan','GPU-Lüfter'),17,muted);txt(299,267,value('fan',tr(' RPM',' U/min')),19,white,True)
    surface.flush();return surface

class Window(Overlay):
    def paint(self,v,history):
        if self.last is None:
            self.win.set_wm_name('Sensorverlauf OSD');self.win.map();self.last=True

        base=min(3,self.h/1080);scale=OPTIONS['size']/100*base
        img=panel(v,history,scale);w,h=img.get_width(),img.get_height()
        x=self.w-w-round(18*base);y=round(18*base)
        for i in range(0,h,48):
            self.win.put_image(self.gc,x,y+i,w,min(48,h-i),X.ZPixmap,32,0,bytes(img.get_data()[i*w*4:(i+48)*w*4]))
        self.d.sync()

def read(p,div=1):
    try:return int(p.read_text())/div
    except (OSError,ValueError,AttributeError):return None
class Sensors:
    def __init__(self):
        folders={p.read_text().strip():p.parent for p in Path('/sys/class/hwmon').glob('hwmon*/name')}
        self.g=folders['amdgpu'];self.cpu=folders['k10temp']/'temp1_input'
        self.energy=next((p.with_name(p.name.replace('label','input')) for p in folders.get('zenergy',Path('/dev/null')).glob('energy*_label') if p.read_text().strip()=='Esocket0'),None)
        self.prev=read(self.energy);self.t=time.monotonic()
    def sample(self):
        now=time.monotonic();e=read(self.energy);watts=None
        if e!=None and self.prev!=None and now-self.t>.1 and e>=self.prev:watts=(e-self.prev)/1e6/(now-self.t)
        self.prev=e;self.t=now
        return dict(cpu=read(self.cpu,1000),cpuw=watts,gpu=read(self.g/'temp1_input',1000),hot=read(self.g/'temp2_input',1000),mem=read(self.g/'temp3_input',1000),gpuw=read(self.g/'power1_average',1e6),fan=read(self.g/'fan1_input'))
class Frames:
    def __init__(self,path):
        self.path=path;self.fd=None;self.tail=b'';self.last=0;self.val=None;self.history=deque(maxlen=30)
    def close(self):
        if self.fd!=None:os.close(self.fd);self.fd=None
    def get(self):
        try:
            if self.fd is None:
                if not stat.S_ISFIFO(self.path.stat().st_mode):return None
                self.fd=os.open(self.path,os.O_NONBLOCK|os.O_RDONLY)
            while True:
                buf=os.read(self.fd,8192)
                if not buf:break
                *lines,self.tail=(self.tail+buf).split(b'\n')
                for line in lines:
                    if re.fullmatch(rb'fps=\d+(?:\.\d+)?',line):
                        self.val=float(line[4:]);self.last=time.monotonic();self.history.append(self.val)
        except BlockingIOError:pass
        except OSError:self.close()
        if time.monotonic()-self.last>3:self.history.clear();return None
        return self.val
class Combo:
    def __init__(self):self.down=set();self.lock=False
    def press(self,code,value):
        if code not in (E.BTN_THUMBL,E.BTN_THUMBR):return False
        if value:self.down.add(code)
        else:self.down.discard(code)
        if not self.down:self.lock=False
        if len(self.down)==2 and not self.lock:self.lock=True;return True
        return False

def openpad(path):
    # Per-descriptor input filters leave Steam and the game unaffected.
    import fcntl,ctypes
    d=evdev.InputDevice(path)
    try:
        for kind,bits in [(0,1<<E.EV_KEY),(E.EV_KEY,(1<<E.BTN_THUMBL)|(1<<E.BTN_THUMBR))]:
            mask=ctypes.create_string_buffer(bits.to_bytes(96,'little'))
            import struct
            fcntl.ioctl(d.fd,0x40104593,struct.pack('IIQ',kind,96,ctypes.addressof(mask)))
    except OSError:pass
    return d

def devices():
    for path in Path('/sys/class/input').glob('event*/device/name'):
        try:
            if path.read_text().strip()!='Sony Interactive Entertainment DualSense Wireless Controller':continue
            yield '/dev/input/'+path.parents[1].name
        except OSError:pass
OPTIONS=backend.settings()
LIMITS={k:OPTIONS[k] for k in ('cpu','hot')}
class Alerts:
    def __init__(self):
        self.above=set()
        self.until=0
    def update(self,now,v,enabled):
        if not enabled:
            self.above.clear();self.until=0;return
        for key,limit in LIMITS.items():
            value=v.get(key)
            if value is None:continue
            if value<=limit:self.above.discard(key)
            elif key not in self.above:
                self.above.add(key)
                self.until=now+OPTIONS['seconds']

def main():
    alerts=Alerts();sensors=Sensors()
    disabled=Path.home()/'.local/share/sensorverlauf/hotspot-aus'
    pads={};nextscan=0;visible=False;window=None;tick=0
    pipe=Path(os.environ['XDG_RUNTIME_DIR'])/'gamescope-stats/stats.pipe'
    while True:
        now=time.monotonic()
        if now>=nextscan:
            for path in devices():
                if path not in pads:
                    try:pads[path]=(openpad(path),Combo())
                    except OSError:continue
            nextscan=now+3
        ready=select.select([d for d,_ in pads.values()],[],[],max(0,min(.2,tick-now,alerts.until-now if alerts.until>now else .2)))[0]
        for dev in ready:
            try:
                for event in dev.read():
                    if event.type==E.EV_KEY and pads[dev.path][1].press(event.code,event.value):
                        visible=not visible;tick=0
            except OSError:
                pads.pop(dev.path,None);dev.close();visible=False
        now=time.monotonic()
        refresh=now>=tick
        if refresh:
            tick=now+1
            language.refresh()
            changed=backend.settings()
            if changed!=OPTIONS:
                if window:
                    frames.close();window.close();window=None
                OPTIONS.update(changed)
                LIMITS.update({k:OPTIONS[k] for k in LIMITS})
            v=sensors.sample() if visible or window else dict(cpu=read(sensors.cpu,1000),hot=read(sensors.g/'temp2_input',1000))
            alerts.update(now,v,not disabled.exists())
        show=visible or now<alerts.until
        if not show and window:
            frames.close();window.close();window=None
        if show and refresh:
            if window is None:
                screen=find_screen()
                if not screen:continue
                window=Window(screen);frames=Frames(pipe)
                if 'gpu' not in v:v=sensors.sample()
            v['fps']=frames.get();window.paint(v,frames.history)
if __name__=='__main__':main()
