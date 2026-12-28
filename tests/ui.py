"""Read-only navigation checks on the target AMD system."""
import sys,runpy,tempfile
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'app'
sys.path.insert(0,str(src))
import tv_backend as b
from osd import Alerts,LIMITS,OPTIONS
with tempfile.TemporaryDirectory() as d:
    b.base=Path(d);b.prefs=b.base/'osd.json';b.flag=b.base/'hotspot-aus'
    v=runpy.run_path(str(src/'Sensorverlauf-TV.py'))
    g=v['main'].__globals__
    g['data']=b.base/'sitzungen';g['reportdir']=b.base/'berichte'
    b.config=lambda:({'name':'Demo'}, {})
    def forbidden(*args):raise AssertionError('No LACT writes in UI test')
    b.request=forbidden
    for i in range(5):
        assert g['tab']==i
        g['change'](i);g['draw']()
        if i==4:assert g['update'].state=='idle'
        if i==1:
            assert g['gpu_ready']
            g['action']('left');g['action']('open')
            assert g['modal']=='review'
            g['draw']();g['action']('back')
        if i==2:
            g['action']('toggle');assert b.flag.exists()
            g['action']('up');g['action']('right');g['draw']()
            assert b.keys[b.settings()['keyboard']]=='F1'
            g['action']('left');assert b.settings()['keyboard']==0
            g['cursor']=g['listkeys'].index('mem')
            g['action']('open');assert b.settings()['mem']==90
            g['action']('right');assert b.settings()['mem']==91
            g['action']('open');assert b.settings()['mem']==0
        g['action']('next')
    alerts=Alerts()
    alerts.update(1,dict(LIMITS),True);assert alerts.until==0
    alerts.update(2,{'cpu':LIMITS['cpu']+1},True);assert alerts.until==2+OPTIONS['seconds']
    alerts.update(3,{'cpu':LIMITS['cpu']+1},True);assert alerts.until==2+OPTIONS['seconds']
print('UI OK')

from osd import Shortcut,E
k=Shortcut(E.KEY_F8)
assert k.press(E.KEY_F8,1) and not any(k.press(E.KEY_F8,v) for v in (0,2))
assert not k.press(E.KEY_F7,1)
import automatik as recorder
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    recorder.tool_ids=lambda:{'9000000000'}
    active={}
    recorder.events(['[test] AppID 9000000000 adding PID 1 as a tracked process'],active)
    assert active['9000000000'][0] is False
    for appid in ('9000000000','123'):
        (folder/f'20260101-100000-000000_{appid}_Steam.csv').touch()
    assert len(recorder.game_files(folder))==1 and '_123_' in recorder.game_files(folder)[0].name
