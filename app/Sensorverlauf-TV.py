#!/usr/bin/python3
import ctypes as C, csv, datetime as dt, time, sys, os, math
from pathlib import Path
import cairo
data=Path.home()/'.local/share/sensorverlauf/sitzungen'
mint='#55E5BF';white='#F1F7FC';dim='#A1B8CD';blue='#6CBAFF'
colors=[mint,'#FFAD76','#C8A2FF',blue]
names=['GPU','Hotspot','Grafikspeicher','CPU']
def color(h):c.set_source_rgb(*(int(h[i:i+2],16)/255 for i in [1,3,5]))
def rect(x,y,w,h,k,r=14):
 color(k);c.new_sub_path()
 for i,(a,b) in enumerate([(x+w-r,y+r),(x+w-r,y+h-r),(x+r,y+h-r),(x+r,y+r)]):
  c.arc(a,b,r,(i-1)*math.pi/2,i*math.pi/2)
 c.close_path();c.fill()
def text(x,y,s,size=26,k=white,b=False,maxw=1500):
 c.select_font_face('DejaVu Sans',0,int(b));c.set_font_size(size);color(k)
 if c.text_extents(s).width>maxw:
  while s and c.text_extents(s+'…').width>maxw:s=s[:-1]
  s+='…'
 c.move_to(x,y);c.show_text(s)
def line(x,y,a,b,k,width=2):
 color(k);c.set_line_width(width);c.move_to(x,y);c.line_to(a,b);c.stroke()
def read(path):
 rows=[]
 try:
  with path.open() as f:
   for row in csv.reader(f):
    if len(row)!=11:continue
    try:rows.append([dt.datetime.fromisoformat(row[0]).timestamp()]+[float(v) if v else None for v in row[1:5]])
    except ValueError:pass
 except OSError:pass
 return rows
def when(t,fmt='%H:%M:%S'):return dt.datetime.fromtimestamp(t).strftime(fmt)
def metric(v):return f'{v:.1f}'.replace('.',',')+'°' if v!=None else '–'
def load():
 global sessions,idx
 sessions=[]
 for p in sorted(data.glob('*.csv'),reverse=True)[:10]:
  rows=read(p)
  if rows:sessions.append((p.stem.split('_',2)[-1],rows))
 idx=min(idx,max(0,len(sessions)-1))
def history():
 if not sessions:
  text(74,200,'Deine Spieltemperaturen',56,white,True)
  for n,s in enumerate(['Ein Steam-Spiel in Gamescope starten.','Spielen und das Spiel beenden.','Sensorverlauf erneut öffnen.']):
   rect(76,286+n*120,1440,100,'#172739')
   text(106,350+n*120,'0'+str(n+1),32,mint,True);text(205,350+n*120,s,32)
  text(76,725,'Noch keine Aufzeichnung gespeichert. Die Messung läuft beim Spielen automatisch.',26,dim)
 elif not detail:
  text(74,149,'Letzte Spielstarts',50,white,True)
  for x,s in [(100,'SPIEL'),(735,'START'),(1030,'DAUER'),(1220,'GPU MAX.'),(1380,'CPU MAX.')]:text(x,211,s,20,dim,True)
  first=min(max(idx-3,0),max(0,len(sessions)-7))
  for j,(title,rows) in enumerate(sessions[first:first+7]):
   y=232+j*78;on=first+j==idx;k='#0B2630' if on else white
   rect(74,y,1452,69,mint if on else '#162639')
   text(100,y+45,title,28,k,True,605)
   text(735,y+44,when(rows[0][0],'%d.%m.%y   %H:%M'),24,k)
   text(1030,y+44,str(max(1,round((rows[-1][0]-rows[0][0])/60)))+' min',24,k)
   for a,x in [(1,1220),(4,1380)]:text(x,y+45,metric(max((r[a] for r in rows if r[a]!=None),default=None)),28,k,True)
 else:
  title,rows=sessions[idx];t0=rows[0][0];span=max(1,rows[-1][0]-t0)
  text(74,144,title,44,white,True,1060);text(1175,139,when(t0,'%d.%m.%Y   %H:%M'),26,dim)
  for j in range(4):
   x=74+367*j;v=[r[j+1] for r in rows if r[j+1]!=None]
   rect(x,180,350,112,'#192A3D' if mode in (0,j+1) else '#101D2D')
   text(x+20,221,names[j],25,colors[j] if mode in (0,j+1) else dim,True)
   text(x+20,265,'Ø '+metric(sum(v)/len(v))+'    Max '+metric(max(v)) if v else 'Keine Werte',23)
  rect(74,312,1452,466,'#111F30')
  cols=[mode] if mode else [1,2,3,4]
  vals=[r[j] for j in cols for r in rows if r[j]!=None]
  low=math.floor(min(vals or [30])/10)*10-5;high=math.ceil(max(vals or [80])/10)*10+5
  X=lambda r:177+1270*(r[0]-t0)/span
  Y=lambda v:358+310*(high-v)/(high-low)
  for n in range(6):
   y=358+n*62;line(177,y,1447,y,'#2B4054')
   text(100,y+8,str(round(high-n*(high-low)/5))+'°',22,dim)
   text(125+n*254,716,when(t0+n*span/5),22,dim)
  for j in cols:
   color(colors[j-1]);c.set_line_width(3);prev=None
   for r in rows:
    if r[j]==None:prev=None;continue
    (c.line_to if prev!=None and r[0]-prev<12 else c.move_to)(X(r),Y(r[j]));prev=r[0]
   c.stroke()
   if rows[-1][j]!=None:c.arc(X(rows[-1]),Y(rows[-1][j]),5,0,6.284);c.fill()
  text(105,758,'Alle Temperaturen' if not mode else names[mode-1],21,mint,True)
  text(1175,758,f'Sitzung {idx+1} von {len(sessions)}',21,dim)
idx=mode=0;detail=False
import tv_backend as backend
import textwrap, re
from osd import Sensors,panel,OPTIONS,LIMITS
tabs=['Sensorverlauf','Grafikkarte','OSD-Einstellungen','Absturzberichte']
tab=cursor=scroll=0
message='';modal='';deadline=0;allow=0;last_draw=0
gpu_ready=False
settings=backend.settings()
listkeys=['enabled',*backend.fields]
labels=['Automatische Warnungen','CPU über','GPU-Hotspot über','Anzeigedauer','OSD-Größe','Deckkraft']
suffix=['',' °C',' °C',' s',' %',' %']
reports=[];lines=[];compare=False
reportdir=backend.base/'berichte'
def notice(msg):
 global message,until
 message=msg;until=time.monotonic()+3.5
def refreshgpu():
 global gpu_ready,active,draft,ranges,factory,cardname,reason,meters
 gpu_ready=False;reason='';meters=None
 try:
  active,ranges,factory=backend.hardware()
  draft=list(active)
  meters=Sensors()
  card,_=backend.config()
  cardname=card.get('name') or 'AMD Radeon'
  gpu_ready=True
 except Exception as e:reason='LACT nicht verfügbar. '+str(e)
def refreshreports():
 global reports,cursor
 reports=[]
 tag='Spielende' if compare else 'Unreal'
 for p in sorted(reportdir.glob('*_'+tag+'_*.txt'),reverse=True):
  try:
   body=p.read_text(errors='replace')
   when_,title,*_=p.stem.split('_')
   stamp=dt.datetime.strptime(when_,'%Y%m%d-%H%M%S').strftime('%d.%m.%Y   %H:%M:%S')
   exit_=re.search('Beenden angefordert +([^\n]+)',body)
   status=('Beim Beenden' if exit_[1]=='ja' else 'Im Betrieb') if exit_ else 'Prozessende' if compare else 'Unklar'
   err=re.search('(?:Fehlermeldung|Exit-Code) +([^\n]+)',body)
   kind='Exit-Code '+err[1] if compare and err else 'Speicherzugriff' if err and re.search('ACCESS_VIOLATION|Segmentation fault',err[1]) else (err[1] if err else 'Bericht')
   reports.append((title,stamp,status,kind,body))
  except (ValueError,OSError):pass
 cursor=min(cursor,max(0,len(reports)-1))
def change(new):
 global tab,cursor,detail,scroll,mode,settings,modal,message
 tab=new%4;cursor=scroll=mode=0;detail=False;modal=message=''
 if tab==0:load()
 if tab==1:refreshgpu()
 if tab==2:settings=backend.settings()
 if tab==3:refreshreports()
def top():
 color('#0B1421');c.paint()
 for x,k in [(62,'L1'),(1472,'R1')]:
  rect(x,29,66,50,'#26384D',10);text(x+14,63,k,24,white,True)
 for j,name in enumerate(tabs):
  x=145+j*326
  if j==tab:rect(x,26,312,57,'#163C3B',12);line(x+22,84,x+290,84,mint,3)
  text(x+21,64,name,25,mint if j==tab else dim,True)
def hint(items):
 line(74,800,1526,800,'#30445B')
 for i,(key,what) in enumerate(items):
  x=78+i*(1450/len(items));y=849
  if key=='X':
   line(x,y-12,x+24,y+12,blue,4);line(x,y+12,x+24,y-12,blue,4)
  elif key=='O':
   color('#FF918A');c.new_path();c.arc(x+14,y,14,0,6.284);c.set_line_width(4);c.stroke()
  elif key=='S':
   color('#F69ADC');c.rectangle(x+1,y-13,26,26);c.set_line_width(4);c.stroke()
  elif key=='T':
   line(x,y+12,x+15,y-14,mint,4);line(x+15,y-14,x+30,y+12,mint,4);line(x,y+12,x+30,y+12,mint,4)
  else:text(x,858,key,24,mint,True)
  text(x+(55 if len(key)==1 else 109),858,what,24,white,True)
def row(i,y,label,value,width=860):
 on=i==cursor;k='#0C2133' if on else white
 rect(74,y,width,72,mint if on else '#18293B')
 text(99,y+46,label,26,k,True)
 text(74+width-242,y+46,('‹   '+value+'   ›') if on else value,26,k,True)
def gpu_page():
 text(74,157,'Grafikkarte',48,white,True)
 if not gpu_ready:
  text(76,292,reason,26,'#FFAF8A',False,1400)
  hint([('X','Erneut versuchen'),('O','Zurück zu Steam')]);return
 text(74,205,cardname+'   /   LACT',26,dim)
 live=meters.sample()
 for i,(label,unit) in enumerate([('Undervolting',' mV'),('Powerlimit',' W')]):
  row(i,252+i*146,label,str(draft[i])+unit)
  text(98,363+i*146,f'Aktiv    {active[i]}{unit}       Bereich    {ranges[i][0]} bis {ranges[i][1]}{unit}',24,dim)
 rect(977,251,549,350,'#132233')
 text(1008,309,'AKTUELLE MESSWERTE',22,mint,True)
 for n,(name,key,unit) in enumerate([('GPU','gpu',' °C'),('Hotspot','hot',' °C'),('Leistung','gpuw',' W'),('Lüfter','fan',' U/min')]):
  y=375+61*n;text(1008,y,name,27,dim);val=live.get(key)
  text(1287,y,str(round(val))+unit if val is not None else '–',27,white,True)
 text(77,593,'Steuerkreuz links / rechts   ·   5 mV oder 5 W pro Schritt',24,dim)
 rect(74,650,1452,108,'#172739')
 text(100,695,'Änderungen vorbereitet' if tuple(draft)!=active else 'Aktive Einstellungen',26,mint,True)
 text(100,734,'Erst nach Prüfung mit Kreuz startet ein befristeter Test. Kreis verwirft den Entwurf.',24,white)
 hint([('X','Prüfen'),('S','Werkswerte wählen'),('O','Verwerfen' if tuple(draft)!=active else 'Zurück zu Steam')])
def osd_page():
 text(74,155,'OSD-Einstellungen',46,white,True)
 for i,k in enumerate(listkeys):
  v=('Aus' if backend.flag.exists() else 'Ein') if not i else f'{settings[k]:g}'.replace('.',',')+suffix[i]
  row(i,200+i*88,labels[i],v,785)
 text(74,765,'Links / rechts zum Ändern. Einstellungen werden sofort gespeichert.',22,dim)
 text(923,223,'VORSCHAU   /   BEISPIELWERTE',21,mint,True)
 OPTIONS.update(settings);LIMITS.update({k:settings[k] for k in LIMITS})
 img=panel(dict(cpu=82,gpu=63,hot=93,mem=74,gpuw=247,cpuw=76,fan=1305,fps=116),[112,114,118,116,117,115,116,118,116,114,116,115,118,119,118,116,117,116,115,116,118,116,119,118,115,116,117,119,118,116],settings['size']*.013)
 rect(920,251,598,487,'#293E56')
 x=1489-img.get_width();c.set_source_surface(img,x,275);c.paint()
 hint([('T','Warnungen'),('S','Standardwerte'),('O','Zurück zu Steam')])
def crash_page():
 if detail and reports:
  a,b,_,_,_=reports[cursor]
  text(74,150,a+'    /    '+b,35,white,True)
  text(1275,149,f'{scroll+1} – {min(len(lines),scroll+15)} / {len(lines)}',21,mint,True)
  rect(74,183,1452,589,'#142335')
  for i,s in enumerate(lines[scroll:scroll+15]):text(101,226+i*37,s,23,mint if s.startswith(('Fehlermeldung','Beenden angefordert','Systemjournal','Exception was')) else white,False,1396)
  hint([('D-Pad','Scrollen und blättern'),('O','Übersicht')]);return
 text(74,149,'Spielenden zum Vergleich' if compare else 'Unreal-Absturzberichte',43,white,True)
 text(1230,147,str(len(reports))+' Einträge',24,dim)
 for x,s in [(100,'SPIEL'),(430,'ZEITPUNKT'),(857,'PHASE'),(1150,'MELDUNG')]:text(x,211,s,20,dim,True)
 if not reports:text(100,300,'Keine Berichte vorhanden.',27,dim)
 first=min(max(cursor-3,0),max(0,len(reports)-7))
 for i,r in enumerate(reports[first:first+7]):
  y=231+i*78;on=i+first==cursor
  rect(74,y,1452,69,mint if on else '#162639')
  for x,s,w in zip((100,430,857,1150),r[:4],(305,399,273,350)):text(x,y+45,s,25,'#0B2630' if on else white,True,w)
 hint([('X','Lesen'),('S','Abstürze' if compare else 'Spielenden'),('O','Zurück zu Steam')])
def dialog():
 c.set_source_rgba(0,0,0,.78);c.paint()
 rect(219,201,1162,478,'#1A2C40',24)
 test=modal=='test'
 text(267,277,'Einstellungen behalten?' if test else 'GPU-Einstellungen testen?',43,white,True)
 text(267,353,f'Undervolting       {active[0]} mV     auf     {draft[0]} mV',33,mint,True)
 text(267,411,f'Powerlimit           {active[1]} W      auf     {draft[1]} W',33,mint,True)
 if test:
  text(267,493,f'Automatisch zurück in {max(0,math.ceil(deadline-time.monotonic()))} Sekunden',30,'#FFBC84',True)
 else:
  text(267,485,'Zu wenig Spannung kann Spiele oder den Rechner zum Absturz bringen.',25,'#FFBC84')
  text(267,528,'LACT setzt unbestätigte Werte nach Ablauf des Tests zurück.',25,dim)
 text(267,613,'Kreuz    '+('Behalten' if test else 'Test starten'),27,blue,True)
 text(927,613,'Kreis    Abbrechen',27,'#FF918A',True)
def draw():
 top()
 if tab==0:
  history()
  hint([('X','Verlauf'),('T','Warnungen '+('aus' if backend.flag.exists() else 'ein')),('O','Zurück zu Steam')] if not detail else [('D-Pad','Sensor und Spiel wählen'),('O','Übersicht')])
 elif tab==1:gpu_page()
 elif tab==2:osd_page()
 else:crash_page()
 if modal:dialog()
 if message and time.monotonic()<until:
  rect(108,695,1384,85,'#2E4562');text(134,749,message,25,white,True,1328)
def endtest(keep):
 global modal
 modal=''
 try:
  if keep and backend.hardware()[0]!=tuple(draft):
   backend.finish(False);notice('Treiberwerte weichen ab. Rücknahme angefordert.')
  else:
   backend.finish(keep);notice('Übernahme bestätigt.' if keep else 'Test beendet. Bisherige Werte werden wiederhergestellt.')
 except Exception as e:notice('LACT prüfen. '+str(e))
 time.sleep(.25);refreshgpu()
def action(key):
 global idx,detail,mode,cursor,modal,deadline,allow,scroll,compare,lines,settings,draft,message
 if modal:
  if key=='back':
   if modal=='test':endtest(False)
   else:modal=''
  elif key=='open' and time.monotonic()>allow:
   if modal=='test':endtest(time.monotonic()<deadline)
   else:
    modal=''
    deadline=backend.apply(active,draft)
    modal='test';allow=time.monotonic()+.65
  return True
 if key in ('prev','next'):
  change(tab+(1 if key=='next' else -1));return True
 if key=='toggle':
  backend.toggle();notice('Automatische Warnungen '+('ausgeschaltet' if backend.flag.exists() else 'eingeschaltet'));return True
 if key=='back':
  if detail:detail=False;mode=scroll=0
  elif tab==1 and gpu_ready and tuple(draft)!=active:draft=list(active);notice('Änderungen verworfen.')
  else:return False
 dy=(key=='down')-(key=='up');dx=(key=='right')-(key=='left')
 if tab==0 and sessions:
  if key=='open':detail=True
  idx=(idx+dy)%len(sessions)
  if detail:mode=(mode+dx)%5
 elif tab==1:
  if not gpu_ready:
   if key=='open':refreshgpu()
   return True
  cursor=(cursor+dy)%2
  if dx:
   lo,hi=ranges[cursor];draft[cursor]=min(hi,max(lo,draft[cursor]+5*dx))
  if key=='square':draft=list(factory);notice('Werkswerte für Spannung und Powerlimit vorgemerkt.')
  if key=='open':
   if tuple(draft)!=active:modal='review';message='';allow=time.monotonic()+.35
   else:notice('Keine Änderungen vorhanden.')
 elif tab==2:
  cursor=(cursor+dy)%len(listkeys)
  if key=='square':
   settings={k:v[0] for k,v in backend.fields.items()};backend.save(settings);backend.flag.unlink(missing_ok=True);notice('OSD-Standardwerte wiederhergestellt.')
  elif cursor==0 and (dx or key=='open'):backend.toggle()
  elif dx:
   k=listkeys[cursor];_,lo,hi,step=backend.fields[k];settings[k]=min(hi,max(lo,settings[k]+step*dx));backend.save(settings)
 elif tab==3:
  if detail:scroll=max(0,min(max(0,len(lines)-15),scroll+dy+dx*14))
  elif key=='square':compare=not compare;cursor=0;refreshreports()
  elif reports:
   cursor=(cursor+dy)%len(reports)
   if key=='open':
    lines=[]
    for s in reports[cursor][4].splitlines():
     if s.strip():lines.extend(textwrap.wrap(s,width=80))
    scroll=0;detail=True
 return True
def expired():
 return modal=='test' and time.monotonic()>=deadline
surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,1600,900);c=cairo.Context(surface)
def main():
 load()
 s=C.CDLL('libSDL2-2.0.so.0');P=C.c_void_p;I=C.c_int;S=C.c_char_p
 def bind(name,ret,*args):
  fn=getattr(s,'SDL_'+name);fn.restype=ret;fn.argtypes=args;return fn
 error=bind('GetError',S)
 bind('SetHint',I,S,S)(b'SDL_JOYSTICK_HIDAPI_PS5_RUMBLE',b'0')
 if s.SDL_Init(0x2020):raise RuntimeError(error())
 win=bind('CreateWindow',P,S,I,I,I,I,I)(b'Sensorverlauf',0x2fff0000,0x2fff0000,1600,900,0x1001)
 if not win:raise RuntimeError(error())
 s.SDL_ShowCursor(0)
 ren=bind('CreateRenderer',P,P,I,I)(win,-1,0)
 if not ren:raise RuntimeError(error())
 bind('RenderSetLogicalSize',I,P,I,I)(ren,1600,900)
 tex=bind('CreateTexture',P,P,I,I,I,I)(ren,0x16362004,0,1600,900)
 if not tex:raise RuntimeError(error())
 update=bind('UpdateTexture',I,P,P,P,I);copy=bind('RenderCopy',I,P,P,P,P);present=bind('RenderPresent',None,P);clear=bind('RenderClear',I,P)
 pixels=(C.c_char*(1600*900*4)).from_buffer(surface.get_data())
 openpad=bind('GameControllerOpen',P,I);close=bind('GameControllerClose',None,P)
 attached=bind('GameControllerGetAttached',I,P);button=bind('GameControllerGetButton',I,P,I);axis=bind('GameControllerGetAxis',C.c_int16,P,I)
 pads=[];count=0;dirty=True;held={};focused=True
 poll=bind('PollEvent',I,P);event=C.create_string_buffer(80)
 keys={115:'square',116:'toggle',13:'open',32:'open',27:'back',8:'back',1073741906:'up',1073741905:'down',1073741904:'left',1073741903:'right',113:'prev',101:'next'}
 last=0
 while True:
  actions=set()
  while poll(event):
   kind=C.c_uint.from_buffer(event).value
   if kind==0x100:return
   if kind==0x200:
    dirty=True
    if event.raw[12] in (12,13):focused=event.raw[12]==12
    if event.raw[12]==14:return
   if kind==0x300 and not event.raw[13]:
    k=keys.get(C.c_int.from_buffer(event,20).value)
    if k:actions.add(k)
   if kind in (0x653,0x654):count=0
  if count<=0:
   for pad in pads:close(pad)
   pads=[p for i in range(s.SDL_NumJoysticks()) if s.SDL_IsGameController(i) and (p:=openpad(i))]
   count=1000000 if pads else 90
  count-=1
  now=time.monotonic();pressed=set()
  for p in pads:
   if not attached(p):count=0;continue
   for n,k in [(2,'square'),(3,'toggle'),(0,'open'),(1,'back'),(9,'prev'),(10,'next'),(11,'up'),(12,'down'),(13,'left'),(14,'right')]:
    if button(p,n):pressed.add(k)
   for n,left,right in [(0,'left','right'),(1,'up','down')]:
    v=axis(p,n)
    if abs(v)>19000:pressed.add(left if v<0 else right)
  for key in list(held):
   if key not in pressed:del held[key]
  for key in pressed:
   if key not in held or (key in ('up','down','left','right') and now>=held[key]):
    actions.add(key);held[key]=now+(.16 if key in held else .45)
  if focused:
   for key in sorted(actions,key=lambda k:0 if k=='back' else 1):
    try:
     if not action(key):return
    except Exception as e:notice(str(e))
    dirty=True
    if key=='back' or modal:break
  if expired():
   endtest(False);dirty=True
  if (tab==1 or message) and now-last>.5:
   last=now;dirty=True
   if message and now>=until:globals()['message']=''
  if dirty:
   draw();surface.flush();update(tex,None,pixels,6400);clear(ren);copy(ren,tex,None,None);present(ren);dirty=False
  time.sleep(.025)
if __name__=='__main__':
 try:main()
 finally:
  if modal=='test':endtest(False)
