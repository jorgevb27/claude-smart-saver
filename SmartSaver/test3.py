import tempfile,subprocess,os,json,sys,time,sqlite3,urllib.request,io
from pathlib import Path
src=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix='ss3 ') as tmp:
    root=Path(tmp)
    env=dict(os.environ,CLAUDE_CONFIG_DIR=str(root/'profile'),SAVER_PORT='0',PYTHONUTF8='1')
    home=root/'profile/smart-saver'
    f=home/'saver.py'
    def run(*args,data={}):
        return subprocess.check_output([sys.executable,*args],text=True,input=json.dumps(data),env=env,cwd=root,encoding='utf8')
    run(src/'install.py')
    now=int(time.time())
    q=dict(session_id='sim',rate_limits={'five_hour':dict(used_percentage=20,resets_at=now+9000),'seven_day':dict(used_percentage=45,resets_at=now+333000)},context_window=dict(total_input_tokens=100))
    run(f,'status',data=q)
    run(f,'bench','start')
    q['context_window']['total_input_tokens']=180
    run(f,'status',data=q)
    assert '80' in run(f,'bench','pass')
    db=sqlite3.connect(home/'local.db')
    with db:
        db.execute('insert into state values(?,?)',('opt'+db.execute('select p from usage2').fetchone()[0],json.dumps(dict(backup=True))))
        for i in (1,2):db.execute('insert into pace values(?,?,?,?)',(now-i*3600,'7d',now+333000,45-i*5))
    target=root/'demo.py'
    target.write_text('print(1)')
    hook=dict(hook_event_name='PreToolUse',tool_name='Edit',tool_input=dict(file_path=str(target)))
    run(f,'hook',data=hook)
    target.write_text('print(2)')
    hook['hook_event_name']='PostToolUse'
    run(f,'hook',data=hook)
    assert Path(run(f,'restore','1').strip()).read_text()=='print(1)' and target.read_text()=='print(2)'
    target.write_text('password="123"')
    run(f,'hook',data=hook)
    assert db.execute('select count(*) from versions').fetchone()[0]==2
    hook.update(tool_name='Bash',tool_input=dict(command='example'),tool_response=dict(stdout='processing repeated line\n'*200,stderr=''))
    assert 'updatedToolOutput' in run(f,'hook',data=hook)
    run(f,'hook',data=dict(hook_event_name='UserPromptSubmit',prompt='pagos en producción'))
    assert not run(f,'hook',data=hook)
    print('OK recuperación, exclusión, comparación, filtro, protección')
    browser_test='--browser' in sys.argv
    if browser_test or '--integration' in sys.argv:
        if browser_test:from playwright.sync_api import sync_playwright
        import openpyxl,getpass,engine
        engine.HOME=home
        getpass.getpass=lambda *a:'temporal-testing'
        p=db.execute('select p from usage2').fetchone()[0]
        sys.argv=['test','encrypt']
        engine.seal(db,p)
        sys.argv=['test','decrypt',str(next(home.glob('*.aes')))]
        engine.seal(db,p)
        assert next(home.glob('extraido-*/0.txt')).read_text()=='print(1)'
        proc=subprocess.Popen([sys.executable,f,'web','--quiet'],cwd=root,env=env,stdout=subprocess.PIPE,text=True)
        try:
            url=proc.stdout.readline().strip()
            assert 'riesgo en' in json.load(urllib.request.urlopen(url+'data'))['pred'][1]
            if browser_test:
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
                    page=browser.new_page()
                    page.set_default_timeout(3500)
                    page.on('pageerror',lambda err:print(err))
                    page.goto(url)
                    page.get_by_text('20%',exact=True).wait_for()
                    assert 'riesgo en' in page.locator('body').inner_text()
                    for label in ['Resumen','Comparar','Recuperar','Auditoría','Configuración']:
                        page.get_by_role('button',name=label,exact=True).click()
                    with page.expect_response('**/set') as result:page.locator('[data-key=backup]').uncheck()
                    assert result.value.ok
                    page.get_by_role('button',name='Consumo',exact=True).click()
                    assert page.pdf().startswith(b'%PDF')
                    browser.close()
            else:
                source=urllib.request.urlopen(url).read().decode().split('<script>')[1].split('</script>')[0]
                fixture=urllib.request.urlopen(url+'data').read().decode()
                js="const node={},document={getElementById:()=>node,querySelector:()=>node};"+source.split('refresh();setInterval')[0]+";data="+fixture+";for(page=0;page<6;page++){render(data);if(!node.innerHTML.includes('<section>'))throw Error('render')}"
                subprocess.run(['node','-e',js],check=True)
                req=urllib.request.Request(url+'set',data=b'["backup",false]',headers={'Origin':url.rsplit('/',2)[0]})
                assert json.load(urllib.request.urlopen(req))
            assert '180' in urllib.request.urlopen(url+'csv').read().decode()
            assert openpyxl.load_workbook(io.BytesIO(urllib.request.urlopen(url+'xlsx').read())).active['C2'].value==180
            print('OK AES, preferencias, CSV y XLSX', 'Chromium PDF' if browser_test else 'Node y HTTP')
        finally:proc.terminate();proc.wait()
    db.close()
    run(src/'install.py','--uninstall')
