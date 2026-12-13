import os,sys,json,time,shutil,datetime,re,engine,sqlite3
from web import info
def paint(s,c):
    return s if 'NO_COLOR' in os.environ else f'\033[{c}m{s}\033[0m'
def bar(n,width=14):
    if n is None:return paint('·'*width,90)
    x=min(width,max(0,round(width*n/100)))
    return paint('█'*x,91 if n>=90 else 93 if n>=40 else 92)+paint('░'*(width-x),90)
def status(a,b,ctx,level,budget,forecast):
    def cell(name,v):
        return name+' '+(f'{v:g}%' if v!=None else 's/d')+' '+bar(v,9)
    first=cell('5h',a[0] if a else None)+'  '+cell('7d',b[0] if b else None)+'  '+cell('Ctx',ctx)
    second='Saver · '+level+(' · '+str(max(0,round((a[1]-time.time())/60)))+' min' if a else '')+(f' · 24h ≤{budget:.1f} pp' if budget!=None else '')
    if 'riesgo' in forecast:second+=' · '+forecast
    return first+'\n'+second
labels={'quality':'Protección de tareas sensibles','compress':'Comprimir repeticiones de Bash','loops':'Avisos de bucle','cache':'Comprobar contenido por SHA-256','forecast':'Previsión de consumo','alerts':'Alertas de reserva','backup':'Versiones locales sin cifrar'}
def view(d,page=0,width=68,pos=0,note=''):
    w=max(36,min(width-2,80))
    rows=[paint('SMART SAVER   4.0',96)+'    '+paint(d['mode'].upper(),92)+'    '+d['id'],paint('─'*w,90)]
    rows+=['  '.join(paint(str(i+1)+' '+x,92 if page==i else 90) for i,x in enumerate(['Resumen','Historial','Ajustes','Copias','Ayuda'])),'']
    if page==0:
        for title,win in zip(['Sesión 5 h','Semana 7 d'],d['windows']):
            n=win[0] if win else None
            rows.append(f'{title:12} '+bar(n,w-23)+' '+(f'{n:g} %' if win else 's/d'))
            rows.append(paint('  Reinicio '+datetime.datetime.fromtimestamp(win[1]).strftime('%d/%m · %H:%M') if win else '  Esperando datos de Claude Code',90))
        rows+=['',paint('CONSUMO DIARIO · TOKENS',96)]
        days=sorted(d['daily'])[-7:]
        if not days:rows+=['Todavía no hay muestras de este proyecto.']
        for date in days:
            n=d['daily'][date]
            rows+=[date[5:]+'  '+paint('█'*round((w-23)*n/max(1,max(d['daily'][k] for k in days))),96)+f' {n:,}']
        total=sum(d['daily'].values())
        rows+=['',f'Tokens registrados     {total:,}',f'Reducción estimada     {round(sum(r[3] for r in d["history"])/4):,} tokens', 'Presupuesto 24 h       '+(str(d['budget'])+' pp' if d['budget']!=None else 's/d'),d['pred'][1]]
        if d['opt']['alerts'] and any(x and x[0]>=90 for x in d['windows']):rows.append(paint('Revisá la reserva disponible',91))
    elif page==1:
        rows+=['FECHA        MODO         TOKENS   CARACT. REDUCIDOS']+[f'{a}   {b:8} {c:10,}   {e:10,}' for a,b,c,e in d['history'][:10]]
        rows+=['',paint('ENSAYOS · MODO / TOKENS / SEGUNDOS / PRUEBA',96)]+['  '.join(map(str,r)) for r in d['bench'][:4]]
    elif page==2:
        rows+=['M  Cambiar modo · '+d['mode'],'']
        for i,(key,label) in enumerate(labels.items()):
            rows.append(('› ' if pos==i else '  ')+f'{label:<33}'+paint(' ON' if d['opt'][key] else ' OFF',92 if d['opt'][key] else 90))
        rows+=['','J / K  Mover     Espacio  Cambiar','Copias locales · solo en proyectos autorizados']
    elif page==3:
        rows+=['J / K  Mover    E  Extraer copia verificada','']
        if not d['versions']:rows+=['No hay versiones disponibles.']
        start=max(0,pos-7)
        for i,r in enumerate(d['versions'][start:start+9],start):
            rows.append(('› ' if i==pos else '  ')+str(r[0])+' '+r[1][5:16]+' '+r[3]+' '+re.sub(r'[^ -~]','?',r[2])[:max(8,w-32)])
        rows+=['','Destino · smart-saver/recuperados']
    else:rows+=['1  Límites de cuenta y tokens del proyecto','2  Historial y ensayos','3  Configuración del directorio','4  Extraer versiones sin sobrescribir','5  Esta ayuda','Q  Cerrar solo el monitor','','s/d   Lectura ausente o vencida','pp    Puntos porcentuales','Estimación · caracteres reducidos / 4','La cuota real depende de Claude.']
    return '\n'.join(rows+['',paint(note,93),paint('─'*w,90),'1–5  Vistas     Q  Salir     Actualización 2 s'])
def run(db,p):
    if not sys.stdin.isatty():return print(view(info(db,p)))
    if os.name=='nt':
        import msvcrt
        os.system('')
        def read():
            for _ in range(40):
                if msvcrt.kbhit():return msvcrt.getwch().lower()
                time.sleep(.05)
            return ''
    else:
        import tty,termios,select
        old=termios.tcgetattr(0)
        tty.setcbreak(0)
        def read():return os.read(0,1).decode(errors='ignore').lower() if select.select([0],[],[],2)[0] else ''
    page=pos=0
    note=''
    try:
        print('\033[?1049h\033[?25l',end='')
        while True:
            d=info(db,p)
            w,h=shutil.get_terminal_size()
            body=view(d,page,w,pos,note) if w>=58 and h>=29 else 'Ampliá la terminal a 58 x 29 o más. Q para salir.'
            print('\033[H\033[2J'+body,end='',flush=True)
            k=read()
            if k=='q':break
            if w<58 or h<29:continue
            if not k:continue
            note=''
            if k in '12345':page,pos=int(k)-1,0
            elif page in (2,3):
                count=len(labels) if page==2 else len(d['versions'])
                pos=min(pos,max(0,count-1))
                if k in ('j','k'):pos=(pos+(1 if k=='j' else -1))%max(1,count)
                elif page==2 and k in ('m',' '):
                    if k=='m':
                        modes=['auto','eco','turbo','off']
                        key,val=p,modes[(modes.index(d['mode'])+1)%4]
                    else:
                        key,val='opt'+p,d['opt']
                        name=list(labels)[pos]
                        val[name]=not val[name]
                    with db:db.execute('replace into state values(?,?)',(key,json.dumps(val)))
                    engine.log(db,p,'Preferencia desde terminal')
                    note='Guardado'
                elif page==3 and k=='e' and count:
                    try:
                        path=engine.recover(db,p,d['versions'][pos][0])
                        note='Extraído · '+path.name[:w-12]
                    except Exception:note='No se pudo verificar o extraer la versión.'
    except KeyboardInterrupt:pass
    finally:
        if os.name!='nt':termios.tcsetattr(0,termios.TCSADRAIN,old)
        print('\033[?25h\033[?1049l',end='',flush=True)
