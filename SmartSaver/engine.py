import sqlite3,time,os,hashlib,json,re,zlib,datetime,sys,collections,math
from pathlib import Path
HOME=Path(__file__).resolve().parent
defaults=dict(backup=False,compress=True,quality=True,loops=True,cache=True,alerts=True,forecast=True,interval=30)
def setup(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS pace(t INTEGER,kind TEXT,r INTEGER,p REAL,PRIMARY KEY(kind,r,t));
    CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY,t INTEGER,p TEXT,name TEXT,h TEXT,body BLOB,phase TEXT);
    CREATE TABLE IF NOT EXISTS audit(t INTEGER,p TEXT,what TEXT);
    CREATE TABLE IF NOT EXISTS bench(p TEXT,tag TEXT,t INTEGER,n INTEGER,seconds INTEGER,passed TEXT);
    """)
def options(db,p):
    row=db.execute('select v from state where k=?',('opt'+p,)).fetchone()
    return {**defaults,**(json.loads(row[0]) if row else {})}
def log(db,p,what):
    with db:db.execute('insert into audit values(?,?,?)',(int(time.time()),p,what))
def observe(db,a,b,now,days):
    with db:
        for kind,w in zip(('5h','7d'),(a,b)):
            if w:db.execute('replace into pace values(?,?,?,?)',(now//60*60,kind,w[1],w[0]))
        for table in ('pace','audit','versions'):
            db.execute('delete from '+table+' where t<?',(now-days*86400,))
def predict(db,kind,w):
    if not w:return 'Sin lectura vigente'
    now=time.time()
    rows=db.execute('select t,p from pace where kind=? and r=? and t>=? order by t',(kind,w[1],now-(86400*7 if kind=='7d' else 18000))).fetchall()
    if len(rows)<3 or rows[-1][0]-rows[0][0]<(3600 if kind=='7d' else 600):return 'Reuniendo muestras'
    rate=(rows[-1][1]-rows[0][1])*3600/(rows[-1][0]-rows[0][0])
    if rate<=0:return 'Sin aumento observado'
    hours=(100-w[0])/rate
    return f'{rate:.2f} pp/h · '+('alcanzaría hasta el reinicio' if hours*3600>=w[1]-now else 'riesgo en '+f'{hours:.1f} h')
def habits(db):
    days=collections.defaultdict(list)
    for r,t,p in db.execute("select r,t,p from pace where kind='7d' order by t"):
        days[(r,datetime.date.fromtimestamp(t))].append(p)
    values=collections.defaultdict(list)
    for (_,d),seq in days.items():
        if len(seq)>1:values[d.weekday()].append(max(seq)-min(seq))
    return {['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'][i]:round(sum(v)/len(v),2) for i,v in sorted(values.items())}
def snapshot(db,p,root,f,phase):
    if not f:return
    target=(root/f).resolve()
    if not target.is_relative_to(root) or target.is_relative_to(HOME) or not target.is_file():return
    rel=target.relative_to(root)
    if any(x.startswith('.') or x.lower() in ('node_modules','vendor','dist','build','venv') for x in rel.parts):return
    if target.suffix.lower() not in '.py .js .ts .jsx .tsx .md .css .html .java .kt .php .go .rs .vue .dart .cs .cpp .c .sql'.split():return
    if re.search('secret|token|credential|password|private|config',str(rel),re.I):return
    with target.open('rb') as stream:raw=stream.read(1048577)
    if len(raw)>1048576 or b'\0' in raw or re.search(rb'(?i)BEGIN .*PRIVATE KEY|(?:password|api[_-]?key|secret|token)\s*[:=]|sk-[A-Za-z0-9]{16}',raw):return
    h=hashlib.sha256(raw).hexdigest()
    if db.execute('select h from versions where p=? and name=? order by id desc limit 1',(p,str(rel))).fetchone()==(h,):return
    with db:
        db.execute('insert into versions(t,p,name,h,body,phase) values(?,?,?,?,?,?)',(int(time.time()),p,str(rel),h,zlib.compress(raw),phase))
        db.execute('delete from versions where p=? and id not in (select id from versions where p=? order by id desc limit 200)',(p,p))
def recover(db,p,index):
    row=db.execute('select body,h,name from versions where id=? and p=?',(index,p)).fetchone()
    if not row:raise ValueError('Versión inexistente')
    raw=zlib.decompress(row[0])
    if hashlib.sha256(raw).hexdigest()!=row[1]:raise ValueError('Integridad inválida')
    folder=HOME/'recuperados'
    folder.mkdir(exist_ok=True)
    dest=folder/(str(time.time_ns())+'-'+Path(row[2]).name+'.txt')
    with dest.open('xb') as out:out.write(raw)
    log(db,p,'Recuperación verificada')
    return dest
def seal(db,p):
    import getpass,secrets
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    key=getpass.getpass('Clave de archivo (mínimo 12 caracteres): ')
    if len(key)<12:raise ValueError('Clave corta')
    def derive(s):return hashlib.pbkdf2_hmac('sha256',key.encode(),s,600000,32)
    if sys.argv[1]=='encrypt':
        if key!=getpass.getpass('Repetir clave: '):raise ValueError('Claves distintas')
        salt,nonce=secrets.token_bytes(16),secrets.token_bytes(12)
        rows=[[n,h,v.hex()] for n,h,v in db.execute('select name,h,body from versions where p=? order by id',(p,))]
        if not rows:raise ValueError('Sin versiones')
        dest=HOME/f'copia-{time.time_ns()}.aes'
        dest.write_bytes(salt+nonce+AESGCM(derive(salt)).encrypt(nonce,json.dumps(rows).encode(),b'SS3'))
        print(dest)
    else:
        raw=Path(sys.argv[2]).read_bytes()
        rows=json.loads(AESGCM(derive(raw[:16])).decrypt(raw[16:28],raw[28:],b'SS3'))
        dest=HOME/f'extraido-{time.time_ns()}'
        dest.mkdir()
        for i,(name,h,v) in enumerate(rows):
            plain=zlib.decompress(bytes.fromhex(v))
            if hashlib.sha256(plain).hexdigest()!=h:raise ValueError('Integridad inválida')
            (dest/f'{i}.txt').write_bytes(plain)
        (dest/'indice.json').write_text(json.dumps([r[0] for r in rows]))
        print(dest)
def bench(db,p,mode,args):
    total=db.execute('select coalesce(sum(n),0) from usage2 where p=?',(p,)).fetchone()[0]
    k='start'+p
    with db:
        if args==['start']:
            db.execute('replace into state values(?,?)',(k,json.dumps([mode,int(time.time()),total])))
            print('Medición iniciada',mode)
        elif args in (['pass'],['fail']):
            tag,t,n=json.loads(db.execute('select v from state where k=?',(k,)).fetchone()[0])
            if total<=n or tag!=mode:raise ValueError('Faltan muestras nuevas o cambió el modo')
            db.execute('insert into bench values(?,?,?,?,?,?)',(p,tag,t,total-n,int(time.time())-t,args[0]))
            db.execute('delete from state where k=?',(k,))
            print('Tokens observados',total-n)
        else:print('bench start | pass | fail')
