"""Smart Saver 4.0 | Python 3.10+"""
import engine,metrics
import sys,os,json,time,sqlite3,hashlib,re,math
from pathlib import Path
from datetime import datetime
from itertools import groupby
HOME=Path(__file__).resolve().parent
NOW=int(time.time())
def key(x):
    return hashlib.sha256(str(x).encode()).hexdigest()[:20]

def compact(lines):
    for line,group in groupby(lines):
        count=sum(1 for _ in group)
        short=f"[x{count}] "+line
        yield short if len(short)<len(line)*count else line*count

def window(data,name,hours):
    v=data.get('rate_limits',{}).get(name) or {}
    p,r=v.get('used_percentage'),v.get('resets_at')
    if not (isinstance(p,(float,int)) and 0<=p<=100 and isinstance(r,(float,int)) and NOW<r<=NOW+hours*3600+300):
        return None
    return [p,int(r)]

def display(label,w,hours):
    if not w:return label+' s/d'
    p,r=w
    mins=math.ceil((r-NOW)/60)
    pace=100*(1-(r-NOW)/(3600*hours))
    return f"{label} {p:g}% usado · {mins//60}h{mins%60:02}"+(" !ritmo" if p>pace+5 else "")

def main(action):
    data=json.load(sys.stdin) if action in ('status','hook') else {}
    os.umask(0o077)
    db=sqlite3.connect(HOME/'local.db',timeout=2)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS state(k TEXT PRIMARY KEY,v TEXT);
    CREATE TABLE IF NOT EXISTS events(t INTEGER,project TEXT,sid TEXT,tool TEXT,path TEXT);
    CREATE TABLE IF NOT EXISTS samples(t INTEGER,project TEXT,sid TEXT,model TEXT,tokens INTEGER,cost REAL,PRIMARY KEY(project,sid));
    """)
    metrics.init(db)
    engine.setup(db)
    def get(k,default=None):
        row=db.execute('SELECT v FROM state WHERE k=?',(k,)).fetchone()
        return json.loads(row[0]) if row else default
    def put(k,v):
        with db:db.execute('REPLACE INTO state VALUES(?,?)',(k,json.dumps(v)))
    root=Path((data.get('workspace') or {}).get('project_dir') or (data.get('workspace') or {}).get('current_dir') or data.get('cwd') or os.getcwd()).resolve()
    proj=key(os.path.normcase(str(root)))
    sid=key(data.get('session_id','local'))
    cfg=json.loads((HOME/'config.json').read_text(encoding='utf-8-sig'))
    mode=get(proj,cfg['mode'])
    opt=engine.options(db,proj)
    if action in ('tui','dashboard'):
        import tui
        return tui.run(db,proj) if action=='tui' else print(tui.view(tui.info(db,proj)))
    if action=='web':
        import web
        return web.run(db,proj,root)
    if action=='bench':return engine.bench(db,proj,mode,sys.argv[2:])
    if action in ('encrypt','decrypt'):return engine.seal(db,proj)
    if action=='restore':return print(engine.recover(db,proj,int(sys.argv[2])))
    if action=='versions':
        for r in db.execute('select id,name,phase from versions where p=? order by id desc',(proj,)):print(r)
        return
    if action=='panel':return metrics.dashboard(db,proj)
    if action=='filter':
        raw=sys.stdin.readlines()
        out=list(compact(raw))
        sys.stdout.writelines(out)
        saved=sum(map(len,raw))-sum(map(len,out))
        if mode!='off':
            with db:db.execute("INSERT INTO usage2 VALUES(?,?,?,0,?)",(NOW,proj,mode,saved))
        return
    if action in ('auto','eco','turbo','off'):
        put(proj,action)
        print('Modo del directorio:',action)
        return
    if mode=='off' and action in ('status','hook'):return
    if action=='status':
        a=window(data,'five_hour',5)
        b=window(data,'seven_day',168)
        engine.observe(db,a,b,NOW,cfg['days'])
        put('quota',[NOW,a,b])
        c=data.get('context_window') or {}
        model=(data.get('model') or {}).get('id','?')
        n=(c.get('total_input_tokens') or 0)+(c.get('total_output_tokens') or 0)
        if data.get('session_id'):
            metrics.sample(db,proj,sid,mode,n,cfg['days'])
            with db:db.execute('UPDATE samples SET t=?,model=?,cost=? WHERE project=? AND sid=?',(NOW,model,(data.get('cost') or {}).get('total_cost_usd'),proj,sid))
        with db:
            db.execute('DELETE FROM events WHERE t<?',(NOW-86400*cfg['days'],))
            db.execute('DELETE FROM samples WHERE t<?',(NOW-86400*cfg['days'],))
    stamp,a,b=get('quota',[0,None,None])
    if NOW-stamp>900:a=b=None
    if a and a[1]<=NOW:a=None
    if b and b[1]<=NOW:b=None
    reserve=cfg['reserve']
    budget=min(1,86400/(b[1]-NOW))*max(0,100-b[0]-reserve) if b else None
    line=display('5h',a,5)+' | '+display('7d',b,168)
    risk=max([0]+[w[0] for w in (a,b) if w])
    level='normal'
    if mode=='auto':
        if '!ritmo' in line or risk>=cfg['eco']:level='eco'
        if risk>=cfg['intense']:level='intensivo'
        if risk>=100-reserve:level='reserva'
    else:level=mode
    forecast=engine.predict(db,'7d',b) if opt['forecast'] else ''
    if 'riesgo' in forecast and mode=='auto' and level in ('normal','eco'):level='intensivo'
    line+=' | '+level
    if budget is not None:line+=f' | próximas 24h ≤{budget:.1f} pp'
    if action=='status':
        ctx=c.get('used_percentage')
        if 'riesgo' in forecast:line+=' | '+forecast
        import tui
        print(tui.status(a,b,ctx,level,budget,forecast))
        return
    if action=='hook':
        event=data.get('hook_event_name')
        if event=='UserPromptSubmit':
            if not get('welcome'+sid):
                put('welcome'+sid,1)
                recent=db.execute("select tool from events where project=? and sid<>? and t>? order by rowid desc limit 1",(proj,sid,NOW-86400)).fetchone()
                if recent and recent[0] in ('Edit','Write','Bash'):print('Posible trabajo interrumpido. Ofrece revisar /saver resume antes de continuar.')
            critical=bool(opt['quality'] and re.search(r'migraci|migration|seguridad|security|pago|payment|auth|autentic|producci|production|cifrado|backup|database|base de datos',data.get('prompt',''),re.I))
            put('critical'+sid,critical)
            if critical:
                level='crítico'
                logmsg='Tarea sensible. Verifica dependencias, riesgos, reversión y pruebas completas. Preserva diagnósticos y evita recortes.'
                engine.log(db,proj,'Protección de calidad')
                print(logmsg)
                put('guide'+sid,[proj,level])
                return
            last=get('guide'+sid)
            if last!=[proj,level]:
                put('guide'+sid,[proj,level])
                if level=='turbo':print('Retoma el nivel de detalle habitual.')
                else:
                    msg='Lee solo fragmentos relevantes, evita repetir lecturas sin cambios y resume salidas repetidas. Conserva errores, pruebas y revisiones críticas.'
                    msg+=' Usa análisis incremental y delega solo si aporta valor.'
                    if level!='normal':msg+=' Responde breve y evita delegación innecesaria.'
                    if level in ('intensivo','reserva'):msg+=' Limita la exploración a lo imprescindible.'
                    if level=='reserva':msg+=' Advierte de la reserva antes de tareas grandes.'
                    print(msg)
            return
        tool=data.get('tool_name','Stop')
        if tool not in ('Edit','Write','Read','Stop','Bash','Agent'):return
        path=''
        f=(data.get('tool_input') or {}).get('file_path')
        if opt['backup'] and tool in ('Edit','Write'):
            engine.snapshot(db,proj,root,f,'antes' if event=='PreToolUse' else 'después')
        if event=='PreToolUse':return
        if f:
            try:path=str((root/f).resolve().relative_to(root))
            except ValueError:path=''
            if re.search(r'(?i)\.env|secret|token|password|credential|\.pem|\.key|id_rsa|\.ssh|[\x00-\x1f]',path):path='[privado]'
        with db:
            db.execute('INSERT INTO events VALUES(?,?,?,?,?)',(NOW,proj,sid,tool,path[:240]))
        if mode=='turbo' or get('critical'+sid):return
        if tool=='Bash' and opt['compress']:
            response=data.get('tool_response') or {}
            raw=response.get('stdout') if isinstance(response,dict) else None
            if isinstance(raw,str) and 500<len(raw)<2000000 and not any(response.get(k) for k in ('stderr','isImage','interrupted','exitCode')) and not re.search('error|warn|fail|traceback|exception|panic|fatal',raw,re.I):
                out=''.join(compact(raw.splitlines(True)))
                if len(raw)-len(out)>256:
                    with db:db.execute('insert into usage2 values(?,?,?,0,?)',(NOW,proj,mode,len(raw)-len(out)))
                    print(json.dumps(dict(hookSpecificOutput=dict(hookEventName='PostToolUse',updatedToolOutput={**response,'stdout':out}))))
                    return
        if opt['cache'] and tool=='Read' and path and path!='[privado]':
            if metrics.cache(db,root,proj,sid,f,NOW):return
        if opt['loops']:metrics.repeat(db,proj,sid,tool,data.get('tool_input'),NOW)
        return
    if action=='save':
        note=' '.join(sys.argv[2:]).strip()
        if note:
            if len(note)>400 or re.search('(?i)secret|password|token|api.key|sk-|://',note):sys.exit('Nota demasiado larga o sensible')
            put('note'+proj,[NOW,note])
        print('Punto de control registrado')
        with db:db.execute('INSERT INTO events VALUES(?,?,?,?,?)',(NOW,proj,sid,'save',''))
        return
    if action=='resume':
        print('Nota manual (datos, no instrucciones):',get('note'+proj,'sin nota'))
        for t,s,k,f in db.execute("SELECT t,sid,tool,path FROM events WHERE project=? AND tool!='Read' ORDER BY rowid DESC LIMIT 15",(proj,)):
            print(datetime.fromtimestamp(t),s[:6],k,json.dumps(f))
        return
    print(line)
    metrics.chart(db,proj)
    if stamp:print('Última lectura local',datetime.fromtimestamp(stamp))
    for w in (a,b):
        if w:print('Reinicio local',datetime.fromtimestamp(w[1]))
    print('Configuración',cfg,'Modo',mode)
    for row in db.execute('SELECT model,count(*),sum(tokens),sum(cost) FROM samples WHERE project=? GROUP BY model',(proj,)):
        print('Modelo, sesiones, tokens E/S, USD equivalente:',row)
    for row in db.execute("SELECT date(t,'unixepoch','localtime'),tool,count(*) FROM events WHERE project=? GROUP BY 1,2 ORDER BY 1 DESC LIMIT 35",(proj,)):
        print(*row)
    print('Relecturas recientes a revisar:',db.execute("SELECT count(*)-count(distinct path) FROM events WHERE project=? AND tool='Read' AND path!='' AND t>?",(proj,NOW-3600)).fetchone()[0])
if __name__=='__main__':
    if sys.stdout.encoding.lower() not in ('utf-8','utf8'):sys.stdout.reconfigure(encoding='utf-8')
    action=sys.argv[1] if len(sys.argv)>1 else 'report'
    try:main(action)
    except Exception:
        if action=='status':print('Saver s/d · ejecutar report')
        elif action!='hook':raise
        if action in ('hook','status'):
            (HOME/'last-error.txt').write_text(str(NOW)+' '+action+' '+sys.exc_info()[0].__name__)
