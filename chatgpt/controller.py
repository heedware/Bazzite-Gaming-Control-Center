import os,subprocess,ctypes as C,time,signal,sys
from Xlib import display,X,XK,error
from Xlib.ext import xtest

def focus(d,pid):
    try:
        w=d.get_input_focus().focus
        for _ in range(6):
            if not hasattr(w,'get_full_property'):break
            prop=w.get_full_property(d.intern_atom('_NET_WM_PID'),X.AnyPropertyType)
            if prop:return prop.value[0]==pid
            w=w.query_tree().parent
    except error.XError:pass
    return False

def control(child,extra=False):
    os.environ.update(SDL_VIDEO_DRIVER="x11",SDL_VIDEODRIVER="x11")
    d=display.Display()
    if not d.has_extension('XTEST'):raise RuntimeError('XTEST fehlt')
    s=C.CDLL('libSDL2-2.0.so.0')
    P=C.c_void_p;I=C.c_int
    def fn(name,result,*args):
        f=getattr(s,'SDL_'+name);f.argtypes=args;f.restype=result;return f
    op=fn('GameControllerOpen',P,I)
    close=fn('GameControllerClose',None,P)
    axis=fn('GameControllerGetAxis',C.c_int16,P,I)
    btn=fn('GameControllerGetButton',I,P,I)
    attached=fn('GameControllerGetAttached',I,P)
    if s.SDL_Init(0x2020):raise RuntimeError('SDL Gamecontroller')
    def key(*names):
        codes=[d.keysym_to_keycode(XK.string_to_keysym(n)) for n in names]
        if all(codes):
            for k in codes:xtest.fake_input(d,X.KeyPress,k)
            for k in reversed(codes):xtest.fake_input(d,X.KeyRelease,k)
    def click(n):
        xtest.fake_input(d,X.ButtonPress,n);xtest.fake_input(d,X.ButtonRelease,n)
    def curve(v):
        return max(0,(abs(v)-8200)/24568)**1.8*(1 if v>0 else -1)
    guide=None
    if os.environ.get('GAMESCOPE_WAYLAND_DISPLAY') or os.environ.get('SteamAppId') or os.environ.get('DISPLAY')==':1' or extra:
        try:
            from hilfe import Guide
            guide=Guide(':0')
        except Exception as e:print('Tastenhilfe:',e,flush=True)
    check=0;active=False
    pads=[];prev=set();scroll=scan=0;event=C.create_string_buffer(80)
    while child.poll() is None:
        now=time.monotonic()
        while s.SDL_PollEvent(event):
            if C.c_uint.from_buffer(event).value in (0x653,0x654):scan=0
        if now>=scan or any(not attached(p) for p in pads):
            for p in pads:close(p)
            pads=[p for i in range(s.SDL_NumJoysticks()) if s.SDL_IsGameController(i) and (p:=op(i))]
            scan=now+(86400 if pads else 1)
        down={n for n in ((2,10) if extra else (0,1,2,3,10,11,12)) if any(btn(p,n) for p in pads)}
        fresh=down-prev;prev=down
        x,y,sy=[max((curve(axis(p,j)) for p in pads),default=0,key=abs) for j in (0,1,3)]
        if extra:x=y=sy=0
        if now>=check or fresh:
            active=focus(d,child.pid) and (not guide or guide.active())
            check=now+.15
            if guide:
                try:guide.update(now,active,10 in fresh)
                except Exception as e:print('Tastenhilfe:',e,flush=True);guide=None
        if active and (fresh or down or x or y or sy) and focus(d,child.pid):
            if 2 in fresh:key('Return')
            if x or y:
                speed=max(15,d.screen().width_in_pixels/70)
                xtest.fake_input(d,X.MotionNotify,1,x=round(x*speed),y=round(y*speed))
            if 0 in fresh:click(1)
            if 1 in fresh:key('Escape')
            if 3 in fresh:key('Control_L','Shift_L','d')
            if now>=scroll and (sy or 11 in down or 12 in down):
                click(4 if sy<0 or 11 in down else 5);scroll=now+.12
            d.flush()
        time.sleep(.017 if pads else .3)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--live':
        class Existing:
            pid=int(sys.argv[2])
            def poll(self):
                return None if os.path.exists('/proc/'+str(self.pid)) else 0
        os.environ['SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS']='1'
        control(Existing(),True)
        sys.exit(0)
    app=subprocess.Popen(['/usr/bin/chatgpt','--ozone-platform=x11','--start-maximized','--force-dark-mode'])
    def stop(*_):
        if app.poll() is None:app.terminate()
        raise SystemExit
    signal.signal(signal.SIGTERM,stop)
    try:control(app)
    except Exception as e:print('Controller:',e,file=sys.stderr)
    sys.exit(app.wait())
