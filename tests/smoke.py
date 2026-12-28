from pathlib import Path
import sys,subprocess,tempfile,os
root=Path(__file__).resolve().parents[1]
for file in root.rglob('*.py'):compile(file.read_text(),str(file),'exec')
with tempfile.TemporaryDirectory() as d:
    home=Path(d);(home/'.test-home').touch()
    def go(cmd,expect=True):
        status=subprocess.run(['sh',str(root/(cmd+'.sh')),'--stage',d,'--chatgpt']).returncode
        assert (status==0)==expect
    go('install');app=home/'.local/share/sensorverlauf'
    assert (app/'spiel').stat().st_mode&0o100
    assert (home/'.local/share/chatgpt-steam/controller.py').exists()
    data=app/'osd.json';data.write_text('{}')
    go('update');assert data.read_text()=='{}'
    go('uninstall');assert data.exists() and not (app/'spiel').exists()
    (app/'spiel').write_text('private')
    go('install',False);assert (app/'spiel').read_text()=='private'
print('Staging OK')
