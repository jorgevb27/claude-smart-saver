import sys,json,os,shutil,time,shlex
from pathlib import Path
if sys.version_info<(3,10):sys.exit('Se necesita Python 3.10 o superior')
src=Path(__file__).resolve().parent
base=Path(os.environ.get('CLAUDE_CONFIG_DIR',Path.home()/'.claude')).expanduser().resolve()
dest=base/'smart-saver'
settings=base/'settings.json'
skill=base/'skills'/'saver'
manifest=dest/'installed.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    temp=p.with_name(p.name+'.tmp-'+str(time.time_ns()))
    temp.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    os.replace(temp,p)
def run():
    os.umask(0o077)
    base.mkdir(exist_ok=True,parents=True)
    conf=read(settings) if settings.exists() else {}
    undo='--uninstall' in sys.argv
    if not undo:
        import doctor
        doctor.check()
        if (base/"commands/saver.md").exists():sys.exit("Ya existe el comando saver")
    if undo:
        if not manifest.exists():sys.exit('No hay instalación registrada')
        meta=read(manifest)
        if conf.get('statusLine')==meta['line']:
            if meta['old'] is None:conf.pop('statusLine',None)
            else:conf['statusLine']=meta['old']
        for k,v in meta['hooks'].items():
            items=conf.get('hooks',{}).get(k,[])
            if v in items:items.remove(v)
            if not items and 'hooks' in conf:conf['hooks'].pop(k,None)
        if conf.get('hooks')=={}:conf.pop('hooks')
    else:
        if manifest.exists() or skill.exists():sys.exit('Ya existe saver. Revisá la instalación antes de continuar.')
        if dest.exists() and not (dest/'removed.json').exists():sys.exit('Directorio ocupado')
        if 'statusLine' in conf and '--replace-bar' not in sys.argv:sys.exit('Barra existente. Para sustituirla y guardar la anterior usá --replace-bar')
        exe=Path(sys.executable).as_posix()
        script=(dest/'saver.py').as_posix()
        cmd=shlex.join([exe,script])
        hooks={}
        for event in ['UserPromptSubmit','PreToolUse','PostToolUse','Stop']:
            obj={'hooks':[{'type':'command','command':cmd+' hook','timeout':5}]}
            if event=='PreToolUse':obj['matcher']='Edit|Write'
            if event=='PostToolUse':obj['matcher']='Read|Edit|Write|Bash|Agent'
            hooks[event]=obj
            conf.setdefault('hooks',{}).setdefault(event,[]).append(obj)
        line={'type':'command','command':cmd+' status'}
        meta=dict(version=4,old=conf.get('statusLine'),line=line,hooks=hooks)
        conf['statusLine']=line
        dest.mkdir(exist_ok=True)
        for f in ['saver.py','metrics.py','tui.py','engine.py','web.py','panel.html','config.json']:
            if f!='config.json' or not (dest/f).exists():shutil.copyfile(src/f,dest/f)
        skill.mkdir(parents=True)
        meta['skill']=(src/'SKILL.md').read_text(encoding='utf8').replace('@CMD@',cmd)
        (skill/'SKILL.md').write_text(meta['skill'],encoding='utf8')
        write(manifest,meta)
    if settings.exists():shutil.copy2(settings,base/('settings.backup-'+str(time.time_ns())+'.json'))
    write(settings,conf)
    if undo:
        p=skill/'SKILL.md'
        if p.exists() and p.read_text(encoding='utf8')==meta['skill']:
            p.unlink()
            if not any(skill.iterdir()):skill.rmdir()
        os.replace(manifest,dest/'removed.json')
        print('Desactivado. Datos locales conservados en',dest)
    else:print('Instalado. Reiniciá Claude Code. Comando local:',cmd,'report')
if __name__=='__main__':run()
