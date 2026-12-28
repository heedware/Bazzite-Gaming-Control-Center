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
            g['action']('left');g['action']('open');g['action']('back')
        if i==2:
            g['action']('toggle');assert b.flag.exists()
        g['action']('next')
    alerts=Alerts()
    alerts.update(1,dict(LIMITS),True);assert alerts.until==0
    alerts.update(2,{'cpu':LIMITS['cpu']+1},True);assert alerts.until==2+OPTIONS['seconds']
    alerts.update(3,{'cpu':LIMITS['cpu']+1},True);assert alerts.until==2+OPTIONS['seconds']
print('UI OK')
