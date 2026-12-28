#!/usr/bin/python3
import language
from automatik import game_files
from language import tr
import ctypes as C, csv, datetime as dt, time, sys, os, math
from pathlib import Path
import cairo
data=Path.home()/'.local/share/sensorverlauf/sitzungen'
mint='#55E5BF';white='#F1F7FC';dim='#A1B8CD';blue='#6CBAFF'
colors=[mint,'#FFAD76','#C8A2FF',blue]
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
   rect(76,286+n*120,1440,100,'#172739')
   text(106,350+n*120,'0'+str(n+1),32,mint,True);text(205,350+n*120,s,32)
  text(76,725,tr('Your first recording will appear here after you play.','Noch keine Aufzeichnung gespeichert. Die Messung läuft beim Spielen automatisch.'),26,dim)
 elif not detail:
  text(74,149,tr('Recent sessions','Letzte Spielstarts'),50,white,True)
  for x,s in [(100,tr('GAME','SPIEL')),(735,'START'),(1030,tr('DURATION','DAUER')),(1220,tr('PEAK GPU','GPU MAX.')),(1380,tr('PEAK CPU','CPU MAX.'))]:text(x,211,s,20,dim,True)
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
   text(x+20,265,'Ø '+metric(sum(v)/len(v))+'    Max '+metric(max(v)) if v else tr('No readings','Keine Werte'),23)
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
  text(105,758,tr('All temperatures','Alle Temperaturen') if not mode else names[mode-1],21,mint,True)
  text(1175,758,tr(f'Session {idx+1} of {len(sessions)}',f'Sitzung {idx+1} von {len(sessions)}'),21,dim)
idx=mode=0;detail=False
import tv_backend as backend
import textwrap, re
from osd import Sensors,panel,OPTIONS,LIMITS
tab=cursor=scroll=0
message='';modal='';deadline=0;allow=0;last_draw=0
gpu_ready=False
settings=backend.settings()
listkeys=['enabled',*backend.fields]
suffix=['',' °C',' °C',' °C',' s',' %',' %']
reports=[];lines=[];compare=False
reportdir=backend.base/'berichte'
def notice(msg):
 global message,until
 message=msg;until=time.monotonic()+3.5
def localize():
 global tabs,names,labels
 names=['GPU','Hotspot',tr('Video memory','Grafikspeicher'),'CPU']
 tabs=[tr('Sensor history','Sensorverlauf'),tr('Graphics card','Grafikkarte'),tr('Overlay settings','OSD-Einstellungen'),tr('Crash reports','Absturzberichte'),'System']
 labels=[tr('Automatic alerts','Automatische Warnungen'),tr('CPU above','CPU über'),tr('GPU hotspot above','GPU-Hotspot über'),tr('VRAM above','VRAM über'),tr('Alert duration','Anzeigedauer'),tr('Overlay size','OSD-Größe'),tr('Opacity','Deckkraft'),tr('Keyboard shortcut','Tastaturbelegung')]
localize()
import updater
update=updater.Update()
selection=language.choice()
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
 text(74,157,tr('System & updates','System & Updates'),46,white,True)
 text(1235,149,'v'+updater.VERSION,31,mint,True)
 row(0,222,tr('Language','Sprache'),{'auto':tr('Automatic','Automatisch'),'de':'Deutsch','en':'English'}[selection],900)
 state=update.state
 label={'checking':tr('Checking…','Prüfe…'),'installing':tr('Installing…','Installiere…'),'done':tr('Installed','Installiert'),'ready':tr('Review','Prüfen'),'confirm':tr('Install','Installieren')}.get(state,tr('Check','Suchen'))
 row(1,317,'GitHub  ·  Updates',label,900)
 rect(1012,222,514,167,'#14283A')
 text(1044,273,tr('ACTIVE LANGUAGE','AKTIVE SPRACHE'),21,dim,True)
 text(1044,340,tr('English','Deutsch'),36,mint,True)
 rect(74,446,1452,294,'#172739')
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
 text(106,574,version+info[state],26,mint,True,1370)
 text(106,631,'github.com/'+updater.REPO,24,dim)
 text(106,690,tr('Select a language with left / right and confirm for all views.','Sprache mit links / rechts wählen und für alle Ansichten bestätigen.'),24,white)
 hint([('X',tr('Confirm','Bestätigen')),('O',tr('Cancel','Abbrechen') if state=='confirm' else tr('Back to Steam','Zurück zu Steam'))])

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
 global tab,cursor,detail,scroll,mode,settings,modal,message
 tab=new%len(tabs);cursor=scroll=mode=0;detail=False;modal=message=''
 if tab==0:load()
 if tab==1:refreshgpu()
 if tab==2:settings=backend.settings()
 if tab==3:refreshreports()
def top():
 color('#0B1421');c.paint()
 for x,k in [(62,'L1'),(1472,'R1')]:
  rect(x,29,66,50,'#26384D',10);text(x+14,63,k,24,white,True)
 for j,name in enumerate(tabs):
  x=145+j*262
  if j==tab:rect(x,26,252,57,'#163C3B',12);line(x+22,84,x+230,84,mint,3)
  text(x+15,63,name,22,mint if j==tab else dim,True,226)
def symbol(x,y,key):
  if key=='X':
   line(x,y-12,x+24,y+12,blue,4);line(x,y+12,x+24,y-12,blue,4)
  elif key=='O':
   color('#FF918A');c.new_path();c.arc(x+14,y,14,0,6.284);c.set_line_width(4);c.stroke()
  elif key=='S':
   color('#F69ADC');c.rectangle(x+1,y-13,26,26);c.set_line_width(4);c.stroke()
  elif key=='T':
   line(x,y+12,x+15,y-14,mint,4);line(x+15,y-14,x+30,y+12,mint,4);line(x,y+12,x+30,y+12,mint,4)
  elif key=='D-Pad':
   line(x+15,y-16,x+15,y+16,mint,10);line(x,y,x+30,y,mint,10)
  else:text(x,y+9,key,24,mint,True)
def hint(items):
 line(74,800,1526,800,'#30445B')
 for i,(key,what) in enumerate(items):
  x=78+i*(1450/len(items));y=849
  symbol(x,y,key)
  text(x+55,858,what,24,white,True)
def row(i,y,label,value,width=860):
 on=i==cursor;k='#0C2133' if on else white
 rect(74,y,width,63 if tab==2 else 72,mint if on else '#18293B')
 text(99,y+(41 if tab==2 else 46),label,26,k,True)
 text(74+width-242,y+(41 if tab==2 else 46),('‹   '+value+'   ›') if on else value,26,k,True)
def gpu_page():
 text(74,157,tr('Graphics card','Grafikkarte'),48,white,True)
 if not gpu_ready:
  text(76,292,reason,26,'#FFAF8A',False,1400)
  hint([('X',tr('Try again','Erneut versuchen')),('O',tr('Back to Steam','Zurück zu Steam'))]);return
 text(74,205,cardname+'   /   LACT',26,dim)
 live=meters.sample()
 for i,(label,unit) in enumerate([('Undervolting',' mV'),(tr('Power limit','Powerlimit'),' W')]):
  row(i,252+i*146,label,str(draft[i])+unit)
  text(98,363+i*146,tr(f'Active    {active[i]}{unit}       Range    {ranges[i][0]} to {ranges[i][1]}{unit}',f'Aktiv    {active[i]}{unit}       Bereich    {ranges[i][0]} bis {ranges[i][1]}{unit}'),24,dim)
 rect(977,251,549,350,'#132233')
 text(1008,309,tr('LIVE READINGS','AKTUELLE MESSWERTE'),22,mint,True)
 for n,(name,key,unit) in enumerate([('GPU','gpu',' °C'),('Hotspot','hot',' °C'),(tr('Power','Leistung'),'gpuw',' W'),(tr('Fan','Lüfter'),'fan',tr(' RPM',' U/min'))]):
  y=375+61*n;text(1008,y,name,27,dim);val=live.get(key)
  text(1287,y,str(round(val))+unit if val is not None else '–',27,white,True)
 symbol(80,584,'D-Pad');text(130,593,tr('Left / right   ·   Steps of 5 mV or 5 W','Links / rechts   ·   5 mV oder 5 W pro Schritt'),24,dim)
 rect(74,650,1452,108,'#172739')
 text(100,695,tr('Pending changes','Änderungen vorbereitet') if tuple(draft)!=active else tr('Current settings','Aktive Einstellungen'),26,mint,True)
 text(100,734,tr('Review the settings before starting the timed test.','Prüfe die Werte vor dem befristeten Test.'),24,white)
 hint([('X',tr('Review','Prüfen')),('S',tr('Stage defaults','Werkswerte wählen')),('O',tr('Discard','Verwerfen') if tuple(draft)!=active else tr('Back to Steam','Zurück zu Steam'))])
def osd_page():
 text(74,155,tr('Overlay settings','OSD-Einstellungen'),46,white,True)
 for i,k in enumerate(listkeys):
  if k=='keyboard':
   v=backend.keys[settings[k]] or tr('Off','Aus')
   v={'INSERT':'Einfg','HOME':'Pos1','END':'Ende','SCROLLLOCK':'Rollen'}.get(v,v) if language.current=='de' else v
  elif k=='mem' and not settings[k]:v=tr('Off','Aus')
  else:v=(tr('Off','Aus') if backend.flag.exists() else tr('On','Ein')) if not i else f'{settings[k]:g}'.replace('.',tr('.',','))+suffix[i]
  row(i,179+i*69,labels[i],v,785)
 text(74,765,tr('Left / right to adjust. Changes are saved immediately.','Links / rechts zum Ändern. Einstellungen werden sofort gespeichert.'),22,dim)
 rect(920,618,598,159,'#142335')
 text(945,655,tr('MANUAL TOGGLE','MANUELL EIN / AUS'),22,mint,True)
 for x,k in [(946,'L3'),(1058,'R3')]:
  rect(x,671,68,45,'#29415B',10);text(x+15,702,k,24,white,True)
 text(1026,703,'+',26,mint,True)
 text(1144,702,tr('Press both sticks','Beide Sticks drücken'),24,white,True)
 text(945,755,tr('Keyboard shortcut also reaches the game.','Tastendruck geht auch ans Spiel.'),21,dim)
 text(923,223,tr('PREVIEW   /   SAMPLE DATA','VORSCHAU   /   BEISPIELWERTE'),21,mint,True)
 OPTIONS.update(settings);LIMITS.update({k:settings[k] for k in LIMITS})
 img=panel(dict(cpu=82,gpu=63,hot=93,mem=74,gpuw=247,cpuw=76,fan=1305,fps=116),[112,114,118,116,117,115,116,118,116,114,116,115,118,119,118,116,117,116,115,116,118,116,119,118,115,116,117,119,118,116],settings['size']*.0096*render_scale)
 img.set_device_scale(render_scale,render_scale)
 rect(920,245,598,357,'#293E56')
 x=1489-img.get_width()/render_scale;c.set_source_surface(img,x,258);c.paint()
 if listkeys[cursor]=='mem':
  hint([('X',tr('VRAM alert on / off','VRAM-Warnung ein / aus')),('D-Pad',tr('Adjust threshold','Grenzwert ändern')),('O',tr('Back to Steam','Zurück zu Steam'))])
  return
 hint([('T',tr('Alerts','Warnungen')),('S',tr('Defaults','Standardwerte')),('O',tr('Back to Steam','Zurück zu Steam'))])
def crash_page():
 if detail and reports:
  a,b,_,_,_=reports[cursor]
  text(74,150,a+'    /    '+b,35,white,True)
  text(1275,149,f'{scroll+1} – {min(len(lines),scroll+15)} / {len(lines)}',21,mint,True)
  rect(74,183,1452,589,'#142335')
  for i,s in enumerate(lines[scroll:scroll+15]):text(101,226+i*37,s,23,mint if s.startswith(('Fehlermeldung','Beenden angefordert','Systemjournal','Exception was','Error','Exit requested','Journal')) else white,False,1396)
  hint([('D-Pad',tr('Scroll or page','Scrollen und blättern')),('O',tr('Overview','Übersicht'))]);return
 text(74,149,tr('Game exits for comparison','Spielenden zum Vergleich') if compare else tr('Unreal crash reports','Unreal-Absturzberichte'),43,white,True)
 text(1230,147,str(len(reports))+tr(' entries',' Einträge'),24,dim)
 for x,s in [(100,tr('GAME','SPIEL')),(430,tr('DATE AND TIME','ZEITPUNKT')),(857,'PHASE'),(1150,tr('MESSAGE','MELDUNG'))]:text(x,211,s,20,dim,True)
 if not reports:text(100,300,tr('No reports available.','Keine Berichte vorhanden.'),27,dim)
 first=min(max(cursor-3,0),max(0,len(reports)-7))
 for i,r in enumerate(reports[first:first+7]):
  y=231+i*78;on=i+first==cursor
  rect(74,y,1452,69,mint if on else '#162639')
  for x,s,w in zip((100,430,857,1150),r[:4],(305,399,273,350)):text(x,y+45,s,25,'#0B2630' if on else white,True,w)
 hint([('X',tr('Read','Lesen')),('S',tr('Crashes','Abstürze') if compare else tr('Game exits','Spielenden')),('O',tr('Back to Steam','Zurück zu Steam'))])
def dialog():
 c.set_source_rgba(0,0,0,.78);c.paint()
 rect(219,201,1162,478,'#1A2C40',24)
 test=modal=='test'
 text(267,277,tr('Keep these settings?','Einstellungen behalten?') if test else tr('Test GPU settings?','GPU-Einstellungen testen?'),43,white,True)
 text(267,353,tr(f'Undervolting       {active[0]} mV     to     {draft[0]} mV',f'Undervolting       {active[0]} mV     auf     {draft[0]} mV'),33,mint,True)
 text(267,411,tr(f'Power limit          {active[1]} W      to     {draft[1]} W',f'Powerlimit           {active[1]} W      auf     {draft[1]} W'),33,mint,True)
 if test:
  text(267,493,tr(f'Auto-revert in {max(0,math.ceil(deadline-time.monotonic()))} seconds',f'Automatisch zurück in {max(0,math.ceil(deadline-time.monotonic()))} Sekunden'),30,'#FFBC84',True)
 else:
  text(267,485,tr('Undervolting may crash the game or the computer.','Zu wenig Spannung kann Spiele oder den Rechner zum Absturz bringen.'),25,'#FFBC84')
  text(267,528,tr('LACT reverts unconfirmed changes when the test ends.','LACT setzt unbestätigte Werte nach Ablauf des Tests zurück.'),25,dim)
 symbol(267,604,'X');text(320,613,tr('Keep','Behalten') if test else tr('Start test','Test starten'),27,blue,True)
 symbol(927,604,'O');text(980,613,tr('Cancel','Abbrechen'),27,'#FF918A',True)
def draw():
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
  rect(108,695,1384,85,'#2E4562');text(134,749,message,25,white,True,1328)
def endtest(keep):
 global modal
 modal=''
 try:
  if keep and backend.hardware()[0]!=tuple(draft):
   backend.finish(False);notice(tr('Driver values differ. Requested rollback.','Treiberwerte weichen ab. Rücknahme angefordert.'))
  else:
   backend.finish(keep);notice(tr('Changes confirmed.','Übernahme bestätigt.') if keep else tr('Test finished. Restoring previous settings.','Test beendet. Bisherige Werte werden wiederhergestellt.'))
 except Exception as e:notice(tr('Check LACT. ','LACT prüfen. ')+str(e))
 time.sleep(.25);refreshgpu()
def action(key):
 global idx,detail,mode,cursor,modal,deadline,allow,scroll,compare,lines,settings,draft,message
 global selection
 if tab==4:
  if update.state=='installing':return True
  if update.state=='confirm':
   if key=='back':update.state='ready'
   elif key=='open':update.start()
   return True
  if key in ('up','down'):
   cursor=1-cursor;return True
  if not cursor and key in ('left','right'):
   selection=language.CHOICES[(language.CHOICES.index(selection)+(1 if key=='right' else -1))%3];return True
  if key=='open':
   if not cursor:
    language.save(selection);localize();notice(tr('Language saved. Reopen desktop windows to refresh.','Sprache gespeichert. Desktop-Fenster bitte erneut öffnen.'))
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
  cursor=(cursor+dy)%2
  if dx:
   lo,hi=ranges[cursor];draft[cursor]=min(hi,max(lo,draft[cursor]+5*dx))
  if key=='square':draft=list(factory);notice(tr('Stock voltage and power limit staged.','Werkswerte für Spannung und Powerlimit vorgemerkt.'))
  if key=='open':
   if tuple(draft)!=active:modal='review';message='';allow=time.monotonic()+.35
   else:notice(tr('No changes.','Keine Änderungen vorhanden.'))
 elif tab==2:
  cursor=(cursor+dy)%len(listkeys)
  if key=='square':
   settings={k:v[0] for k,v in backend.fields.items()};backend.save(settings);backend.flag.unlink(missing_ok=True);notice(tr('Overlay defaults restored.','OSD-Standardwerte wiederhergestellt.'))
  elif cursor==0 and (dx or key=='open'):backend.toggle()
  elif listkeys[cursor]=='mem' and (dx or key=='open'):
   old=settings['mem']
   if key=='open':settings['mem']=0 if old else 90
   elif not old:settings['mem']=90 if dx>0 else 0
   else:settings['mem']=min(110,old+dx) if old+dx>=60 else 0
   backend.save(settings)
  elif dx:
   k=listkeys[cursor];_,lo,hi,step=backend.fields[k];settings[k]=min(hi,max(lo,settings[k]+step*dx));backend.save(settings)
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
 win=bind('CreateWindow',P,S,I,I,I,I,I)(tr('Sensor History','Sensorverlauf').encode(),0x2fff0000,0x2fff0000,mode.w,mode.h,0x3001)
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
    if key=='back' or modal or update.state=='confirm':break
  if expired():
   endtest(False);dirty=True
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
