"""All drawings, as plain SVG strings. One light, flat style; colour carries meaning."""
import math, html, re
Y,G,B,R,K,W,S,A='#ffc72c','#006747','#0b4ea2','#c8202f','#18191c','#ffffff','#5c5f66','#a86f00'
TY,TG,TB,TR,TS='#fff0c2','#d8eee0','#d9e7f8','#fbdcdf','#ececea'
INK={Y:K,TY:K,TG:K,TB:K,TR:K,TS:K,W:K}
e=html.escape
def svg(w,h,x,cls='',label=''): return f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">{x}</svg>'
def rough(s):
    """Redraw every box of a diagram with two loose pen lines. Curves that carry data are left exact."""
    import random; rg=random.Random(len(s)); n=s.count('<rect')
    def one(m):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m[0])); x,y,w,h=[float(a.get(k,0)) for k in('x','y','width','height')]; f=a.get('fill',K)
        if w<16 or h<14 or n>40 or f=='none' or 'opacity' in m[0]: return m[0]
        j=lambda q=2.2:rg.uniform(-q,q)
        def loop(q,o=0):
            P=[(x-o,y-o),(x+w+o,y-o),(x+w+o,y+h+o),(x-o,y+h+o)]; P=[(u+j(q),v+j(q)) for u,v in P]; d=f'M{P[0][0]:.1f} {P[0][1]:.1f}'
            for i in range(4):
                (u,v),(u2,v2)=P[i],P[(i+1)%4]; d+=f'Q{(u+u2)/2+j(q*1.3):.1f} {(v+v2)/2+j(q*1.3):.1f} {u2+(j(q) if i==3 else 0):.1f} {v2+(j(q) if i==3 else 0):.1f}'
            return d
        return f'<path d="{loop(1.5)}Z" fill="{f}"/><path d="{loop(1.8,.5)}" fill="none" stroke="{K}" stroke-width="2.2" stroke-linecap="round"/><path d="{loop(2.6,1)}" fill="none" stroke="{K}" stroke-width="1" stroke-linecap="round" opacity=".7"/>'
    return re.sub(r'<rect [^>]*/>',one,s)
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

# --- memory images live in pics.py (140 x 110 each) ------------------------
sk=lambda f:r_(0,0,140,110,f,10)
# --- the memory system: 13 places, 49 facts --------------------------------
MEM=[
('gcam','GCAM','The souq','Many buyers and sellers. Nobody is in charge. Prices do the talking.','GCAM is a <b>G</b>iant <b>CAM</b>el market.',[
 ('flags','A camel stands inside a net that ties five systems together. Pull one string and every string moves.','Five linked systems: economy, energy, land, water, climate.'),
 ('scale','Barrels on one pan, cars on the other. A red price marker moves up and down until the beam is level.','Market equilibrium: prices move until supply equals demand in every market.'),
 ('lantern','A traveller with a torch in a tunnel. The light reaches one period. Beyond it there are only question marks.','Dynamic-recursive: each period is solved in turn, without knowing the future.'),
 ('stairs','Someone jumps up a staircase, five years at a time, from real data in 2021 to a flag at 2100.','Five-year steps, calibrated through 2021 and usually run to 2100.'),
 ('juice','Three measuring cylinders filled to 55, 28 and 16 percent. The cheapest is fullest, and none is empty.','Logit choice: cheaper options get more, but no winner takes all.'),
 ('stones','A hidden hand under the table pushes one block up until it reaches the line of what really sold.','Share weights: set in calibration, they hold everything cost does not explain.'),
 ('trucks','Three trucks drive down a falling curve. The 1990 truck is on a walking stick, still working.','Vintages: what is built keeps running for years, so change is slow.'),
 ('teeth','Three glass maps in a stack: 32 tiles, 235 basins, one climate.','32 economy and energy regions, 235 water basins, one global climate.')]),
('message','MESSAGEix','The planner’s tower','One planner, one plan. Everything is counted before anything is built.','A <b>MESSAGE</b> comes down from the tower: “Do it for less!”',[
 ('coin','A workshop clamp squeezes a coin until it sweats.','Objective: the lowest total discounted cost.'),
 ('bell','A tank with a red demand line on it. The water must never fall below the line.','Demand must be met. That is a constraint, not a wish.'),
 ('fence','A square sheep in a field fenced with rulers. One corner is circled in red.','A linear program: straight-line costs and straight-line limits.'),
 ('tag','Noura pushes a fence one step further and coins jump out. A price tag hangs on the fence.','Shadow price: what one more unit of a limit would save.'),
 ('scope','A telescope on the tower lights up 2030, 2050, 2070 and 2100 in one beam.','Perfect foresight by default: all periods are solved together.'),
 ('lift','A building cut open, with an energy lift: oil in the basement, a lamp on the top floor.','Five energy levels: resource, primary, secondary, final, useful.'),
 ('bikes','One bicycle with a “new” tag, three in the garage, and one being ridden.','New capacity, installed capacity and activity: buy, own, use.'),
 ('phones','Four telephones on curly wires, all connected to one tower.','Linked models: MACRO, GLOBIOM, GAINS and MAGICC.')]),
('xanthos','Xanthos','The river','In Homer, Xanthos is a river and its god. So: water that flows.','<b>Xanthos</b> is a river god.',[
 ('cup','Mountains, rain and a river, all inside a giant measuring jug.','It answers: how much fresh water is there?'),
 ('halftile','Twelve calendar pages stacked on one square of the map.','Monthly steps on a 0.5 degree grid.'),
 ('slide','The sun drinks through a pipe, the soil spills over, and the river carries the rest away.','Three parts: evaporation, runoff, river routing.')]),
('tethys','Tethys','The taps','In Greek myth, Tethys is the mother of the rivers. She shares out the water.','<b>Tethys</b> feeds her river children, one by one.',[
 ('pour','One big jug pours into row after row of tiny cups, each filled to a different level.','Splits GCAM’s regional water demand into monthly 0.5 degree cells.'),
 ('taps','One pipe with six taps: a house, a lightning bolt, wheat, a cow, a gear and a pickaxe.','Six sectors: homes, electricity, irrigation, livestock, manufacturing, mining.'),
 ('proxy','Footprints, hoofprints and rows of crops lead to three pins on a map.','It uses stand-ins such as population, animals and irrigated area to place demand.')]),
('demeter','Demeter','The field','In Greek myth, Demeter is the goddess of the harvest.','<b>Demeter</b> looks after the field.',[
 ('paint','A bucket marked with one number, and a roller that turns it into coloured squares.','Turns GCAM’s regional land totals into a detailed grid map.'),
 ('full','Yellow squares are topped up first. Then one arrow jumps over the line to the next square.','Intensify existing cells first, then expand to new ones.'),
 ('rules','A road barrier and a stop sign stand between a tractor and the forest.','Neighbours and rules decide where change goes and which land gives way.')]),
('hector','Hector','The watchman','In Homer, Hector is the defender of Troy. Here he watches the heat.','<b>Hector</b> feels the heat.',[
 ('fast','The Earth inside a stopwatch, with speed lines behind it.','A simple global climate and carbon model that runs almost instantly.'),
 ('domino','Four dominoes marked E, C, F and T fall one after another, towards a thermometer.','Emissions change concentration, then forcing, then temperature.'),
 ('boxes','Eight boxes joined by arrows: one of air, three of land, four of ocean. A factory pushes carbon in from below.','Carbon moves between boxes. It is global, so it has no local climate.')]),
('moirai','moirai','The weavers','In Greek myth, the Moirai are the three Fates, who spin and cut thread.','<b>moirai</b> spin maps into tables.',[
 ('weave','A loom turns three threads, maps, tables and money, into one cloth.','Prepares recent historical land data for GCAM.'),
 ('cross','Scissors cut a country along a border and a river, and four numbered pieces appear.','Land unit = country crossed with water basin.'),
 ('ledger','An open account book with four columns: a field, an ear of wheat, a coin and a lump of carbon.','Gives areas, harvests, land rent and carbon for each unit.')]),
('gcamdata','gcamdata','The kitchen','Every dish in the souq is cooked here first.','<b>gcam-data</b>: the data before GCAM.',[
 ('cook','Messy files fall into a pot marked “R code”, and neat XML files come out.','Turns raw data into the XML input files GCAM reads.'),
 ('line','A potato travels along a belt past three machines and leaves as a box of fries.','Many small R steps, called chunks, run in order.'),
 ('nosalt','A red “no” sign over a salt shaker above the plate. The recipe book next to it says “here”.','Change the inputs, not the finished XML, or your change is lost next time.')]),
('macro','MACRO','The shopkeeper','The red telephone.','<b>MACRO</b> means big: the big economy.',[
 ('shop','A whole city inside a glass globe, with a single slot for one coin.','A simple, single-sector model of the whole economy.'),
 ('seesaw','A petrol pump rises at one end of a seesaw, and a car sinks at the other.','Higher energy prices lower energy demand.'),
 ('shake','A line that swings up and down, less each time, and settles while two telephones talk.','It repeats with MESSAGEix until prices and demand agree.')]),
('globiom','GLOBIOM','The suitcase farm','The green telephone.','<b>GLO</b>be + <b>BIO</b>sphere + <b>M</b>odel.',[
 ('suitcase','An open trunk with a forest, wheat, a cow and a lightning bolt growing out of it.','Covers farming, forestry, bioenergy and land emissions.'),
 ('buffet','A sound mixer with four sliders, and each slider plays a kind of land.','An emulator: MESSAGEix blends land pathways worked out in advance.'),
 ('encore','A cow in an evening dress sings alone under one spotlight.','The full GLOBIOM runs once more with the final bioenergy demand and carbon price.')]),
('gains','GAINS','The nose','The yellow telephone.','Clean air <b>GAINS</b> you years.',[
 ('nose','A gas mask with two filters, one marked SO₂ and the other CO₂.','Covers air pollutants as well as greenhouse gases.'),
 ('labels','A grey car pulls a price tag, but the tag shows grams per kilometre.','Gives emission factors for each technology.'),
 ('lungs','A pair of lungs, one pink beside a tree, one grey beside a factory.','Can run afterwards to estimate air quality and health effects.')]),
('magicc','MAGICC','The hat','The blue telephone.','<b>MAGICC</b> pulls a thermometer from a hat.',[
 ('hat','Gases go into a magician’s hat, and a thermometer comes out.','A simple climate model: emissions in, temperature out.'),
 ('same','Two identical thermometers, one plugged into the souq and one into the tower.','It does for MESSAGEix what Hector does for GCAM.'),
 ('after','A tortoise carries the thermometer. The plan is already past the finish line.','It runs after the optimisation, not inside it.')]),
('ixmp','ixmp','The library','The cellar of the tower.','<b>ix</b> <b>m</b>odelling <b>p</b>latform: the shelves.',[
 ('shelf','Folders hang from the ceiling of a cellar like sleeping bats.','Stores the data, scenarios and results.'),
 ('three','A big padlock with three dials: model, scenario, version.','A scenario is known by model name, scenario name and version.'),
 ('clone','A camel goes through a photocopier. The original stays brown, and the copies are blue and green.','Clone a scenario before you change it.')]),
]
pic_=lambda f,alt,cls='mi',w=840,h=660: f'<img class="{cls}" src="assets/img/{f}.jpg" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy">'
def img(k): return pic_(k,SCN[k])
NM={m[0]:m for m in MEM}
SCN={i:sc for m in MEM for i,sc,f in m[5]}
def palace(key):
    m=NM[key]; big=len(m[5])>3
    return f'<section class="palace {"big" if big else ""}" id="mem-{key}"><h3>{m[2]}: remember {m[1]}</h3><p class="hook">{m[4]} {m[3]}</p><ol>'+''.join(f'<li>{img(i)}<div><p class="sc">{s}</p><p class="ft">{f}</p></div></li>' for i,s,f in m[5])+'</ol></section>'

cover='<img src="assets/img/cover.jpg" alt="A road with a red car winds past a market and a couple towards a green tower, under five linked symbols" width="900" height="1280">'

# --- teaching figures ------------------------------------------------------
def _hand():
    f=[(258,-52,140),(262,-14,176),(301,-3,196),(341,8,180),(382,20,146)]; P='M240 262Q238 236 262 236L382 236Q402 238 400 262L394 318Q390 346 362 346L276 346Q250 346 246 318Z'
    d=[f'M{x} 272Q{x+h*.5*math.sin(math.radians(a))+3:.0f} {270-h*.5*math.cos(math.radians(a)):.0f} {x+(h-18)*math.sin(math.radians(a)):.0f} {270-(h-18)*math.cos(math.radians(a)):.0f}' for x,a,h in f]
    ln=lambda c,w:''.join(f'<path d="{q}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for q in d)
    nails=''.join(f'<path d="M{x+(h-24)*math.sin(math.radians(a))-7:.0f} {270-(h-24)*math.cos(math.radians(a)):.0f}q7 -13 14 0" fill="none" stroke="{K}" stroke-width="1.8" stroke-linecap="round"/>' for x,a,h in f)
    return ln(K,41)+f'<path d="{P}" fill="#d99a66" stroke="{K}" stroke-width="5"/>'+ln('#d99a66',36)+f'<path d="M268 292Q320 268 372 288M276 316Q316 300 330 330" fill="none" stroke="#8a5a33" stroke-width="2.4" stroke-linecap="round"/>'+nails
HAND=_hand()
sg=lambda x:1/(1+math.exp(-x)); rng=lambda a,b,n=80:[a+(b-a)*i/n for i in range(n+1)]
F={
'five':lambda:dia(640,330,{'e':(320,34,150,50,'Economy',S),'n':(545,130,130,50,'Energy',Y),'l':(480,290,140,50,'Land and food',G),'w':(160,290,130,50,'Water',B),'c':(95,130,130,50,'Climate',R)},[('e','n','more travel',{'dx':52,'dy':-6}),('n','l','fuel crops',{'dx':48,'dy':4}),('w','l','irrigation',{'dy':14}),('n','c','CO₂'),('n','w','cooling',{'dx':36,'dy':14}),('c','w','rain and heat',{'dx':-58,'dy':4}),('c','e','damage',{'dx':-40,'dy':-6}),('l','c','forest carbon',{'dx':-62,'dy':-22})],'Five linked systems'),
'hand':lambda:svg(640,350,HAND+''.join(tx(x,y,s,17,K,an,800)+tx(x,y+21,d,13.5,S,an) for x,y,an,s,d in [(126,166,'end','If what?','the assumption'),(196,84,'end','Who decides?','people or a planner'),(288,24,'middle','Compared with what?','the other case'),(384,82,'start','How do we know?','data, tests, sources'),(452,140,'start','Where and when?','which place, which year')]),label='A hand with five questions'),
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
'feas':lambda:svg(640,330,p_('M70 20V280H620',st=K,sw=3)+p_('M250 280L70 100V20H620V280Z',TG)+p_('M70 100L250 280',st=B,sw=4)+p_('M70 190H620',st=R,sw=4)+p_('M160 190H620V20H70V100Z','#bfe3cd')+p_('M100 60L320 280M60 76L268 284',st=A,sw=3).replace('/>',' stroke-dasharray="9 7"/>',1)+c_(160,190,10,K)+tx(176,212,'cheapest plan',15.5,'#18191d','start',800)+tx(400,96,'every plan here is allowed',16,G,b=600)+tx(520,206,'emission limit',14.5,R,b=600)+tx(118,262,'too little',14,B,'middle',600)+tx(340,306,'Gas used',15,K,b=600)+f'<g transform="translate(36 150) rotate(-90)">{tx(0,0,"Clean power used",15,K,b=600)}</g>'),
'merit':lambda:svg(640,190,''.join(tx(150,36+i*56,s,15,K,'end',600)+''.join(r_(170+x*4.5,16+i*56,w*4.5-2,40,f)+tx(170+(x+w/2)*4.5,36+i*56,t,14.5,INK.get(f,W),b=600) for x,w,f,t in R_) for i,(s,R_) in enumerate([('No limit',[(0,30,G,'wind 30'),(30,70,K,'coal 70')]),('Limit 50 Mt',[(0,30,G,'wind 30'),(30,36.7,K,'coal 37'),(66.7,33.3,A,'gas 33')]),('Limit 28 Mt',[(0,30,G,'wind 30'),(30,70,A,'gas 70')])]))+tx(395,182,'units of electricity, out of 100',14,S)),
'res':lambda:dia(640,290,{'co':(70,40,120,46,'Coal mine',K),'wi':(70,130,120,46,'Wind',G),'pp':(230,40,120,46,'Coal plant',K),'wt':(230,130,120,46,'Wind turbine',G),'gr':(390,85,110,50,'Grid',Y),'bu':(550,40,120,46,'Lamp',Y),'ev':(550,130,120,46,'Electric car',B)},[('co','pp',''),('wi','wt',''),('pp','gr',''),('wt','gr',''),('gr','bu',''),('gr','ev','')]).replace('</svg>',''.join(tx(x,210,s,14,S,b=600) for x,s in [(70,'resource, primary'),(230,'becomes secondary'),(390,'becomes final'),(550,'becomes useful')])+tx(320,252,'Read it left to right: every arrow is a commodity, every box is a technology.',14.5,K)+'</svg>'),
'grow':lambda:plot([{'p':[(0,0),(1,6.1),(2,15.9),(3,31.8),(4,57.3),(5,98.4)],'c':G}],'Five-year period','Most wind allowed',(0,5),(0,110),[(i,str(i)) for i in range(6)],[(0,'0'),(50,'50'),(100,'100')],[(1,6.1,'6',0,-20,'middle'),(2,15.9,'16',0,-20,'middle'),(3,31.8,'32',-6,-18,'middle'),(4,57.3,'57',-8,-18,'middle'),(5,98.4,'98',-14,-12,'middle')],label='Growth limit'),
'fam':lambda:dia(640,320,{'m':(320,160,180,70,'MESSAGEix|energy',G),'a':(110,45,170,60,'MACRO|economy',R),'g':(110,275,170,60,'GLOBIOM|land','#2f7d3a'),'p':(530,45,170,60,'GAINS|air pollution',Y),'c':(530,275,170,60,'MAGICC|climate',B)},[('m','a','prices',{'bend':-.22,'dx':52,'dy':-14}),('a','m','demand',{'bend':-.22,'dx':-44,'dy':14}),('g','m','biomass, land CO₂',{'dx':-84,'dy':-6}),('p','m','emission factors',{'dx':78,'dy':8}),('m','c','all emissions',{'dx':64,'dy':-6})]),
'iter':lambda:svg(640,190,''.join(r_(60+i*135,150-d*1.3,90,d*1.3,f)+tx(105+i*135,136-d*1.3,str(d),16,K,b=800)+tx(105+i*135,170,s,14,S,b=600) for i,(d,s,f) in enumerate([(100,'start',S),(80,'round 1',B),(72.3,'round 2',B),(72.9,'round 3',G)]))),
'tree':lambda:dia(640,330,{'q':(250,34,420,48,'Is it about long-term, linked systems?',S),'n':(555,130,160,62,'Use a local or sector model',TS),'w':(250,130,300,48,'What kind of question is it?',A),'g':(120,222,210,48,'What will people do?',TB),'m':(400,222,210,48,'What is cheapest?',TG),'g2':(120,300,210,48,'GCAM',B),'m2':(400,300,210,48,'MESSAGEix',G)},[('q','n','no',{'dx':22}),('q','w','yes',{'dx':-24,'dy':0}),('w','g',''),('w','m',''),('g','g2',''),('m','m2','')]),
}

# --- picture book ------------------------------------------------------------
def bare(k): return pic_(k,'Memory picture')
OPEN={n:f'w{n:02d}' for n in range(1,22)}
ALT={1:'A couple looks at three cars; an arrow links one car to five systems',2:'Five gears: economy, energy, land, water, climate',3:'A car with short headlights, and a tower whose beam covers the whole road to 2100',4:'Two market stalls with crossing supply and demand lines between them',5:'A crowd splits into three streams of car buyers: 55, 28 and 16 percent',6:'Layers of vehicles built in different years; old layers fade slowly',7:'A cut through the land: food, forest, fuel and city above soil and groundwater',8:'Rain, mountains and a river that ends at a measuring scale',9:'One pipe of 10 cubic kilometres feeding five users',10:'A field of squares: cropland fills, then spreads',11:'Emissions, CO2 in the air, trapped heat and warming, linked by arrows',12:'Threads of maps, tables and money woven into a land ledger',13:'A belt with four machines turning a raw file into XML',14:'A tower on a hill between a map of limits and three plans of falling cost',15:'The energy chain: dig, make, carry, plug in, go',16:'Two telephones exchange price and quantity between a tower and a city',17:'Forest, animals and food beside a box of biomass on its way to the tower',18:'A chimney with a filter: SO2 goes to nearby lungs, CO2 to the whole globe',19:'Budget, plan, emissions and a thermometer in a loop',20:'Noura walks down to a cellar full of files',21:'A fork in the road: the souq or the tower'}
def scene(n,plain=0): return pic_(OPEN[n],'Chapter scene' if plain else ALT[n],'scene',1280,460)
STORY={1:'One private choice joins the economy, energy, land, water and climate.',2:'Five wheels: turn one and the others move.',3:'Models differ in how far their headlights reach.',4:'In the souq, prices move until supply equals demand.',5:'Same prices, different choices: everyone sells some.',6:'Old machines stay beside new ones, so change is slow.',7:'Wheat, forest, fuel and water share one piece of land.',8:'Xanthos counts the water that nature gives.',9:'Tethys shares water out by place, month and sector.',10:'Demeter decides which squares of the field change.',11:'Hector turns emissions into degrees, in moments.',12:'moirai weave maps and tables into one land ledger.',13:'gcamdata cooks raw data, one small step at a time.',14:'In the tower, one planner looks for the lowest cost.',15:'Buy it, own it, use it: building an energy system.',16:'MACRO answers: at that price, we want less.',17:'GLOBIOM packs farms and forests for the planner.',18:'GAINS smells what else comes out of the chimney.',19:'MAGICC pulls the temperature out of the hat, at the end.',20:'ixmp keeps every plan safe in the cellar.',21:'Souq or tower? Ask what kind of question you have.'}
def lures(): return ''.join(pic_(f'l{i}','Picture') for i in range(14))
