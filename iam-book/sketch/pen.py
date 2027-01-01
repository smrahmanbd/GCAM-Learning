"""A small pen: ink lines with pressure and wobble, flat marker colour, hatching, hand lettering."""
import skia,math,random,re,zlib
K='#1a1c22';R='#e5382b';B='#1c6dd0';G='#0c9a78';Y='#ffc21a';O='#ff7d1f';V='#7b4fc9';W='#ffffff';S='#8d929c';LB='#cfe3fb';LY='#fff0b8';LG='#cdeee2';LR='#ffd5cf';LV='#e4dafa';LS='#e7e9ed'
FT={k:skia.Typeface.MakeFromFile(f'fonts/{v}.ttf') for k,v in(('h','architects-daughter'),('b','permanent-marker'))}
def col(c): return skia.Color(*(int(c[i:i+2],16) for i in(1,3,5)))
def parse(d):
    T=re.findall(r'[MLHVCQZmlhvcqz]|-?\d*\.?\d+',d); i=0; P=[]; cur=None; x=y=sx=sy=0.; cmd=None
    def n():
        nonlocal i; v=float(T[i]); i+=1; return v
    while i<len(T):
        if T[i].isalpha(): cmd=T[i]; i+=1
        r=cmd.islower(); c=cmd.upper(); ox,oy=(x,y) if r else(0,0)
        if c=='Z': cur.append(('L',(sx,sy))); x,y=sx,sy; cur[0]=('M',cur[0][1],1); continue
        if c=='M': x,y=ox+n(),oy+n(); sx,sy=x,y; cur=[('M',(x,y))]; P.append(cur); cmd='l' if r else 'L'
        elif c=='L': x,y=ox+n(),oy+n(); cur.append(('L',(x,y)))
        elif c=='H': x=ox+n(); cur.append(('L',(x,y)))
        elif c=='V': y=oy+n(); cur.append(('L',(x,y)))
        elif c=='Q': a=(ox+n(),oy+n()); e=(ox+n(),oy+n()); cur.append(('C',(x+2/3*(a[0]-x),y+2/3*(a[1]-y)),(e[0]+2/3*(a[0]-e[0]),e[1]+2/3*(a[1]-e[1])),e)); x,y=e
        elif c=='C': a=(ox+n(),oy+n()); b=(ox+n(),oy+n()); e=(ox+n(),oy+n()); cur.append(('C',a,b,e)); x,y=e
    return P
class Pen:
    def __init__(s,name,w=420,h=330,k=3,dots=True):
        s.w,s.h,s.k,s.name=w,h,k,name; s.rg=random.Random(zlib.crc32(name.encode())); s.sf=skia.Surface(int(w*k),int(h*k)); s.c=s.sf.getCanvas(); s.c.clear(skia.ColorWHITE); s.c.scale(k,k); s.m=(1,1,0,0,0)
        if dots:
            p=skia.Paint(AntiAlias=True,Color=col('#e3e6eb'))
            for i in range(1,int(w/15)+1):
                for j in range(1,int(h/15)+1): s.c.drawCircle(i*15-7.5,j*15-7.5,.55,p)
    def at(s,x,y,k=1,flip=0,rot=0):
        o=s; 
        class A:
            def __enter__(a): a.o=s.m; sx,sy,tx,ty,r=s.m; c,d=s.tr((x,y)); s.m=(sx*k*(-1 if flip else 1),sy*k,c,d,r+rot)
            def __exit__(a,*_): s.m=a.o
        return A()
    def tr(s,p):
        sx,sy,tx,ty,r=s.m; x,y=p[0]*sx,p[1]*sy
        if r: a=math.radians(r); x,y=x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)
        return x+tx,y+ty
    def poly(s,d):
        out=[]
        for sub in parse(d):
            closed=len(sub[0])>2; p0=s.tr(sub[0][1]); segs=[]; 
            for g in sub[1:]:
                if g[0]=='L': q=s.tr(g[1]); L=math.dist(p0,q); m=max(2,int(L/3)); segs.append([(p0[0]+(q[0]-p0[0])*i/m,p0[1]+(q[1]-p0[1])*i/m) for i in range(m+1)]) if L>.01 else 0
                else:
                    a,b,q=map(s.tr,g[1:]); m=max(6,int((math.dist(p0,a)+math.dist(a,b)+math.dist(b,q))/3)); segs.append([tuple((1-t)**3*p0[k]+3*(1-t)**2*t*a[k]+3*(1-t)*t*t*b[k]+t**3*q[k] for k in(0,1)) for t in[i/m for i in range(m+1)]])
                p0=q
            out.append((closed,segs))
        return out
    def stroke(s,pts,w,c,over=1.2,taper=True):
        n=len(pts); rg=s.rg
        if n<2: return
        L=sum(math.dist(a,b) for a,b in zip(pts,pts[1:])); 
        if over and L>14:
            (a,b),(e,f)=(pts[0],pts[1]),(pts[-2],pts[-1]); u=lambda p,q,k:((q[0]-p[0])*k/max(.01,math.dist(p,q)),(q[1]-p[1])*k/max(.01,math.dist(p,q)))
            d=u(b,a,over*rg.random()); pts=[(a[0]+d[0],a[1]+d[1])]+pts; d=u(e,f,over*rg.random()*1.4); pts=pts+[(f[0]+d[0],f[1]+d[1])]; n+=2
        ph=[rg.uniform(0,6.28) for _ in range(5)]; am=min(1.15,.25+L/160); q=0; lf=[];rt=[]
        for i,(x,y) in enumerate(pts):
            a=pts[max(0,i-1)];b=pts[min(n-1,i+1)]; d=math.dist(a,b) or 1; nx,ny=-(b[1]-a[1])/d,(b[0]-a[0])/d
            if i: q+=math.dist(pts[i-1],pts[i])
            z=am*(.62*math.sin(q/31+ph[0])+.3*math.sin(q/13+ph[1])+.12*math.sin(q/5.3+ph[2])); pr=1+.16*math.sin(q/24+ph[3])+.1*math.sin(q/7+ph[4])
            if taper: pr*=.55+.45*min(1,q/7)*1 if q<7 else 1; pr*=(.45+.55*min(1,(L-q)/9)) if L-q<9 else 1
            h=max(.25,w*pr/2); lf.append((x+nx*(z+h),y+ny*(z+h))); rt.append((x+nx*(z-h),y+ny*(z-h)))
        p=skia.Path(); p.addPoly([skia.Point(*v) for v in lf+rt[::-1]],True); p.setFillType(skia.PathFillType.kWinding); s.c.drawPath(p,skia.Paint(AntiAlias=True,Color=col(c)))
    def area(s,d):
        p=skia.Path()
        for cl,segs in s.poly(d):
            pts=[q for g in segs for q in g]; p.addPoly([skia.Point(*v) for v in pts],True)
        return p
    def p(s,d,w=2.1,c=K,f=None,h=None,ha=45,hg=4.5,hc=None,off=(1.6,1.3),dash=0,base=W,over=1.2):
        """d path; f marker colour; h hatch; base paper fill so that things in front hide things behind"""
        if f or h or base and re.search('[zZ]',d):
            a=s.area(d)
            if base and re.search('[zZ]',d): s.c.drawPath(a,skia.Paint(AntiAlias=True,Color=col(base)))
            if f: b=skia.Path(a); b.offset(*off); s.c.drawPath(b,skia.Paint(AntiAlias=True,Color=col(f)))
            if h: s.hatch(a,ha,hg,hc or K)
        if not w: return
        for cl,segs in s.poly(d):
            run=[]; runs=[]
            for g in segs:
                if run:
                    a,b,e,f2=run[-2],run[-1],g[0],g[1]; t=abs((math.atan2(b[1]-a[1],b[0]-a[0])-math.atan2(f2[1]-e[1],f2[0]-e[0])+math.pi)%(2*math.pi)-math.pi)
                    if t>.5: runs.append(run); run=[]
                run=run+(g[1:] if run else g)
            if run: runs.append(run)
            for r in runs:
                if dash: 
                    i=0
                    while i<len(r)-1: s.stroke(r[i:i+dash+1],w,c,0); i+=dash+2
                else: s.stroke(r,w,c,over)
    def hatch(s,area,ang=45,gap=4.5,c=K,w=.85):
        b=area.getBounds(); s.c.save(); s.c.clipPath(area,doAntiAlias=True); cx,cy=b.centerX(),b.centerY(); D=math.hypot(b.width(),b.height())/2+4; a=math.radians(ang); u=(math.cos(a),math.sin(a)); v=(-u[1],u[0]); t=-D
        while t<D:
            e=s.rg.uniform(-.5,.5); m=12; s.stroke([(cx+v[0]*(t+e)+u[0]*(-D+2*D*i/m),cy+v[1]*(t+e)+u[1]*(-D+2*D*i/m)) for i in range(m+1)],w,c,0,False); t+=gap
        s.c.restore()
    def o(s,x,y,rx,ry=None,**k):
        ry=ry or rx; q=.5523; s.p(f'M{x+rx} {y}C{x+rx} {y+ry*q} {x+rx*q} {y+ry} {x} {y+ry}C{x-rx*q} {y+ry} {x-rx} {y+ry*q} {x-rx} {y}C{x-rx} {y-ry*q} {x-rx*q} {y-ry} {x} {y-ry}C{x+rx*q} {y-ry} {x+rx} {y-ry*q} {x+rx} {y}Z',**k)
    def r(s,x,y,wd,ht,**k): s.p(f'M{x} {y}H{x+wd}V{y+ht}H{x}Z',**k)
    def a(s,d,w=2.1,c=K,hd=8,**k):
        s.p(d,w,c,base=None,**k); cl,g=s.poly(d)[-1]; pts=[q for z in g for q in z]; e=pts[-1]; b=pts[max(0,len(pts)-4)]; t=math.atan2(e[1]-b[1],e[0]-b[0])
        for v in(2.55,-2.55): s.stroke([(e[0]+hd*i/4*math.cos(t+v),e[1]+hd*i/4*math.sin(t+v)) for i in range(5)],w,c,0)
    def dot(s,x,y,r=2,c=K): X,Y=s.tr((x,y)); s.c.drawCircle(X,Y,r,skia.Paint(AntiAlias=True,Color=col(c)))
    def t(s,x,y,tx,z=17,c=K,f='h',an='m',rot=0,halo=0):
        X,Y=s.tr((x,y)); ft=skia.Font(FT[f],z); ft.setEdging(skia.Font.Edging.kAntiAlias); run=[]; W_=0
        for ch in tx:
            sub={'₂':'2','³':'3','²':'2','₄':'4'}.get(ch); g=skia.Font(FT[f],z*.62) if sub else ft; dy=z*.2 if ch in'₂₄' else -z*.35 if sub else 0; q=sub or ch
            tf=g.getTypeface()
            if not tf.unicharToGlyph(ord(q)): g=skia.Font(FT['h'] if FT['h'].unicharToGlyph(ord(q)) else skia.Typeface('DejaVu Sans'),z*.9)
            w=g.measureText(q); run.append((q,g,W_,dy)); W_+=w+.3
        s.c.save(); s.c.translate(X,Y); s.c.rotate(rot); x0={'m':-W_/2,'s':0,'e':-W_}[an]
        for ps in((1,0) if halo else(0,)):
            for q,g,dx,dy in run:
                pa=skia.Paint(AntiAlias=True,Color=col(W if ps else c)); 
                if ps: pa.setStyle(skia.Paint.kStroke_Style); pa.setStrokeWidth(5)
                elif f=='h': pa.setStyle(skia.Paint.kStrokeAndFill_Style); pa.setStrokeWidth(z*.022)
                s.c.drawString(q,x0+dx,dy+(s.rg.uniform(-.35,.35) if not ps else 0),g,pa)
        s.c.restore()
    def save(s,f): s.sf.makeImageSnapshot().save(f,skia.kPNG)
