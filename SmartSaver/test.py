import tempfile,subprocess,json,sys,time,os
from pathlib import Path
src=Path(__file__).resolve().parent
def call(file,*args,data={},ok=True):
    r=subprocess.run([sys.executable,file,*args],input=json.dumps(data),encoding='utf8',text=True,capture_output=True,env=env,cwd=root)
    assert (r.returncode==0)==ok,(r.stdout,r.stderr)
    return r.stdout
with tempfile.TemporaryDirectory(prefix='demo saver ') as tmp:
    root=Path(tmp)
    env=dict(os.environ,PYTHONUTF8='1',CLAUDE_CONFIG_DIR=tmp)
    i=src/'install.py'
    f=root/'smart-saver'/'saver.py'
    p=root/'settings.json'
    orig={'statusLine':{'type':'command','command':'echo demo'},'hooks':{'Stop':[{'hooks':[]}]}}
    p.write_text(json.dumps(orig))
    call(i,ok=False)
    call(i,'--replace-bar')
    call(i,ok=False)
    now=int(time.time())
    q={'session_id':'test','rate_limits':{'five_hour':dict(used_percentage=10,resets_at=now+16680),'seven_day':dict(used_percentage=46,resets_at=now+4*86400)}}
    line=call(f,'status',data=q)
    assert '11.0 pp' in line and 'eco' in line,line
    hook=dict(session_id='test',hook_event_name='UserPromptSubmit')
    assert call(f,'hook',data=hook) and not call(f,'hook',data=hook)
    for path in ('a.py','.env'):
        call(f,'hook',data=dict(tool_name='Edit',tool_input=dict(file_path=path)))
    call(f,'save','revisar pruebas')
    r=call(f,'resume')
    assert 'a.py' in r and '.env' not in r and 'revisar pruebas' in r
    q['rate_limits']['five_hour']['resets_at']=now-1
    assert '5h s/d' in call(f,'status',data=q)
    assert '7d s/d' in call(f,'status')
    call(f,'off')
    assert not call(f,'status',data=q)
    call(f,'auto')
    assert 'Modelo' in call(f,'report')
    for n,label in [(0,'normal'),(30,'normal'),(31,'eco'),(70,'eco'),(71,'intensivo'),(89,'intensivo'),(90,'reserva'),(100,'reserva')]:
        q['rate_limits']['seven_day'].update(used_percentage=n,resets_at=now+3600)
        q['context_window']=dict(total_input_tokens=500)
        assert label in call(f,'status',data=q)
    for text in ['OK\nOK\n','a line repeated\n'*100+'ERROR\n']:
        out=subprocess.check_output([sys.executable,f,'filter'],text=True,input=text,env=env,cwd=root)
        assert len(out)<=len(text)
        if 'ERROR' in text:assert 'ERROR' in out and len(out)<len(text)
    b=dict(hook_event_name='PostToolUse',tool_name='Bash',tool_input=dict(command='echo ejemplo'))
    assert not call(f,'hook',data=b)
    assert not call(f,'hook',data=b)
    assert 'bucle' in call(f,'hook',data=b)
    file=root/'demo.py'
    file.write_text('x')
    b.update(tool_name='Read',tool_input=dict(file_path=str(file)))
    assert not call(f,'hook',data=b)
    assert 'repetida' in call(f,'hook',data=b)
    file.write_text('nuevo')
    assert not call(f,'hook',data=b)
    call(f,'panel')
    assert list(f.parent.glob('panel-*.html'))
    report=call(f,'report')
    assert '500' in report and 'Semana ISO' in report
    import sqlite3
    con=sqlite3.connect(f.parent/'local.db')
    assert con.execute('select sum(n) from usage2').fetchone()[0]==500
    con.close()
    conf=json.loads(p.read_text())
    conf['language']='spanish'
    p.write_text(json.dumps(conf))
    call(i,'--uninstall')
    assert json.loads(p.read_text())==dict(orig,language='spanish')
    call(i,'--replace-bar')
    call(i,'--uninstall')
    print('OK')
