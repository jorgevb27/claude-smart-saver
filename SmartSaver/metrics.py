import sqlite3,time,datetime,collections,hashlib,json,os
from pathlib import Path

def init(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS usage2(t INTEGER,p TEXT,m TEXT,n INTEGER,saved INTEGER);
    CREATE INDEX IF NOT EXISTS usage2_time ON usage2(t);
    CREATE TABLE IF NOT EXISTS seen(k TEXT PRIMARY KEY,t INTEGER);
    """)

def sample(db,p,s,m,n,days):
    now=int(time.time())
    with db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT tokens FROM samples WHERE project=? AND sid=?",(p,s)).fetchone()
        delta=max(0,n-(row[0] if row else 0))
        if delta:db.execute("INSERT INTO usage2 VALUES(?,?,?,?,0)",(now,p,m,delta))
        db.execute("DELETE FROM usage2 WHERE t<?",(now-days*86400,))
        db.execute("DELETE FROM seen WHERE t<?",(now-86400,))
        db.execute("INSERT OR IGNORE INTO samples VALUES(?,?,?,'',0,NULL)",(now,p,s))
        db.execute("UPDATE samples SET tokens=max(tokens,?) WHERE project=? AND sid=?",(n,p,s))

def repeat(db,p,s,tool,inputs,now):
    if tool not in ('Bash','Read') or not inputs:return
    k=hashlib.sha256((p+s+tool+json.dumps(inputs,sort_keys=True)).encode()).hexdigest()
    with db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT t FROM seen WHERE k=?",(k,)).fetchone()
        db.execute("REPLACE INTO seen VALUES(?,?)",(k,now))
        if not row or now-row[0]>60:return
        count=db.execute("SELECT count(*) FROM seen WHERE k=? AND t>=?",('r'+k,now-60)).fetchone()[0]
        db.execute("REPLACE INTO seen VALUES(?,?)",('r'+k,now))
        if count:
            print(json.dumps(dict(hookSpecificOutput=dict(hookEventName='PostToolUse',additionalContext='Posible bucle. Tres operaciones idénticas en intervalos breves. Verifica el resultado antes de repetir.'))))
            db.execute("DELETE FROM seen WHERE k IN (?,?)",(k,'r'+k))

def cache(db,root,p,s,filename,now):
    f=(root/filename).resolve()
    if not f.is_relative_to(root) or not f.is_file():return
    stat=f.stat()
    if stat.st_size>2000000:return
    digest=hashlib.sha256(f.read_bytes()).hexdigest()
    key='file'+hashlib.sha256((p+s+str(f)+digest).encode()).hexdigest()
    row=db.execute("SELECT t FROM seen WHERE k=?",(key,)).fetchone()
    with db:db.execute("REPLACE INTO seen VALUES(?,?)",(key,now))
    if row and now-row[0]<3600:
        print(json.dumps(dict(hookSpecificOutput=dict(hookEventName='PostToolUse',additionalContext='Lectura repetida sin cambios aparentes. Reutiliza el contexto si cubre las líneas necesarias.'))))
        return True

def chart(db,p):
    day=collections.Counter()
    week=collections.Counter()
    modes=collections.Counter()
    skipped=0
    for t,m,n,b in db.execute("SELECT * FROM (SELECT t,m,n,saved FROM usage2 WHERE p=?) ORDER BY t",(p,)):
        d=datetime.date.fromtimestamp(t)
        day[str(d)]+=n
        week[d.strftime('%G-W%V')]+=n
        modes[m]+=n
        skipped+=b
    print('Caracteres evitados por filter',skipped,'· tokens estimados',round(skipped/4))
    for label,rows in [('Día',day),('Semana ISO',week),('Modo',modes)]:
        print(label,'· tokens registrados')
        peak=max(rows.values(),default=0) or 1
        for k,n in sorted(rows.items()):print(f'{k:12} {n:10} '+'#'*round(24*n/peak))

def dashboard(db,p):
    import html
    from pathlib import Path
    data=db.execute("SELECT t,m,n,saved FROM usage2 WHERE p=? ORDER BY t",(p,)).fetchall()
    groups=[collections.Counter() for _ in range(3)]
    for t,m,n,b in data:
        d=datetime.date.fromtimestamp(t)
        for g,k in zip(groups,[str(d),d.strftime('%G-W%V'),m]):g[k]+=n
    body="""<!doctype html><html lang=es><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Smart Saver · Historial</title><style>body{max-width:790px;margin:auto;background:#102238;color:#ebf4ff;padding:5%;font:16px system-ui}section{background:#18314b;border-radius:18px;padding:20px;margin:16px 0}h2{font-size:19px;color:#74edd0}div{display:grid;grid-template-columns:110px 1fr 90px;gap:8px;align-items:center;margin:10px 0}span{height:11px;background:#4bdbc1;border-radius:6px}b{text-align:right}p{line-height:1.5;color:#bbd4ef}</style>
<small>SMART SAVER / 4.0</small><h1>Consumo del proyecto</h1><p>Tokens de entrada y salida observados. El volumen depende del trabajo realizado. Compará tareas equivalentes.</p>"""
    for g,title in zip(groups,['Por día','Por semana ISO','Por modo configurado']):
        body+='<section><h2>'+title+'</h2>'
        if not g:body+='<p>Sin muestras para este directorio.</p>'
        for k,v in sorted(g.items()):
            body+=f'<div>{html.escape(k)}<span style="width:{100*v/max(1,max(g.values())):.3f}%"></span><b>{v:,}</b></div>'
        body+='</section>'
    total=sum(r[3] for r in data)
    body+=f'<p>Filtro manual · {total} caracteres evitados ≈ {round(total/4)} tokens estimados. No mide la cuota de la cuenta.</p></html>'
    path=Path(__file__).parent/('panel-'+p+'.html')
    path.write_text(body,encoding='utf8')
    print('Abrí el informe local',path)
