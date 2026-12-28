"""Use a private FIFO and a simulated clock, without changing Gamescope."""
import os,sys,tempfile
from pathlib import Path
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import osd
with tempfile.TemporaryDirectory() as d,patch.object(osd.time,'monotonic') as clock:
    p=Path(d)/'stats.pipe'
    f=osd.Frames(p)
    clock.return_value=0
    assert f.get() is None
    os.mkfifo(p)
    assert f.get() is None
    writer=os.open(p,os.O_WRONLY|os.O_NONBLOCK)
    os.write(writer,b'fps=60.0\nfocus=game\n')
    assert f.get()==60
    clock.return_value=5
    assert f.get()==60
    os.write(writer,b'fps=3')
    assert f.get()==60
    os.write(writer,b'0,00\n')
    assert f.get()==30
    clock.return_value=15
    assert f.get()==30
    clock.return_value=29
    assert f.get() is None
    p.unlink();os.mkfifo(p)
    assert f.get() is None
    os.close(writer)
    writer=os.open(p,os.O_WRONLY|os.O_NONBLOCK)
    os.write(writer,b'fps=120.0\n')
    assert f.get()==120
    os.close(writer)
    assert f.get() is None
    f.close()
a=osd.Alerts()
osd.LIMITS['mem']=0
a.update(1,{'mem':94},True)
assert not a.until
osd.LIMITS['mem']=90
a.update(2,{'mem':90},True)
assert not a.until
a.update(3,{'mem':91},True)
assert a.until==3+osd.OPTIONS['seconds']
a.update(5,{'mem':92},True)
assert a.until==3+osd.OPTIONS['seconds']
a.update(6,{'mem':89},True)
a.update(7,{'mem':91},True)
assert a.until==7+osd.OPTIONS['seconds']
w=object.__new__(osd.Window)
w.origin=(0,0,1.5);w.win=Mock();w.gc=Mock();w.d=Mock()
w.spin(0,1);w.spin(None,2)
assert not w.win.put_image.called
w.spin(1200,3);first=w.win.put_image.call_args.args[-1]
w.spin(1200,3.1)
assert first!=w.win.put_image.call_args.args[-1]
print('FPS, VRAM and fan OK')

osd.LIMITS.update(cpu=80,gpu=78)
osd.OPTIONS.update(pause=30,seconds=5)
a=osd.Alerts()
a.update(1,{'cpu':83},True)
a.update(4,{'cpu':78},True)
a.update(7,{'cpu':82},True)
assert a.until==6
a.update(8,{'cpu':82,'gpu':79},True)
assert a.until==13 and a.triggered=={'gpu'}
a.update(31,{'cpu':80},True)
a.update(32,{'cpu':81},True)
assert a.until==37
for corner,expected in enumerate([(1582,18),(18,18),(1582,774),(18,774)]):
    osd.OPTIONS.update(corner=corner,margin=18,shift=0)
    assert osd.position(1920,1080,320,288,1,0)==expected
    osd.OPTIONS['shift']=1
    assert osd.position(1920,1080,320,288,1,120)!=expected
for small in (0,1):
    osd.OPTIONS.update(compact=small)
    for mask in range(1,256):
        for i,k in enumerate(osd.backend.metrics):osd.OPTIONS['show_'+k]=int(bool(mask&(1<<i)))
        img=osd.panel({'cpu':87,'gpu':78,'mem':92,'hot':101,'fan':1200},[60,90])
        assert img.get_height()<=288
assert img.get_width()<320
osd.OPTIONS.update(compact=0,graph=1)
assert osd.panel({},[]).get_height()==288
osd.OPTIONS.update(animate=0)
w.win.reset_mock();w.spin(1200,5);w.win.put_image.assert_not_called()
print('All layouts, per-sensor cooldown and OLED movement OK')
