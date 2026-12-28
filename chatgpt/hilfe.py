from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'sensorverlauf'))
from language import tr
import os,math,cairo,time
from Xlib import display,X,Xatom
from Xlib.ext import shape

def draw(scale):
    img=cairo.ImageSurface(cairo.FORMAT_ARGB32,round(960*scale),round(76*scale))
    c=cairo.Context(img);c.scale(scale,scale)
    def color(h):c.set_source_rgb(*(int(h[i:i+2],16)/255 for i in [0,2,4]))
    for i,(x,y) in enumerate([(940,20),(940,56),(20,56),(20,20)]):
        c.arc(x,y,18,(i-1)*math.pi/2,i*math.pi/2)
    c.close_path();c.set_source_rgba(.04,.065,.096,.95);c.fill_preserve()
    color('466278');c.set_line_width(1.3);c.stroke()
    def text(x,msg,size=20):
        c.select_font_face('Noto Sans',0,1);c.set_font_size(size)
        c.move_to(x,45);c.show_text(msg)
    def path(*pts):
        c.new_path()
        for x,y in pts:c.line_to(x,y)
        c.set_line_width(3);c.set_line_join(1);c.stroke()
    color('62EAC0');path((24,48),(36,27),(48,48),(24,48))
    color('F998D6');path((220,28),(240,28),(240,48),(220,48),(220,28))
    color('8BC1FF');path((374,28),(394,48));path((374,48),(394,28))
    color('B2C7DF');text(496,'LS');text(665,'RS');text(831,'R1')
    color('FFFFFF')
    for x,s in [(60,tr('Dictation','Diktat an/aus')),(253,tr('Send','Senden')),(406,tr('Click','Klick')),(534,tr('Mouse','Maus')),(703,tr('Scroll','Scrollen')),(870,tr('Help','Hilfe'))]:text(x,s)
    img.flush();return img

class Guide:
    def __init__(self,name):
        self.d=d=display.Display(name);s=d.screen();root=s.root
        self.focus=d.intern_atom('GAMESCOPE_FOCUSED_APP')
        self.scale=min(3,s.height_in_pixels/1080,s.width_in_pixels/1020)
        self.w=s.width_in_pixels;self.h=s.height_in_pixels
        self.visual=next(v.visual_id for depth in s.allowed_depths if depth.depth==32 for v in depth.visuals if v.visual_class==X.TrueColor)
        self.cmap=root.create_colormap(self.visual,X.AllocNone)
        self.win=None;self.until=None
    def active(self):
        p=self.d.screen().root.get_full_property(self.focus,X.AnyPropertyType)
        return p is None or (len(p.value)>0 and str(p.value[0])==os.environ.get('SteamAppId'))
    def update(self,now,active,toggle=False):
        if active and self.until is None:self.until=now+12
        if active and toggle:self.until=0 if self.win else float('inf')
        if not active or not self.until or now>=self.until:
            if self.win:self.win.destroy();self.d.sync();self.win=None
            return
        if self.win:return
        d=self.d
        self.win=w=d.screen().root.create_window(0,0,self.w,self.h,0,32,X.InputOutput,self.visual,colormap=self.cmap,background_pixel=0,border_pixel=0,override_redirect=True)
        w.set_wm_name('ChatGPT Controllerhilfe')
        w.change_property(d.intern_atom('GAMESCOPE_EXTERNAL_OVERLAY'),Xatom.CARDINAL,32,[1])
        w.change_property(d.intern_atom('_NET_WM_WINDOW_OPACITY'),Xatom.CARDINAL,32,[0xffffffff])
        w.shape_rectangles(shape.SO.Set,shape.SK.Input,X.Unsorted,0,0,[])
        gc=w.create_gc();w.map()
        im=draw(self.scale);a,b=im.get_width(),im.get_height()
        for y in range(0,b,16):
            w.put_image(gc,(self.w-a)//2,round(16*self.scale)+y,a,min(16,b-y),X.ZPixmap,32,0,bytes(im.get_data()[y*a*4:(y+16)*a*4]))
        gc.free();d.sync()
