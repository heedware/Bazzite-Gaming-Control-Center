"""Offline release and locale tests. Neither GitHub nor a running GPU is needed."""
import io, hashlib, os, sys, tempfile, subprocess, zipfile, json
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
import language as lang, updater as up

with tempfile.TemporaryDirectory() as d:
    home=Path(d)
    lang.PREF=home/'language'
    for system,expected in [('de_DE.UTF-8','de'),('de-AT','de'),('en_US','en'),('fr_FR','en')]:
        with patch.dict(os.environ,{'LANG':system},clear=True):
            assert lang.detect()==expected
            lang.save('de');assert lang.detect()=='de'
            lang.save('en');assert lang.detect()=='en'
            lang.save('auto');assert lang.detect()==expected
    (home/'.test-home').touch()
    subprocess.run(['sh',str(ROOT/'install.sh'),'--stage',d,'--chatgpt'],check=True)
    tag='v1.2.0'
    name=up.PROJECT+'-'+tag
    url=f'https://github.com/{up.REPO}/releases/download/{tag}/{name}.zip'
    def archive(extra=False):
        data=io.BytesIO()
        with zipfile.ZipFile(data,'w') as z:
            z.writestr(name+'/VERSION',tag[1:])
            for folder in ['app','services','chatgpt']:
                for p in (ROOT/folder).iterdir():
                    if p.is_file():
                        content=p.read_bytes()
                        if p.name=='updater.py':content=content.replace(up.VERSION.encode(),tag[1:].encode())
                        z.writestr(name+'/'+folder+'/'+p.name,content)
            if extra:z.writestr(name+'/app/../escape','x')
        raw=data.getvalue()
        return (tag,url,'sha256:'+hashlib.sha256(raw).hexdigest()),raw
    release,data=archive()
    api=[json.dumps({'id':up.REPO_ID,'full_name':up.REPO}),json.dumps(dict(tag_name=tag,draft=False,prerelease=False,assets=[dict(name=name+'.zip',browser_download_url=url,digest=release[2])]))]
    with patch.object(up,'fetch',side_effect=api):assert up.latest()==release
    for args in [(release,data+b'x'),archive(True)]:
        try:up.apply(*args,home)
        except ValueError:pass
        else:raise AssertionError('Invalid package accepted')
    fn=home/'.local/share/sensorverlauf/osd.py'
    old=fn.read_bytes();fn.write_bytes(old+b' ')
    try:up.apply(release,data,home)
    except ValueError:pass
    else:raise AssertionError('Local change overwritten')
    fn.write_bytes(old)
    up.apply(release,data,home)
    assert json.loads((home/up.MANIFEST).read_text())['version']==tag[1:]
    subprocess.run(['sh',str(ROOT/'uninstall.sh'),'--stage',d],check=True)
print('Locale and release tests OK')
