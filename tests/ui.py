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
            g['action']('subnext');g['action']('open');g['draw']()
            assert b.settings()['show_fps']==0
            g['action']('square');assert b.settings()['show_fps']==1
            g['action']('subnext')
            g['cursor']=g['groups'][2].index('gpu')
            g['action']('open');assert b.settings()['gpu']==80
            g['action']('open');assert b.settings()['gpu']==0
            g['cursor']=g['groups'][2].index('mem')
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

# Mock LACT and the driver for every change, including the timed preview.
from unittest.mock import patch
from copy import deepcopy
cfg={'power_cap':300,'voltage_offset':-70,'pmfw_options':{'zero_rpm':False,'zero_rpm_threshold':50}}
hw=((-70,300),((-200,0),(200,370)),(0,320))
with patch.object(b,'hardware',return_value=hw),patch.object(b,'zero_rpm',return_value=False),patch.object(b,'config',side_effect=lambda:({'id':'demo'},deepcopy(cfg))),patch.object(b,'request',return_value=15) as send:
    g['change'](1)
    for k in ('down','down','right','square'):g['action'](k)
    assert g['draft']==[0,320,True]
    g['action']('back')
    assert g['draft']==[-70,300,False]
    g['action']('right');g['action']('open');g['draw']()
    send.assert_not_called()
    g['allow']=0;g['action']('open');g['draw']()
    expected=deepcopy(cfg);expected['pmfw_options']['zero_rpm']=True
    send.assert_called_once_with('set_gpu_config',{'id':'demo','config':expected})
    g['allow']=0;g['action']('open')
    send.assert_called_with('confirm_pending_config',{'command':'revert'})
    assert not b.zero_available(dict(cfg,fan_control_enabled=True,fan_control_settings={'mode':'static'}),False)
    assert not b.zero_available(cfg,True)
    assert not b.zero_available({},None)
print('Zero RPM OK')

with tempfile.TemporaryDirectory() as tmp:
    b.base=Path(tmp);b.prefs=b.base/'osd.json';b.flag=b.base/'hotspot-aus'
    g=runpy.run_path(str(src/'Sensorverlauf-TV.py'))['main'].__globals__
    g['change'](4)
    for k in ('down','right'):g['action'](k)
    assert g['layout']==1 and b.settings()['xbox']==0
    g['draw']();g['action']('open')
    assert b.settings()['xbox']==1
    g=runpy.run_path(str(src/'Sensorverlauf-TV.py'))['main'].__globals__
    assert g['layout']==1
    for i in range(5):g['change'](i);g['draw']()
    g['action']('down');g['action']('left');g['action']('open')
    assert b.settings()['xbox']==0
print('Controller profiles OK')
