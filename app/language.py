"""Language preference shared by the TV viewer, OSD and desktop viewer."""
import os
from pathlib import Path

PREF = Path.home()/'.local/share/sensorverlauf/language'
CHOICES = ('auto', 'en', 'de')

def choice():
    try:
        lang = PREF.read_text().strip()
    except OSError:
        return 'auto'
    return lang if lang in CHOICES else 'auto'

def detect():
    selected = os.getenv('COUCH_SENSORS_LANG') or choice()
    if selected in ('de', 'en'):
        return selected
    for name in ('LANGUAGE', 'LC_ALL', 'LC_MESSAGES', 'LANG'):
        raw = os.getenv(name)
        if raw:
            code = raw.split(':')[0].replace('-', '_').split('_')[0].split('.')[0]
            return 'de' if code.lower() == 'de' else 'en'
    return 'en'

def save(selected):
    if selected not in CHOICES:
        raise ValueError(selected)
    PREF.parent.mkdir(parents=True, exist_ok=True)
    tmp = PREF.with_suffix('.tmp')
    tmp.write_text(selected)
    tmp.replace(PREF)
    refresh()

def refresh():
    global current
    current = detect()

def tr(en, de):
    return de if current == 'de' else en

refresh()
