import json,sys,os,shutil,sqlite3,datetime,subprocess,time
from pathlib import Path
src=Path(__file__).resolve().parent
base=Path(os.environ.get('CLAUDE_CONFIG_DIR',Path.home()/'.claude')).expanduser().resolve()
dest=base/'smart-saver'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else {}
def check(test=False):
    lines=['Smart Saver 4.0 | '+datetime.datetime.now().isoformat(timespec='seconds')]
    def flag(ok,label):lines.append(('OK   ' if ok else 'VER  ')+label)
    flag(sys.version_info>=(3,10),'Python 3.10+')
    flag(shutil.which('claude'),'Claude Code en PATH')
    flag(shutil.which('bash'),'Bash en PATH')
    try:
        conf=read(base/'settings.json')
        meta=read(dest/'installed.json')
        flag(not conf.get('disableAllHooks'),'Hooks permitidos por ajustes personales')
        flag(not (base/'commands/saver.md').exists(),'Sin comando personal duplicado')
        flag(not any((Path.cwd()/'.claude'/f).exists() for f in ['commands/saver.md','skills/saver/SKILL.md']),'Sin /saver local duplicado en directorio actual')
        if meta:
            flag(meta.get('version')==4,'Versión instalada 4.0')
            flag(meta['line']==conf.get('statusLine'),'Barra registrada')
            for k,v in meta['hooks'].items():
                items=conf.get('hooks',{}).get(k,[])
                flag(v in items,k)
                if len(items)>1:lines.append('INFO Otros hooks en '+k)
            flag((base/'skills/saver/SKILL.md').read_text(encoding='utf8')==meta['skill'],'Skill sin cambios')
            for f in ('metrics.py','saver.py','engine.py','web.py','panel.html'):
                flag((dest/f).exists() and (dest/f).read_bytes()==(src/f).read_bytes(),f)
            cfg=read(dest/'config.json')
            flag(0<cfg['eco']<cfg['intense']<100-cfg['reserve']<=100 and cfg['days']>0,'Umbrales válidos')
            flag(not (dest/'last-error.txt').exists(),'Sin errores registrados desde la instalación o última limpieza')
            if (dest/'local.db').exists():
                with sqlite3.connect((dest/'local.db').as_uri()+'?mode=ro',uri=True) as db:
                    flag(db.execute('pragma quick_check').fetchone()[0]=='ok','Integridad SQLite')
                    row=db.execute("SELECT v FROM state WHERE k='quota'").fetchone()
                    if row:
                        stamp,a,b=json.loads(row[0])
                        flag(time.time()-stamp<900,'Barra recibida en últimos 15 minutos')
                        for w,l in [(a,'5 h'),(b,'7 días')]:flag(w and w[1]>time.time(),'Datos disponibles '+l)
                    else:lines.append('VER  Barra aún sin datos')
                    flag(db.execute("SELECT count(*) FROM events WHERE t>?",(time.time()-900,)).fetchone()[0],'Eventos en últimos 15 minutos')
            else:lines.append('INFO Iniciá Claude Code para generar datos')
        else:
            lines.append('INFO Sin instalación registrada')
            flag('statusLine' not in conf,'Barra libre')
            flag(not (base/'skills/saver').exists(),'Nombre saver disponible')
    except Exception as e:lines.append('VER  Configuración o instalación incompleta '+type(e).__name__)
    if test:
        r=subprocess.run([sys.executable,str(src/'test.py')],capture_output=True)
        r3=subprocess.run([sys.executable,str(src/'test3.py')],capture_output=True)
        r4=subprocess.run([sys.executable,str(src/'test4.py')],capture_output=True)
        flag(r4.returncode==0,'Barra y resumen de terminal')
        flag(r3.returncode==0,'Pruebas de recuperación y calidad')
        flag(r.returncode==0,'Pruebas aisladas con datos simulados')
    print('\n'.join(lines))
    if test:
        target=src/('Diagnostico-'+str(time.time_ns())+'.txt')
        target.write_text('\n'.join(lines),encoding='utf8')
        print('Informe generado',target.name)
def repair():
    meta=read(dest/'installed.json')
    if meta.get('version')!=3:sys.exit('Se requiere instalación 4.0')
    folder=base/('reparacion-'+str(time.time_ns()))
    folder.mkdir(mode=0o700)
    for f in ['saver.py','metrics.py','tui.py','engine.py','web.py','panel.html']:
        target=dest/f
        if target.is_symlink():continue
        if target.exists():
            if target.read_bytes()==(src/f).read_bytes():continue
            shutil.copy2(target,folder/f)
        temp=folder/(f+'.new')
        shutil.copyfile(src/f,temp)
        os.replace(temp,target)
    print('Reparación de componentes terminada. Copias en',folder)
if __name__=='__main__':
    if '--repair' in sys.argv:repair()
    check(True)
