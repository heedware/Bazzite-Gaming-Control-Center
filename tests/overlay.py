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
