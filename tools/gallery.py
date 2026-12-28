import os,sys,runpy,cairo,math,random,datetime
from pathlib import Path
src=Path('app').resolve();sys.path.insert(0,str(src))
import tempfile
import language
from language import tr
import tv_backend as b
tmp=tempfile.TemporaryDirectory()
b.prefs=Path(tmp.name)/'prefs'
language.PREF=Path(tmp.name)/'language'
language.refresh()
from osd import panel
img=Path('docs/img')/language.current;img.mkdir(exist_ok=True,parents=True)
v=runpy.run_path('app/Sensorverlauf-TV.py');g=v['main'].__globals__
b.flag=Path('/dev/null/flag')
def render(name):
 g['draw']();g['surface'].write_to_png(str(img/(name+'.png')))
rng=random.Random(44)
t=datetime.datetime(2026,1,18,20,45).timestamp()
def session(j):
 rows=[]
 for i in range(500):
  load=.45+.21*math.sin(i/41)+.15*math.sin(i/12)+.14*math.cos(i/25)
  if i<36:load*=i/36
  if 184<i<209:load=.02
  k=1-math.exp(-i/36)
  rows.append([t-j*82500+i*3]+[round(start+k*delta+f*load+rng.gauss(0,noise),1) for start,delta,f,noise in [(33,18,16,.55),(39,22,23,.66),(41,28,8,.28),(48,10,16,1.35)]])
 return rows
g['sessions']=[(n,session(j)) for j,n in enumerate(['Cronos: The New Dawn','SILENT HILL: Townfall','Test Session'])]
g['detail']=True;render('history')
class Meter:
 def sample(self):return dict(gpu=48,hot=63,gpuw=101,fan=912)
g.update(tab=1,cursor=2,detail=False,active=(0,300,False),draft=[0,300,False],ranges=((-200,0),(231,374)),gpu_ready=True,cardname='AMD Radeon RX 9070 XT',meters=Meter())
render('gpu')
g.update(tab=2,section=0,cursor=0,settings={**{k:item[0] for k,item in b.fields.items()},'mem':90,'keyboard':8});render('osd')
g['canvas'](3840,2160)
for i,n in enumerate(['overlay-settings-4k','metrics','warnings']):
 g.update(section=i,cursor=[0,5,7][i]);render(n)
g['canvas'](1600,900)
g.update(tab=3,cursor=0,reports=[('Cronos','18.01.2026   21:10:00','Beim Beenden','Speicherzugriff',''),('Townfall','16.01.2026   19:25:00','Im Betrieb','Speicherzugriff','') ])
g['reports']=[(n,t,tr('During exit','Beim Beenden') if i==0 else tr('In game','Im Betrieb'),tr('Memory access','Speicherzugriff'),m) for i,(n,t,_,__,m) in enumerate(g['reports'])]
render('reports')
g.update(tab=4,cursor=1,selection='auto',layout=1);render('system')
sys.path.insert(0,str(Path('chatgpt').resolve()))
import hilfe
hilfe.draw(1).write_to_png(str(img/'controller.png'))
def background(w,h):
 global c,s
 s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s)
 grad=cairo.LinearGradient(0,0,w,h);grad.add_color_stop_rgb(0,.035,.05,.14);grad.add_color_stop_rgb(.6,.085,.061,.19);grad.add_color_stop_rgb(1,.17,.1,.29)
 c.set_source(grad);c.paint()
def text(x,y,m,size,col=(.95,.98,1)):
 c.select_font_face('Noto Sans',0,1);c.set_font_size(size);c.move_to(x,y);c.set_source_rgb(*col);c.show_text(m)
background(1600,540)
mint=(.78,.7,1)
for i in range(16):
 c.set_source_rgba(.65,.55,1,.05);c.move_to(0,i*38);c.line_to(1600,i*38);c.stroke()
for i in range(40):
 c.move_to(i*42,0);c.line_to(i*42,540);c.stroke()
for j,col in enumerate([mint,(.26,.46,1)]):
 c.set_line_width(3);c.set_source_rgba(*col,.55)
 for i in range(401):
  y=433+j*41-18*math.sin(i*.085)-9*math.sin(i*.315+j)-3*math.sin(i*1.6)-32*(i>200)
  c.line_to(i*4,y)
 c.stroke()
text(80,99,tr('INDEPENDENT COMMUNITY PROJECT','UNABHÄNGIGES COMMUNITY-PROJEKT')+'     ·     v1.3.0',28,mint)
text(74,212,'Couch Sensors',89);text(78,297,'for Bazzite / Gamescope',53)
text(80,373,'DualSense     +     KDE Plasma     +     LACT',30,(.67,.77,.88))
p=panel(dict(cpu=59,gpu=62,hot=78,mem=74,cpuw=64,gpuw=238,fan=1285,fps=117),[113,116,118,116,117,118,119,118,115,116,117,114,112,111,113,116,118,119,120,119,117,116,114,115,117,116,119,117,118,117],1.54)
c.set_source_surface(p,1020,48);c.paint();s.write_to_png(str(img/'banner.png'))

background(1600,500)
text(77,83,tr('AUTOMATIC TEMPERATURE ALERTS','AUTOMATISCHE TEMPERATURWARNUNGEN'),26,mint)
text(72,185,tr('Play with the HUD hidden.','Spielen ohne Daueranzeige.'),58)
text(76,258,tr('CPU > 80 °C   /   GPU hotspot > 90 °C','CPU > 80 °C   /   GPU-Hotspot > 90 °C'),37,(1,.68,.39))
text(77,333,tr('Five seconds on screen. Both thresholds are adjustable.','Fünf Sekunden sichtbar. Beide Grenzen sind einstellbar.'),28)
text(77,425,tr('Default settings    ·    Simulated readings','Standardwerte    ·    Beispielmessung'),24,(.68,.78,.9))
p=panel(dict(cpu=82,gpu=63,hot=93,mem=74,cpuw=85,gpuw=275,fan=1510,fps=116),[117,116,118,116,117,118,119,118,115,116,117,114,112,111,113,116,118,119,120,119,117,116,114,115,117,116,119,117,118,117],1.45)
c.set_source_surface(p,1050,36);c.paint();s.write_to_png(str(img/'alerts.png'))

# Steam library artwork for new installations
for suffix,w,h in [('',920,430),('p',600,900),('_hero',1920,620)]:
 background(w,h)
 for i in range(14):
  c.set_source_rgba(.75,.72,1,.065);c.move_to(0,h*i/14);c.line_to(w,h*i/14);c.stroke()
 for j,col in enumerate([(.53,.36,1),(.26,.64,1),(.74,.59,1)]):
  c.set_source_rgb(*col);c.set_line_width(w/190)
  for i in range(61):
   y=h*(.71+.078*j+.025*math.sin(i*3.1+j)+.04*math.sin(i*.4+j)-.19*math.exp(-((i-39)/2.8)**2))
   c.line_to(i*w/60,y)
  c.stroke()
 if suffix=='p':
  text(48,154,'COUCH',101);text(48,252,'SENSORS',89)
  text(52,317,'FOR BAZZITE / GAMESCOPE',26,mint)
 elif not suffix:
  text(52,117,'Couch Sensors',94)
  text(55,175,'FOR BAZZITE / GAMESCOPE',28,mint)
 else:
  text(1030,210,'Couch Sensors',96)
  text(1036,280,'FOR BAZZITE / GAMESCOPE',32,mint)
 s.write_to_png('art/sensors'+suffix+'.png')
