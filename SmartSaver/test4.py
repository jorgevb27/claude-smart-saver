import sys,subprocess,os,tempfile,json,time
from pathlib import Path
src=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    env=dict(os.environ,CLAUDE_CONFIG_DIR=str(root/'profile'),PYTHONUTF8='1')
    def run(*args,data={}):
        return subprocess.check_output([sys.executable,*args],input=json.dumps(data),text=True,encoding='utf8',env=env,cwd=root)
    run(src/'install.py')
    f=root/'profile/smart-saver/saver.py'
    now=int(time.time())
    q=dict(session_id='test',rate_limits=dict(five_hour=dict(used_percentage=10,resets_at=now+16680),seven_day=dict(used_percentage=46,resets_at=now+320000)),context_window=dict(used_percentage=30,total_input_tokens=1234))
    s=run(f,'status',data=q)
    assert '10%' in s and '46%' in s and '30%' in s
    assert '1,234' in run(f,'dashboard')
    if '--pty' in sys.argv:
        import pexpect
        child=pexpect.spawn(sys.executable,[str(f),'tui'],env=env,cwd=tmp,encoding='utf8',dimensions=(35,75),timeout=5)
        for key,label in [('','SMART SAVER'),('2','ENSAYOS'),('3','Cambiar modo'),('m','Guardado'),('j','Comprimir'),(' ','Guardado'),('4','Extraer copia'),('5','Esta ayuda'),('1','CONSUMO DIARIO')]:
            if key:child.send(key)
            child.expect_exact(label)
        child.send('q')
        child.expect(pexpect.EOF)
        assert 'ECO' in run(f,'dashboard')
    run(src/'install.py','--uninstall')
    print('OK Smart Saver 4')
