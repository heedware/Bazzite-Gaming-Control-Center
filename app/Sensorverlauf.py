import language
from automatik import game_files
from language import tr
import gi,sys,os,csv,subprocess,datetime,math
from pathlib import Path
gi.require_version('Gtk','4.0')
from gi.repository import Gtk,Gdk,GLib,Gio
root=Path(__file__).resolve().parent
history=Path.home()/'.local/share/sensorverlauf/sitzungen'
unit='sensorverlauf-'+str(os.getuid())+'.service'
GLib.set_prgname('Sensorverlauf')
GLib.set_application_name('Sensorverlauf')
app=Gtk.Application(application_id='de.local.Sensorverlauf')
names=['GPU','Hotspot',tr('Video memory','Grafikspeicher'),'CPU',tr('GPU power','GPU-Leistung'),tr('Fan','Lüfter'),tr('GPU load','GPU-Auslastung'),tr('GPU clock','GPU-Takt'),tr('Voltage offset','Spannungsoffset'),tr('Power limit','Powerlimit')]
units=['°C']*4+['W',tr('RPM','U/min'),'%','MHz','mV','W']
colors=['#54e0be','#ffad73','#af98ff','#62bbff']
def label(s,style=''):
 t=Gtk.Label(label=s,xalign=0)
 if style:t.add_css_class(style)
 return t
def box(parent,vertical=False,style=''):
 b=Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL,spacing=12)
 if style:b.add_css_class(style)
 if parent:parent.append(b)
 return b
def button(parent,s,fn):
 b=Gtk.Button(label=s);b.connect('clicked',fn);parent.append(b);return b
def color(c,h):
 c.set_source_rgb(*(int(h[i:i+2],16)/255 for i in [1,3,5]))
def stamp(v):return datetime.datetime.fromtimestamp(v).strftime('%H:%M:%S')
class View:
 def __init__(self):
  self.win=Gtk.ApplicationWindow(application=app,title=tr('Sensor History','Sensorverlauf'),default_width=960,default_height=610)
  self.win.set_hide_on_close(False)
  css=Gtk.CssProvider()
  css.load_from_data(b'window {background:#0d1620;color:#e6eff9;} .main {padding:24px;} .title {font-size:24px;font-weight:bold;} .muted {color:#a1b7ce;} .panel {background:#162433;border-radius:14px;padding:16px;} button {border-radius:8px;padding:9px;} .go {background:#55dfbf;color:#10242e;font-weight:bold;border:none;} .stat {font-size:19px;font-weight:bold;}')
  Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(),css,600)
  base=box(None,True,'main');self.win.set_child(base)
  top=box(base);head=box(top,True);head.set_hexpand(True)
  head.append(label(tr('Sensor History','Sensorverlauf'),'title'));self.status=label('','muted');head.append(self.status)
  button(top,tr('Sessions','Sitzungen'),self.overview)
  button(top,tr('CSV folder','CSV-Ordner'),self.open_folder)
  self.run=button(top,tr('Start recording','Manuell starten'),self.toggle);self.run.add_css_class('go')
  pick=box(base);self.file=Gtk.ComboBoxText();self.file.set_hexpand(True);pick.append(self.file)
  self.mode=Gtk.ComboBoxText()
  for s in [tr('All temperatures','Alle Temperaturen')]+names:self.mode.append_text(s)
  self.mode.set_active(0);pick.append(self.mode)
  self.period=Gtk.ComboBoxText()
  for s in [tr('Full session','Gesamter Lauf'),tr('Last 30 min','Letzte 30 Min.'),tr('Last 10 min','Letzte 10 Min.'),tr('Last 2 min','Letzte 2 Min.')]:self.period.append_text(s)
  self.period.set_active(0);pick.append(self.period)
  self.stats=box(base);self.stats.set_homogeneous(True)
  panel=box(base,True,'panel')
  self.canvas=Gtk.DrawingArea(vexpand=True,content_height=210);panel.append(self.canvas)
  self.canvas.set_draw_func(self.draw);self.hover=None
  motion=Gtk.EventControllerMotion();motion.connect('motion',lambda _,x,y:self.point(x));motion.connect('leave',lambda *_:self.point(None));self.canvas.add_controller(motion)
  self.details=label('','muted');panel.append(self.details)
  self.note=label(tr('Gamescope  ·  A sample every 3 seconds during play  ·  Keeps the last 10 Steam sessions.','Gamescope  ·  Alle 3 Sekunden während eines Steam-Spiels  ·  Die letzten 10 Spielstarts bleiben gespeichert.'),'muted');self.note.set_wrap(True);base.append(self.note)
  self.paths=[];self.rows=[];self.busy=False;self.key=None;self.active=False
  for w in [self.file,self.mode,self.period]:w.connect('changed',lambda *_:self.load())
  self.refresh();GLib.timeout_add_seconds(2,self.refresh)
  self.win.present()
 def caption(self,path):
  try:
   date,appid,title=path.stem.split('_',2)
   return datetime.datetime.strptime(date,'%Y%m%d-%H%M%S-%f').strftime('%d.%m.%y  %H:%M')+'  ·  '+title[:30]
  except ValueError:return path.stem
 def open_folder(self,*_):
  history.mkdir(parents=True,exist_ok=True)
  i=self.file.get_active()
  folder=self.paths[i].parent if i>=0 else history
  Gio.AppInfo.launch_default_for_uri(folder.as_uri(),None)
 def overview(self,*_):
  win=Gtk.Window(title=tr('Recent sessions','Letzte Spielstarts'),transient_for=self.win,modal=True,default_width=840,default_height=530)
  base=box(None,True,'main');win.set_child(base)
  base.append(label(tr('Last 10 game sessions','Letzte 10 Spielstarts'),'title'))
  base.append(label(tr('Average / peak in °C    ·    Select a game to open its graph','Durchschnitt / höchster Messwert in °C    ·    Spiel anklicken für den Verlauf'),'muted'))
  scroll=Gtk.ScrolledWindow(vexpand=True);base.append(scroll);panel=box(None,True);scroll.set_child(panel)
  grid=Gtk.Grid(column_spacing=16,row_spacing=8);panel.append(grid)
  for j,title in enumerate([tr('Start and game','Beginn und Spiel'),'GPU','Hotspot','VRAM','CPU']):grid.attach(label(title,'muted'),j,0,1,1)
  n=0
  for i,path in enumerate(self.paths):
   if path.parent!=history:continue
   n+=1
   b=Gtk.Button(label=self.caption(path));grid.attach(b,0,n,1,1)
   b.connect('clicked',lambda _,k=i:(self.file.set_active(k),self.mode.set_active(0),self.period.set_active(0),win.close()))
   values=[[] for _ in range(4)]
   with path.open() as f:
    for row in csv.reader(f):
     for col,v in zip(values,row[1:5]):
      try:col.append(float(v))
      except ValueError:pass
   for j,v in enumerate(values,1):
    grid.attach(label(f'{sum(v)/len(v):.1f} / {max(v):g}' if v else '—'),j,n,1,1)
  if not n:panel.append(label(tr('No Gamescope sessions recorded yet.','Noch keine Gamescope-Sitzungen gespeichert.')))
  win.present()
 def toggle(self,*_):
  if self.busy:return
  self.busy=True;self.run.set_sensitive(False)
  cmd=['systemctl','stop',unit] if self.active else ['systemd-run','--collect','--unit='+unit,'--uid='+str(os.getuid()),'--property=RuntimeMaxSec=2h','/usr/bin/python3',str(root/'Gamescope-Messung.py')]
  self.note.set_text(tr('Waiting for system approval …','Warte auf Systemfreigabe …'))
  import threading
  def task():
   r=subprocess.run(cmd,capture_output=True,text=True)
   GLib.idle_add(self.done,r.returncode,r.stderr)
  threading.Thread(target=task,daemon=True).start()
 def done(self,err,msg):
  self.busy=False;self.run.set_sensitive(True)
  self.note.set_text((tr('Error · ','Fehler · ')+msg.strip())[:210] if err else tr('One sample per second  ·  Stops after two hours  ·  CSV retained.','Messintervall 1 Sekunde  ·  Automatisches Ende nach 2 Stunden  ·  CSV bleibt gespeichert.'))
  self.refresh()
  if self.active:self.file.set_active(0)
 def refresh(self):
  r=subprocess.run(['systemctl','is-active',unit],capture_output=True,text=True)
  self.active=r.stdout.strip() in ('active','activating','deactivating')
  self.run.set_label(tr('Stop recording','Manuell stoppen') if self.active else tr('Start recording','Manuell starten'))
  self.status.set_text(tr('Recording manually','Manuelle Aufnahme läuft') if self.active else (tr('Service status unknown','Dienststatus unbekannt') if r.stderr else tr('Manual recording idle','Keine manuelle Aufnahme')))
  files=game_files(history)[::-1][:10]+sorted(root.glob('Sensoren-*.csv'),reverse=True)
  if files!=self.paths:
   self.paths=files;self.file.remove_all()
   for path in files:
    try:s=datetime.datetime.strptime(path.stem,'Sensoren-%Y%m%d-%H%M%S').strftime('%d.%m.%Y   ·   %H:%M:%S')
    except ValueError:s=path.stem
    if path.parent==history:s=self.caption(path)
    self.file.append_text(s)
   self.file.set_active(0)
  self.load();return True
 def load(self):
  i=self.file.get_active();self.m=self.mode.get_active();p=self.period.get_active()
  path=self.paths[i] if 0<=i<len(self.paths) else None
  key=(path,path.stat().st_size if path and path.exists() else 0,self.m,p)
  if key==self.key:return
  self.key=key;self.rows=[]
  if path and path.exists():
   with path.open() as f:
    for row in csv.reader(f):
     if len(row)!=11:continue
     try:self.rows.append([datetime.datetime.fromisoformat(row[0]).timestamp()]+[float(v) if v else None for v in row[1:]])
     except ValueError:pass
  if self.rows and p:self.rows=[r for r in self.rows if r[0]>=self.rows[-1][0]-[0,1800,600,120][p]]
  self.cols=[self.m] if self.m else [1,2,3,4]
  while self.stats.get_first_child():self.stats.remove(self.stats.get_first_child())
  vals=[]
  for j in self.cols:
   v=[r[j] for r in self.rows if r[j]!=None];vals+=v
   card=box(self.stats,True,'panel')
   title=label('');title.set_markup(f'<span foreground="{colors[(j-1)%4]}">●  {names[j-1]}</span>');card.append(title)
   card.append(label(f'{v[-1]:g} {units[j-1]}' if v else '—','stat'))
   card.append(label(f'Ø {sum(v)/len(v):.1f}   Max {max(v):g}' if v else tr('No readings','Keine Werte'),'muted'))
  self.low=math.floor(min(vals)/5)*5-5 if vals else 0
  self.high=math.ceil(max(vals)/5)*5+5 if vals else 100
  self.point(self.hover)
 def point(self,x):
  self.hover=x;self.canvas.queue_draw()
 def draw(self,_,c,w,h):
  c.set_font_size(13);color(c,'#acc4da')
  if not self.rows:
   c.move_to(22,h/2);c.show_text(tr('No data yet. Start a Steam game in Gamescope.','Noch keine Daten. Starte ein Steam-Spiel im Gamescope-Modus.'))
   GLib.idle_add(self.details.set_text,tr('Choose a recorded session from the date selector.','Gespeicherte Messungen erscheinen oben in der Datumsauswahl.'));return
  t=self.rows[0][0];dt=max(1,self.rows[-1][0]-t);W=max(1,w-94);H=h-50
  X=lambda r:54+(r[0]-t)/dt*W
  Y=lambda v:14+H*(self.high-v)/(self.high-self.low)
  for n in range(5):
   y=14+H*n/4;color(c,'#324355');c.set_line_width(1);c.move_to(54,y);c.line_to(54+W,y);c.stroke()
   color(c,'#a9bed3');c.move_to(3,y+4);c.show_text(f'{self.high-(self.high-self.low)*n/4:g}')
   c.move_to(26+W*n/4,h-9);c.show_text(stamp(t+dt*n/4))
  for j in self.cols:
   color(c,colors[(j-1)%4]);c.set_line_width(2);prev=None
   for r in self.rows:
    if r[j] is None:prev=None;continue
    (c.line_to if prev and r[0]-prev<4 else c.move_to)(X(r),Y(r[j]));prev=r[0]
   c.stroke()
  r=self.rows[-1] if self.hover is None else min(self.rows,key=lambda a:abs(X(a)-self.hover))
  color(c,'#849bb1');c.set_line_width(1);c.move_to(X(r),14);c.line_to(X(r),H+14);c.stroke()
  for j in self.cols:
   if r[j]!=None:
    color(c,colors[(j-1)%4]);c.arc(X(r),Y(r[j]),4,0,6.284);c.fill()
  GLib.idle_add(self.details.set_text,'   ·   '.join([stamp(r[0])]+[f'{names[j-1]} {r[j]:g} {units[j-1]}' for j in self.cols if r[j]!=None]))
import dbus,dbus.service
from dbus.mainloop.glib import DBusGMainLoop
DBusGMainLoop(set_as_default=True)
sni='org.kde.StatusNotifierItem'
props='org.freedesktop.DBus.Properties'
class Tray(dbus.service.Object):
 def __init__(self):
  self.bus=dbus.SessionBus()
  super().__init__(self.bus,'/StatusNotifierItem')
  self.values={'Category':'SystemServices','Id':'Sensorverlauf','Title':'Sensorverlauf','Status':'Active','IconName':str(root/'Sensorverlauf.svg'),'ItemIsMenu':dbus.Boolean(False),'Menu':dbus.ObjectPath('/NO_DBUSMENU'),'WindowId':dbus.UInt32(0)}
  watcher=self.bus.get_object('org.kde.StatusNotifierWatcher','/StatusNotifierWatcher')
  watcher.RegisterStatusNotifierItem('/StatusNotifierItem',dbus_interface='org.kde.StatusNotifierWatcher')
 @dbus.service.method(props,in_signature='s',out_signature='a{sv}')
 def GetAll(self,i):return self.values if i==sni else {}
 @dbus.service.method(props,in_signature='ss',out_signature='v')
 def Get(self,i,k):return self.values[k]
 @dbus.service.method(sni,in_signature='ii',out_signature='')
 def Activate(self,x,y):
  if app.view.win.is_visible():app.view.win.hide()
  else:app.view.win.present()
 @dbus.service.method(sni,in_signature='ii',out_signature='')
 def ContextMenu(self,x,y):app.view.win.present()
def activate(a):
 if a.get_windows():a.get_windows()[0].present()
 else:
  a.view=View()
  try:
   a.tray=Tray()
   button(a.view.win.get_child().get_first_child(),tr('Hide','Ausblenden'),lambda *_:a.view.win.hide())
  except dbus.DBusException as e:print(e,file=sys.stderr)
app.connect('activate',activate)
app.run()
