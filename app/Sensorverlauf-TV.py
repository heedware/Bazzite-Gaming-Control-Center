#!/usr/bin/python3
import language
from automatik import game_files
from language import tr
import ctypes as C, csv, datetime as dt, time, sys, os, math
from pathlib import Path
import cairo
data=Path.home()/'.local/share/sensorverlauf/sitzungen'
accent='#C5AEFF';white='#FAF9FF';dim='#B6BAD5';blue='#72C3FF'
ps_green='#55E5BF'
colors=[ps_green,'#FFAD76',accent,blue]
def color(h):c.set_source_rgb(*(int(h[i:i+2],16)/255 for i in [1,3,5]))
def rect(x,y,w,h,k,r=14):
 if k==accent:
  # Use the local Bazzite palette for selection, independent of input glyphs.
  grad=cairo.LinearGradient(x,y,x+w,y+h)
  grad.add_color_stop_rgb(0,0,71/255,171/255)
  grad.add_color_stop_rgb(1,138/255,43/255,226/255)
  c.set_source(grad)
 else:color(k)
 c.new_sub_path()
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
def metric(v):return f'{v:.1f}'.replace('.',tr('.',','))+'°' if v!=None else '–'
def load():
 global sessions,idx
 sessions=[]
 for p in game_files(data)[::-1][:10]:
  rows=read(p)
  if rows:sessions.append((p.stem.split('_',2)[-1],rows))
 idx=min(idx,max(0,len(sessions)-1))
def history():
 if not sessions:
  text(74,200,tr('Your game temperatures','Deine Spieltemperaturen'),56,white,True)
  for n,s in enumerate([tr('Start a Steam game in Gamescope.','Ein Steam-Spiel in Gamescope starten.'),tr('Play a session, then exit the game.','Spielen und das Spiel beenden.'),tr('Open Sensor History again.','Sensorverlauf erneut öffnen.')]):
   rect(76,286+n*120,1440,100,'#1D203E')
   text(106,350+n*120,'0'+str(n+1),32,accent,True);text(205,350+n*120,s,32)
  text(76,725,tr('Your first recording will appear here after you play.','Noch keine Aufzeichnung gespeichert. Die Messung läuft beim Spielen automatisch.'),26,dim)
 elif not detail:
  text(74,149,tr('Recent sessions','Letzte Spielstarts'),50,white,True)
  for x,s in [(100,tr('GAME','SPIEL')),(735,'START'),(1030,tr('DURATION','DAUER')),(1220,tr('PEAK GPU','GPU MAX.')),(1380,tr('PEAK CPU','CPU MAX.'))]:text(x,211,s,20,dim,True)
  first=min(max(idx-5,0),max(0,len(sessions)-10))
  for j,(title,rows) in enumerate(sessions[first:first+10]):
   y=226+j*56;on=first+j==idx;k='#FFFFFF' if on else white
   rect(74,y,1452,50,accent if on else '#1A1D37')
   text(100,y+34,title,24,k,True,605)
   text(735,y+33,when(rows[0][0],'%d.%m.%y   %H:%M'),24,k)
   text(1030,y+33,str(max(1,round((rows[-1][0]-rows[0][0])/60)))+' min',24,k)
   for a,x in [(1,1220),(4,1380)]:text(x,y+34,metric(max((r[a] for r in rows if r[a]!=None),default=None)),24,k,True)
 else:
  title,rows=sessions[idx];t0=rows[0][0];span=max(1,rows[-1][0]-t0)
  text(74,144,title,44,white,True,1060);text(1175,139,when(t0,'%d.%m.%Y   %H:%M'),26,dim)
  for j in range(4):
   x=74+367*j;v=[r[j+1] for r in rows if r[j+1]!=None]
   rect(x,180,350,112,'#202341' if mode in (0,j+1) else '#12152C')
   text(x+20,221,names[j],25,colors[j] if mode in (0,j+1) else dim,True)
   text(x+20,265,'Ø '+metric(sum(v)/len(v))+'    Max '+metric(max(v)) if v else tr('No readings','Keine Werte'),23)
  rect(74,312,1452,466,'#12152C')
  cols=[mode] if mode else [1,2,3,4]
  vals=[r[j] for j in cols for r in rows if r[j]!=None]
  low=math.floor(min(vals or [30])/10)*10-5;high=math.ceil(max(vals or [80])/10)*10+5
  X=lambda r:177+1270*(r[0]-t0)/span
  Y=lambda v:358+310*(high-v)/(high-low)
  for n in range(6):
   y=358+n*62;line(177,y,1447,y,'#36395A')
   text(100,y+8,str(round(high-n*(high-low)/5))+'°',22,dim)
   text(125+n*254,716,when(t0+n*span/5),22,dim)
  for j in cols:
   color(colors[j-1]);c.set_line_width(3);prev=None
   for r in rows:
    if r[j]==None:prev=None;continue
    (c.line_to if prev!=None and r[0]-prev<12 else c.move_to)(X(r),Y(r[j]));prev=r[0]
   c.stroke()
   if rows[-1][j]!=None:c.arc(X(rows[-1]),Y(rows[-1][j]),5,0,6.284);c.fill()
  text(105,758,tr('All temperatures','Alle Temperaturen') if not mode else names[mode-1],21,accent,True)
  text(1175,758,tr(f'Session {idx+1} of {len(sessions)}',f'Sitzung {idx+1} von {len(sessions)}'),21,dim)
idx=mode=0;detail=False
import tv_backend as backend
import textwrap, re
from osd import Sensors,position,panel,OPTIONS,LIMITS
tab=cursor=scroll=0
message='';modal='';deadline=0;allow=0;last_draw=0
gpu_ready=False
settings=backend.settings()
MENU_SCALE=.91
section=0
groups=(('corner','margin','size','opacity','compact','shift','animate','keyboard'),
        ('show_fps','graph','show_cpu','show_cpuw','show_gpu','show_gpuw','show_hot','show_mem','show_fan'),
        ('enabled','cpu','gpu','hot','mem','seconds','pause','palette','critical'))
reports=[];lines=[];compare=False
reportdir=backend.base/'berichte'
def notice(msg):
 global message,until
 message=msg;until=time.monotonic()+3.5
def localize():
 global tabs,names
 names=['GPU','Hotspot',tr('Video memory','Grafikspeicher'),'CPU']
 tabs=[tr('Sensor history','Sensorverlauf'),tr('Graphics card','Grafikkarte'),tr('Overlay settings','OSD-Einstellungen'),tr('Crash reports','Absturzberichte'),'System']

localize()
import updater
update=updater.Update()
selection=language.choice()
layout=settings["xbox"]
def report_text(body):
 if language.current=='de':return body
 mapping={'Unreal-Ereignis':'Unreal event','Fehlermeldung':'Error','Beenden angefordert':'Exit requested','Laufzeit in Sekunden':'Seconds running','Plattform':'Platform','Grafikschnittstelle':'Graphics API','Grafiktreiber':'Graphics driver','Speichermangel gemeldet':'Out of memory','Diagnose und Aufrufliste':'Diagnostics and call stack','Aufrufliste':'Call stack','Quelle':'Source','Nächstes Steam-Prozessende':'Next Steam process exit','Systemjournal    120 Sekunden davor bis 15 Sekunden danach':'Journal    120 seconds before to 15 seconds after','Für dieses Zeitfenster sind keine Journaleinträge verfügbar.':'No journal records available for this period.','Keine passenden Einträge im verfügbaren Journal.':'No matching journal entries.','Steam-Prozessende (allein kein Absturznachweis)':'Steam exit (does not prove a crash)','Nicht verfügbar':'Unavailable','Speichermangel':'Out of memory','Exit-Code':'Exit code'}
 result=[]
 for line in body.splitlines():
  for k,val in mapping.items():
   if line.startswith(k):
    line=val+line[len(k):].replace('    ja','    yes').replace('    nein','    no').replace('Exit-Code','Exit code')
    break
  result.append(line)
 return '\n'.join(result)

def system_page():
 text(74,157,tr('Couch Sensors · System & updates','Couch Sensors · System & Updates'),46,white,True)
 text(1235,149,'v'+updater.VERSION,31,accent,True)
 row(0,188,tr('Language','Sprache'),{'auto':tr('Automatic','Automatisch'),'de':'Deutsch','en':'English'}[selection],900)
 state=update.state
 label={'checking':tr('Checking…','Prüfe…'),'installing':tr('Installing…','Installiere…'),'done':tr('Installed','Installiert'),'ready':tr('Review','Prüfen'),'confirm':tr('Install','Installieren')}.get(state,tr('Check','Suchen'))
 row(1,272,tr('Controller layout','Controller-Belegung'),'Xbox' if layout else 'PlayStation',900)
 row(2,356,'GitHub  ·  Updates',label,900)
 rect(1012,188,514,240,'#202342')
 text(1044,230,'Xbox' if layout else 'PlayStation',26,accent,True)
 for i,(k,label) in enumerate([('X',tr('Confirm','Bestätigen')),('O',tr('Back','Zurück')),('S',tr('Defaults','Standard')),('T',tr('Alerts','Warnungen'))]):
  x=1044+i%2*232;y=278+i//2*54
  symbol(x,y,k);text(x+47,y+7,label,21,white,True)
 text(1044,399,'LB / RB     ·     LT / RT     ·     LS + RS' if layout else 'L1 / R1     ·     L2 / R2     ·     L3 + R3',22,dim,True)
 rect(74,446,1452,294,'#1D203E')
 text(106,509,tr('Release channel   /   Stable','Veröffentlichungen   /   Stabil'),30,white,True)
 info={'idle':tr('Check GitHub on demand. No automatic downloads.','Die Suche auf GitHub startet nur auf Wunsch.'),
       'checking':tr('Checking GitHub for a newer release…','Suche auf GitHub nach einer neueren Version…'),
       'current':tr('You have the latest stable version.','Die aktuelle stabile Version ist installiert.'),
       'ready':tr('Update available. Select Review to continue.','Update verfügbar. Mit Prüfen fortfahren.'),
       'confirm':tr('Download and install this version?','Diese Version herunterladen und installieren?'),
       'installing':tr('Verifying and installing. Please keep this window open.','Prüfung und Installation laufen. Bitte geöffnet lassen.'),
       'done':tr('Installed. Reboot to load all updated services.','Installiert. Zum Laden aller Dienste den Rechner neu starten.'),
       'offline':tr('Check failed. Verify the connection or try again later.','Suche fehlgeschlagen. Verbindung prüfen oder später erneut versuchen.'),
       'install_error':tr('Update stopped. Check local changes or use the manual installer.','Update gestoppt. Lokale Änderungen prüfen oder manuell aktualisieren.')}
 version=update.release[0]+'   ·   ' if update.release else ''
 text(106,574,version+info[state],26,accent,True,1370)
 text(106,631,'github.com/'+updater.REPO,24,dim)
 text(106,690,tr('Left / right to preview. Confirm to save.','Mit links / rechts auswählen und zum Speichern bestätigen.') if cursor!=2 else tr('Confirm to continue.','Zum Fortfahren bestätigen.'),24,white)
 hint([('X',tr('Confirm','Bestätigen')),('O',tr('Cancel','Abbrechen') if state=='confirm' else tr('Back to Steam','Zurück zu Steam'))])

def refreshgpu():
 global gpu_ready,active,draft,ranges,factory,cardname,reason,meters
 gpu_ready=False;reason='';meters=None
 try:
  active,ranges,factory=backend.hardware()
  meters=Sensors()
  card,cfg=backend.config()
  zero=backend.zero_rpm()
  active=(*active,zero if backend.zero_available(cfg,zero) else None)
  draft=list(active)
  cardname=card.get('name') or 'AMD Radeon'
  gpu_ready=True
 except Exception as e:reason=tr('LACT unavailable. ','LACT nicht verfügbar. ')+str(e)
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
   status=(tr('During exit','Beim Beenden') if exit_[1]=='ja' else tr('In game','Im Betrieb')) if exit_ else tr('Process exit','Prozessende') if compare else tr('Unknown','Unklar')
   err=re.search('(?:Fehlermeldung|Exit-Code) +([^\n]+)',body)
   kind='Exit-Code '+err[1] if compare and err else tr('Memory access','Speicherzugriff') if err and re.search('ACCESS_VIOLATION|Segmentation fault',err[1]) else (err[1] if err else tr('Report','Bericht'))
   reports.append((title,stamp,status,kind,body))
  except (ValueError,OSError):pass
 cursor=min(cursor,max(0,len(reports)-1))
def change(new):
 global tab,cursor,detail,scroll,mode,settings,modal,message,layout
 layout=settings["xbox"]
 tab=new%len(tabs);cursor=scroll=mode=0;detail=False;modal=message=''
 if tab==0:load()
 if tab==1:refreshgpu()
 if tab==2:settings=backend.settings()
 if tab==3:refreshreports()
def top():
 bg=cairo.LinearGradient(0,0,1600,900)
 bg.add_color_stop_rgb(0,.045,.072,.16)
 bg.add_color_stop_rgb(.54,.048,.045,.105)
 bg.add_color_stop_rgb(1,.105,.056,.19)
 c.set_source(bg);c.paint()
 for x,k in [(62,'L1'),(1472,'R1')]:
  if layout:k=k[0]+'B'
  rect(x,29,66,50,'#303458',10);text(x+14,63,k,24,white,True)
 for j,name in enumerate(tabs):
  x=145+j*262
  if j==tab:rect(x,26,252,57,'#37305D',12);line(x+22,84,x+230,84,accent,3)
  text(x+15,63,name,22,accent if j==tab else dim,True,226)
def symbol(x,y,key):
  if layout and key in ('X','O','S','T'):
   letter,tint={'X':('A','#81E780'),'O':('B','#FF8276'),'S':('X','#67B9FF'),'T':('Y','#FFDA65')}[key]
   c.save();color('#101926');c.new_path();c.arc(x+14,y,17,0,math.tau);c.fill_preserve()
   color(tint);c.set_line_width(2.4);c.stroke()
   c.select_font_face('DejaVu Sans',0,1);c.set_font_size(23)
   ext=c.text_extents(letter);c.move_to(x+14-ext.x_advance/2,y+8);c.show_text(letter);c.restore()
  elif key=='X':
   line(x,y-12,x+24,y+12,blue,4);line(x,y+12,x+24,y-12,blue,4)
  elif key=='O':
   color('#FF918A');c.new_path();c.arc(x+14,y,14,0,6.284);c.set_line_width(4);c.stroke()
  elif key=='S':
   color('#F69ADC');c.rectangle(x+1,y-13,26,26);c.set_line_width(4);c.stroke()
  elif key=='T':
   line(x,y+12,x+15,y-14,ps_green,4);line(x+15,y-14,x+30,y+12,ps_green,4);line(x,y+12,x+30,y+12,ps_green,4)
  elif key=='D-Pad':
   c.save();c.translate(x+15,y);c.set_line_join(cairo.LINE_JOIN_ROUND)
   if layout:
    color('#27394E');c.new_path();c.arc(0,0,21,0,math.tau);c.fill_preserve();color(dim);c.set_line_width(2);c.stroke()
   for _ in range(4):
    c.new_path();c.move_to(-6,-18);c.line_to(6,-18);c.line_to(6,-10);c.line_to(0,-4);c.line_to(-6,-10);c.close_path()
    color(white if layout else ps_green);c.fill()
    c.rotate(math.pi/2)
   c.restore()
  else:text(x,y+9,key,24,ps_green,True)
def hint(items):
 line(74,800,1526,800,'#383C62')
 for i,(key,what) in enumerate(items):
  x=78+i*(1450/len(items));y=849
  symbol(x,y,key)
  text(x+55,858,what,24,white,True)
def row(i,y,label,value,width=860):
 on=i==cursor;k='#FFFFFF' if on else white
 rect(74,y,width,63 if tab==2 else 72,accent if on else '#1E213F')
 text(99,y+(41 if tab==2 else 46),label,26,k,True)
 text(74+width-242,y+(41 if tab==2 else 46),('‹   '+value+'   ›') if on else value,26,k,True)
def fan_label(value):
 if value is None:return tr('Unavailable','Nicht verfügbar')
 return tr('On','Ein') if value else tr('Off','Aus')
def gpu_page():
 text(74,157,tr('Graphics card','Grafikkarte'),48,white,True)
 if not gpu_ready:
  text(76,292,reason,26,'#FFAF8A',False,1400)
  hint([('X',tr('Try again','Erneut versuchen')),('O',tr('Back to Steam','Zurück zu Steam'))]);return
 text(74,205,cardname+'   /   LACT',26,dim)
 live=meters.sample()
 for i,(label,unit) in enumerate([('Undervolting',' mV'),(tr('Power limit','Powerlimit'),' W')]):
  row(i,230+i*123,label,str(draft[i])+unit)
  text(98,334+i*123,tr(f'Active    {active[i]}{unit}       Range    {ranges[i][0]} to {ranges[i][1]}{unit}',f'Aktiv    {active[i]}{unit}       Bereich    {ranges[i][0]} bis {ranges[i][1]}{unit}'),24,dim)
 rect(977,251,549,350,'#191C36')
 text(1008,309,tr('LIVE READINGS','AKTUELLE MESSWERTE'),22,accent,True)
 for n,(name,key,unit) in enumerate([('GPU','gpu',' °C'),('Hotspot','hot',' °C'),(tr('Power','Leistung'),'gpuw',' W'),(tr('Fan','Lüfter'),'fan',tr(' RPM',' U/min'))]):
  y=375+61*n;text(1008,y,name,27,dim);val=live.get(key)
  text(1287,y,str(round(val))+unit if val is not None else '–',27,white,True)
 selected=cursor==2
 ink='#FFFFFF' if selected else white
 rect(74,476,860,72,accent if selected else '#1E213F')
 text(99,522,'Zero RPM',26,ink,True)
 if draft[2] is not None:
  text(330,522,tr('Active','Aktiv')+'   '+fan_label(active[2]),22,ink)
  rect(790,491,108,42,'#251C50' if draft[2] else '#414567',21)
  color(white);c.new_path();c.arc(876 if draft[2] else 812,512,16,0,math.tau);c.fill()
 text(674,522,fan_label(draft[2]),25,ink,True)
 text(98,583,tr('On lets the fans stop when the GPU is cool.','Ein erlaubt Lüfterstillstand bei kühler GPU.') if draft[2] is not None else tr('Check fan settings in LACT.','Lüftereinstellungen in LACT prüfen.'),23,dim)
 symbol(80,619,'D-Pad');text(130,628,tr('Left off   /   Right on','Links aus   /   Rechts ein') if selected else tr('Left / right   ·   Steps of 5 mV or 5 W','Links / rechts   ·   5 mV oder 5 W pro Schritt'),23,dim)
 rect(74,650,1452,108,'#1D203E')
 text(100,695,tr('Pending changes','Änderungen vorbereitet') if tuple(draft)!=active else tr('Current settings','Aktive Einstellungen'),26,accent,True)
 text(100,734,tr('Review the settings before starting the timed test.','Prüfe die Werte vor dem befristeten Test.'),24,white)
 hint([('X',tr('Review','Prüfen')),('S',tr('Reset mV / W','Werkswerte mV / W')),('O',tr('Discard','Verwerfen') if tuple(draft)!=active else tr('Back to Steam','Zurück zu Steam'))])
def menu_labels():
 return dict(corner=tr('Screen corner','Bildschirmecke'),margin=tr('Edge distance','Randabstand'),
  size=tr('Overlay size','OSD-Größe'),opacity=tr('Opacity','Deckkraft'),compact=tr('Compact layout','Kompaktmodus'),
  shift=tr('OLED pixel shift','OLED-Pixelverschiebung'),animate=tr('Fan animation','Lüfteranimation'),
  keyboard=tr('Keyboard shortcut','Tastaturbelegung'),show_fps='FPS',graph=tr('FPS graph','FPS-Verlauf'),
  show_cpu=tr('CPU temperature','CPU-Temperatur'),show_gpu=tr('GPU temperature','GPU-Temperatur'),
  show_hot='GPU-Hotspot',show_mem=tr('VRAM temperature','VRAM-Temperatur'),show_cpuw=tr('CPU power','CPU-Leistung'),
  show_gpuw=tr('GPU power','GPU-Leistung'),show_fan=tr('GPU fan speed','GPU-Lüfterdrehzahl'),
  enabled=tr('Automatic alerts','Automatische Warnungen'),cpu=tr('CPU above','CPU über'),gpu=tr('GPU above','GPU über'),
  hot=tr('GPU hotspot above','GPU-Hotspot über'),mem=tr('VRAM above','VRAM über'),
  seconds=tr('Alert duration','Anzeigedauer'),pause=tr('Cooldown per sensor','Warnpause je Sensor'),
  palette=tr('Alert colors','Warnfarben'),critical=tr('Red above limit by','Rot ab Grenzwert plus'))
def menu_value(k):
 v=not backend.flag.exists() if k=='enabled' else settings[k]
 if k=='enabled' or backend.fields[k][2]==1:return tr('On','Ein') if v else tr('Off','Aus')
 if k=='corner':return tr(('Top right','Top left','Bottom right','Bottom left'),('Oben rechts','Oben links','Unten rechts','Unten links'))[v]
 if k=='palette':return ('Orange',tr('Yellow / red','Gelb / Rot'),tr('Red','Rot'))[v]
 if k=='keyboard':
  key=backend.keys[v] or tr('Off','Aus')
  return {'INSERT':'Einfg','HOME':'Pos1','END':'Ende','SCROLLLOCK':'Rollen'}.get(key,key) if language.current=='de' else key
 if k in ('gpu','mem','pause') and not v:return tr('Off','Aus')
 return f'{v:g}'.replace('.',tr('.',','))+({'size':' %','opacity':' %','margin':' px','seconds':' s','pause':' s'}.get(k,' °C'))
def update_menu(key,dx,dy):
 global section,cursor,settings
 if key in ('subprev','subnext'):
  section=(section+(1 if key=='subnext' else -1))%3;cursor=0;return
 items=groups[section]
 cursor=(cursor+dy)%len(items)
 k=items[cursor]
 if key=='square':
  for name in items:
   if name=='enabled':backend.flag.unlink(missing_ok=True)
   else:settings[name]=backend.fields[name][0]
  backend.save(settings);notice(tr('Section defaults restored.','Bereich zurückgesetzt.'));return
 if not dx and key!='open':return
 if k=='enabled':
  if not dx or (dx>0)==backend.flag.exists():backend.toggle()
  return
 _,lo,hi,step=backend.fields[k];v=settings[k]
 if k in ('gpu','mem'):
  if not dx:v=0 if v else (80 if k=='gpu' else 90)
  elif not v:v=(80 if k=='gpu' else 90) if dx>0 else 0
  else:v=min(hi,v+dx) if v+dx>=60 else 0
 elif hi==1:
  v=int(dx>0) if dx else 1-v
  if k.startswith('show_') and not v and sum(settings['show_'+m] for m in backend.metrics)==1 and settings[k]:
   notice(tr('Keep one reading visible.','Mindestens einen Messwert anzeigen.'));return
  if k=='graph' and v:settings['show_fps']=1
  if k=='animate' and v:settings['show_fan']=1
 elif k in ('corner','palette','keyboard'):v=(v+(dx or 1))%(hi+1)
 else:v=max(lo,min(hi,v+dx*step))
 settings[k]=v
 backend.save(settings)
def osd_page():
 names=tr(('Appearance','Readings','Alerts'),('Darstellung','Messwerte','Warnungen'))
 for x,key in [(74,'L2'),(817,'R2')]:
  if layout:key=key[0]+'T'
  rect(x,112,64,47,'#303458',10);text(x+14,144,key,23,white,True)
 for i,name in enumerate(names):
  x=148+i*222;on=i==section
  rect(x,110,214,51,'#37305D' if on else '#191C36',10)
  text(x+24,144,name,23,accent if on else dim,True)
 items=groups[section];titles=menu_labels()
 for i,k in enumerate(items):
  on=i==cursor;y=181+i*62;fg='#FFFFFF' if on else white
  rect(74,y,808,55,accent if on else '#1E213F',10)
  text(98,y+36,titles[k],23,fg,True,473)
  val=menu_value(k)
  text(601,y+36,('‹   '+val+'   ›') if on else val,23,fg if on else accent,True,265)
 key=items[cursor]
 if key in ('gpu','mem'):helptext=tr('Toggle with ','Ein / aus mit ')+('A' if layout else '✕')+tr(' · Adjust with left / right.',' · Links / rechts zum Ändern.')
 elif key=='shift':helptext=tr('Shifts a few pixels every two minutes.','Verschiebt die Anzeige alle zwei Minuten um wenige Pixel.')
 elif key=='margin':helptext=tr('Pixels at 1080p. Scales with display resolution.','Pixel bei 1080p. Der Abstand skaliert mit der Auflösung.')
 elif key=='pause':helptext=tr('Applies to repeat alerts from the same sensor.','Gilt nur für erneute Warnungen desselben Sensors.')
 elif key in ('palette','critical'):helptext=tr('Yellow / red uses the extra degrees for the red stage.','Gelb / Rot nutzt den Zusatzwert für die rote Warnstufe.')
 elif section==1:helptext=tr('Hidden temperatures still appear during their alerts.','Ausgeblendete Temperaturen erscheinen bei einer Warnung.')
 elif key=='keyboard':helptext=tr('The game also receives the selected key.','Das Spiel empfängt die ausgewählte Taste ebenfalls.')
 else:helptext=tr('Left / right to adjust. Saved automatically.','Links / rechts zum Ändern. Wird sofort gespeichert.')
 if section==2 and backend.flag.exists():helptext=tr('Enable automatic alerts with ','Automatische Warnungen einschalten mit ')+('Y' if layout else '△')
 text(76,767,helptext,21,dim,False,810)
 text(932,144,tr('LIVE PREVIEW  /  SAMPLE DATA','LIVE-VORSCHAU  /  BEISPIELWERTE'),21,accent,True)
 OPTIONS.update(settings);LIMITS.update({k:settings[k] for k in LIMITS})
 now=time.monotonic()
 sample=dict(cpu=82,gpu=63,hot=93,mem=74,gpuw=247,cpuw=76,fan=1305,fps=116)
 if section==2:
  for k,delta in [('cpu',2),('gpu',1),('hot',settings['critical']),('mem',2)]:
   if settings[k]:sample[k]=settings[k]+delta
 density=render_scale*MENU_SCALE
 img=panel(sample,[112,114,118,116,117,115,116,118,116,114,116,115,118,119,118,116,117,116,115,116,118,116,119,118,115,116,117,119,118,116],settings['size']*.01*density,now*1.6,([k for k in LIMITS if settings[k]] if section==2 and not backend.flag.exists() else ()))
 img.set_device_scale(density,density)
 rect(920,180,606,430,'#282B4D')
 for j in range(1,6):line(930,180+70*j,1516,180+70*j,'#34385A')
 x,y=position(606,430,img.get_width()/density,img.get_height()/density,.60,now,2)
 c.set_source_surface(img,920+x,180+y);c.paint()
 rect(920,624,606,151,'#1C1F3C')
 text(945,662,tr('MANUAL TOGGLE','MANUELL EIN / AUS'),21,accent,True)
 text(945,706,'LS + RS' if layout else 'L3 + R3',26,white,True)
 text(1102,706,tr('Press both sticks','Beide Sticks drücken'),23,white,True)
 text(945,750,tr('Keyboard','Tastatur')+'   ·   '+menu_value('keyboard'),21,dim)
 text(1190,750,tr('Alerts','Warnungen')+'   ·   '+menu_value('enabled'),21,dim)
 hint([('D-Pad',tr('Adjust','Ändern')),('T',tr('Alerts','Warnungen')),('S',tr('Reset section','Bereich zurücksetzen')),('O',tr('Back to Steam','Zurück zu Steam'))])
def crash_page():
 if detail and reports:
  a,b,_,_,_=reports[cursor]
  text(74,150,a+'    /    '+b,35,white,True)
  text(1275,149,f'{scroll+1} – {min(len(lines),scroll+15)} / {len(lines)}',21,accent,True)
  rect(74,183,1452,589,'#1C1F3C')
  for i,s in enumerate(lines[scroll:scroll+15]):text(101,226+i*37,s,23,accent if s.startswith(('Fehlermeldung','Beenden angefordert','Systemjournal','Exception was','Error','Exit requested','Journal')) else white,False,1396)
  hint([('D-Pad',tr('Scroll or page','Scrollen und blättern')),('O',tr('Overview','Übersicht'))]);return
 text(74,149,tr('Game exits for comparison','Spielenden zum Vergleich') if compare else tr('Unreal crash reports','Unreal-Absturzberichte'),43,white,True)
 text(1230,147,str(len(reports))+tr(' entries',' Einträge'),24,dim)
 for x,s in [(100,tr('GAME','SPIEL')),(430,tr('DATE AND TIME','ZEITPUNKT')),(857,'PHASE'),(1150,tr('MESSAGE','MELDUNG'))]:text(x,211,s,20,dim,True)
 if not reports:text(100,300,tr('No reports available.','Keine Berichte vorhanden.'),27,dim)
 first=min(max(cursor-5,0),max(0,len(reports)-10))
 for i,r in enumerate(reports[first:first+10]):
  y=226+i*56;on=i+first==cursor
  rect(74,y,1452,50,accent if on else '#1A1D37')
  for x,s,w in zip((100,430,857,1150),r[:4],(305,399,273,350)):text(x,y+34,s,23,'#FFFFFF' if on else white,True,w)
 hint([('X',tr('Read','Lesen')),('S',tr('Crashes','Abstürze') if compare else tr('Game exits','Spielenden')),('O',tr('Back to Steam','Zurück zu Steam'))])
def dialog():
 c.set_source_rgba(0,0,0,.78);c.paint()
 rect(219,201,1162,478,'#242547',24)
 test=modal=='test'
 text(267,277,tr('Keep these settings?','Einstellungen behalten?') if test else tr('Test GPU settings?','GPU-Einstellungen testen?'),43,white,True)
 text(267,353,tr(f'Undervolting       {active[0]} mV     to     {draft[0]} mV',f'Undervolting       {active[0]} mV     auf     {draft[0]} mV'),33,accent,True)
 text(267,411,tr(f'Power limit          {active[1]} W      to     {draft[1]} W',f'Powerlimit           {active[1]} W      auf     {draft[1]} W'),33,accent,True)
 if active[2] is not None:
  text(267,464,'Zero RPM              '+fan_label(active[2])+'   →   '+fan_label(draft[2]),31,accent,True)
 if test:
  text(267,532,tr(f'Auto-revert in {max(0,math.ceil(deadline-time.monotonic()))} seconds',f'Automatisch zurück in {max(0,math.ceil(deadline-time.monotonic()))} Sekunden'),30,'#FFBC84',True)
 else:
  text(267,508,tr('Undervolting may crash the game or the computer.','Zu wenig Spannung kann Spiele oder den Rechner zum Absturz bringen.'),25,'#FFBC84')
  text(267,549,tr('LACT reverts unconfirmed changes when the test ends.','LACT setzt unbestätigte Werte nach Ablauf des Tests zurück.'),25,dim)
 symbol(267,604,'X');text(320,613,tr('Keep','Behalten') if test else tr('Start test','Test starten'),27,blue,True)
 symbol(927,604,'O');text(980,613,tr('Cancel','Abbrechen'),27,'#FF918A',True)
def draw():
 c.save()
 c.translate(800*(1-MENU_SCALE),450*(1-MENU_SCALE))
 c.scale(MENU_SCALE,MENU_SCALE)
 top()
 if tab==0:
  history()
  hint([('X',tr('Graph','Verlauf')),('T',tr('Alerts ','Warnungen ')+(tr('off','aus') if backend.flag.exists() else tr('on','ein'))),('O',tr('Back to Steam','Zurück zu Steam'))] if not detail else [('D-Pad',tr('Select sensor and game','Sensor und Spiel wählen')),('O',tr('Overview','Übersicht'))])
 elif tab==1:gpu_page()
 elif tab==2:osd_page()
 elif tab==3:crash_page()
 else:system_page()
 if modal:dialog()
 if message and time.monotonic()<until:
  rect(108,695,1384,85,'#423A75');text(134,749,message,25,white,True,1328)
 c.restore()
def endtest(keep):
 global modal
 modal=''
 try:
  if keep and not backend.matches(draft):
   backend.finish(False);notice(tr('Driver values differ. Requested rollback.','Treiberwerte weichen ab. Rücknahme angefordert.'))
  else:
   backend.finish(keep);notice(tr('Changes confirmed.','Übernahme bestätigt.') if keep else tr('Test finished. Restoring previous settings.','Test beendet. Bisherige Werte werden wiederhergestellt.'))
 except Exception as e:notice(tr('Check LACT. ','LACT prüfen. ')+str(e))
 time.sleep(.25);refreshgpu()
def action(key):
 global idx,detail,mode,cursor,modal,deadline,allow,scroll,compare,lines,settings,draft,message
 global selection,layout
 if tab==4:
  if update.state=='installing':return True
  if update.state=='confirm':
   if key=='back':update.state='ready'
   elif key=='open':update.start()
   return True
  if key in ('up','down'):
   cursor=(cursor+(1 if key=='down' else -1))%3
   layout=settings['xbox'];return True
  if cursor==1 and key in ('left','right'):
   layout=1-layout;return True
  if not cursor and key in ('left','right'):
   selection=language.CHOICES[(language.CHOICES.index(selection)+(1 if key=='right' else -1))%3];return True
  if key=='open':
   if not cursor:
    language.save(selection);localize();notice(tr('Language saved. Reopen desktop windows to refresh.','Sprache gespeichert. Desktop-Fenster bitte erneut öffnen.'))
   elif cursor==1:
    values=backend.settings();values['xbox']=layout;backend.save(values)
    settings=values;notice(tr('Controller layout saved.','Controller-Belegung gespeichert.'))
   elif update.state=='ready':update.state='confirm'
   else:update.start()
   return True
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
  backend.toggle();notice(tr('Automatic alerts ','Automatische Warnungen ')+(tr('off','ausgeschaltet') if backend.flag.exists() else tr('on','eingeschaltet')));return True
 if key=='back':
  if detail:detail=False;mode=scroll=0
  elif tab==1 and gpu_ready and tuple(draft)!=active:draft=list(active);notice(tr('Changes discarded.','Änderungen verworfen.'))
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
  cursor=(cursor+dy)%(3 if active[2] is not None else 2)
  if dx and cursor==2:draft[2]=dx>0
  elif dx:
   lo,hi=ranges[cursor];draft[cursor]=min(hi,max(lo,draft[cursor]+5*dx))
  if key=='square':draft[:2]=factory;notice(tr('Stock voltage and power limit staged.','Werkswerte für Spannung und Powerlimit vorgemerkt.'))
  if key=='open':
   if tuple(draft)!=active:modal='review';message='';allow=time.monotonic()+.35
   else:notice(tr('No changes.','Keine Änderungen vorhanden.'))
 elif tab==2:
  update_menu(key,dx,dy)
 elif tab==3:
  if detail:scroll=max(0,min(max(0,len(lines)-15),scroll+dy+dx*14))
  elif key=='square':compare=not compare;cursor=0;refreshreports()
  elif reports:
   cursor=(cursor+dy)%len(reports)
   if key=='open':
    lines=[]
    for s in report_text(reports[cursor][4]).splitlines():
     if s.strip():lines.extend(textwrap.wrap(s,width=80))
    scroll=0;detail=True
 return True
def expired():
 return modal=='test' and time.monotonic()>=deadline
def canvas(width,height):
 # Keep the 1600 x 900 layout in logical units and rasterize at output density.
 global surface,c,render_scale
 render_scale=min(width/1600,height/900)
 surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,width,height)
 surface.set_device_scale(render_scale,render_scale)
 c=cairo.Context(surface)
canvas(1600,900)
def main():
 load()
 s=C.CDLL('libSDL2-2.0.so.0');P=C.c_void_p;I=C.c_int;S=C.c_char_p
 def bind(name,ret,*args):
  fn=getattr(s,'SDL_'+name);fn.restype=ret;fn.argtypes=args;return fn
 error=bind('GetError',S)
 bind('SetHint',I,S,S)(b'SDL_JOYSTICK_HIDAPI_PS5_RUMBLE',b'0')
 if s.SDL_Init(0x2020):raise RuntimeError(error())
 class Mode(C.Structure):
  _fields_=[('format',C.c_uint),('w',I),('h',I),('rate',I),('data',P)]
 mode=Mode()
 if bind('GetDesktopDisplayMode',I,I,P)(0,C.byref(mode))!=0:raise RuntimeError(error())
 win=bind('CreateWindow',P,S,I,I,I,I,I)(b'Couch Sensors',0x2fff0000,0x2fff0000,mode.w,mode.h,0x3001)
 if not win:raise RuntimeError(error())
 s.SDL_ShowCursor(0)
 ren=bind('CreateRenderer',P,P,I,I)(win,-1,0)
 if not ren:raise RuntimeError(error())
 output=bind('GetRendererOutputSize',I,P,P,P)
 create=bind('CreateTexture',P,P,I,I,I,I)
 destroy=bind('DestroyTexture',None,P)
 logical=bind('RenderSetLogicalSize',I,P,I,I)
 tex=None
 size=None
 update_texture=bind('UpdateTexture',I,P,P,P,I);copy=bind('RenderCopy',I,P,P,P,P);present=bind('RenderPresent',None,P);clear=bind('RenderClear',I,P)
 openpad=bind('GameControllerOpen',P,I);close=bind('GameControllerClose',None,P)
 attached=bind('GameControllerGetAttached',I,P);button=bind('GameControllerGetButton',I,P,I);axis=bind('GameControllerGetAxis',C.c_int16,P,I)
 pads=[];count=0;dirty=True;held={};focused=True
 poll=bind('PollEvent',I,P);event=C.create_string_buffer(80)
 keys={91:'subprev',93:'subnext',115:'square',116:'toggle',13:'open',32:'open',27:'back',8:'back',1073741906:'up',1073741905:'down',1073741904:'left',1073741903:'right',113:'prev',101:'next'}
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
   if axis(p,4)>15000:pressed.add('subprev')
   if axis(p,5)>15000:pressed.add('subnext')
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
    if key=='back' or modal or update.state=='confirm':break
  if expired():
   endtest(False);dirty=True
  if tab==2 and focused and now-last>(.12 if settings['animate'] and settings['show_fan'] else 2) and (settings['shift'] or (settings['animate'] and settings['show_fan'])):
   dirty=True
   last=now
   if message and now>=until:globals()['message']=''
  if (tab in (1,4) or message) and now-last>.5:
   last=now;dirty=True
   if message and now>=until:globals()['message']=''
  if dirty:
   w,h=I(),I()
   if output(ren,C.byref(w),C.byref(h))!=0:raise RuntimeError(error())
   if min(w.value,h.value)<=0:
    time.sleep(.1);continue
   # Letterbox other aspect ratios, with a maximum UHD backing texture.
   unit=max(1,min(240,w.value//16,h.value//9))
   target=(16*unit,9*unit)
   if target!=size:
    if tex:destroy(tex)
    tex=create(ren,0x16362004,0,*target)
    if not tex or logical(ren,*target)!=0:raise RuntimeError(error())
    canvas(*target)
    stride=surface.get_stride()
    pixels=(C.c_char*(stride*target[1])).from_buffer(surface.get_data())
    size=target
   draw();surface.flush()
   if update_texture(tex,None,pixels,stride)!=0:raise RuntimeError(error())
   clear(ren);copy(ren,tex,None,None);present(ren);dirty=False
  time.sleep(.025)
if __name__=='__main__':
 try:main()
 finally:
  if modal=='test':endtest(False)
