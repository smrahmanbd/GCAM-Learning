from mem import *; import mem
X={}
def w(f): X[f.__name__]=f; return f
def fork(s,*a): pass
def steam(s,x,y): put(s,smoke,x,y,.8)
@w
def w01(s):
    base(s,16,206,608); put(s,who,70,204,1.25,'w',V); put(s,who,112,204,1.25,'m',W,arm='M-10 -62C-17 -54 -18 -44 -15 -36M10 -62C18 -60 26 -64 34 -70')
    for x,c,t in((214,R,'petrol'),(330,Y,'hybrid'),(446,G,'electric')): put(s,car,x,204,1,c); s.t(x,224,t,15)
    s.a('M214 146C240 84 300 64 380 62',1.8,S,dash=4) if 0 else None
    P=[(300,coin_,Y),(366,bolt,Y),(432,wheat,Y),(498,drop,B),(564,thermo,R)]
    for i,(x,f,c) in enumerate(P):
        s.o(x,64,25,f=[LY,LY,LG,LB,LR][i]); put(s,f,x,[64,64,86,64,80][i],[.9,1,.85,.95,.75][i],c); i and s.p(f'M{P[i-1][0]+27} 64H{x-27}',1.8,base=None)
    s.a('M330 150C320 126 306 108 302 96',2.2,R); cue(s,150,54,'one car...',K,24); cue(s,556,150,'five systems',R,19)
@w
def w02(s):
    for i,(x,c,f,cc) in enumerate(((96,LY,coin_,Y),(208,LR,bolt,Y),(320,LG,wheat,Y),(432,LB,drop,B),(544,LR,thermo,R))):
        wheel(s,x,[112,100,112,100,112][i],50,c); put(s,f,x,[112,100,138,100,130][i],[1.1,1.3,1,1.15,.95][i],cc)
        s.t(x,[190,178,190,178,190][i],['economy','energy','land','water','climate'][i],17)
    s.a('M34 84C40 50 70 42 100 46',2.6,R); cue(s,320,222,'turn one, turn all',R,21)
@w
def w03(s):
    s.p('M16 196H624',2.2,base=None); s.p('M146 176L330 150V196L146 188Z',0,f=LY,off=(0,0)); put(s,car,106,196,1.15,R); [s.t(x,220,t,15) for x,t in((106,'2025'),(230,'2030'),(360,'2050'),(480,'2075'),(600,'2100'))]; cue(s,214,130,'short lights',K,18); s.t(390,150,'?',34,S,'b')
    s.p('M520 62L16 30V120L520 78Z',0,f=LY,off=(0,0)) ; put(s,tower,560,196,1.15,LG,74); s.p('M524 62L16 30M524 78L16 120',1.3,Y,base=None); cue(s,250,82,'sees the whole road',R,21)
@w
def w04(s):
    base(s,16,208,608); put(s,stall,90,206,1.5,R); put(s,stall,552,206,1.5,B); put(s,who,166,206,1,'m',W); put(s,who,474,206,1,'w',G)
    s.p('M226 40V190H412',2.1,base=None); s.p('M240 62L398 180',3.2,R,base=None); s.p('M240 180L398 62',3.2,B,base=None); s.o(319,121,8,f=Y,w=2.2); s.p('M226 121H310M319 130V190',1.3,S,base=None,dash=3); s.t(404,60,'supply',15,an='s'); s.t(388,164,'demand',15,an='s'); s.t(214,126,'P',18,R,'b'); cue(s,319,28,'nobody decides the price',K,18)
@w
def w05(s):
    put(s,lambda q:(q.p('M0 0',0) if 0 else None),0,0)
    for i in range(5): put(s,who,40+i*26,196+(i%2)*6,.9,['m','w','p','w','m'][i],[W,V,O,B,W][i])
    for y0,y1,hh,c,t,y in((112,62,44,R,'55%',62),(146,126,24,Y,'28%',128),(165,182,14,G,'16%',182)): s.p(f'M182 {y0}C290 {y0} 300 {y1-hh/2} 420 {y1-hh/2}V{y1+hh/2}C300 {y1+hh/2} 290 {y0+hh*.7} 182 {y0+hh*.7}Z',2,f=c); put(s,car,500,y+18,.85,c); cue(s,590,y+12,t,K,23)
    cue(s,206,44,'same prices,',K,20); cue(s,206,68,'different choices',R,20)
@w
def w06(s):
    s.p('M60 24V196H612',2.2,base=None); pal=['#b9bdc7',LY,'#ffb98a',LG,G]
    import math as m
    yr=[1990,2005,2015,2025,2035]; prev=[0]*19
    for k in range(5):
        cur=[]
        for i in range(19):
            t=1990+i*4; v=0
            if t>=yr[k]-6: a=t-yr[k]; v=34*min(1,(a+6)/8)/(1+m.exp((a-26)/5))
            cur.append(prev[i]+v)
        X_=[60+i*29 for i in range(19)]; d='M'+'L'.join(f'{x:.0f} {194-c:.0f}' for x,c in zip(X_,cur))+'L'+'L'.join(f'{x:.0f} {194-c:.0f}' for x,c in list(zip(X_,prev))[::-1])+'Z'; s.p(d,1.7,f=pal[k],off=(0,0)); prev=cur
    [s.t(x,216,t,15) for x,t in((70,'1990'),(190,'2006'),(306,'2022'),(422,'2038'),(560,'2054'))]; cue(s,170,58,'old layers fade slowly',R,20); s.t(30,110,'stock',16,rot=-90)
    with s.at(560,92,1.15): s.p('M-46 -10V-44H12V-10ZM12 -34H32C38 -28 40 -22 40 -10H12Z',2,f=LR); s.p('M17 -29H29L33 -21H17Z',1.4); [s.o(q,-8,8.5,w=2) for q in(-28,24)]; s.t(-17,-22,'1990',13)
@w
def w07(s):
    s.p('M30 92H610V122H30Z',2.1,f=LG); s.p('M30 122H610V160H30Z',2.1,f='#e7cfa0',h=1,ha=30,hg=10,hc='#a77b3a'); s.p('M30 160H610V200H30Z',2.1,f='#9cc4f5')
    for x in range(52,200,18): put(s,wheat,x,92,.95)
    [put(s,f,x,92,1.15) for f,x in((tree,246),(pine,282),(tree,322),(pine,360))]; [put(s,bolt,x,70,.8,O) for x in(420,452,484)]; [s.p(f'M{x} 92V80',1.6,G,base=None) for x in(420,452,484)]; put(s,house,560,92,1.1)
    for x,t in((124,'food'),(302,'forest'),(452,'fuel'),(560,'city')): cue(s,x,113,t,K,15)
    s.t(320,147,'soil and its carbon',16,halo=1); s.t(320,186,'groundwater',16); cue(s,490,22,'one piece of land,',K,19); cue(s,490,45,'many uses',R,19); s.p('M400 190V60',0)
@w
def w08(s):
    s.p('M20 190L110 66L170 130L230 60L330 150L420 168H620V204H20Z',2.3,f=LG); s.p('M212 82L230 60L246 76L236 74L228 84Z',1.6,f=W); put(s,cloud,120,38,1.2); s.p('M100 56L92 76M122 58L114 78M144 56L136 76',1.8,B,base=None)
    s.p('M228 96C240 130 280 130 300 156C360 172 460 166 560 190H600V204H500C440 190 340 190 284 172C250 160 226 130 222 98Z',1.9,f=B); s.a('M330 128C336 100 330 84 326 66',2.4,O,dash=4); s.t(346,92,'back to the sky',15,an='s'); [put(s,house,470+i*40,158,.7) for i in range(2)]; [put(s,wheat,400+i*13,158,.55) for i in range(4)]
    s.p('M566 100V186',2.2,base=None); [s.p(f'M566 {110+i*14}h10',1.5,base=None) for i in range(6)]; s.t(590,96,'km³',15); cue(s,470,40,'count every drop',R,22)
@w
def w09(s):
    s.p('M20 92H150V118H20Z',2.2,f='#9cc4f5'); 
    for i,(x,y,f,k,t) in enumerate(((250,46,house,.9,'homes'),(330,178,wheat,.9,'crops'),(400,46,bolt,1,'power'),(480,178,cowhead,.85,'animals'),(560,46,None,1,'factories'))):
        s.p(f'M150 105H{x-40+18}',0); s.p(f'M{x} 105V{y+ (34 if y<100 else -34)}',5,'#5b9be8',base=None)
    s.p('M150 105H600',7,'#5b9be8',base=None)
    for i,(x,y,f,k,t) in enumerate(((250,46,house,.9,'homes'),(330,166,wheat,.9,'crops'),(400,46,bolt,1,'power'),(480,166,cowhead,.85,'animals'),(560,46,None,1,'factories'))):
        s.o(x,y,31,f=[LR,LG,LY,'#ffe1c7',LV][i],w=2.1)
        if f: put(s,f,x,y+{house:15,wheat:22,bolt:0,cowhead:12}[f],k)
        else: wheel(s,x,y,17,V)
    s.t(86,112,'10 km³',18); cue(s,96,62,'one pipe',K,21); cue(s,144,186,'whose tap, which month?',R,18)
@w
def w10(s):
    for j in range(5):
        for i in range(15): x=34+i*30+j*12; y=66+j*26; c=Y if (i<4+j%2) else (G if i>11-j%3 else LG); s.p(f'M{x} {y}H{x+30}L{x+42} {y+26}H{x+12}Z',1.2,f=c,off=(0,0),over=.4)
    for i in range(4): s.p(f'M{34+(5+i%2)*30+i*12} {66+i*26}h30l12 26h-30z',2,f=O,off=(0,0))
    s.a('M130 44C160 26 200 28 222 56',2.6,R); cue(s,76,46,'fill',K,22); cue(s,284,44,'then spread',R,22); put(s,globe,586,58,.8,40); s.p('M560 88L520 120M604 96L568 200',1.2,S,base=None,dash=3); s.t(586,118,'5 km cells',15)
@w
def w11(s):
    base(s,16,200,608); put(s,factory,64,198,1.3,LS); put(s,smoke,92,134,1,K); s.a('M130 130H176',2.6)
    s.p('M196 76V190H300V76',2.3,base=None); s.p('M198 120C220 114 260 126 298 118V188H198Z',0,f=LS,off=(0,0)); s.t(248,160,'CO₂',19); s.a('M316 130H362',2.6)
    put(s,globe,424,134,1,38); s.p('M372 134C372 64 476 64 476 134',2.4,O,base=None); s.a('M400 62L412 84',2,O);s.a('M424 54V78',2,O);s.a('M448 62L436 84',2,O); s.a('M492 130H536',2.6); put(s,thermo,582,178,2,R)
    for x,t in((70,'emissions'),(248,'in the air'),(424,'trapped heat'),(582,'warming')): s.t(x,220,t,16)
    cue(s,260,40,'smoke becomes degrees',R,22)
@w
def w12(s):
    for i,(t,c) in enumerate((('map',R),('table',B),('money',Y))): s.o(60,46+i*66,23,f=c,w=2); s.p(f'M44 {40+i*66}C54 {32+i*66} 68 {32+i*66} 78 {40+i*66}M40 {50+i*66}C54 {42+i*66} 70 {42+i*66} 82 {50+i*66}',1.3,base=None); s.p(f'M84 {46+i*66}C160 {46+i*66} 170 {96+i*18} 236 {96+i*18}',2.6,c,base=None); s.t(118,36+i*66,t,16)
    s.p('M236 50H256V188H236ZM470 50H490V188H470Z',2.1,f='#e9c79a')
    for j in range(9):
        for i in range(15):
            if (i+j)%2==0: s.p(f'M{258+i*14} {62+j*13}h14v11h-14z',.7,f=[R,B,Y][(i//5+j//3)%3],off=(0,0),over=0)
    put(s,doc,560,110,2.4,LG); s.a('M496 110H520',2.4); s.t(560,178,'land ledger',17); cue(s,362,30,'weave what disagrees',R,20); 
@w
def w13(s):
    s.p('M20 158H620V176H20Z',2.2,f=LS); [s.o(36+i*35,167,5,w=1.3) for i in range(17)]; put(s,doc,66,138,1.1,LY,'csv',rot=-6)
    for i,c in enumerate((R,B,G,O)): x=150+i*104; s.p(f'M{x-18} 40H{x+18}V72H{x-18}ZM{x-4} 72V100H{x+4}V72M{x-13} 100H{x+13}L{x+8} 116H{x-8}Z',2,f=c); s.t(x,63,str(i+1),20,W,'b'); s.a(f'M{x-22} 142H{x+22}',1.8)
    for i in range(3): x=202+i*104; s.r(x-14,128,28,28,w=1.8,f=[LY,LG,LB][i])
    s.p('M536 116H606V156H536Z',2.1,f=V); s.t(571,142,'<XML>',17,W); cue(s,320,24,'small steps, in order',R,21); s.t(66,204,'raw',17); s.t(320,204,'the kitchen behind the souq',17); s.t(571,204,'served',17)
@w
def w14(s):
    s.p('M20 206C160 200 220 150 320 140C420 150 480 200 620 206',2.2,f=None,base=None); put(s,tower,320,142,.95,LG,60); s.p('M60 60H200V160H60Z',2.1); s.p('M76 150V74M76 146H190',1.6,base=None); s.p('M84 90L150 84L180 112L168 138L104 140Z',1.9,f=LG); s.o(104,140,6,w=2.2,c=R,base=None); s.t(130,178,'all limits',16)
    for i,(h,c) in enumerate(((74,S),(52,Y),(30,G))): s.p(f'M{452+i*48} 162V{162-h}H{488+i*48}V162Z',2,f=c); put(s,coin_,470+i*48,150-h,.7)
    s.a('M462 60C510 62 560 84 580 108',2.4,R); cue(s,320,34,'find the cheapest plan',R,22)
@w
def w15(s):
    base(s,16,186,608); put(s,barrel,46,184,1.1,K); put(s,factory,140,184,1.25); put(s,turbine,222,184,1.25); put(s,pylon,310,184,1.5); put(s,pylon,400,184,1.5); put(s,house,494,184,1.5); put(s,car,588,184,.72,G)
    s.p('M334 122C350 134 366 134 378 122M424 122C440 136 458 142 478 150',1.5,base=None); [s.a(f'M{a} 60H{b}',2.4,R) for a,b in((74,120),(226,304),(404,446),(546,566))]
    for x,t in((46,'dig'),(180,'make'),(356,'carry'),(498,'plug in'),(592,'go')): cue(s,x,66,t,K,17)
    cue(s,320,218,'buy it, own it, use it',R,20)
@w
def w16(s):
    put(s,tower,70,206,1.2,LG,74); put(s,phone,180,150,1.6,G); put(s,phone,420,150,1.6,R); s.a('M224 128C270 96 330 96 374 124',2.6,B); s.a('M374 164C330 192 270 192 224 166',2.6,R); cue(s,300,90,'price',B,21); cue(s,300,208,'how much',R,21)
    for i,h in enumerate((46,74,98,62)): s.p(f'M{498+i*28} 206V{206-h}h24V206Z',2,f=[LR,LY,LB,LG][i]); s.p(''.join(f'M{504+i*28} {212-h+j*14}h4m6 0h4' for j in range(1,h//14)),1.4,base=None)
    base(s,20,206,110); base(s,480,206,140); cue(s,300,34,'the economy answers back',K,20)
@w
def w17(s):
    base(s,16,202,608); [put(s,tree,50+i*44,200,1.3) for i in range(3)]; put(s,cowhead,202,180,1.5); [put(s,wheat,252+i*17,200,1.3) for i in range(5)]; s.p('M370 130H470V202H370ZM370 130L384 112H484L470 130M470 130L484 112V186L470 202',2.1,f='#b9793f'); put(s,bolt,420,166,1.6); s.a('M492 150H538',2.6,R); put(s,tower,582,202,1.05,LG,64)
    for x,t in((92,'forest'),(202,'animals'),(286,'food')): s.t(x,222,t,16)
    s.t(424,222,'biomass',16); cue(s,250,52,'how much can land spare?',R,22)
@w
def w18(s):
    base(s,16,204,608); s.p('M250 204L262 92H302L314 204Z',2.4,f=LS); s.p('M244 104H320V128H244Z',2.2,f=Y,h=1,ha=60,hg=6); s.t(372,122,'filter',17); s.a('M352 117H326',1.8)
    s.a('M268 82C240 50 190 56 150 92',3,V); s.a('M296 82C330 44 420 40 500 56',3,K); cue(s,196,44,'SO₂',V,21); cue(s,398,30,'CO₂',K,21)
    with s.at(-38,30,.62): D['_l'](s) if '_l' in D else None
    for k in(-1,1): s.p(f'M{96+k*5} 118C{96+k*14} 92 {96+k*38} 98 {96+k*46} 132C{96+k*52} 168 {96+k*48} 186 {96+k*34} 188C{96+k*12} 184 {96+k*6} 160 {96+k*5} 118Z',2.2,f=LR); s.p(f'M96 110C{96+k*14} 130 {96+k*26} 136 {96+k*30} 160M{96+k*18} 132C{96+k*16} 150 {96+k*18} 164 {96+k*20} 172',1.6,R,base=None)
    s.p('M93 84H99V112H93Z',1.8); put(s,globe,560,112,1,40); s.p('M506 112C506 40 614 40 614 112',2.2,O,base=None); s.t(96,222,'next door',16); s.t(560,180,'everywhere',16); cue(s,328,226,'two kinds of dirt',R,19)
@w
def w19(s):
    P=[(90,'budget',LY),(230,'plan',LG),(370,'emissions',LS)]
    for i,(x,t,c) in enumerate(P): s.p(f'M{x-52} 84H{x+52}V140H{x-52}Z',2.3,f=c); s.t(x,118,t,19); s.a(f'M{x+56} 112H{x+84}',2.4)
    put(s,thermo,512,160,2.3,R); s.a('M500 184C400 222 170 222 96 150',2.6,R); cue(s,300,190,'too warm? try again',R,20); cue(s,584,84,'2 °C?',K,24); cue(s,230,44,'check at the end',K,21)
@w
def w20(s):
    s.p('M16 40H240L300 92V204H624',2.4,base=None) ; [s.p(f'M{240+i*16} {40+i*14}V{54+i*14}H{256+i*16}',2,base=None) for i in range(0)]; s.p('M180 40V62H206V84H232V106H258V128H284V150H310V172H336V204',2.4,base=None); put(s,who,196,62,.0001) if 0 else None; put(s,who,245,106,.82,'w',V,arm='M-10 -62C-17 -54 -18 -44 -15 -36M10 -62C18 -58 24 -56 30 -58')
    s.p('M276 54H288V70H276Z',1.8,f=Y); s.p('M360 104H612M360 156H612M360 204H612M360 52H612V204M360 52V204',2.4,base=None)
    for j in range(3):
        for i in range(10): h=[36,40,32,38,42][(i*3+j)%5]; s.p(f'M{368+i*24} {[104,156,204][j]}v-{h}h18v{h}z',1.8,f=[R,B,Y,G,V,O,LS][(i+j*2)%7])
    cue(s,96,120,'every plan,',K,20); cue(s,96,146,'every version',R,20); s.t(96,172,'in the cellar',17)
@w
def w21(s):
    s.p('M280 228C284 170 210 138 130 128M360 228C356 170 430 138 516 128M136 106C240 112 300 130 320 166C340 130 400 112 510 106',2.2,base=None); s.p('M320 226C322 190 310 168 298 156M320 226',0); put(s,stall,76,120,1.15,R); put(s,tower,566,120,.8,LG,60)
    s.p('M316 158V52H324V158Z',2,f='#b9793f'); s.p('M316 62H226L210 78L226 94H316Z',2.1,f=LR); s.p('M324 92H426L442 108L426 124H324Z',2.1,f=LG); s.t(266,84,'the souq',16); s.t(378,114,'the tower',16)
    put(s,car,320,222,.0001) if 0 else None; put(s,who,306,226,.68,'w',V); put(s,who,334,226,.68,'m',W); put(s,who,0,0,.0001) if 0 else None
    cue(s,118,172,'what will people do?',R,18); cue(s,520,172,'what is cheapest?',G,18); cue(s,320,30,'ask the question first',K,20)
C={}
def cover():
    s=Pen('cover',450,640,3,0); s.c.clear(col('#ffc21a')); 
    s.p('M150 640C170 560 330 520 250 440C190 384 130 372 180 330C210 306 250 300 262 286L278 290C270 318 250 326 232 344C206 372 300 390 338 446C390 520 330 580 330 640Z',2.4,f='#3a3d46',off=(0,0)); s.p('M238 636C262 570 330 530 290 458C250 404 180 372 214 334',2,W,base=None,dash=7)
    s.p('M286 326C320 318 390 318 436 328',2.2,base=None); put(s,tower,350,324,1.5,LG,84); put(s,stall,84,402,1.3,R); put(s,stall,56,500,1.5,B) ; put(s,who,136,536,1.15,'w',V); put(s,who,172,542,1.15,'m',W,arm='M-10 -62C-17 -54 -18 -44 -15 -36M10 -62C18 -60 26 -64 34 -70')
    with s.at(262,584,1.35,rot=-8): car(s,R)
    put(s,camel,392,592,.72,'#ecc98f'); put(s,turbine,416,420,1.05); put(s,tree,378,452,1.05); put(s,wheat,352,470,.8); put(s,wheat,366,478,.8)
    for i,(x,y,f,k,c) in enumerate(((60,290,coin_,1,Y),(122,258,bolt,1.05,Y),(188,238,wheat,.95,Y),(250,226,drop,1,B),(304,186,thermo,.8,R))): 
        s.o(x,y,25,w=2.2); put(s,f,x,y+[0,0,22,0,14][i],k,c)
    s.p('M84 280L100 270M146 248L164 246M212 232L226 230M272 210L284 200',2.2,base=None); s.save('out/cover.png')
LU={}
def lu(f): LU[f.__name__]=f; return f
def L_(n,fn,t,x=210,y=298):
    def g(s): fn(s); cue(s,x,y,t,R,22)
    LU[n]=g
Z=lambda d,**k:(lambda s:s.p(d,**k))
def l0(s): s.p('M70 150C80 60 340 60 350 150C330 134 300 134 282 150C262 134 232 134 210 150C188 134 158 134 138 150C120 134 90 134 70 150Z',2.5,f=B); s.p('M210 80V236C210 262 176 262 176 240',3,base=None); [s.p(f'M{x} {y}l-8 20',1.8,B,base=None) for x,y in((60,60),(110,40),(300,36),(360,70))]
def l1(s): s.p('M130 110H270V220C270 240 130 240 130 220Z',2.5,f=LS); s.p('M270 130C320 126 320 200 270 196',2.5,base=None); [s.p(f'M{x} 96C{x-10} 80 {x+10} 70 {x} 50',2,S,base=None) for x in(165,200,235)]; s.p('M100 244H300',2.4,base=None); s.p('M280 60H340V110H280Z',2,f=LY); s.t(310,92,'9:00',18)
def l2(s): s.p('M210 40C250 80 254 150 246 210H174C166 150 170 80 210 40Z',2.5,f=LS); s.o(210,120,18,f=LB,w=2.2); s.p('M174 170L140 220V240L176 210M246 170L280 220V240L244 210',2.2,f=R); s.p('M186 214L196 256L210 226L224 256L234 214Z',2,f=O); s.a('M320 220V80',2.4,R)
def l3(s): s.p('M170 250V90C170 50 250 50 250 90V250Z',2.5,f=G); s.p('M170 170H130V120M250 150H290V100',14,G,base=None); s.p('M130 250H290L276 284H144Z',2.3,f='#b9793f') ; [s.p(f'M{x} {y}l-6 -5m6 5l6 -5',1.5,base=None) for x in(190,210,230) for y in(100,140,180,220)]
def l4(s): s.p('M90 110H330V230H90Z',2.5,f='#e9c79a'); s.o(150,170,40,f=LS,w=2.3); s.o(150,170,20,f=K); s.p('M210 130H310V156H210Z',2,f=LY); [s.o(226+i*32,196,10,f=R,w=2) for i in range(3)]; s.p('M110 110L190 50',2.4,base=None); [s.p(f'M{340+i*16} {140-i*8}C{352+i*18} 160 {352+i*18} 180 {340+i*16} {200+i*8}',2,base=None) for i in range(3)]
def l5(s): s.p('M90 200H330L296 246H124Z',2.5,f='#b9793f'); s.p('M206 200V50',3,base=None); s.p('M214 60V186H316Z',2.3,f=R); s.p('M198 80V186H120Z',2.3,f=LB); s.p('M50 256C80 244 100 268 130 256C160 244 180 268 210 256C240 244 260 268 290 256C320 244 340 268 370 256',2.4,B,base=None)
def l6(s): 
    with s.at(210,150,1,0,38): s.p('M-16 -100H16V70L0 104L-16 70Z',2.5,f=Y); s.p('M-16 -100V-122H16V-100Z',2.3,f=LR); s.p('M-5 -98V68M5 -98V68',1.3,base=None); s.p('M-5 94L0 104L5 94Z',1.6,f=K)
    s.p('M70 250C100 220 120 270 150 244',2.2,base=None)
def l7(s): s.o(130,150,52,f=Y,w=2.6); s.o(130,150,24,w=2.2); s.p('M182 138H340V164H324V190H304V164H284V184H264V164H182Z',2.5,f=Y)
def l8(s): s.p('M120 130H300V250H120Z',2.5,f=LV); s.p('M108 100H312V130H108Z',2.5,f=V); s.p('M198 100H222V250H198Z',2,f=Y); s.p('M210 100C170 40 130 80 210 100C290 80 250 40 210 100Z',2.4,f=Y)
def l9(s): s.p('M250 50C170 50 130 110 150 170C170 232 240 250 290 214C230 214 196 180 200 130C202 94 222 66 250 50Z',2.6,f=LY); [s.p(f'M{x} {y-9}V{y+9}M{x-9} {y}H{x+9}',2,base=None) for x,y in((300,80),(340,140),(270,130))]
def l10(s): [s.p(f'M80 {y}H340V{y+18}H80Z',2.3,f='#e9c79a') for y in(90,122,176)]; s.p('M104 194V250M316 194V250M104 90V176M316 90V176',3,base=None); s.p('M60 252H360',2,base=None); put(s,tree,372,250,.0001) if 0 else None
def l11(s): s.p('M210 40C280 40 310 100 290 150C276 184 244 196 236 210H184C176 196 144 184 130 150C110 100 140 40 210 40Z',2.5,f=R); s.p('M210 40C180 80 180 160 200 210M210 40C240 80 240 160 220 210',1.9,base=None); s.p('M186 210L194 240M234 210L226 240M190 240H230V264H190Z',2.2,f='#b9793f'); put(s,cloud,340,90,.9)
def l12(s): s.o(180,130,70,f=LB,w=3.4); s.p('M232 180L314 258L330 240L248 164Z',2.5,f=K); s.p('M140 110C150 90 166 82 184 82',2.2,W,base=None)
def l13(s): s.p('M210 50C270 50 290 110 262 150C250 168 244 180 244 200H176C176 180 170 168 158 150C130 110 150 50 210 50Z',2.5,f=Y); s.p('M178 206H242M180 218H240M186 230H234',2.6,base=None); s.p('M196 200V150L186 130M224 200V150L234 130M186 130L210 146L234 130',1.7,base=None); [s.p(d,2.2,base=None) for d in('M120 100H96','M300 100H326','M140 50L122 32','M280 50L298 32')]
for i,t in enumerate(('rain today','too early','lift off','keep dry','on air','good wind','sharpen it','spare key','open later','night shift','take a seat','going up','look closer','new idea')): L_(f'l{i}',globals()[f'l{i}'],t,210,304)
if __name__=='__main__':
    import sys,traceback
    for n,f in X.items():
        s=Pen(n,640,230)
        try: f(s); s.save(f'out/{n}.png')
        except Exception: print('FAIL',n,traceback.format_exc()[-300:])
    cover()
    for n,f in LU.items(): s=Pen(n); f(s); s.save(f'out/{n}.png')
