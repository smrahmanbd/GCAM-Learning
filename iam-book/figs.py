"""All drawings, as plain SVG strings. One light, flat style; colour carries meaning."""
import math, html
Y,G,B,R,K,W,S,A='#ffc72c','#006747','#0b4ea2','#c8202f','#18191c','#ffffff','#5c5f66','#a86f00'
TY,TG,TB,TR,TS='#fff0c2','#d8eee0','#d9e7f8','#fbdcdf','#ececea'
INK={Y:K,TY:K,TG:K,TB:K,TR:K,TS:K,W:K}
e=html.escape
def svg(w,h,x,cls='',label=''): return f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">{x}</svg>'
def tx(x,y,s,sz=15,c=K,an='middle',b=400,wd=None):
    L=[]
    for part in str(s).split('|'):
        if wd:
            cur=''
            for t in part.split():
                if len(cur+' '+t)*sz*.53>wd and cur: L.append(cur);cur=t
                else: cur=(cur+' '+t).strip()
            L.append(cur)
        else: L.append(part)
    y0=y-(len(L)-1)*sz*.6
    return ''.join(f'<text x="{x:.0f}" y="{y0+i*sz*1.2+sz*.35:.0f}" font-size="{sz}" fill="{c}" text-anchor="{an}" font-weight="{b}">{e(l)}</text>' for i,l in enumerate(L))
def box(x,y,w,h,s,f=TS,sz=15,b=600,r=8): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}"/>'+tx(x+w/2,y+h/2,s,sz,INK.get(f,W),'middle',b,w-12)
def arr(x1,y1,x2,y2,c=K,w=3,d='',bend=0):
    mx,my=(x1+x2)/2-(y2-y1)*bend,(y1+y2)/2+(x2-x1)*bend; a=math.atan2(y2-my,x2-mx); s=11
    p=lambda t:f'{x2-s*math.cos(a+t):.1f} {y2-s*math.sin(a+t):.1f}'
    ex,ey=x2-6*math.cos(a),y2-6*math.sin(a)
    return f'<path d="M{x1} {y1}Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="{c}" stroke-width="{w}" {"stroke-dasharray=%r"%d if d else ""}/><path d="M{x2} {y2}L{p(.45)}L{p(-.45)}Z" fill="{c}"/>'
def dia(w,h,nodes,edges,label=''):
    x='';P={}
    for k,(cx,cy,bw,bh,s,f) in nodes.items(): P[k]=(cx,cy,bw/2+3,bh/2+3)
    def edge(p,q):
        dx,dy=q[0]-p[0],q[1]-p[1]; t=min(p[2]/abs(dx) if dx else 9,p[3]/abs(dy) if dy else 9); return p[0]+dx*t,p[1]+dy*t
    for ed in edges:
        a,b,s=ed[:3]; o=ed[3] if len(ed)>3 else {}
        x1,y1=edge(P[a],P[b]);x2,y2=edge(P[b],P[a]); bd=o.get('bend',0); x+=arr(round(x1),round(y1),round(x2),round(y2),o.get('c',K),3,o.get('d',''),bd)
        if s: x+=tx((x1+x2)/2-(y2-y1)*(bd*.7)+o.get('dx',0),(y1+y2)/2+(x2-x1)*(bd*.7)+o.get('dy',-12),s,13.5,o.get('tc',S),o.get('an','middle'),600)
    for cx,cy,bw,bh,s,f in nodes.values(): x+=box(cx-bw/2,cy-bh/2,bw,bh,s,f)
    return svg(w,h,x,label=label)
def flow(items,label='',h=96,w=640):
    n=len(items);bw=(w-(n-1)*30)/n
    return svg(w,h,''.join(box(i*(bw+30),8,bw,h-16,s,f,14.5)+(arr(i*(bw+30)-28,h/2,i*(bw+30)-3,h/2) if i else '') for i,(s,f) in enumerate(items)),label=label)
def plot(curves,xl,yl,xr,yr,xt=(),yt=(),marks='',w=640,h=330,label=''):
    X=lambda v:64+(v-xr[0])/(xr[1]-xr[0])*(w-90);Y_=lambda v:h-52-(v-yr[0])/(yr[1]-yr[0])*(h-80)
    x=f'<path d="M64 20V{h-52}H{w-20}" fill="none" stroke="{K}" stroke-width="2"/>'
    for v,s in xt: x+=tx(X(v),h-36,s,13.5,S)
    for v,s in yt: x+=tx(56,Y_(v),s,13.5,S,'end')+f'<path d="M64 {Y_(v):.0f}H{w-26}" stroke="#ddd"/>'
    x+=tx((w+40)/2,h-12,xl,14.5,K,'middle',600)+f'<g transform="translate(14 {h/2-14}) rotate(-90)">{tx(0,0,yl,14.5,K,"middle",600)}</g>'
    for c in curves:
        pts=' '.join(f'{X(a):.1f},{Y_(b):.1f}' for a,b in c['p']); x+=f'<polyline points="{pts}" fill="none" stroke="{c["c"]}" stroke-width="4" {"stroke-dasharray=%r"%c["d"] if c.get("d") else ""}/>'
        if 'l' in c: a,b,an=c['at'];x+=tx(X(a),Y_(b),c['l'],14.5,c.get('tc',c['c']),an,600)
    for m in (marks or []): 
        x+=f'<circle cx="{X(m[0]):.0f}" cy="{Y_(m[1]):.0f}" r="7" fill="{K}"/>'+tx(X(m[0])+m[3],Y_(m[1])+m[4],m[2],14.5,K,m[5],600)
    return svg(w,h,x,label=label)
def steps(rows,xl,yl,ymax,w=640,h=300,label=''):
    tot=sum(r[1] for r in rows);x=f'<path d="M64 16V{h-50}H{w-14}" fill="none" stroke="{K}" stroke-width="2"/>';p=64;sc=(w-90)/tot;v=(h-80)/ymax
    for s,q,c,f in rows: x+=f'<rect x="{p:.0f}" y="{h-51-c*v:.0f}" width="{q*sc-3:.0f}" height="{c*v:.0f}" fill="{f}"/>'+tx(p+q*sc/2,h-51-c*v-24,s,13.5,K,'middle',600);p+=q*sc
    return svg(w,h,x+tx((w+40)/2,h-14,xl,14.5,K,'middle',600)+f'<g transform="translate(16 {h/2-14}) rotate(-90)">{tx(0,0,yl,14.5,K,"middle",600)}</g>',label=label)

# --- small picture library -------------------------------------------------
def at(x,y,s,g): return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'
def c_(x,y,r,f,o=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {o}/>'
def r_(x,y,w,h,f,r=0,o=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {o}/>'
def p_(d,f='none',st='',sw=4): return f'<path d="{d}" fill="{f}" '+(f'stroke="{st}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if st else '')+'/>'
def car(f): return p_('M1 9V6.500Q1 5.500 3 5.200L6 4.800 8.500 1.800Q9.200 1 10.500 1H15Q16.200 1 17 1.900L19.500 4.800Q23 5.200 23 7V9Z',f)+p_('M9 2.600H12V4.800H7.300ZM13 2.600H15.500L17.300 4.800H13Z','#d9e7f8')+c_(6.5,9.5,2.5,K)+c_(17.5,9.5,2.5,K)+c_(6.5,9.5,1,W)+c_(17.5,9.5,1,W)
def camel(f='#c98a3c',extra=''):   # Hisab, about 100 x 90
    return p_('M20 48Q26 20 40 22Q52 24 54 40Q62 42 66 34Q70 16 80 10L96 12Q100 18 94 22L84 22Q78 34 74 50Q70 60 58 60H30Q20 60 20 48Z',f)+''.join(p_(f'M{x} 56V88',st=f,sw=6) for x in (26,34,56,64))+p_('M20 46Q12 52 14 62',st=f,sw=3)+p_('M34 24H50L56 42H28Z',R)+p_('M34 32H53',st=Y,sw=3)+c_(86,15,1.8,K)+extra
def drop(f='#7cc4f5'): return p_('M20 2Q38 26 36 38A16 16 0 0 1 4 38Q2 26 20 2Z',f)
def tree(f='#2f7d3a'): return r_(17,34,6,16,'#7a4e22')+c_(20,22,18,f)
def man(f=B,arms='M20 30L6 44M20 30L34 44'): return c_(20,11,9,'#b97a4b')+p_('M9 58Q8 24 20 23T31 58Z',f)+p_(arms,st=f,sw=6)
def jar(f): return p_('M10 6H30V12Q40 20 38 34T28 54H12Q0 48 2 34T10 12Z',f)
def dial(a,f=R): return c_(30,30,28,W,f'stroke="{K}" stroke-width="4"')+p_(f'M30 30L{30+20*math.cos(a):.0f} {30+20*math.sin(a):.0f}',st=f,sw=5)+c_(30,30,4,K)
def grid(n,m,s,cols): return ''.join(r_(i%n*s,i//n*s,s-2,s-2,cols[i%len(cols)]) for i in range(n*m))
def phone(f): return r_(4,18,44,26,f,8)+p_('M4 14Q26 -4 48 14',st=f,sw=9)+c_(26,31,8,W)
def bike(f): return c_(14,34,12,'none',f'stroke="{f}" stroke-width="4"')+c_(52,34,12,'none',f'stroke="{f}" stroke-width="4"')+p_('M14 34L26 16H44L52 34M26 16L34 34L44 16M14 34H34M22 12H30M44 16L42 8H48',st=f,sw=4)
def cal(s='12'): return r_(0,4,52,48,W,5,f'stroke="{K}" stroke-width="3"')+r_(0,4,52,14,R,5)+tx(26,36,s,20,K,b=800)

# --- memory images: 140 x 110 each ----------------------------------------
sk=lambda f:r_(0,0,140,110,f,10)
def fence(x,y): return ''.join(p_(f'M{x+i*15} {y+34}V{y+4}L{x+6+i*15} {y-3}L{x+12+i*15} {y+4}V{y+34}Z','#fff',K,2) for i in range(6))+p_(f'M{x} {y+16}H{x+88}',st=K,sw=3)
I={
'flags':sk(TY)+r_(16,34,12,76,A)+r_(112,34,12,76,A)+p_('M10 38Q70 -8 130 38',st=A,sw=12)+''.join(p_(f'M{32+i*16} {44+abs(2-i)*-3+8}v26l12 -6v-20z',f) for i,f in enumerate([S,Y,'#3f9a4c',B,R]))+p_('M30 46H112',st=K,sw=2),
'scale':sk(TB)+p_('M70 20V92M46 94H94M24 34H116',st=K,sw=5)+p_('M24 34L10 62H38ZM116 34L102 62H130Z',Y)+at(12,40,.55,jar(R))+at(105,42,.9,car(B))+c_(70,20,7,R),
'lantern':sk('#22335c')+p_('M0 92Q70 78 140 92V110H0Z','#c9a05a')+p_('M112 46L140 30V92L104 88Z','#ffe58a')+at(8,14,.88,camel())+r_(94,34,12,16,Y,3,f'stroke="{K}" stroke-width="2"')+p_('M100 34V25',st=K,sw=2),
'stairs':sk(TS)+''.join(r_(8+i*24,86-i*17,26,24+i*17,[Y,'#f0b429'][i%2])+''.join(p_(f'M{11+i*24+j*4} {80-i*17}v6',st='#7a3b10',sw=3.4) for j in range(5)) for i in range(4))+r_(104,4,32,34,G,4)+tx(120,21,'2100',12,W,b=800),
'juice':sk('#ffe1b8')+r_(0,72,140,38,'#8a5a2b')+''.join(p_(f'M{x} {72-h}h20l-3 {h}h-14z','#fff')+p_(f'M{x+1} {72-h*l}h18l-2.500 {h*l}h-13z',f) for x,h,l,f in [(14,46,.9,R),(44,46,.6,'#f08a24'),(74,46,.35,'#8bbf3f'),(104,46,.15,'#8b4fa8')])+tx(70,92,'everyone sells some',13,W,b=600),
'stones':sk(TG)+at(20,10,.9,jar('#f08a24'))+at(84,10,.9,jar('#8b4fa8'))+p_('M14 84Q36 54 60 84Z',S)+p_('M90 84Q101 66 114 84Z',S)+r_(6,84,128,8,A)+tx(37,76,'big',12,W,b=800)+tx(70,102,'secret stones',13,K,b=600),
'trucks':sk('#f7d9b0')+r_(0,88,140,22,S)+''.join(at(x,y,1.9,car(f)) for x,y,f in [(4,64,'#9c6b3f'),(48,64,'#b98a5a'),(92,64,'#6f8f6a')])+''.join(p_(f'M{x} 58q-6 -10 0 -18t0 -18',st=S,sw=4) for x in (12,56,100))+tx(70,14,'still working',13,K,b=600),
'teeth':sk(TR)+p_('M14 40Q70 124 126 40Z',R)+''.join(r_(22+i*12,40,10,13,W,2) for i in range(8))+''.join(r_(40+i*12,74-abs(2-i)*3,10,11,W,2) for i in range(5))+tx(70,20,'32 teeth',17,K,b=800),
'coin':sk('#cfe3d6')+at(44,20,1.35,man(G,'M20 30L4 24M20 30L36 24'))+c_(70,14,13,Y,f'stroke="{A}" stroke-width="3"')+tx(70,14,'1',16,K,b=800)+tx(110,62,'only|one!',15,K,b=800),
'bell':sk(TB)+''.join(at(4+i*30,42,.95,man(f)) for i,f in enumerate([R,A,B]))+p_('M98 66Q98 30 116 28T134 66Z',Y)+r_(94,66,44,7,A,3)+c_(116,24,5,A)+tx(70,16,'Serve us all!',15,K,b=800),
'fence':sk('#dff0c8')+fence(26,58)+p_('M10 100L130 20',st=B,sw=5)+at(8,8,.5,camel()),
'tag':sk('#dff0c8')+fence(10,56)+p_('M78 30L98 18H132V48H98Z',Y,K,2.5)+c_(94,33,4,W,f'stroke="{K}" stroke-width="2"')+tx(114,33,'$25',14,K,b=800),
'scope':sk('#22335c')+c_(116,20,9,'#ffe58a')+p_('M48 62L104 30',st=Y,sw=15)+p_('M98 34L112 26',st=A,sw=21)+at(4,30,.75,camel())+tx(84,96,'sees it all',14,W,b=600),
'lift':sk(TS)+''.join(r_(34,6+i*20,72,18,f)+tx(70,15+i*20,s,11.5,INK.get(f,W),b=600) for i,(s,f) in enumerate([('useful',Y),('final','#f0b429'),('secondary',B),('primary',G),('resource',K)]))+arr(120,102,120,10,R,5),
'bikes':sk('#fde3b5')+at(4,4,.72,bike(R))+p_('M22 6l10 6l-10 6zM42 6l-10 6l10 6z',R)+at(78,4,.72,bike(B))+at(38,54,.9,bike(G))+tx(26,48,'buy',13,K,b=800)+tx(104,48,'own',13,K,b=800)+tx(118,86,'use',13,K,b=800),
'phones':sk('#22335c')+at(10,8,1,phone(R))+at(80,8,1,phone('#3f9a4c'))+at(10,60,1,phone(Y))+at(80,60,1,phone('#4f8fe0')),
'cup':sk(TB)+p_('M0 84Q35 70 70 84T140 84V110H0Z',B)+p_('M46 20H96L90 82H52Z','#fff',K,3)+p_('M50 48H93L90 80H53Z','#7cc4f5')+''.join(p_(f'M{84} {30+i*12}h9',st=K,sw=2) for i in range(4))+tx(26,40,'How|much?',14,K,b=800),
'halftile':sk(TS)+at(8,24,1.2,cal('Jan'))+at(82,14,1,grid(4,5,13,['#7cc4f5',B,'#b9dcf5']))+tx(105,94,'½ degree',13,K,b=800),
'slide':sk('#fff0c2')+c_(22,22,14,'#f0a020')+p_('M34 30Q44 40 44 56',st='#f08a24',sw=5)+r_(26,56,44,28,'#e8b04a',8)+''.join(c_(34+i*9,66+(i%2)*8,2.5,A) for i in range(4))+p_('M70 70Q96 70 100 88T136 100',st=B,sw=12)+at(100,54,.5,drop(B)),
'pour':sk(TB)+at(44,4,.85,jar(B))+''.join(at(22+i*22,58,.35,drop('#3a86d6')) for i in range(5))+at(16,80,1,grid(8,2,13.5,['#7cc4f5','#b9dcf5'])),
'taps':sk(TS)+''.join(at(8+(i%3)*44,8+(i//3)*50,1,p_('M4 14H24V26',st=f,sw=8)+p_('M14 14V4M6 4H22',st=K,sw=4)+at(17,30,.32,drop('#3a86d6'))) for i,f in enumerate([B,Y,'#3f9a4c','#c98a3c',S,R])),
'proxy':sk('#dff0c8')+at(8,26,1,man(B))+at(44,36,.55,camel())+p_('M104 40v38M116 34v44M128 40v38',st='#3f9a4c',sw=5)+at(16,82,.4,drop('#3a86d6'))+at(62,86,.4,drop('#3a86d6'))+at(108,82,.45,drop('#3a86d6')),
'paint':sk('#dff0c8')+at(66,34,1,grid(5,5,14,['#3f9a4c',Y,'#a7d06a','#3f9a4c','#e0c070',Y]))+p_('M20 90L58 46',st='#7a4e22',sw=8)+p_('M52 38Q72 26 70 44L62 54Z',Y),
'full':sk('#fff0c2')+''.join(r_(8+i*22,34,20,30,Y if i<3 else '#a7d06a') for i in range(6))+''.join(p_(f'M{12+i%3*22+i//3*7} 58V40',st='#7a4e22',sw=3) for i in range(6))+p_('M80 78H112',st=R,sw=5)+arr(76,78,122,78,R,5)+tx(38,20,'1. fill up',14,K,b=800)+tx(92,98,'2. then spread',12,K,b=800),
'rules':sk('#dff0c8')+at(4,34,1,tree())+at(96,34,1,tree())+at(50,22,1,p_('M20 60V30',st=S,sw=5)+p_('M8 6H32L40 18L32 30H8L0 18Z',R)+tx(20,18,'STOP',11,W,b=800))+tx(70,100,'grass first, forest last',12,K,b=600),
'fast':sk(TR)+c_(62,58,36,B)+p_('M40 48Q56 30 74 42T84 64 52 70 40 48Z','#3f9a4c')+p_('M106 20L92 52H104L96 86L126 44H112L120 20Z',Y,K,2),
'domino':sk(TS)+''.join(at(8+i*32,18+i*3,1,f'<g transform="rotate({24-i*7} 12 60)">'+r_(4,10,18,54,f,4)+'</g>') for i,f in enumerate([S,A,'#e8762c',R]))+tx(70,101,'smoke air heat °C',12.5,K,b=600),
'boxes':sk(TB)+r_(52,6,38,26,'#b9dcf5',4)+tx(71,19,'air',13,K,b=800)+''.join(r_(8+i*18,50,16,34,'#3f9a4c',3) for i in range(3))+''.join(r_(70+i*16,50,14,34,B,3) for i in range(4))+arr(58,34,38,48,K,3)+arr(84,48,80,34,K,3)+tx(34,98,'3 land',13,K,b=600)+tx(102,98,'4 ocean',13,K,b=600),
'weave':sk('#fbe6d0')+''.join(at(6+i*44,8,.95,man(f,'M20 30L8 52M20 30L32 52')) for i,f in enumerate([R,B,G]))+p_('M10 74Q70 60 130 74',st=R,sw=4)+p_('M10 82Q70 68 130 82',st=B,sw=4)+p_('M10 90Q70 76 130 90',st=G,sw=4),
'cross':sk(TS)+p_('M10 16H86V92H10Z','#f7c6c9')+p_('M52 30Q90 10 126 44T100 100 48 80Z',B)+p_('M55 30Q72 21 86 21V92H72Q50 88 48 80Z','#5a3f8a')+tx(26,28,'land',13,K,b=700)+tx(108,62,'basin',13,W,b=700),
'ledger':sk('#fbe6d0')+p_('M12 22Q40 12 70 24V98Q40 86 12 96ZM128 22Q100 12 70 24V98Q100 86 128 96Z',W,K,3)+''.join(tx(x,y,s,13,c,b=700) for x,y,s,c in [(40,40,'area',G),(40,66,'harvest',A),(100,40,'rent',B),(100,66,'carbon',R)]),
'cook':sk('#fff0c2')+at(6,36,.9,grid(3,3,12,[S,'#aaa','#ccc']))+p_('M56 54H98V78Q98 88 88 88H66Q56 88 56 78Z',K)+p_('M50 58H104',st=K,sw=5)+p_('M66 44q-5 -8 0 -15M80 44q-5 -8 0 -15',st=S,sw=3)+r_(108,40,28,38,W,3,f'stroke="{K}" stroke-width="2"')+tx(122,58,'XML',11,B,b=800)+tx(24,96,'raw',13,K,b=600),
'line':sk(TS)+''.join(at(6+i*34,20,.8,man(f)) for i,f in enumerate([R,Y,G,B]))+r_(0,68,140,10,K)+''.join(r_(14+i*34,56,14,12,'#e8b04a',2) for i in range(4))+tx(70,94,'small cooks, one job each',11.5,K,b=600),
'nosalt':sk(TR)+p_('M30 60H110Q106 92 70 92T30 60Z',W,K,3)+p_('M36 60Q70 34 104 60Z','#e8762c')+p_('M66 6h16l3 24h-22z',S)+c_(70,56,42,'none',f'stroke="{R}" stroke-width="7"')+p_('M41 27L99 85',st=R,sw=7),
'shop':sk('#d9e0f0')+r_(28,44,84,58,A)+p_('M20 44L34 20H106L120 44Z',R)+p_('M41 44L48 20H62L60 44ZM80 44L78 20H92L99 44Z',W)+at(54,52,.8,man(B))+tx(70,12,'the whole economy',12,K,b=600),
'seesaw':sk(TY)+p_('M70 60L56 96H84Z',S)+p_('M16 88L124 32',st=K,sw=6)+c_(112,20,15,R)+tx(112,20,'price',10.5,W,b=800)+c_(26,68,15,B)+tx(26,68,'need',10.5,W,b=800),
'shake':sk(TG)+at(14,12,1.3,man(R,'M20 30L42 38'))+at(74,12,1.3,man(B,'M20 30L-2 38'))+c_(70,60,8,'#b97a4b')+tx(70,102,'again... again... agreed!',12,K,b=600),
'suitcase':sk('#dff0c8')+r_(24,44,92,56,A,8)+p_('M54 44V34H86V44',st=A,sw=6)+at(28,2,.8,tree())+at(82,2,.8,tree())+p_('M62 42V22M70 42V16M78 42V22',st=Y,sw=4)+tx(70,72,'farm + forest',12.5,W,b=700),
'buffet':sk('#fff0c2')+''.join(c_(22+(i%3)*30,24+(i//3)*28,12,f,f'stroke="{W}" stroke-width="3"') for i,f in enumerate(['#3f9a4c','#7ab648','#a7d06a',Y,'#f0b429','#e8762c','#c98a3c',A,'#7a4e22']))+arr(98,52,110,52,K,3)+c_(124,52,13,'#b5b53a',f'stroke="{K}" stroke-width="3"'),
'encore':sk('#22335c')+p_('M0 0H20Q30 60 10 110H0ZM140 0H120Q110 60 130 110H140Z',R)+at(50,24,1.05,tree('#3f9a4c'))+tx(70,96,'full show at the end',12,W,b=600),
'nose':sk('#dcdcd8')+c_(56,52,32,'#b97a4b')+p_('M52 40L84 66Q66 74 50 64Z','#8a5230')+c_(66,65,4,K)+c_(46,42,4,K)+p_('M86 40q10 -10 20 0t20 0M88 62q10 -10 20 0t20 0M88 82q10 -10 20 0t20 0',st=S,sw=6),
'labels':sk(TS)+at(8,38,2,car(R))+at(76,38,2,car(G))+p_('M20 10H52V30H20ZM88 10H120V30H88Z',Y,K,2)+tx(36,20,'0.9',14,K,b=800)+tx(104,20,'0.1',14,K,b=800)+tx(70,90,'dirt per engine',13,K,b=600),
'lungs':sk('#e3f3fb')+p_('M66 14V40',st=K,sw=6)+p_('M62 36Q30 30 28 84Q50 96 62 80ZM72 36Q104 30 106 84Q84 96 72 80Z','#f0909a',K,3)+p_('M100 14h24M112 2v24',st=G,sw=7),
'hat':sk('#3a2a5c')+p_('M44 50H96L90 98H50Z',K,W,2)+r_(32,44,76,9,K,3,f'stroke="{W}" stroke-width="2"')+r_(64,6,12,40,W,6)+c_(70,42,9,R)+r_(68,18,4,26,R),
'same':sk(TR)+at(8,28,1,c_(26,26,24,B)+tx(26,26,'MAG',13,W,b=800))+at(80,28,1,c_(26,26,24,R)+tx(26,26,'HEC',13,W,b=800))+p_('M62 50H78M62 58H78',st=K,sw=5)+tx(70,96,'same kind of job',13,K,b=600),
'after':sk(TS)+r_(6,34,60,36,G,6)+tx(36,52,'planner',13,W,b=700)+arr(68,52,88,52,K,4)+r_(94,20,14,56,W,7,f'stroke="{K}" stroke-width="3"')+c_(101,78,11,R)+r_(98,44,6,32,R)+tx(70,101,'thermometer last',12,K,b=600),
'shelf':sk('#f7e3c4')+''.join(r_(8,y,124,6,A) for y in (50,98))+''.join(r_(12+i*13,18+(i%3)*4,11,32-(i%3)*4,[R,B,G,Y][i%4]) for i in range(9))+''.join(r_(12+i*13,64+(i%2)*5,11,34-(i%2)*5,[G,Y,S,R][i%4]) for i in range(9)),
'three':sk(TB)+r_(24,12,92,86,W,5,f'stroke="{K}" stroke-width="3"')+''.join(tx(70,32+i*25,s,14.5,c,b=800) for i,(s,c) in enumerate([('model',B),('scenario',G),('version',R)])),
'clone':sk(TG)+at(0,16,.68,camel())+at(70,16,.68,camel('#8a8f98'))+arr(60,84,82,84,K,4)+tx(70,100,'copy, then scribble',12.5,K,b=600),
}
# --- the memory system: 13 places, 49 facts --------------------------------
MEM=[
('gcam','GCAM','The souq','Many buyers and sellers. Nobody is in charge. Prices do the talking.','GCAM is a <b>G</b>iant <b>CAM</b>el market.',[
 ('flags','A gate with five flags on one rope. Pull one and all five flap.','Five linked systems: economy, energy, land, water, climate.'),
 ('scale','A giant scale at the first stall. The price tag climbs and falls until the pans are level.','Market equilibrium: prices move until supply equals demand in every market.'),
 ('lantern','Hisab the camel walks at night with a small lantern. He sees one step ahead.','Dynamic-recursive: each period is solved in turn, without knowing the future.'),
 ('stairs','A staircase of date boxes, five dates on each step, up to a door marked 2100.','Five-year steps, calibrated through 2021 and usually run to 2100.'),
 ('juice','A juice bar where every flavour sells some, even the strange purple one.','Logit choice: cheaper options get more, but no winner takes all.'),
 ('stones','The juice seller slips secret stones under the jars so today’s sales come out right.','Share weights: set in calibration, they hold everything cost does not explain.'),
 ('trucks','Ancient trucks puff at the back of the souq and refuse to retire.','Vintages: what is built keeps running for years, so change is slow.'),
 ('teeth','The carpet seller laughs and shows all 32 teeth. Behind him stand 235 water jars.','32 economy and energy regions, 235 water basins, one global climate.')]),
('message','MESSAGEix','The planner’s tower','One planner, one plan. Everything is counted before anything is built.','A <b>MESSAGE</b> comes down from the tower: “Do it for less!”',[
 ('coin','At the door, the planner clutches one coin and refuses to let go.','Objective: the lowest total discounted cost.'),
 ('bell','A crowd rings the bell and will not leave until every order is filled.','Demand must be met. That is a constraint, not a wish.'),
 ('fence','Room one is full of fences, all perfectly straight.','A linear program: straight-line costs and straight-line limits.'),
 ('tag','A price tag hangs on one fence: $25 to move it one step.','Shadow price: what one more unit of a limit would save.'),
 ('scope','On the balcony Hisab has a telescope and sees the whole road to the end.','Perfect foresight by default: all periods are solved together.'),
 ('lift','A lift stops at five floors, from the cellar of oil to the lamp on the roof.','Five energy levels: resource, primary, secondary, final, useful.'),
 ('bikes','Three bicycles: one with a ribbon, one in the garage, one being ridden.','New capacity, installed capacity and activity: buy, own, use.'),
 ('phones','Four telephones ring on the roof: red, green, yellow, blue.','Linked models: MACRO, GLOBIOM, GAINS and MAGICC.')]),
('xanthos','Xanthos','The river','In Homer, Xanthos is a river and its god. So: water that flows.','<b>Xanthos</b> is a river god.',[
 ('cup','The river god holds a giant measuring cup.','It answers: how much fresh water is there?'),
 ('halftile','A calendar floats down the river on half a tile.','Monthly steps on a 0.5 degree grid.'),
 ('slide','The sun drinks through a straw, a sponge drips, water goes down a slide.','Three parts: evaporation, runoff, river routing.')]),
('tethys','Tethys','The taps','In Greek myth, Tethys is the mother of the rivers. She shares out the water.','<b>Tethys</b> feeds her river children, one by one.',[
 ('pour','Tethys pours one big jar into hundreds of tiny cups.','Splits GCAM’s regional water demand into monthly 0.5 degree cells.'),
 ('taps','Six coloured taps on one wall.','Six sectors: homes, electricity, irrigation, livestock, manufacturing, mining.'),
 ('proxy','Drops run after people, camels and crops.','It uses stand-ins such as population, animals and irrigated area to place demand.')]),
('demeter','Demeter','The field','In Greek myth, Demeter is the goddess of the harvest.','<b>Demeter</b> looks after the field.',[
 ('paint','Demeter paints squares of a field with a broom-sized brush.','Turns GCAM’s regional land totals into a detailed grid map.'),
 ('full','She fills the old field until it bursts, then steps next door.','Intensify existing cells first, then expand to new ones.'),
 ('rules','A stop sign stands between the grass and the forest.','Neighbours and rules decide where change goes and which land gives way.')]),
('hector','Hector','The watchman','In Homer, Hector is the defender of Troy. Here he watches the heat.','<b>Hector</b> feels the heat.',[
 ('fast','Hector throws lightning around a small globe.','A simple global climate and carbon model that runs almost instantly.'),
 ('domino','Four dominoes fall: smoke, air, heat, thermometer.','Emissions change concentration, then forcing, then temperature.'),
 ('boxes','He stacks carbon in boxes: one of air, three of land, four of ocean.','Carbon moves between boxes. It is global, so it has no local climate.')]),
('moirai','moirai','The weavers','In Greek myth, the Moirai are the three Fates, who spin and cut thread.','<b>moirai</b> spin maps into tables.',[
 ('weave','Three weavers twist maps and tables into one cloth.','Prepares recent historical land data for GCAM.'),
 ('cross','They stitch a country onto a river basin.','Land unit = country crossed with water basin.'),
 ('ledger','Their finished cloth is a ledger.','Gives areas, harvests, land rent and carbon for each unit.')]),
('gcamdata','gcamdata','The kitchen','Every dish in the souq is cooked here first.','<b>gcam-data</b>: the data before GCAM.',[
 ('cook','Raw files go into the pot and XML comes out.','Turns raw data into the XML input files GCAM reads.'),
 ('line','A line of small cooks, each with one job.','Many small R steps, called chunks, run in order.'),
 ('nosalt','Never salt the finished dish.','Change the inputs, not the finished XML, or your change is lost next time.')]),
('macro','MACRO','The shopkeeper','The red telephone.','<b>MACRO</b> means big: the big economy.',[
 ('shop','One small shop stands for a whole country.','A simple, single-sector model of the whole economy.'),
 ('seesaw','Price goes up on the seesaw and need goes down.','Higher energy prices lower energy demand.'),
 ('shake','Two people bargain again and again until they shake hands.','It repeats with MESSAGEix until prices and demand agree.')]),
('globiom','GLOBIOM','The suitcase farm','The green telephone.','<b>GLO</b>be + <b>BIO</b>sphere + <b>M</b>odel.',[
 ('suitcase','A whole farm and forest packed in a suitcase.','Covers farming, forestry, bioenergy and land emissions.'),
 ('buffet','Pre-cooked dishes are mixed on one plate.','An emulator: MESSAGEix blends land pathways worked out in advance.'),
 ('encore','The full orchestra plays only at the end.','The full GLOBIOM runs once more with the final bioenergy demand and carbon price.')]),
('gains','GAINS','The nose','The yellow telephone.','Clean air <b>GAINS</b> you years.',[
 ('nose','A huge nose sniffs the smoke.','Covers air pollutants as well as greenhouse gases.'),
 ('labels','Every engine wears a dirt label.','Gives emission factors for each technology.'),
 ('lungs','Healthy lungs at the end of the corridor.','Can run afterwards to estimate air quality and health effects.')]),
('magicc','MAGICC','The hat','The blue telephone.','<b>MAGICC</b> pulls a thermometer from a hat.',[
 ('hat','A thermometer rises out of a magician’s hat.','A simple climate model: emissions in, temperature out.'),
 ('same','MAGICC and Hector wear the same uniform.','It does for MESSAGEix what Hector does for GCAM.'),
 ('after','The temperature is read after the plan is made.','It runs after the optimisation, not inside it.')]),
('ixmp','ixmp','The library','The cellar of the tower.','<b>ix</b> <b>m</b>odelling <b>p</b>latform: the shelves.',[
 ('shelf','Shelves packed with every plan ever made.','Stores the data, scenarios and results.'),
 ('three','Every book has three lines on its cover.','A scenario is known by model name, scenario name and version.'),
 ('clone','Photocopy the camel before you draw on it.','Clone a scenario before you change it.')]),
]
def img(k): return svg(140,110,I[k],'mi','memory picture')
NM={m[0]:m for m in MEM}
def palace(key):
    m=NM[key]; big=len(m[5])>3
    return f'<section class="palace {"big" if big else ""}" id="mem-{key}"><h3>{m[2]}: remember {m[1]}</h3><p class="hook">{m[4]} {m[3]}</p><ol>'+''.join(f'<li>{img(i)}<div><p class="sc">{s}</p><p class="ft">{f}</p></div></li>' for i,s,f in m[5])+'</ol></section>'

# --- chapter scenes, 640 x 230 ---------------------------------------------
def scn(bg,x,l): return svg(640,230,r_(0,0,640,230,bg)+x,'scene',l)
skyline=''.join(r_(x,170-h,w,h,f) for x,w,h,f in [(20,40,60,'#d99a00'),(66,30,96,'#e8b024'),(102,44,48,'#d99a00'),(470,36,80,'#d99a00'),(512,50,120,'#e8b024'),(568,40,56,'#d99a00')])+p_('M530 50L537 14L544 50Z','#e8b024')
road=r_(0,170,640,60,'#3a3b40')+p_('M0 200H640',st=Y,sw=4).replace('/>',' stroke-dasharray="26 20"/>')
SC={
1:scn(Y,skyline+road+at(210,112,5.4,car(R))+at(370,100,.95,camel())+c_(330,54,26,W),'A red car and a camel on a road in front of a city'),
2:scn('#cfe6f7',r_(0,190,640,40,'#d9b36a')+''.join(c_(110+i*105,105,46,f)+(p_(f'M{156+i*105} 105H{170+i*105}',st=K,sw=8)) *(i<4) for i,f in enumerate([S,Y,'#3f9a4c',B,R]))+at(94,82,1.5,c_(10,14,13,W)+tx(10,14,'$',19,K,b=800))+p_('M220 74L200 110H214L206 138L232 98H218L226 74Z',K)+at(300,78,1,tree(W))+at(405,82,1,drop(W))+at(520,72,1,r_(4,0,12,44,W,6)+c_(10,48,11,W)+r_(7,14,6,32,K))+at(10,140,.7,camel()),'Five linked wheels for economy, energy, land, water and climate'),
3:scn('#1d2b50',''.join(c_(x,y,2,W) for x,y in [(40,30),(130,50),(260,24),(390,40),(600,30),(500,60)])+p_('M0 230L250 110H390L640 230Z','#3a3b40')+p_('M320 226V190M320 172V150M320 140V126',st=Y,sw=5)+p_('M150 200L300 116H345L330 210Z','#ffe58a','',0).replace('/>',' opacity=".5"/>')+at(70,146,4.6,car(R))+at(430,96,1.1,camel())+c_(560,46,20,'#ffe58a'),'A car whose headlights reach only part of a long night road'),
4:scn('#ffe1a8',r_(0,190,640,40,'#d9b36a')+''.join(p_(f'M{x} 190V96H{x+130}V190',st=A,sw=8)+p_(f'M{x-10} 96L{x+10} 60H{x+120}L{x+140} 96Z',f)+''.join(c_(x+22+i*22,150,11,g) for i,g in enumerate([R,'#f08a24',Y,'#3f9a4c'])) for x,f in [(36,R),(476,B)])+at(262,58,1.05,p_('M55 10V120M20 124H90M4 30H106',st=K,sw=7)+p_('M4 30L-14 70H22ZM106 30L88 70H124Z',R)+c_(55,10,9,B)),'Two market stalls with a large balance scale between them'),
5:scn(Y,road+at(14,106,6,car(R))+at(240,106,6,car(W))+at(466,106,6,car(B))+at(196,60,1.15,man(G))+tx(219,38,'?',42,K,b=800),'A buyer choosing between three cars'),
6:scn('#f29f3d',p_('M60 190Q92 110 78 46H172Q158 110 190 190ZM205 190Q232 120 222 70H290Q280 120 306 190Z','#fff')+''.join(p_(f'M{x} 190V70',st=K,sw=8)+p_(f'M{x} 70V10M{x} 70L{x+52} 100M{x} 70L{x-52} 100',st=K,sw=8) for x in (420,560))+r_(0,190,640,40,'#7a3b10')+p_('M100 34q-14 -12 0 -22M140 36q-14 -14 0 -28',st=W,sw=8),'Old cooling towers standing beside new wind turbines'),
7:scn('#bfe0f5',p_('M0 120Q160 70 320 110T640 100V230H0Z','#7fb344')+p_('M0 230V170L210 130L260 230ZM330 230L300 126L470 112L560 230Z',Y)+''.join(at(480+i%4*36,60+i//4*34,1,tree()) for i in range(8))+p_('M250 230Q240 170 290 130T300 100',st=B,sw=16)+at(120,96,.9,camel()),'Fields, forest and a river sharing one landscape'),
8:scn(B,p_('M0 230L130 70L230 170L350 34L640 230Z','#083a78')+p_('M350 34Q316 110 370 140T350 230H520Q490 170 420 142T350 34Z','#7cc4f5')+''.join(at(x,y,.8,drop()) for x,y in [(40,14),(120,6),(210,40),(470,18),(560,40)])+at(538,140,.9,camel()),'Rain, mountains and a widening river'),
9:scn('#dff0c8',at(24,30,1,grid(9,6,29,['#3f9a4c','#a7d06a',Y,'#3f9a4c','#e0c070','#7ab648',Y]))+c_(470,250,150,B)+p_('M390 190Q440 130 500 158T560 210 500 236 390 236Z','#3f9a4c')+c_(470,250,172,'none',f'stroke="{R}" stroke-width="7" opacity=".7"')+c_(470,250,194,'none','stroke="#e8762c" stroke-width="6" opacity=".45"'),'A field drawn as a grid beside a warming globe'),
10:scn(G,p_('M150 210L90 90L230 30L400 60L450 160L330 210Z',Y)+p_('M60 130L420 226',st=W,sw=5).replace('/>',' stroke-dasharray="12 9"/>')+c_(330,210,12,R)+at(500,60,1.9,man(B,'M20 30L2 22M20 30L36 42'))+c_(500,96,13,Y,f'stroke="{A}" stroke-width="3"'),'A planner studying the shape of all allowed plans'),
11:scn('#22335c',''.join(r_(70+i*0,30+i*36,0,0,K) for i in range(1))+r_(0,196,640,34,'#141f3b')+r_(40,120,90,76,S)+p_('M56 120V70H76V120M94 120V54H114V120',S)+p_('M170 196V70M160 84H200M160 104H200M330 196V70M320 84H360M320 104H360',st=W,sw=5)+p_('M130 130Q170 90 170 86Q250 130 330 86Q400 120 430 130',st=Y,sw=4)+''.join(r_(x,196-h,56,h,'#4f6aa8')+''.join(r_(x+10+j%2*22,196-h+12+j//2*24,13,13,'#ffe58a') for j in range(4)) for x,h in [(430,84),(496,110),(562,72)]),'A power plant wired to a small town at night'),
12:scn('#dfe6f3',r_(250,20,140,210,G,6)+''.join(r_(270+j*38,40+i*46,24,28,'#ffe58a') for i in range(4) for j in range(3))+''.join(at(x,y,1.5,phone(f)) for x,y,f in [(50,30,R),(50,140,'#3f9a4c'),(510,30,Y),(510,140,B)])+''.join(p_(d,st=K,sw=4) for d in ['M130 62Q190 62 250 90','M130 176Q190 176 250 150','M510 62Q450 62 390 90','M510 176Q450 176 390 150']),'A tower linked by four telephone lines'),
13:scn('#ececea',p_('M320 230V150M320 158Q320 90 190 78M320 158Q320 90 450 78',st='#3a3b40',sw=42)+r_(30,20,190,60,B,8)+tx(125,50,'GCAM',30,W,b=800)+r_(410,20,205,60,G,8)+tx(512,50,'MESSAGEix',28,W,b=800)+at(272,140,.98,camel()),'A camel at a fork in the road between two signs'),
}
cover=svg(560,796,r_(0,0,560,796,Y)+c_(400,250,86,'#fff2c0')+p_('M0 470Q140 400 290 446T560 430V796H0Z','#e8a820')+p_('M0 540Q200 470 560 540V796H0Z','#c98a3c')
 +''.join(p_(f'M{x} 520V430H{x+62}V520',st='#7a4e22',sw=5)+p_(f'M{x-7} 430L{x+8} 398H{x+54}L{x+69} 430Z',f) for x,f in [(22,R),(98,B),(174,G)])
 +r_(424,300,84,236,G)+p_('M416 300L466 250L516 300Z','#004a33')+''.join(r_(438+j*32,322+i*48,20,26,'#ffe58a') for i in range(4) for j in range(2))+p_('M452 246L506 222',st=K,sw=9)
 +p_('M190 796L276 560H318L470 796Z','#3a3b40')+p_('M300 590V606M304 626V650M312 676V712M322 740V790',st=Y,sw=6)+at(214,636,5.2,car(R))+at(392,560,1.5,camel('#7a4a18')),'cover','A road leads a red car towards a souq on the left and a green tower on the right')

# --- teaching figures ------------------------------------------------------
sg=lambda x:1/(1+math.exp(-x)); rng=lambda a,b,n=80:[a+(b-a)*i/n for i in range(n+1)]
F={
'five':lambda:dia(640,330,{'e':(320,34,150,50,'Economy',S),'n':(545,130,130,50,'Energy',Y),'l':(480,290,140,50,'Land and food',G),'w':(160,290,130,50,'Water',B),'c':(95,130,130,50,'Climate',R)},[('e','n','more travel',{'dx':52,'dy':-6}),('n','l','fuel crops',{'dx':48,'dy':4}),('w','l','irrigation',{'dy':14}),('n','c','CO₂'),('n','w','cooling',{'dx':36,'dy':14}),('c','w','rain and heat',{'dx':-58,'dy':4}),('c','e','damage',{'dx':-40,'dy':-6}),('l','c','forest carbon',{'dx':-62,'dy':-22})],'Five linked systems'),
'hand':lambda:svg(640,350,r_(226,232,186,112,'#c98a5c',34)+''.join(f'<g transform="rotate({a} {x} 270)">'+r_(x-18,270-h,36,h,'#c98a5c',18)+'</g>' for x,h,a in [(250,140,-52),(256,176,-14),(299,196,-3),(342,180,8),(384,146,20)])+''.join(tx(x,y,s,17,K,an,800)+tx(x,y+21,d,13.5,S,an) for x,y,an,s,d in [(126,166,'end','If what?','the assumption'),(196,84,'end','Who decides?','people or a planner'),(288,24,'middle','Compared with what?','the other case'),(384,82,'start','How do we know?','data, tests, sources'),(452,140,'start','Where and when?','which place, which year')]),label='A hand with five questions'),
'types':lambda:svg(640,150,box(0,20,300,110,'Detailed process models|GCAM, MESSAGEix|How do we get there?',B)+box(340,20,300,110,'Cost-benefit models|DICE|How far should we go?',A)),
'chain':lambda:flow([('Emissions',S),('Carbon in the air',A),('Trapped heat|(forcing)','#d9541e'),('Temperature',R)],'Climate chain'),
'loops':lambda:dia(640,250,{'r':(130,60,150,50,'Charging points',Y),'e':(130,190,150,50,'Electric cars',B),'p':(500,60,150,50,'Petrol price',A),'d':(500,190,150,50,'Petrol use',R)},[('r','e','more',{'bend':-.35,'dx':34,'dy':0}),('e','r','more',{'bend':-.35,'dx':-34,'dy':0}),('p','d','less use',{'bend':-.35,'dx':50,'dy':0}),('d','p','higher price',{'bend':-.35,'dx':-62,'dy':0})],'A reinforcing and a balancing loop'),
'disc':lambda:plot([{'p':[(t,100/1.02**t) for t in rng(0,60)],'c':G,'l':'2%','at':(50,45,'middle')},{'p':[(t,100/1.05**t) for t in rng(0,60)],'c':B,'l':'5%','at':(30,34,'middle')},{'p':[(t,100/1.10**t) for t in rng(0,60)],'c':R,'l':'10%','at':(17,10,'middle')}],'Years from now','Worth today ($)',(0,60),(0,100),[(0,'0'),(20,'20'),(40,'40'),(60,'60')],[(0,'0'),(50,'50'),(100,'100')],[],label='Discounting'),
'bag':lambda:dia(640,200,{'a':(100,50,170,60,'Equilibrium|(the souq)',B),'b':(100,150,170,60,'Optimisation|(the tower)',G),'c':(330,50,200,60,'Find prices that make plans fit together',TB),'d':(330,150,200,60,'Find the plan with the lowest cost',TG),'g':(560,50,130,60,'GCAM',B),'m':(560,150,130,60,'MESSAGEix',G)},[('a','c',''),('b','d',''),('c','g',''),('d','m','')]),
'sd':lambda:plot([{'p':[(x,(100-x)/5+0) for x in rng(20,95)],'c':R,'l':'Demand','at':(30,15.6,'start')},{'p':[(x,(130-x)/5) for x in rng(35,125)],'c':R,'d':'8 7','l':'Demand with more electric cars','at':(50,18.5,'start')},{'p':[(x,x/10) for x in rng(0,130)],'c':B,'l':'Supply','at':(118,13.6,'middle')}],'Electricity bought and sold','Price',(0,130),(0,20),[(0,'0'),(66.7,'67'),(86.7,'87')],[(6.67,'6.7'),(8.67,'8.7')],[(66.7,6.67,'before',0,24,'middle'),(86.7,8.67,'after',10,20,'start')],label='Supply and demand'),
'period':lambda:flow([('2021|match history',S),('2025|clear markets',B),('2030|clear markets',B),('...|...',TB),('2100|clear markets',B)],'Period by period'),
'logit':lambda:plot([{'p':[(d,100*sg(-b*d)) for d in rng(-3,3)],'c':c,'l':l,'at':t} for b,c,l,t in [(.5,S,'weak reaction',(2.3,38,'middle')),(1.5,B,'medium',(-1.7,83,'end')),(8,R,'very strong',(.35,72,'start'))]],'Extra cost of the electric car','Electric share (%)',(-3,3),(0,100),[(-3,'3 cheaper'),(0,'equal'),(2.7,'3 dearer')],[(0,'0'),(50,'50'),(100,'100')],[(0,50,'equal cost, equal share',14,-16,'start')],label='Logit curves'),
'nest':lambda:dia(640,240,{'t':(320,30,170,44,'Passenger travel',S),'r':(150,120,130,44,'Road',B),'q':(330,120,120,44,'Rail',B),'a':(500,120,120,44,'Air',B),'p':(60,208,110,44,'Petrol',R),'h':(190,208,110,44,'Hybrid',Y),'v':(320,208,110,44,'Electric',G)},[('t','r',''),('t','q',''),('t','a',''),('r','p',''),('r','h',''),('r','v','')]),
'surv':lambda:plot([{'p':[(t,100/(1+math.exp(.1*(t-30)))) for t in rng(0,60)],'c':R}],'Age (years)','Still running (%)',(0,60),(0,100),[(0,'0'),(20,'20'),(30,'30'),(40,'40'),(60,'60')],[(0,'0'),(50,'50'),(100,'100')],[(20,73.1,'73%',14,-10,'start'),(30,50,'50%',14,-10,'start'),(40,26.9,'27%',14,-10,'start')],label='Survival curve'),
'oil':lambda:steps([('easy oil',30,20,'#9fc3ec'),('deeper',25,38,'#5f95d6'),('offshore',22,58,B),('hardest',18,85,'#06305f')],'Total oil used so far','Cost per barrel ($)',100,label='Resource supply steps'),
'land':lambda:svg(640,150,''.join(r_(x,20,w,80,f)+tx(x+w/2,60,s,16,INK.get(f,W),b=600) for x,w,f,s in [(0,446,Y,'Wheat 70%'),(450,132,G,'Forest 21%'),(586,54,A,'Fuel|9%')])+tx(320,128,'Profit per hectare: wheat 300, forest 200, fuel crop 150',14.5,S)),
'wat':lambda:steps([('rivers and rain',35,6,'#7cc4f5'),('shallow wells',20,20,'#3a86d6'),('deep wells',15,42,B),('desalination',30,88,'#06305f')],'Water used in the basin','Cost',110,label='Water supply steps'),
'xan':lambda:flow([('Rain and|temperature',TB),('Evaporation|the sun takes a share','#f0a020'),('Runoff|the soil fills, then spills',A),('Routing|river to river',B),('Streamflow|and water available',TB)],h=110),
'tet':lambda:svg(640,200,box(0,60,140,80,'One region:|10 km³ a year',B)+''.join(at(200+k*150,34,1,grid(6,6,20,c))+tx(259+k*150,176,s,14,K,b=600)+arr(152+k*150,100,192+k*150,100) for k,(s,c) in enumerate([('by population',['#d9e7f8','#7cc4f5',B,'#b9dcf5','#d9e7f8']),('by season',['#b9dcf5',B,'#7cc4f5','#7cc4f5','#d9e7f8','#3a86d6',B]),('monthly map',['#7cc4f5',B,'#06305f','#b9dcf5','#d9e7f8',B,'#3a86d6'])]))),
'dem':lambda:svg(640,210,''.join(at(x,10,1,''.join(r_(i%6*26,i//6*26,24,24,'#3f9a4c' if i%6>3 else '#cfe3a0')+(r_(i%6*26,i//6*26+24*(1-f[i]),24,24*f[i],Y) if f[i] else '') for i in range(36)))+tx(x+78,188,s,14.5,K,b=600) for x,s,f in [(0,'Before',[.5 if i%6<2 and i//6<3 else 0 for i in range(36)]),(236,'Fill existing cells',[1 if i%6<2 and i//6<3 else 0 for i in range(36)]),(472,'Then spread next door',[1 if i%6<2 and i//6<3 else (.6 if i in (2,8,14,18,19) else 0) for i in range(36)])])+arr(166,88,226,88)+arr(402,88,462,88)),
'hec':lambda:dia(640,260,{'f':(90,44,150,50,'Fossil fuels',S),'d':(90,200,150,50,'Cleared land',A),'a':(320,120,170,60,'Atmosphere|1 box',R),'l':(550,44,160,50,'Land: 3 boxes',G),'o':(550,200,160,50,'Ocean: 4 boxes',B)},[('f','a','10',{'dx':10}),('d','a','1',{'dx':10,'dy':20}),('a','l','3.5'),('a','o','3',{'dy':22})]),
'pipe':lambda:dia(640,190,{'m':(80,40,140,54,'moirai|land data',A),'r':(80,140,140,54,'Energy, people,|other data',TS),'g':(280,90,130,60,'gcamdata',Y),'x':(440,90,90,50,'XML files',TS),'c':(575,90,110,60,'GCAM',B)},[('m','g',''),('r','g',''),('g','x',''),('x','c','')]),
'feas':lambda:svg(640,330,p_('M70 20V280H620',st=K,sw=3)+p_('M250 280L70 100V20H620V280Z',TG)+p_('M70 100L250 280',st=B,sw=4)+p_('M70 190H620',st=R,sw=4)+p_('M160 190H620V20H70V100Z','#bfe3cd')+p_('M100 60L320 280M60 76L268 284',st=A,sw=3).replace('/>',' stroke-dasharray="9 7"/>',1)+c_(160,190,10,K)+tx(176,212,'cheapest plan',15.5,K,'start',800)+tx(400,96,'every plan here is allowed',16,G,b=600)+tx(520,206,'emission limit',14.5,R,b=600)+tx(118,262,'too little',14,B,'middle',600)+tx(340,306,'Gas used',15,K,b=600)+f'<g transform="translate(36 150) rotate(-90)">{tx(0,0,"Clean power used",15,K,b=600)}</g>'),
'merit':lambda:svg(640,190,''.join(tx(150,36+i*56,s,15,K,'end',600)+''.join(r_(170+x*4.5,16+i*56,w*4.5-2,40,f)+tx(170+(x+w/2)*4.5,36+i*56,t,14.5,INK.get(f,W),b=600) for x,w,f,t in R_) for i,(s,R_) in enumerate([('No limit',[(0,30,G,'wind 30'),(30,70,K,'coal 70')]),('Limit 50 Mt',[(0,30,G,'wind 30'),(30,36.7,K,'coal 37'),(66.7,33.3,A,'gas 33')]),('Limit 28 Mt',[(0,30,G,'wind 30'),(30,70,A,'gas 70')])]))+tx(395,182,'units of electricity, out of 100',14,S)),
'res':lambda:dia(640,290,{'co':(70,40,120,46,'Coal mine',K),'wi':(70,130,120,46,'Wind',G),'pp':(230,40,120,46,'Coal plant',K),'wt':(230,130,120,46,'Wind turbine',G),'gr':(390,85,110,50,'Grid',Y),'bu':(550,40,120,46,'Lamp',Y),'ev':(550,130,120,46,'Electric car',B)},[('co','pp',''),('wi','wt',''),('pp','gr',''),('wt','gr',''),('gr','bu',''),('gr','ev','')]).replace('</svg>',''.join(tx(x,210,s,14,S,b=600) for x,s in [(70,'resource, primary'),(230,'becomes secondary'),(390,'becomes final'),(550,'becomes useful')])+tx(320,252,'Read it left to right: every arrow is a commodity, every box is a technology.',14.5,K)+'</svg>'),
'grow':lambda:plot([{'p':[(0,0),(1,6.1),(2,15.9),(3,31.8),(4,57.3),(5,98.4)],'c':G}],'Five-year period','Most wind allowed',(0,5),(0,110),[(i,str(i)) for i in range(6)],[(0,'0'),(50,'50'),(100,'100')],[(1,6.1,'6',0,-20,'middle'),(2,15.9,'16',0,-20,'middle'),(3,31.8,'32',-6,-18,'middle'),(4,57.3,'57',-8,-18,'middle'),(5,98.4,'98',-14,-12,'middle')],label='Growth limit'),
'fam':lambda:dia(640,320,{'m':(320,160,180,70,'MESSAGEix|energy',G),'a':(110,45,170,60,'MACRO|economy',R),'g':(110,275,170,60,'GLOBIOM|land','#2f7d3a'),'p':(530,45,170,60,'GAINS|air pollution',Y),'c':(530,275,170,60,'MAGICC|climate',B)},[('m','a','prices',{'bend':-.22,'dx':52,'dy':-14}),('a','m','demand',{'bend':-.22,'dx':-44,'dy':14}),('g','m','biomass, land CO₂',{'dx':-84,'dy':-6}),('p','m','emission factors',{'dx':78,'dy':8}),('m','c','all emissions',{'dx':64,'dy':-6})]),
'iter':lambda:svg(640,190,''.join(r_(60+i*135,150-d*1.3,90,d*1.3,f)+tx(105+i*135,136-d*1.3,str(d),16,K,b=800)+tx(105+i*135,170,s,14,S,b=600) for i,(d,s,f) in enumerate([(100,'start',S),(80,'round 1',B),(72.3,'round 2',B),(72.9,'round 3',G)]))),
'tree':lambda:dia(640,330,{'q':(250,34,420,48,'Is it about long-term, linked systems?',S),'n':(555,130,160,62,'Use a local or sector model',TS),'w':(250,130,300,48,'What kind of question is it?',A),'g':(120,222,210,48,'What will people do?',TB),'m':(400,222,210,48,'What is cheapest?',TG),'g2':(120,300,210,48,'GCAM',B),'m2':(400,300,210,48,'MESSAGEix',G)},[('q','n','no',{'dx':22}),('q','w','yes',{'dx':-24,'dy':0}),('w','g',''),('w','m',''),('g','g2',''),('m','m2','')]),
}
