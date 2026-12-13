import engine,json,time,secrets,sqlite3,io,csv,sys,collections,datetime,webbrowser,os
from http.server import HTTPServer,BaseHTTPRequestHandler
from engine import HOME
def info(db,p):
    def get(k,d):
        row=db.execute('select v from state where k=?',(k,)).fetchone()
        return json.loads(row[0]) if row else d
    stamp,a,b=get('quota',[0,None,None])
    now=time.time()
    if now-stamp>900:a=b=None
    if a and a[1]<=now:a=None
    if b and b[1]<=now:b=None
    opt=engine.options(db,p)
    def rows(sql):return db.execute(sql,(p,)).fetchall()
    history=rows("select date(t,'unixepoch','localtime'),m,sum(n),sum(saved) from usage2 where p=? group by 1,2 order by 1 desc")
    daily=collections.Counter()
    for d,m,n,s in history:daily[d]+=n
    cfg=json.loads((HOME/'config.json').read_text(encoding='utf-8-sig'))
    return dict(mode=get(p,cfg['mode']),id=p[:8],opt=opt,stamp=stamp,windows=[a,b],pred=[engine.predict(db,k,w) if opt['forecast'] else 'Pausado' for k,w in zip(('5h','7d'),(a,b))],
        budget=round(max(0,100-b[0]-cfg['reserve'])/max(1,(b[1]-now)/86400),2) if b else None,
        habits=engine.habits(db),daily=daily,history=history,
        audit=rows("select datetime(t,'unixepoch','localtime'),what from audit where p=? order by rowid desc limit 25"),
        projects=db.execute('select substr(p,1,8),sum(n),sum(saved) from usage2 group by p').fetchall(),
        cost=rows("select model,count(*),sum(tokens),round(sum(cost),4) from samples where project=? group by model"),
        versions=rows("select id,datetime(t,'unixepoch','localtime'),name,phase from versions where p=? order by id desc"),
        events=rows("select datetime(t,'unixepoch','localtime'),tool,path from events where project=? order by rowid desc limit 30"),
        bench=rows("select tag,n,seconds,passed from bench where p=? order by rowid desc limit 30"),
        summary=rows("select tag,count(*),round(avg(n)),round(avg(seconds),1),sum(passed='fail') from bench where p=? group by tag"),
        cache=db.execute("select count(*) from seen where k like 'file%'").fetchone()[0])
def export(data,ext):
    rows=[['Fecha','Modo','Tokens','Caracteres evitados']]+data['history']
    if ext=='csv':
        f=io.StringIO()
        csv.writer(f).writerows(rows)
        return f.getvalue().encode('utf-8-sig')
    import openpyxl
    f=io.BytesIO()
    book=openpyxl.Workbook()
    for i,(name,items) in enumerate([('Historial',rows),('Comparación',[['Modo','Tokens','Segundos','Resultado']]+data['bench']),('Costos',[['Modelo','Sesiones','Tokens','USD equivalente']]+data['cost'])]):
        sheet=book.active if not i else book.create_sheet()
        sheet.title=name
        for row in items:sheet.append(["'"+x if isinstance(x,str) and x.startswith(('=','+','-','@')) else x for x in row])
        for col in 'ABCD':sheet.column_dimensions[col].width=26
    book.save(f)
    return f.getvalue()
def run(db,p,root):
    secret=secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,content,kind='application/json',name=None):
            self.send_response(200)
            self.send_header('Content-Type',kind)
            self.send_header('Cache-Control','no-store')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            if name:self.send_header('Content-Disposition','attachment; filename='+name)
            self.end_headers()
            self.wfile.write(content)
        def do_GET(self):
            if self.headers.get('Host')!=host or not self.path.startswith('/'+secret+'/'):return self.send_error(404)
            op=self.path.split('/')[-1]
            if not op:return self.send((HOME/'panel.html').read_bytes(),'text/html; charset=utf-8')
            data=info(db,p)
            if op=='data':return self.send(json.dumps(data).encode())
            if op in ('csv','xlsx'):
                try:return self.send(export(data,op),'application/octet-stream','Consumo.'+op)
                except ImportError:return self.send_error(501,'Instala openpyxl para exportar Excel')
            self.send_error(404)
        def do_POST(self):
            if self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host or self.path!='/'+secret+'/set':return self.send_error(403)
            try:
                n=int(self.headers['Content-Length'])
                if not 0<n<512:raise ValueError
                k,v=json.loads(self.rfile.read(n))
                if k=='restore':
                    path=engine.recover(db,p,int(v))
                    return self.send(json.dumps(str(path)).encode())
                if k=='mode' and v in ('auto','turbo','eco','off'):key=p
                elif k in engine.defaults and type(v)==bool and k!='interval':
                    key='opt'+p
                    v={**engine.options(db,p),k:v}
                else:raise ValueError
                with db:db.execute('replace into state values(?,?)',(key,json.dumps(v)))
                engine.log(db,p,'Cambio · '+k)
                self.send(b'true')
            except Exception:self.send_error(400)
    server=HTTPServer(('127.0.0.1',int(os.getenv('SAVER_PORT','8787'))),Handler)
    host='127.0.0.1:'+str(server.server_port)
    url='http://'+host+'/'+secret+'/'
    print(url,flush=True)
    if '--quiet' not in sys.argv:webbrowser.open(url)
    server.timeout=1
    tick=time.monotonic()
    try:
        while True:
            server.handle_request()
            if time.monotonic()-tick>=30:
                tick=time.monotonic()
                opt=engine.options(db,p)
                row=db.execute('select v from state where k=?',(p,)).fetchone()
                if opt['backup'] and (not row or json.loads(row[0])!='off'):
                    for (name,) in db.execute("select path from events where project=? and tool in ('Edit','Write') and path not in ('','[privado]') and t>? group by path order by max(t) desc limit 20",(p,time.time()-3600)).fetchall():
                        try:engine.snapshot(db,p,root,name,'seguimiento')
                        except OSError:engine.log(db,p,'Archivo inaccesible al guardar')
    except KeyboardInterrupt:pass
    finally:server.server_close()
