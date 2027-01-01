from icons import *
D={}
def d(f): D[f.__name__]=f; return f
def put(s,f,x,y,k=1,*a,**q):
    fl=q.pop('flip',0); ro=q.pop('rot',0)
    with s.at(x,y,k,fl,ro): f(s,*a,**q)
def base(s,x,y,w): s.p(f'M{x} {y}H{x+w}',1.8,base=None)
def ptag(s,x,y,t,c=LY,w=None,z=15,rot=0):
    w=w or len(t)*z*.62+20
    with s.at(x,y,rot=rot): s.p(f'M0 0L9 -12H{w}V12H9Z',1.8,f=c); s.o(9,0,2.3,w=1.2)
    a=math.radians(rot); q=(w+12)/2; s.t(x+q*math.cos(a)-z*.35*math.sin(a),y+q*math.sin(a)+z*.35*math.cos(a),t,z,rot=rot)
# ---- GCAM
@d
def flags(s):
    P=[(210,66),(334,140),(290,262),(130,262),(86,140)]; I=[(coin_,Y),(bolt,Y),(wheat,Y),(drop,B),(thermo,R)]
    for i in range(5):
        for j in range(i): (a,b),(e,f)=P[i],P[j]; s.p(f'M{a} {b}L{e} {f}',1.3,S,base=None)
    put(s,camel,206,214,.86,'#ecc98f')
    for i,(x,y) in enumerate(P):
        s.a(f'M{206+(x-206)*.42} {180+(y-180)*.42}L{206+(x-206)*.7} {180+(y-180)*.7}',2.4,R) if i else s.a('M206 138L209 102',2.4,R); s.o(x,y,28,f=[LY,LY,LG,LB,LR][i])
        put(s,I[i][0],x,y+[0,0,23,0,16][i],[1,1.1,.95,1,.8][i],I[i][1])
    cue(s,212,316,'pull one, all move',R)
@d
def scale(s):
    s.p('M210 292L196 108H224Z',2,f=LS); base(s,150,294,120); s.p('M66 128L354 108',4,base=None); s.o(210,118,8,f=Y)
    for x,y in((80,127),(340,109)): s.p(f'M{x} {y}L{x-44} {y+88}M{x} {y}L{x+44} {y+88}',1.3,base=None); s.p(f'M{x-50} {y+88}H{x+50}C{x+40} {y+106} {x-40} {y+106} {x-50} {y+88}Z',2,f=LB)
    for i in range(3): put(s,barrel,58+i*23,214,.72,K)
    put(s,barrel,69,191,.72,K); put(s,barrel,92,191,.72,K)
    for i in range(3): put(s,car,314+i*27,196,.34,[R,B,G][i])
    put(s,car,327,180,.34,Y); put(s,car,354,180,.34,V)
    s.p('M184 62A'.replace('A','')+'C184 30 236 30 236 62C236 80 218 88 210 96C202 88 184 80 184 62Z',2.1,f=R); s.t(210,72,'P',26,W,'b'); s.a('M252 78V38',2.2,R); s.a('M168 40V80',2.2,R)
    cue(s,80,258,'supply'); cue(s,340,242,'demand'); cue(s,210,320,'price moves until level',R,17)
@d
def lantern(s):
    s.p('M20 96C60 70 100 60 150 58V268C100 266 60 260 20 236Z',0,f=LS,base=None) if 0 else None
    s.p('M150 60H410V268H150Z',0,f='#2a2d36',off=(0,0)); s.p('M152 176L246 92V252L152 190Z',0,f=LY,off=(0,0)); s.p('M150 60H410M10 268H410',2.2,base=None)
    for i,(x,y) in enumerate(((40,'2030'),(112,'2035'),(198,'2040'),(290,'?'),(366,'?'))): s.p(f'M{x+36} 268V280',1.8,base=None) if i<4 else None; s.t(x,294,y,16,K)
    s.p('M246 92V252',1.4,Y,base=None,dash=3); put(s,who,112,266,1.12,'p',O,arm='M-10 -62C-17 -54 -17 -44 -13 -37M10 -62C18 -60 26 -66 33 -72'); s.p('M146 176H154V192H146Z',1.8,f=Y)
    for x,y in((300,150),(362,200)): s.t(x,y,'?',44,'#767b88','b')
    s.p('M14 64L86 64',0); cue(s,76,50,'one period',K,19); cue(s,318,48,'no peeking',R,19)
@d
def stairs(s):
    y=286;x=22;st=[]
    for i in range(8): s.p(f'M{x} {y}V{y-26}H{x+42}V290H{x}Z',1.9,f=[LB,LB,LB,LB,LB,LB,LB,LG][i]); st.append((x+21,y-26)); x+=42;y-=26
    for i,t in((0,'2021'),(1,'2025'),(2,'2030'),(3,'2035')): s.t(st[i][0],306,t,13.5)
    s.t(st[5][0]-20,306,'...',20); s.t(st[7][0],306,'2100',13.5)
    put(s,flag,st[7][0]+2,st[7][1],1,R); put(s,who,st[3][0]+14,st[3][1]-28,.78,'p',O,arm='M-10 -62C-18 -66 -24 -72 -26 -80M10 -62C18 -66 26 -70 30 -78'); s.a(f'M{st[2][0]} {st[2][1]-16}C{st[2][0]-4} {st[2][1]-92} {st[3][0]+30} 86 {st[4][0]} {st[4][1]-10}',1.6,R,dash=3) if 0 else None
    for i in range(3): s.a(f'M{st[i][0]-6} {st[i][1]-8}C{st[i][0]} {st[i][1]-32} {st[i+1][0]-14} {st[i+1][1]-26} {st[i+1][0]-6} {st[i+1][1]-7}',1.8,R,6)
    cue(s,86,60,'+5 years',R,26); s.t(88,86,'each step',17); s.p('M22 262C10 262 8 292 22 292',0); s.t(43,322,'real data',13)
@d
def juice(s):
    for i,(x,sh,c,p) in enumerate(((90,.55,R,'$4'),(210,.28,B,'$5'),(330,.16,G,'$6'))):
        h=170; s.p(f'M{x-34} 76V{76+h}C{x-34} {258} {x+34} {258} {x+34} {76+h}V76',2.2,base=None); t=76+h-h*sh*1.3; s.p(f'M{x-32} {t}H{x+32}V{76+h}C{x+30} 255 {x-30} 255 {x-32} {76+h}Z',1.5,f=c); s.p(f'M{x-38} 74H{x+40}L{x+46} 68',2,base=None)
        s.p(''.join(f'M{x+20} {100+j*24}h12' for j in range(6)),1.2,base=None); put(s,car,x,284,.62,c); cue(s,x,t-10,['55%','28%','16%'][i],K,20); ptag(s,x-28,310,p,LY,56,17)
    cue(s,212,34,'cheap gets more',R,22); s.a('M382 60C396 90 388 130 356 196',1.8,K); s.t(414,54,'never zero',17,an='e')
@d
def stones(s):
    s.p('M30 176H390V188H30Z',2.1,f='#e9c79a'); s.p('M36 188V300M384 188V300',2.6,base=None)
    for x,h,c,o in((100,52,R,0),(210,52,B,44),(320,52,G,0)): s.p(f'M{x-26} {176-o}V{176-o-h}H{x+26}V{176-o}Z',2,f=c)
    s.p('M180 176H240L234 132H186Z',1.9,f=LS,h=1,ha=60,hg=6,hc=S); s.p('M30 80H390',1.6,K,base=None,dash=4); s.t(342,70,'what really sold',15)
    s.p('M196 300V236C196 226 190 224 184 214L190 206L204 218V196H212V216H218V194H226V216H232V198H240V222C240 236 230 240 230 250V300Z',2.1,f=LR); s.a('M262 252V204',2.4,R); cue(s,300,246,'share',K,20);cue(s,302,268,'weight',K,20)
    cue(s,112,236,'a hidden hand',R,19); s.t(210,166,'α',26)
@d
def trucks(s):
    s.p('M36 40V216H396',2.1,base=None); s.p('M38 56C120 60 170 76 214 128C256 180 300 204 388 210',3,R,base=None)
    X=[(84,'2030',LG,1),(190,'2015',LY,.98),(302,'1990',LR,.92)]
    for i,(x,y,c,k) in enumerate(X):
        with s.at(x,288,k): s.p('M-46 -10V-44H12V-10ZM12 -34H32C38 -28 40 -22 40 -10H12Z',2,f=c); s.p('M17 -29H29L33 -21H17Z',1.4); [s.o(q,-8,8.5,w=2) for q in(-28,24)]
        s.t(x-17,266,y,15)
    s.p('M258 262L266 256L262 249L270 244',1.3,base=None); s.p('M346 288C348 262 350 252 344 246C338 242 332 248 334 254',2.4,base=None); put(s,smoke,262,242,.7)
    s.t(60,34,'still running',15,an='s'); s.t(386,232,'age',15,an='e'); base(s,30,290,366); cue(s,288,78,'built',K,24); cue(s,300,104,'= stays',R,24)
@d
def teeth(s):
    for i,(y,c,t,u) in enumerate(((250,LY,'32','economy + energy'),(164,LB,'235','water basins'),(78,LR,'1','climate'))):
        pl=f'M30 {y}L104 {y-50}H270L204 {y}Z'; s.p(pl,2.2,f=c,off=(2,3)); s.c.save(); s.c.clipPath(s.area(pl))
        if i==0: s.p(f'M70 {y}L140 {y-50}M118 {y}L176 {y-50}M166 {y}L224 {y-50}M40 {y-17}H260M50 {y-34}H270',1.5,base=None,over=0)
        if i==1:
            for k in range(9): a=36+k*26; s.p(f'M{a} {y}C{a+20} {y-14} {a-4} {y-26} {a+26} {y-34}C{a+46} {y-40} {a+40} {y-46} {a+60} {y-52}',1.1,B,base=None)
            s.p(f'M40 {y-10}C80 {y-22} 120 {y-4} 220 {y-16}M60 {y-30}C110 {y-18} 160 {y-42} 260 {y-28}',1.1,B,base=None)
        s.c.restore(); cue(s,328,y-12,t,K,34); s.t(328,y+8,u,13.5)
    for x in(30,204): s.p(f'M{x} 84V158M{x} 170V244',1,S,base=None,dash=2)
    put(s,thermo,150,64,.62,R); cue(s,122,312,'three maps, stacked',R,20)
# ---- MESSAGEix core
@d
def coin(s):
    s.p('M70 118H40V250H70',0); s.p('M56 96H122V262H56Z',2.2,f=LS,h=1,ha=45,hg=9,hc=S); s.p('M298 96H364V262H298Z',2.2,f=LS,h=1,ha=-45,hg=9,hc=S); s.p('M20 262H400V282H20Z',2.2,f=S); s.p('M364 168H402V190H364ZM402 144V214',2.4,f=LS)
    s.p('M122 150H150V210H122ZM270 150H298V210H270Z',2,f=K); s.p('M210 112C250 112 268 142 268 180C268 220 248 250 210 250C172 250 152 220 152 180C152 142 170 112 210 112Z',2.4,f=Y); s.t(210,206,'$',72,K,'b')
    s.p('M172 262L160 276M248 262L262 276',0); put(s,drop,186,92,.5); put(s,drop,236,86,.6); put(s,drop,210,74,.4); s.a('M388 130C378 118 392 108 402 120',2,R)
    cue(s,210,38,'min total cost',R,25)
@d
def bell(s):
    s.p('M70 108V268H350V108',2.4,base=None); s.p('M72 142C120 136 160 148 210 142C260 136 300 148 348 142V267H72Z',0,f='#9cc4f5',off=(0,0)); s.p('M72 142C120 136 160 148 210 142C260 136 300 148 348 142',1.8,B,base=None)
    s.p('M46 158H374',2.6,R,base=None,dash=5); cue(s,396,152,'',R); s.t(388,176,'demand',16,R,an='e',halo=1)
    for x,f,k in((112,house,1),(176,factory,.85),(240,car,.62),(304,house,1)): put(s,f,x,262,k,*([R] if f is car else []))
    s.p('M246 20H328V52H246Z',0); put(s,pylon,370,98,.9) if 0 else None
    with s.at(150,70,rot=18): s.p('M-34 -22H18V20H-34ZM18 -10L46 -24L52 -14L18 8M-34 -12C-54 -14 -54 12 -34 10',2.1,f=LG)
    for i in range(3): s.p(f'M{200+i*5} {78+i*2}C{212+i*5} 90 {214+i*6} 110 {213+i*6} 138',1.5,B,base=None)
    cue(s,296,60,'supply ≥ demand',K,20)
@d
def fence(s):
    s.p('M60 36V276H392',2.1,base=None); pg='M112 92L244 62L350 124L330 232L176 246Z'; s.p(pg,0,f=LG,off=(0,0))
    for a,b,e,f in((112,92,244,62),(244,62,350,124),(350,124,330,232),(330,232,176,246),(176,246,112,92)):
        L=math.dist((a,b),(e,f)); r=math.degrees(math.atan2(f-b,e-a))
        with s.at(a,b,rot=r): s.p(f'M0 -7H{L}V7H0Z',1.9,f=Y); s.p(''.join(f'M{i*10+6} -7v{7 if i%3==0 else 4}' for i in range(int(L/10))),1.1,base=None)
    with s.at(232,188): s.p('M-30 -44H26V-10H-30Z',2,f=W); s.p('M-20 -44V-10M-10 -44V-10M0 -44V-10M10 -44V-10M-30 -33H26M-30 -21H26',1,S,base=None); s.p('M26 -46H46V-28H26Z',2,f=K); s.p('M-22 -10V8M-12 -10V8M8 -10V8M18 -10V8',2.4,base=None); s.dot(39,-39,1.7,W)
    s.o(176,246,11,w=2.4,c=R,base=None); s.a('M118 292C130 288 150 276 166 258',2,R); cue(s,80,304,'best corner',R,18); cue(s,300,40,'straight lines only',K,18); s.t(390,294,'gas',14,an='e'); s.t(50,44,'wind',14,rot=-90,an='e')
@d
def tag(s_,*a,**k): pass
def _tag(s):
    for x in range(5): s.p(f'M{176+x*34} 262V148L{186+x*34} 132L{196+x*34} 148V262Z',2,f='#e9c79a')
    s.p('M164 176H356M164 228H356',3,base=None); put(s,who,128,264,1.3,'w',V,arm='M10 -62C20 -62 28 -66 36 -70M8 -54C18 -52 26 -56 35 -60')
    s.p('M206 182L196 204',1.5,base=None); s.p('M196 200L238 196L246 254L200 260L190 212Z',2.1,f=Y); s.o(204,208,3,w=1.4); cue(s,221,236,'$25',K,20,rot=-5); s.t(222,251,'per tonne',9.5,rot=-5)
    s.a('M352 120H392',2.6,R); cue(s,330,96,'+1',R,30); base(s,20,266,384)
    for x,y in((292,96),(268,72),(306,54)): put(s,lambda q:coin_(q),x,y,.8)
    cue(s,140,40,'what is one more',K,20); cue(s,128,64,'unit worth?',K,20); s.t(210,300,'shadow price',18)
from icons import coin as coin_
D['tag']=_tag
@d
def scope(s):
    put(s,tower,64,292,1.5,LG,74); s.p('M62 122L150 96L158 116L68 144Z',2.1,f=K); s.p('M150 92L176 84L186 112L160 121Z',2.1,f=Y); s.p('M182 96L404 40V252L186 112Z',0,f=LY,off=(0,0)); s.p('M182 92L404 36M187 114L320 226',1.4,Y,base=None)
    for i,(x,y,t) in enumerate(((196,262,'2030'),(246,222,'2050'),(300,178,'2070'),(354,132,'2100'))):
        s.p(f'M{x-52} 292C{x-30} {y+10} {x-20} {y} {x} {y}C{x+24} {y} {x+44} {y+30} {x+66} 292Z' if 0 else f'M{x-34} 292V{y}H{x+20}V292Z',2,f=[LB,'#b4d3f8','#8fbdf3','#62a1ec'][i]); s.t(x-7,y+20,t,15); 
    for (x,y),f,k in zip(((184,262),(234,222),(290,178),(344,132)),(factory,turbine,turbine,turbine),(.55,.55,.62,.7)): put(s,f,x,y,k)
    base(s,20,293,384); cue(s,252,30,'sees every year at once',R,19)
@d
def lift(s):
    F=[('useful',LY),('final',LB),('secondary',LG),('primary',LR),('resource','#b9bdc7')]
    for i,(t,c) in enumerate(F): y=28+i*52; s.p(f'M96 {y}H316V{y+52}H96Z',2.1,f=c); cue(s,372,y+33,t,K,15)
    s.p('M96 28H146V288H96Z',2.1,f=W); s.p('M121 30V146M108 288V30M134 288V30',1.1,base=None); s.p('M104 142H138V188H104Z',2.1,f=Y); put(s,bolt,120,166,.95,R); s.a('M70 260V60',3,R); cue(s,46,166,'up',R,22)
    s.p('M222 28V40',1.5,base=None); s.p('M210 56C206 40 238 40 234 56C232 62 230 62 230 68H214C214 62 212 62 210 56Z',1.9,f=Y); s.p('M200 52L192 50M244 52L252 50M206 38L200 32M238 38L244 32',1.5,base=None)
    s.p('M206 92H240V120H206Z',1.9); s.p('M215 100V108M231 100V108M220 114H226',2,base=None); put(s,pylon,190,184,.8); put(s,pylon,262,184,.8); s.p('M178 150C200 160 240 160 250 150',1.1,base=None); [put(s,barrel,196+i*28,232,.95,K) for i in range(3)]
    s.p('M150 262C190 246 230 274 314 256V287H150Z',0,f=K,off=(0,0)); s.p('M232 240V262M226 240H238',2.4,base=None); cue(s,206,318,'five floors of energy',K,18)
@d
def bikes(s):
    put(s,bike,78,186,1.35,R); s.p('M78 138L70 112',1.4,base=None); ptag(s,68,108,'new',Y,62,17,rot=-10)
    s.p('M152 206V120L210 92L268 120V206Z',2.1,f=LS); [put(s,bike,188+i*22,200,.8,[B,G,O][i]) for i in range(3)]
    put(s,bike,346,186,1.35,G); put(s,who,338,156,.92,'p',O,arm='M10 -62C20 -56 26 -50 30 -44M6 -56C14 -48 22 -44 29 -42'); s.p('M288 150H270M290 164H264M288 178H272',1.6,base=None)
    base(s,20,188,118);base(s,284,188,118)
    for x,t,u in((78,'buy','new capacity'),(210,'own','installed'),(346,'use','activity')): cue(s,x,250,t,R,28); s.t(x,276,u,16)
    s.a('M118 240H166',2);s.a('M256 240H302',2); pass
@d
def phones(s):
    put(s,tower,210,262,1.35,LG,80)
    for x,y,c,t,ic in((66,92,R,'MACRO','demand'),(352,92,G,'GLOBIOM','land'),(66,232,Y,'GAINS','air'),(352,232,B,'MAGICC','°C')):
        put(s,phone,x,y,1.25,c); cue(s,x,y+40,t,K,17); s.t(x,y+58,ic,15); k=1 if x<200 else -1
        s.p(f'M{x+k*28} {y}'+''.join(f'q{k*4} -9 {k*8} 0q{k*-1} 7 {k*-2} 0' for _ in range(6))+f'L{210-k*24} {min(y+20,210)}',1.6,base=None,over=0)
    cue(s,210,314,'four calls, one plan',R,19)
# ---- Xanthos
@d
def cup(s):
    s.p('M96 50H320V262C320 280 300 286 208 286C116 286 96 280 96 262Z',2.5,base=W); s.p('M320 92C384 84 384 212 320 204M320 110C358 106 358 188 320 186',2.3,base=None); s.p('M96 50L74 40',2.4,base=None)
    s.p('M98 236L150 138L176 178L216 104L262 184L284 156L318 224V262C316 278 300 284 208 284C116 284 100 278 98 262Z',2,f=LG); s.p('M206 122L216 104L227 124L219 121L213 128Z',1.5,f=W)
    s.p('M216 130C204 160 238 176 218 204C196 230 168 232 176 283H222C218 246 246 232 244 206C246 178 222 168 224 130Z',1.7,f=B); put(s,cloud,160,82,1.05); s.p('M142 100L136 114M160 100L154 116M178 100L172 114',1.7,B,base=None); put(s,sun,284,84,.7)
    for i in range(5): s.p(f'M98 {252-i*40}h{18 if i%2 else 26}',1.8,base=None); 
    for i,t in((0,'0'),(2,'20'),(4,'40')): s.t(86,257-i*40,t,15,an='e')
    s.t(56,62,'km³',17); cue(s,210,316,'how much is there?',R,20)
@d
def halftile(s):
    for i in range(4):
        for j in range(4): x=210+(i-j)*42; y=176+(i+j)*17; s.p(f'M{x} {y}L{x+42} {y+17}L{x} {y+34}L{x-42} {y+17}Z',1.5,f=[LB,LG,LY,'#9cc4f5'][(i*3+j*2)%4],off=(0,0))
    s.p('M210 210L252 227L210 244L168 227Z',2.6,f=B); s.p('M168 227V131L210 148V244',0); 
    for k in range(5): y=196-k*17; s.p(f'M210 {y}L252 {y+17}L210 {y+34}L168 {y+17}Z',1.8,f=W)
    s.p('M210 128L252 145L210 162L168 145Z',2,f=R); s.t(211,151,'JAN',13,W,'b'); s.p('M262 148V214M258 148H266M258 214H266',1.6,base=None); s.t(276,186,'12 months',16,an='s')
    s.a('M118 254L160 231',1.9); s.a('M160 231',0) if 0 else None; cue(s,72,268,'0.5°',R,27); s.t(72,288,'about 55 km',14.5); cue(s,210,50,'every square, every month',K,20)
@d
def slide(s):
    put(s,sun,70,54,1.2); s.p('M86 76C110 100 96 120 126 134',5,O,base=None); s.p('M30 138H196V196H30Z',2.1,f='#e7cfa0',h=1,ha=30,hg=8,hc='#a77b3a'); [s.o(x,y,5,4,w=1.2) for x,y in((54,160),(92,176),(132,158),(170,178),(74,184),(150,186))]; [put(s,wheat,x,138,.5,G) for x in(44,58,168,182)]
    s.p('M150 22L142 44M172 20L164 46M194 24L186 48M128 24L122 42',1.8,B,base=None); s.a('M196 150C226 150 226 168 240 184',3,B); s.a('M114 196V222',2.4,B); s.p('M46 226H184L172 282H58Z',2.1,f='#9cc4f5'); s.a('M176 262C200 262 214 258 236 250',2,B,dash=4)
    s.p('M238 188C276 196 262 224 306 232C344 240 340 268 400 274V292C330 290 322 258 290 252C250 244 262 212 238 208Z',2,f=B); s.p('M322 250C330 246 336 250 344 256',1.3,W,base=None)
    for x,y,n,t,an in((24,0,'1','',0),): pass
    for x,y,n,t in((226,80,'1','sun takes'),(246,150,'2','soil spills'),(292,206,'3','river flows')): s.o(x,y,11,f=Y,w=1.8); s.t(x,y+6,n,17,K,'b'); s.t(x+18,y+6,t,17,an='s')
    s.p('M212 80H122L112 92',1.2,S,base=None); cue(s,212,318,'rain in, river out',R,19)
# ---- Tethys
@d
def pour(s):
    with s.at(92,92,rot=28): s.p('M-44 -40H36V44C30 54 -38 54 -44 44ZM36 -34L60 -44L54 -20L36 -8M-44 -24C-76 -28 -76 30 -44 26',2.3,f=LB); s.p('M-44 -6C-20 -14 14 2 36 -6V44C30 54 -38 54 -44 44Z',0,f=B,off=(0,0)); s.t(-4,22,'10 km³',17,W)
    for i in range(4): s.p(f'M{140+i*6} {86+i*5}C{190+i*14} {70+i*10} {226+i*18} 110 {230+i*22} 168',1.8,B,base=None)
    for j in range(4):
        for i in range(7):
            x=124+i*42-j*13; y=196+j*30; f=[.9,.2,.6,.3,.1,.8,.4,.7,.2,.5][(i*3+j*7)%10]; s.p(f'M{x-12} {y-10}H{x+12}L{x+9} {y+14}H{x-9}Z',1.6); s.p(f'M{x-10} {y+13-20*f}H{x+10}L{x+9} {y+13}H{x-9}Z',0,f=B,off=(0,0))
    cue(s,306,48,'one number',K,20); s.a('M306 58V80',2,R); cue(s,312,106,'a map',R,24); s.t(210,322,'every month, every cell',16)
@d
def taps(s):
    s.p('M14 84H406V112H14Z',2.4,f='#9cc4f5'); s.a('M28 98H92',2.2,W); 
    for i,(f,k,t) in enumerate(((house,.95,'homes'),(bolt,1.15,'power'),(wheat,.85,'crops'),(cowhead,.85,'animals'),(wheel,1,'factories'),(None,1,'mines'))):
        x=46+i*66; s.p(f'M{x-7} 112V124H{x-14}V134H{x+14}V124H{x+7}V112M{x} 84V70M{x-13} 68H{x+13}',2,base=None); s.p(f'M{x-10} 134H{x+10}V146H{x-10}Z',1.9,f=[R,Y,G,O,V,K][i]); put(s,drop,x,166,.62); s.p(f'M{x-28} 196H{x+28}V264H{x-28}Z',1.8,f=[LR,LY,LG,'#ffe1c7',LV,LS][i])
        if f is wheel: wheel(s,x,230,18,V)
        elif f: put(s,f,x,{0:250,1:231,2:254,3:242}[i],k)
        else: s.p(f'M{x-16} 246L{x+10} 214M{x-6} 208C{x+6} 206 {x+18} 216 {x+19} 228',3,base=None)
        s.t(x,282,t,14.5)
    cue(s,210,44,'six thirsty users',R,24)
@d
def proxy(s):
    s.p('M30 66L140 46L266 70L390 48V250L266 272L140 248L30 268Z',2.3,f='#f6efd9'); s.p('M140 46V248M266 70V272',1.4,base=None)
    def foot(x,y,r):
        with s.at(x,y,rot=r): s.p('M-5 9C-8 0 -7 -9 0 -10C7 -9 6 0 4 9C2 13 -3 13 -5 9Z',1.3,f=K); s.p('M-5 17C-4 14 3 14 4 17C4 23 -5 23 -5 17Z',1.2,f=K)
    for i in range(5): foot(58+i*15+(i%2)*8,232-i*28+(i%2)*6,24)
    def hoof(x,y): s.p(f'M{x-6} {y+6}C{x-9} {y-4} {x-4} {y-8} {x-1.5} {y-6}V{y+6}ZM{x+6} {y+6}C{x+9} {y-4} {x+4} {y-8} {x+1.5} {y-6}V{y+6}Z',1.2,f=O)
    for i in range(5): hoof(176+i*9+(i%2)*10,236-i*25)
    for i in range(3):
        for j in range(3): put(s,wheat,300+i*26,160+j*36,.5,G)
    for x,y in((128,92),(226,104),(326,98)): s.p(f'M{x} {y+22}C{x-20} {y} {x-18} {y-24} {x} {y-24}C{x+18} {y-24} {x+20} {y} {x} {y+22}Z',2.1,f=B); s.o(x,y-4,6,w=1.6)
    cue(s,212,30,'follow the tracks',R,22); 
    for x,t in((84,'people'),(204,'animals'),(330,'irrigated land')): s.t(x,296,t,16)
# ---- Demeter
@d
def paint(s):
    n=7
    for j in range(5):
        for i in range(9):
            on=i<[6,5,6,4,5][j]; s.r(34+i*30,112+j*30,30,30,w=1.3,f=[Y,G,Y,Y,G,LY,O][(i*5+j*3)%7] if on else None,off=(0,0),over=.5)
    with s.at(226,176,rot=0): s.p('M-16 -44H10V60H-16Z',2.3,f=Y); s.p('M-3 -44V-58H44V2H64',2.4,base=None); s.p('M64 -8H116V12H64Z',2.1,f=R)
    put(s,lambda q:q.p('M-34 -28H34L26 26H-26ZM-34 -28C-26 -66 26 -66 34 -28',2.2,f=LY),356,262,1); s.t(356,262,'1000',17); s.t(356,278,'km²',14)
    cue(s,142,64,'one total in',K,21); cue(s,146,92,'many squares out',R,21); s.t(168,290,'satellite map + rules',16)
@d
def full(s):
    def cell(x,y,f,c=Y): s.r(x,y,62,62,w=2); f and s.p(f'M{x+1} {y+62-60*f}H{x+61}V{y+61}H{x+1}Z',1.2,f=c,off=(0,0))
    for i,f in enumerate((1,.92,.88)): cell(40+i*62,74,f); cell(40+i*62,136,[1,.96,.9][i])
    for x,y in((226,74),(288,74),(288,136),(350,74),(350,136)): s.r(x,y,62,62,w=1.6,f=LG,off=(0,0))
    cell(226,136,.32); [put(s,wheat,x,y,.62,G) for x,y in((58,134),(84,134),(120,134),(146,134),(182,134),(208,134),(58,196),(84,196),(120,196),(146,196),(182,196),(208,196))]; [put(s,tree,x,y,.72) for x,y in((257,130),(319,130),(381,130),(319,192),(381,192))]
    s.a('M206 128C222 100 250 112 256 166',2.8,R); [s.a(f'M{x} 48V68',2.2) for x in(71,133,195)]
    for x,n,t in((96,'1','fill up'),(268,'2','then spread')): s.o(x,236,13,f=Y,w=2); s.t(x,242,n,19,K,'b'); cue(s,x+22,243,t,R if n=='2' else K,20,an='s')
    pass
@d
def rules(s):
    for i in range(3): put(s,tree,300+i*40,188+(i%2)*26,1.25); put(s,pine,318+i*36,252,1.05)
    for i in range(16): x=24+i*12+(i%3)*3; y=250-(i*37)%70; s.p(f'M{x} {y}C{x-1} {y-8} {x-5} {y-12} {x-7} {y-15}M{x} {y}V{y-18}M{x} {y}C{x+1} {y-8} {x+4} {y-12} {x+7} {y-14}',1.4,G,base=None)
    s.p('M226 262V112H240V262Z',2.2,f=LS); 
    with s.at(233,140,rot=-8): s.p('M0 -7H152V7H0Z',2,f=W); [s.p(f'M{10+i*30} -7h15l-6 14h-15z',1,f=R,off=(0,0)) for i in range(5)]
    s.p('M212 54L226 40H246L260 54V74L246 88H226L212 74Z',2.3,f=R); s.t(236,70,'STOP',16,W,'b'); s.p('M234 88V112',2.2,base=None); put(s,lambda q:(q.p('M-26 0V-22H10V-44H30V0Z',2,f=Y),q.o(-16,0,11,w=2),q.o(18,-4,15,w=2)),96,232,1.1); s.a('M146 214H206',2.6,R)
    base(s,16,270,390); cue(s,100,296,'grass goes first',K,18); cue(s,322,296,'forest protected',G,18)
# ---- Hector
@d
def fast(s):
    s.o(224,180,92,w=3); s.p('M206 80V62H242V80M200 62H248M298 104L312 90',2.8,base=None,f=None); put(s,globe,224,180,1,64)
    for i in range(12): a=i*math.pi/6; s.p(f'M{224+80*math.cos(a):.0f} {180+80*math.sin(a):.0f}L{224+88*math.cos(a):.0f} {180+88*math.sin(a):.0f}',2,base=None)
    s.a('M224 180L266 132',3.4,R,10); s.o(224,180,5,f=R); s.p('M112 130H40M104 156H18M102 184H34M106 210H52M114 236H70',2.3,base=None)
    cue(s,76,66,'300 years',K,20); cue(s,74,90,'in a blink',R,20); s.t(224,312,'one simple globe, no weather',16); s.t(368,120,'CO₂ in',17); s.a('M350 130L322 150',2); s.a('M322 222L352 246',2); s.t(372,262,'°C out',17)
@d
def domino(s):
    for i,(x,r,c,t,u) in enumerate(((62,38,S,'emissions','GtC'),(150,27,Y,'in the air','ppm'),(240,15,O,'trapped heat','W/m²'),(330,0,R,'warming','°C'))):
        with s.at(x+28,252,rot=r): s.p('M-26 0V-124H0V0Z',2.3,f=c); s.p('M-26 -62H0',1.6,base=None)
        a=math.radians(r); X=x+28+(-13*math.cos(a)+92*math.sin(a)); Y_=252+(-13*math.sin(a)-92*math.cos(a)); s.t(X,Y_+6,'ECFT'[i],24,W if c in(S,R) else K,'b',rot=r); s.t(x+22,274,u,16); s.t(x+22,294,t,13.5)
    s.p('M6 126H46M0 152H36',0); s.a('M14 104C34 92 56 96 72 112',2.8,R); base(s,14,256,392); cue(s,214,40,'always in this order',R,22); put(s,thermo,384,176,1.2)
@d
def boxes(s):
    def bx(x,y,w,h,c,t,z=14): s.p(f'M{x} {y}H{x+w}V{y+h}H{x}ZM{x} {y}L{x+12} {y-10}H{x+w+12}L{x+w} {y}ZM{x+w} {y}L{x+w+12} {y-10}V{y+h-10}L{x+w} {y+h}Z',1.9,f=c); s.t(x+w/2,y+h/2+5,t,z)
    bx(150,44,112,44,LS,'air',20)
    for i,t in enumerate(('plants','litter','soil')): bx(24,138+i*48,98,34,LG,t)
    for i,t in enumerate(('warm top','cold top','middle','deep')): bx(250+(i%2)*74 if i<2 else 262,138 if i<2 else 186+(i-2)*48,64 if i<2 else 112,34,LB,t,12.5 if i<2 else 14)
    s.a('M150 92L102 124',2.2); s.a('M124 128L168 96',1.8,G); s.a('M256 94L290 124',2.2); s.a('M276 128L244 96',1.8,B); s.a('M73 174V184',0) if 0 else None
    put(s,factory,206,232,1.15); s.a('M222 174V100',3,R); cue(s,204,262,'+10',R,22); s.t(204,280,'GtC a year',13.5)
    cue(s,70,40,'8 boxes',K,24); s.t(68,60,'1 + 3 + 4',17); s.t(208,318,'carbon only moves, it never disappears',15)
# ---- moirai
@d
def weave(s):
    s.p('M96 60H330V250H96Z',3,base=None); s.p('M84 50H342V66H84ZM84 244H342V260H84Z',2.2,f='#e9c79a')
    for i in range(20): s.p(f'M{106+i*11.4} 66V{244}',1,S,base=None)
    for j in range(9):
        for i in range(19): 
            if (i+j)%2==0: s.p(f'M{104+i*11.4} {150+j*10}h12v8h-12z',.7,f=[R,B,Y][(j//3+i//6)%3],off=(0,0),over=0)
    for i,(y,c) in enumerate(((84,R),(108,B),(132,Y))):
        x=[40,40,40][i]; s.o(40,60+i*76,20,f=c,w=2); s.p(f'M26 {54+i*76}C36 {48+i*76} 46 {48+i*76} 56 {54+i*76}M24 {62+i*76}C36 {56+i*76} 46 {56+i*76} 57 {62+i*76}',1.3,base=None); s.p(f'M58 {64+i*76}C80 {70+i*50} 90 {y} 112 {y}H{300-i*50}',2.2,c,base=None)
    for i,t in enumerate(('maps','tables','money')): s.t(40,98+i*76,t,15)
    s.p('M352 110L402 132M352 132L402 110',2.6,base=None); s.o(408,106,6,w=2);s.o(408,136,6,w=2); cue(s,212,38,'three threads',K,21); cue(s,214,292,'one cloth: land today',R,21)
@d
def cross(s):
    L='M70 92C110 50 176 74 220 58C270 44 330 66 344 120C356 170 320 190 330 226C300 268 220 250 180 262C130 274 70 250 62 200C56 160 50 120 70 92Z'; s.p(L,2.4,f=LY); s.c.save(); s.c.clipPath(s.area(L))
    s.p('M196 40L206 120L190 170L214 280L400 300V0Z',1.8,f=LR,off=(0,0),base=None); s.p('M30 196C90 150 140 190 196 150C250 112 290 160 400 110',9,B,base=None); s.p('M196 40L206 120L190 170L214 280',2.2,K,base=None,dash=5); s.c.restore()
    s.p('M116 120',0); cue(s,128,122,'1',K,30); cue(s,262,104,'2',K,30); cue(s,126,226,'3',K,30); cue(s,262,206,'4',K,30)
    with s.at(374,104,rot=-58): s.p('M-44 -6L8 2L8 -4L-44 -14ZM-44 12L8 2L8 8L-44 20Z',1.8,f=LS); s.o(22,-9,10,w=2.6,base=None);s.o(22,13,10,w=2.6,base=None)
    cue(s,108,38,'country × basin',R,20); s.t(210,300,'every piece is one land unit',17)
@d
def ledger(s):
    s.p('M210 92C160 70 90 70 30 88V262C90 244 160 246 210 268C260 246 330 244 390 262V88C330 70 260 70 210 92Z',2.4,base=W); s.p('M210 92V268M30 262C90 252 160 254 210 276C260 254 330 252 390 262',1.9,base=None)
    for i,(x,t,u) in enumerate(((74,'area','ha'),(160,'harvest','t'),(258,'rent','$/ha'),(344,'carbon','tC/ha'))): cue(s,x,116,t,[G,O,B,R][i],16); s.t(x,232,u,15)
    s.p('M52 150L72 138L98 150L78 164ZM52 168L72 156M60 172L84 158M70 176L92 162',1.6,f=LG); put(s,wheat,160,196,1); put(s,coin_,258,168,1.2); s.p('M326 178L336 156L352 152L364 168L356 184H336Z',1.9,f=K)
    s.p('M116 104V238M302 104V238',1.1,S,base=None); [s.p(f'M44 {244-i*0}H100',0) for i in range(1)]; cue(s,210,50,'one line per land unit',K,20); put(s,lambda q:q.p('M0 0L40 -44L48 -36L8 8L-4 12Z',1.9,f=Y),352,302,1)
# ---- gcamdata
@d
def cook(s):
    s.p('M140 150H290V232C290 256 274 262 215 262C156 262 140 256 140 232Z',2.5,f=LS); s.p('M130 150H300M140 176H118V192H140M290 176H312V192H290',2.4,base=None); s.p('M158 272C150 288 170 292 166 300M196 270C186 288 210 292 204 302M236 270C226 288 250 292 244 302M272 270C264 286 284 290 278 300',2.4,O,base=None); cue(s,215,216,'R code',K,22)
    for i,(x,y,r,t) in enumerate(((54,62,-14,'csv'),(112,92,10,'csv'),(44,126,8,'xls'))): put(s,doc,x,y,1.15,[LY,LB,LR][i],t,rot=r)
    s.a('M132 84C158 92 172 110 178 140',2.6,R); s.a('M252 140C256 106 276 92 300 88',2.6,G)
    for i,c in enumerate((G,B,V)): s.p(f'M{318+i*14} {58+i*26}H{376+i*14}V{100+i*26}H{318+i*14}Z',2,f=c); s.t(347+i*14,85+i*26,'<XML>',14.5,W)
    for x in(190,214,238): s.p(f'M{x} 142C{x-6} 132 {x+6} 126 {x} 114',1.5,S,base=None)
    cue(s,76,178,'messy in',K,18); cue(s,352,186,'tidy out',G,18)
@d
def line(s):
    s.p('M16 196H404V214H16Z',2.2,f=LS); [s.o(28+i*33,205,5,w=1.4) for i in range(12)]; s.p('M22 214V270M398 214V270M196 214V270',2.2,base=None)
    X=(52,148,244,346)
    for i in range(3):
        x=X[i]+48; s.p(f'M{x-16} 74H{x+16}V104H{x-16}ZM{x-4} 104V134H{x+4}V104M{x-12} 134H{x+12}L{x+8} 148H{x-8}Z',2,f=[R,B,G][i]); s.t(x,95,str(i+1),20,W,'b'); s.a(f'M{x-16} 182H{x+16}',1.8)
    s.p('M34 190C26 170 44 156 58 162C74 160 78 186 66 194C54 198 38 198 34 190Z',2,f='#d9a86a'); [s.dot(x,y,1.2) for x,y in((46,174),(58,180),(64,170))]
    [s.p(f'M{126+i*12} 192V160h9v32z',1.7,f=LY) for i in range(4)]; [s.p(f'M{222+i*9} {190-(i%2)*4}V158h6v{32-(i%2)*4}z',1.5,f=Y) for i in range(5)]; s.p('M316 192H376L366 166H326Z',2,f=R); [s.p(f'M{330+i*8} 166V146h6v20z',1.3,f=Y) for i in range(5)]
    s.p('M52 74H404',0); cue(s,210,44,'many small steps',R,23); s.t(52,240,'raw',17); s.t(148,240,'chunk',17);s.t(244,240,'chunk',17);s.t(346,240,'ready',17); s.t(210,296,'so every number can be traced back',16)
@d
def nosalt(s):
    s.o(210,244,118,26,f=LB,w=2.3); s.o(210,240,80,16,w=1.5); s.p('M170 236C160 204 260 204 250 236Z',2,f=Y); s.t(211,232,'<XML>',15)
    with s.at(218,120,rot=158): s.p('M-22 34L-16 -24H16L22 34Z',2.2,f=W); s.p('M-16 -24C-14 -42 14 -42 16 -24Z',2.2,f=LS); [s.dot(x,-33,1.5) for x in(-6,0,6)]
    for x,y in((196,172),(206,184),(190,190),(202,198),(214,176)): s.dot(x,y,1.8)
    s.o(210,126,84,w=6,c=R,base=None); s.p('M151 67L269 185',6,R,base=None); s.p('M320 96H398V176H320Z',2.1,f=LY); s.p('M320 96L308 104V184L320 176M332 116H386M332 132H386M332 148H370',1.6,base=None); s.a('M352 190C346 214 330 222 322 230',0) if 0 else None
    cue(s,62,120,'not here',R,20); cue(s,360,88,'here',G,20); s.t(358,198,'the recipe',16)
# ---- MACRO
@d
def shop(s):
    s.p('M108 232H312L328 268H92Z',2.3,f='#e9c79a'); s.o(210,146,98,f='#eef5fe',w=2.6); s.p('M130 200C180 216 240 216 290 200',1.8,base=None)
    for x,h,w,c in((142,46,20,LR),(164,74,22,LY),(188,100,24,LB),(214,64,22,LG),(238,86,22,LV),(262,42,20,LR)): s.p(f'M{x} 204V{204-h}H{x+w}V204Z',1.9,f=c); s.p(''.join(f'M{x+5} {200-h+j*14}h4M{x+w-9} {200-h+j*14}h4' for j in range(1,h//14)),1.5,base=None)
    put(s,pylon,148,160,.5); s.p('M148 96C160 72 184 62 200 60',1.6,S,base=None); s.p('M190 246H230V254H190Z',1.9,f=K); put(s,coin_,210,236,.95) ; cue(s,210,34,'whole economy, one shop',R,20); s.t(210,296,'work + machines + energy = everything',16)
@d
def seesaw(s):
    s.p('M210 262L186 214H234Z',2.2,f=LS); s.p('M60 264L362 158',5,base=None); s.p('M340 62H384V150H340Z',2.1,f=R); s.p('M346 70H378V90H346Z',1.6); s.t(362,86,'$$$',13); s.p('M384 84C402 84 394 120 400 128',2.2,base=None); s.a('M330 138V84',2.8,R)
    s.p('M44 262V232M88 250V220',0); put(s,car,92,246,.72,B,rot=-19); put(s,bolt,128,216,1.1); s.a('M44 168V222',2.8,B); base(s,30,272,360); cue(s,318,44,'price up',R,22); cue(s,92,148,'use down',B,22); s.t(210,300,'how far? the elasticity tells',16)
@d
def shake(s):
    s.p('M54 44V214H396',2,base=None); P=[(70,64),(128,148),(186,112),(244,138),(302,124),(370,130)]; s.p('M70 64L128 148L186 112L244 138L302 124L370 130',2.8,R,base=None); [s.o(x,y,5,f=Y,w=1.8) for x,y in P]; s.p('M60 129H396',1.3,S,base=None,dash=3)
    s.t(92,62,'100',16,an='s'); s.t(128,172,'80',16); pass
    s.p('M232 262H262L284 254L300 262L330 262V292H298L282 300L262 292H232Z',0); 
    put(s,phone,134,272,1.3,R); put(s,phone,286,272,1.3,G); s.a('M170 264H246',2.2); s.a('M250 282H174',2.2); s.t(134,312,'MACRO',15); s.t(286,312,'MESSAGEix',15); s.t(210,254,'price',15); s.t(210,302,'demand',15); cue(s,284,62,'call, answer, repeat',K,19); cue(s,330,162,'agreed!',R,20)
# ---- GLOBIOM
@d
def suitcase(s):
    s.p('M66 178H354V282H66Z',2.5,f='#b9793f'); s.p('M66 178L40 108H380L354 178Z',2.3,f='#e9c79a'); s.p('M180 282V294H240V282M104 178V282M316 178V282',2.2,base=None); s.p('M96 212h16v20h-16zM308 212h16v20h-16z',1.8,f=Y)
    put(s,tree,106,172,1.45); put(s,pine,148,172,1.25); [put(s,wheat,188+i*18,174,1.2) for i in range(4)]; put(s,cowhead,290,142,1.5); put(s,bolt,346,140,1.4)
    for x,t in((124,'forest'),(214,'food'),(290,'animals'),(352,'fuel')): s.t(x,[86,86,80,104][[124,214,290,352].index(x)],t,15)
    cue(s,210,44,'all land, packed',R,23); cue(s,210,240,'GLOBIOM',W,22); 
@d
def buffet(s):
    s.p('M34 92H386V286H34Z',2.5,f='#33363f'); 
    for i,(v,t,f,k) in enumerate(((.25,'A',tree,.95),(.7,'B',wheat,.95),(.45,'C',None,1),(.1,'D',bolt,1))):
        x=82+i*85; s.p(f'M{x-5} 150H{x+5}V266H{x-5}Z',1.4,c=W,f=K); y=258-v*100; s.p(f'M{x-19} {y-8}H{x+19}V{y+8}H{x-19}Z',2,f=[G,Y,O,R][i]); s.p(f'M{x-17} {y}H{x+17}',1.4,base=None); [s.p(f'M{x+12} {160+j*20}h7',1,S,base=None) for j in range(6)]
        s.o(x,112,22,w=1.9,f=LS); (put(s,f,x,[128,0,0,112][i] if f is not wheat else 132,k*.8) if f else put(s,cowhead,x,122,.72)); s.t(x-28,272,f'{int(v*100)}%',13,W) if 0 else None
    cue(s,210,38,'mix the recordings',R,23); s.t(210,312,'an emulator',18)
@d
def encore(s):
    s.p('M0 0H420V22H0Z',0,f=R,off=(0,0)); s.p('M70 20L150 250H272L206 20Z',0,f=LY,off=(0,0)) if 0 else s.p('M196 26L120 262H300L224 26Z',0,f=LY,off=(0,0)); s.p('M194 20H226L222 36H198Z',2,f=K)
    for a,b in((8,76),(412,344)): 
        k=1 if a<b else -1; s.p(f'M{a} 20C{a+k*10} 120 {a+k*6} 200 {a} 270H{b-k*14}C{b} 200 {b-k*4} 120 {b} 20Z',2.3,f=R); [s.p(f'M{a+k*(14+i*14)} 24C{a+k*(18+i*15)} 120 {a+k*(12+i*13)} 200 {a+k*(10+i*12)} 266',1.3,base=None) for i in range(4)]
    s.p('M0 20H420M10 272H410',2.4,base=None); put(s,cowhead,210,174,2.3); s.p('M182 190C176 220 170 246 164 268H256C250 246 244 220 238 190C226 200 194 200 182 190Z',2.2,f=V); s.p('M268 110V90L286 84V104M268 112a',0) if 0 else None
    for x,y in((276,112),(138,104),(292,160)): s.o(x,y,5,4,f=K); s.p(f'M{x+4} {y}V{y-22}L{x+14} {y-18}',2,base=None)
    cue(s,210,302,'once more, in full',R,23)
# ---- GAINS
@d
def nose(s):
    s.p('M210 52C276 52 304 96 300 146C298 182 284 206 262 222H158C136 206 122 182 120 146C116 96 144 52 210 52Z',2.6,f=LS); s.o(172,128,31,34,f=LB,w=2.4); s.o(248,128,31,34,f=LB,w=2.4); s.p('M156 112L168 104M232 112L244 104',2,W,base=None)
    s.p('M184 178H236L244 214C244 236 176 236 176 214Z',2.3,f=S); s.p('M192 196H228M190 206H230M192 216H228',1.8,base=None)
    for x,c,t,k in((122,V,'SO₂',-1),(298,K,'CO₂',1)): s.o(x,222,33,w=2.5,f=c); s.o(x,222,24,w=1.5,c=W,base=None); s.t(x,228,t,17,W)
    s.p('M128 84C96 66 84 60 70 62M292 84C324 66 336 60 350 62',2.4,base=None); 
    for x,c in((36,V),(46,V),(374,K),(384,K)): s.p(f'M{x} 292C{x-16} 276 {x+16} 262 {x} 244C{x-14} 228 {x+14} 214 {x+2} 196',2.2,c,base=None)
    cue(s,64,170,'local harm',V,17); cue(s,362,170,'climate',K,17); cue(s,210,296,'two filters, two problems',R,20)
@d
def labels(s):
    put(s,car,150,232,2.1,LS); s.p('M52 212H30V218H52',2.2,f=K); put(s,smoke,20,208,1,K); put(s,smoke,34,202,.8,S)
    s.p('M226 170C250 150 262 142 276 130',1.8,base=None); s.p('M270 116L296 92H396V176H296L270 150Z',2.4,f=Y); s.o(286,132,5,w=1.8); s.t(346,124,'... g NOx',17); s.p('M304 134H388',1.5,base=None); s.t(346,154,'per km',17)
    base(s,20,236,300); cue(s,150,54,'every machine',K,22); cue(s,150,80,'has a label',R,22); s.t(210,274,'dirt = label × how much you use it',17)
@d
def lungs(s):
    s.p('M206 50H222V112H206Z',2.1,f=LS); s.p('M200 118C186 92 158 92 140 118C112 158 104 210 112 244C130 262 176 250 196 226C204 200 204 150 200 118Z',2.5,f=LR); s.p('M228 118C242 92 270 92 288 118C316 158 324 210 316 244C298 262 252 250 232 226C224 200 224 150 228 118Z',2.5,f=LS,h=1,ha=40,hg=7,hc=S)
    for k in(-1,1):
        q=lambda x:214+k*x; s.p(f'M214 112C{q(6)} 126 {q(24)} 134 {q(40)} 150M{q(40)} 150C{q(56)} 160 {q(66)} 176 {q(74)} 198M{q(40)} 150C{q(44)} 176 {q(44)} 196 {q(38)} 216M{q(56)} 168C{q(60)} 190 {q(60)} 208 {q(62)} 228M{q(30)} 142C{q(46)} 134 {q(58)} 128 {q(64)} 126',2.2,K if k>0 else R,base=None); [s.o(q(x),y,4,f=G if k<0 else K,w=1.3) for x,y in((76,202),(37,221),(63,233),(68,125))]
    put(s,factory,372,262,1.1); put(s,smoke,388,210,1,K); put(s,tree,52,262,1.3); cue(s,68,140,'clean plan',G,18); cue(s,364,120,'dirty plan',K,18); cue(s,214,36,'who breathes easier?',R,21); s.t(214,300,'worked out afterwards, from the results',16)
# ---- MAGICC
@d
def hat(s):
    s.p('M140 158L154 262C154 276 266 276 266 262L280 158Z',2.5,f=K); s.p('M150 232C190 244 230 244 270 232L268 250C230 260 190 260 152 250Z',1.8,f=R); s.o(210,156,104,18,f=K,w=2.5); s.o(210,153,66,10,f='#44485a',w=1.6)
    with s.at(210,152): s.p('M-15 0V-94C-15 -110 15 -110 15 -94V0Z',2.3); s.p('M-5 0V-56H5V0Z',0,f=R,off=(0,0)); [s.p(f'M15 {-20-i*15}h-9',1.6,base=None) for i in range(6)]
    for x,y,t in((52,70,'CO₂'),(40,112,'CH₄'),(66,148,'N₂O')): s.t(x,y,t,18)
    s.a('M84 80C120 84 140 110 148 138',2.6,R); s.a('M240 84C280 66 310 76 330 92',2.6,R); cue(s,360,122,'+1.8 °C',R,24); s.t(362,142,'(2 in 3 chance)',13); s.p('M300 46L306 34M318 52L330 44M292 62L282 56',0)
    cue(s,210,304,'all gases in, degrees out',K,20)
@d
def same(s):
    put(s,stall,62,266,1.1); put(s,tower,362,268,1.15,LG,74)
    for x in(168,252): put(s,thermo,x,214,2.1)
    s.p('M94 252C120 262 146 256 160 236M344 252C310 262 274 256 260 236',2,base=None); cue(s,210,172,'=',R,50); cue(s,160,288,'Hector',K,19); cue(s,262,288,'MAGICC',K,19); s.t(62,292,'souq',16); s.t(364,292,'tower',16); cue(s,210,46,'same job, other house',R,22); s.p('M14 268H104M326 268H406',1.8,base=None)
@d
def after(s):
    s.p('M234 60V270M330 60V270',2.4,base=None); s.p('M234 60H330V92H234Z',2.2)
    for i in range(6):
        for j in range(2):
            if (i+j)%2==0: s.p(f'M{234+i*16} {60+j*16}h16v16h-16z',.6,f=K,off=(0,0),over=0)
    put(s,doc,374,208,1.9,LG); s.t(374,158,'plan',18); s.p('M352 262',0); s.o(374,178,0.1,w=0); s.p('M360 246L356 270M388 246L394 270',2.2,base=None); put(s,thermo,126,178,1.3)
    s.p('M66 232C66 180 180 176 186 232Z',2.4,f=G); s.p('M100 228L112 200H140L154 228M112 200L100 190M140 200L152 190',1.7,base=None); s.p('M186 226C196 206 220 208 220 222C220 234 200 238 184 234',2.2,f=LG,base=None); s.dot(210,219,1.7); s.p('M84 234V256H98V236M150 236V256H164V234M66 232L50 240',2.2,base=None)
    base(s,20,271,390); [s.p(f'M{30+i*0} {236+i*12}H{44}',0) for i in range(1)]; cue(s,108,48,'temperature',R,19); cue(s,108,72,'comes last',R,19); s.t(210,302,'too warm? shrink the budget, run again',16)
# ---- ixmp
@d
def shelf(s):
    s.p('M30 74H390V86H30Z',2.3,f='#b9793f'); s.p('M20 40C60 62 120 50 210 56C300 50 360 62 400 40',0)
    for i,c in enumerate((R,B,Y,G,V,O)):
        x=62+i*59; s.p(f'M{x-12} 86C{x-12} 100 {x+12} 100 {x+12} 86',1.8,base=None); s.p(f'M{x-22} 98H{x+22}V206H{x-22}Z',2.2,f=c); s.p(f'M{x-22} 190H{x+22}M{x-13} 116H{x+13}V142H{x-13}Z',1.6); s.p(f'M{x-8} 125H{x+8}M{x-8} 133H{x+4}',1.2,base=None); s.p(f'M{x-22} 206L{x-15} 214L{x-8} 206L{x} 214L{x+8} 206L{x+15} 214L{x+22} 206',1.6,base=None)
    for x,t in((92,'data'),(210,'scenario'),(328,'result')): s.o(x,254,46,20,f=LY,w=2); s.t(x,260,t,18)
    cue(s,151,262,'+',R,26); cue(s,269,262,'+',R,26); cue(s,210,44,'hung up safe in the cellar',R,20)
@d
def three(s):
    s.p('M136 128C136 40 284 40 284 128V152H258V130C258 76 162 76 162 130V152H136Z',2.5,f=S); s.p('M98 150H322V262H98Z',2.7,f=Y)
    for i,t in enumerate(('model','scenario','v 3')): x=136+i*74; s.p(f'M{x-33} 172H{x+33}V240H{x-33}Z',2.1,f=W); s.p(f'M{x-33} 190H{x+33}M{x-33} 222H{x+33}',1.1,S,base=None); s.t(x,212,t,16); s.a(f'M{x} 186V177',1.3,hd=4); s.a(f'M{x} 226V235',1.3,hd=4)
    cue(s,210,36,'three words open it',R,22); put(s,lambda q:q.p('M0 0C0 -14 20 -14 20 0C20 10 8 12 4 6L-26 30L-32 24L-28 18L-36 14Z',0),370,200)
@d
def clone(s):
    s.p('M128 146H292V256H128Z',2.5,f=LS); s.p('M118 122H302V146H118Z',2.4,f=K); s.p('M140 164H196V184H140Z',1.8,f=LB); [s.o(216+i*16,174,5,f=[R,Y,G][i],w=1.5) for i in range(3)]; s.p('M128 210H110V218H128M292 210H326',2.2,base=None)
    s.p('M14 84H104V166H14Z',2.2); put(s,camel,54,158,.68,'#ecc98f'); s.a('M106 104C120 92 136 96 148 114',2.6,R)
    for i,c in enumerate((B,G)): s.p(f'M{304+i*14} {166+i*34}H{394+i*14}V{230+i*34}H{304+i*14}Z',2.1); put(s,camel,344+i*14,224+i*34,.56,[LB,LG][i])
    cue(s,58,188,'v1',K,20); s.t(58,206,'stays as it was',13.5); cue(s,300,106,'copy first',R,23); s.t(300,128,'then change the copy',0.1) if 0 else None; s.t(206,290,'then change only the copy',17)
def run(names=None):
    for n in names or D:
        s=Pen(n); 
        try: D[n](s); s.save(f'out/{n}.png')
        except Exception as x: import traceback; print('FAIL',n,traceback.format_exc()[-260:])
if __name__=='__main__': import sys,os; os.makedirs('out',exist_ok=True); run(sys.argv[1:])
