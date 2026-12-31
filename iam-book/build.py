"""Build the web book and the print PDF:  python3 build.py [--pdf]"""
import re,sys,json,hashlib,pathlib,html,subprocess
import markdown, figs
H=pathlib.Path(__file__).parent; TITLE='Follow One Car'; SUB='Integrated assessment models, from the souq to the tower'
PC={'Principles':'#18191c','GCAM core':'#0b4ea2','GCAM companion models':'#006747','MESSAGEix and its family':'#8a5b00','Choosing and using':'#c8202f'}
BR={'all':'General method','road':'Road transport','env':'Environment','water':'Water resources'}
LT={'sort':'Right tool or wrong tool?','kaya':'Four levers','light':'Short lights, long road','market':'Be the solver','lot':'The hundred-car park','fleet':'Sales are not stock','field':'One field, three uses','bucket':'The sponge and the bucket','paint':'Paint the field','plan':'The planner’s desk','town':'Grow the wind','phone':'Make the call','twin':'Two car parks'}
md=lambda s:markdown.markdown(s,extensions=['tables']).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
KEY=[]
def block(t,a,b,ch,pr):
    B=f'<section class="bx {t}">'
    if t=='fig': return f'<figure>{figs.F[a]()}<figcaption>{md(b)[3:-4]}</figcaption></figure>'
    if t=='eq': return f'<div class="eq">{b}</div>'
    if t=='main': return B+md(b)+'</section>'
    if t in('calc','word','trap'): return B+f'<h3>{dict(calc="Work it out: ",word="Word: ",trap="Trap: ")[t]}{a}</h3>'+md(b)+'</section>'
    if t=='walk':
        d,u,k=[md(x.strip()) for x in b.split('\n---\n')]
        return f'<section class="walk"><h2>{"Before you walk on" if ch<13 else "The end of the road"}</h2><h3>Draw it</h3>{d}<h3>Use it</h3>{u}<div class="hook2">{k}</div></section>'
    if t=='lab': return f'<section class="lab" data-lab="{a}"><h3>{LT[a]}</h3><p>{b}</p><div class="lb"></div></section>'
    if t=='palace': return figs.palace(a)
    if t=='dive':
        rows=[[x.strip() for x in l.split('|')] for l in ((a+'\n'+b).strip()).split('\n')]
        return B+'<h3>Optional deep dives for researchers</h3><p class="s">Planned for the next stages of the web edition. You do not need them to continue.</p><ul class="dv">'+''.join(f'<li><i class="{k}">{BR[k]}</i><span><strong>{n}</strong><small>{d}</small></span></li>' for k,n,d in rows)+'</ul></section>'
    if t=='quiz':
        o='<h2>Check yourself</h2><p>Close the chapter first. Answer from memory, then look back.</p>'
        for n,l in enumerate([x for x in b.split('\n') if x.startswith('?')],1):
            q,why=l[1:].split('||'); q,*op=[x.strip() for x in q.split('|')]
            op=sorted(op,key=lambda x:hashlib.md5((q+x).encode()).hexdigest()); k=[x[0]=='*' for x in op].index(True); op=[x.lstrip('*') for x in op]
            if pr: KEY.append((ch,n,'ABCD'[k],op[k],why.strip())); o+=f'<div class="q"><p>{n}. {q}</p><ol>'+''.join(f'<li>{x}</li>' for x in op)+'</ol></div>'
            else: o+=f'<div class="q" data-why="{html.escape(why.strip())}"><p>{n}. {q}</p>'+''.join(f'<button data-ok="{int(i==k)}">{x}</button>' for i,x in enumerate(op))+'<p class="why" aria-live="polite" hidden></p></div>'
        return o
    raise ValueError(t)
def body(s,ch,pr):
    out='';i=0
    for m in re.finditer(r'^:::(\w+)[ ]?(.*)\n([\s\S]*?)^:::[ ]*$',s,re.M): out+=md(s[i:m.start()])+block(m[1],m[2].strip(),m[3].strip(),ch,pr); i=m.end()
    return out+md(s[i:])
CH=[]
for n in range(1,14):
    s=(H/f'content/{n:02d}.md').read_text(); h,s=s.split('\n\n',1); m=dict(l.split(': ',1) for l in h.split('\n')[1:]); CH.append(dict(n=n,t=h.split('\n')[0][2:],part=m['part'],q=m['question'],s=s))
def chapter(c,pr): return f'{figs.SC[c["n"]]}<header class="head" style="--p:{PC[c["part"]]}"><div><p class="no">Chapter {c["n"]}, {c["part"]}</p><h1>{c["t"]}</h1><p>{c["q"]}</p></div></header><main>{body(c["s"],c["n"],pr)}</main>'
REFS=['Calvin, K. V., et al. (2019). GCAM v5.1: representing the linkages between energy, water, land, climate, and economic systems. <i>Geoscientific Model Development</i>, 12, 677–698. 10.5194/gmd-12-677-2019','Huppmann, D., et al. (2019). The MESSAGE Integrated Assessment Model and the ix modeling platform (ixmp). <i>Environmental Modelling &amp; Software</i>. 10.1016/j.envsoft.2018.11.012','Li, X., et al. (2017). Xanthos – A Global Hydrologic Model. <i>Journal of Open Research Software</i>. 10.5334/jors.181','Thompson, I., Vernon, C. R., &amp; Khan, Z. (2024). Tethys: A Spatiotemporal Downscaling Model for Global Water Demand. <i>Journal of Open Source Software</i>. 10.21105/joss.05855','Khan, Z., et al. (2023). Global monthly sectoral water use for 2010–2100 at 0.5° resolution across alternative futures. <i>Scientific Data</i>. 10.1038/s41597-023-02086-2','Vernon, C. R., et al. (2018). Demeter – A Land Use and Land Cover Change Disaggregation Model. <i>Journal of Open Research Software</i>. 10.5334/jors.208','Chen, M., et al. (2019). Calibration and analysis of the uncertainty in downscaling global land use and land cover projections from GCAM using Demeter (v1.0.0). <i>Geoscientific Model Development</i>. 10.5194/gmd-12-1753-2019','Hartin, C. A., et al. (2015). A simple object-oriented and open-source model for scientific and policy analyses of the global climate system – Hector v1.0. <i>Geoscientific Model Development</i>. 10.5194/gmd-8-939-2015','Di Vittorio, A. V., Vernon, C. R., &amp; Shu, S. (2020). Moirai Version 3. <i>Journal of Open Research Software</i>. 10.5334/jors.266','Bond-Lamberty, B., et al. (2019). gcamdata: An R Package for Preparation, Synthesis, and Tracking of Input Data for the GCAM Integrated Human-Earth Systems Model. <i>Journal of Open Research Software</i>. 10.5334/jors.232','Fricko, O., et al. (2017). The marker quantification of the Shared Socioeconomic Pathway 2. <i>Global Environmental Change</i>. 10.1016/j.gloenvcha.2016.06.004','Meinshausen, M., Raper, S. C. B., &amp; Wigley, T. M. L. (2011). Emulating coupled atmosphere-ocean and carbon cycle models with a simpler model, MAGICC6 – Part 1. <i>Atmospheric Chemistry and Physics</i>. 10.5194/acp-11-1417-2011','McCollum, D. L., et al. (2017). Improving the behavioral realism of global integrated assessment models: An application to consumers’ vehicle choices. <i>Transportation Research Part D</i>. 10.1016/j.trd.2016.04.003','Edelenbosch, O. Y., et al. (2017). Decomposing passenger transport futures. <i>Transportation Research Part D</i>. 10.1016/j.trd.2016.07.003','Awais, M., et al. (2024). MESSAGEix-GLOBIOM nexus module: integrating water sector and climate impacts. <i>Geoscientific Model Development</i>. 10.5194/gmd-17-2447-2024','Riahi, K., et al. (2017). The Shared Socioeconomic Pathways and their energy, land use, and greenhouse gas emissions implications. <i>Global Environmental Change</i>. 10.1016/j.gloenvcha.2016.05.009','Wilson, C., et al. (2021). Evaluating process-based integrated assessment models of climate change mitigation. <i>Climatic Change</i>. 10.1007/s10584-021-03099-9','Harmsen, M., et al. (2021). Integrated assessment model diagnostics: key indicators and model evolution. <i>Environmental Research Letters</i>. 10.1088/1748-9326/abf964','McFadden, D. (1974). Conditional logit analysis of qualitative choice behavior. In P. Zarembka (Ed.), <i>Frontiers in Econometrics</i>. Academic Press.']
def refs(): return '<h2>References</h2><ol class="refs">'+''.join('<li>'+re.sub(r'(10\.\d{4,}/\S+)$',r'<a href="https://doi.org/\1">https://doi.org/\1</a>',r)+'</li>' for r in REFS)+'</ol><p>Model documentation: GCAM, <a href="https://jgcri.github.io/gcam-doc/">jgcri.github.io/gcam-doc</a>. MESSAGEix, <a href="https://docs.messageix.org/">docs.messageix.org</a>. MESSAGEix-GLOBIOM, <a href="https://message-doc.readthedocs.io/">message-doc.readthedocs.io</a>.</p>'
HOW='''<p>Noura and Faisal live in Riyadh and need a car. This book follows their choice through the economy, the power station, the river, the field and the sky, and does not let go until they decide.</p>
<p>Two places carry the whole story. <strong>GCAM is a souq</strong>: many buyers and sellers, no one in charge, prices doing the talking. <strong>MESSAGEix is a tower</strong> on the hill: one careful planner who wants the cheapest plan that works. A camel called Hisab, whose name means <em>calculation</em> in Arabic, walks through both.</p>
<h2>Every chapter is one walk</h2><ul><li><strong>You arrive with a question</strong> that the last chapter left open.</li><li><strong>You see it</strong> in a picture, then <strong>work it out</strong> with small numbers, and only then meet the formula. The yellow boxes let you move it with your own hands in the web edition. Guess first.</li><li><strong>You catch a trap</strong>, using one of five questions that you carry on the fingers of one hand.</li><li><strong>You close the book and answer from memory.</strong></li><li><strong>You draw it, use it, and walk on</strong> with the next question.</li></ul>
<h2>How to remember it</h2><p>At some stops, strange things happen. Each strange thing stands for one fact: eight for each main model and three for every other. Close your eyes and walk through. Do it today, tomorrow, in three days, in a week and in a month. That is 49 facts, and they cover thirteen models.</p>
<h2>In a hurry?</h2><p>Read the black boxes, the traps and the memory pages. Researchers can return later for the optional deep dives.</p>
<p><strong>About the numbers.</strong> The small examples use invented or rounded numbers chosen for clear arithmetic. They are not forecasts for Saudi Arabia or anywhere else.</p>'''
def toc(pr,pg={}):
    o='';last=''
    for c in CH:
        if c['part']!=last: o+=('</ol>' if last else '')+f'<h3 class="pt" style="background:{PC[c["part"]]}">{c["part"]}</h3><ol class="toc">'; last=c['part']
        i=f'<b>{c["n"]}</b><span>{c["t"]}<small>{c["q"]}</small></span><span>{pg.get(c["n"],"")}</span>'
        o+='<li>'+(f'<div>{i}</div>' if pr else f'<a href="ch{c["n"]:02d}.html">{i}</a>')+'</li>'
    return o+'</ol>'
def page(t,b,desc='',cls=''): return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><meta name="description" content="{html.escape(desc)}"><link rel="stylesheet" href="assets/css/book.css"></head><body class="{cls}">{b}<script src="assets/js/book.js"></script></body></html>'
NAV='<nav class="top" aria-label="Book"><a href="index.html">'+TITLE+'</a><a href="index.html#contents">Contents</a><a href="memory.html">Memory walk</a><a href="reference.html">Reference</a><a href="follow-one-car.pdf">PDF</a></nav>'
end=(H/'content/99.md').read_text(); proj,rest=end.split('## Equation sheet'); eqs,glo=rest.split('## Glossary')
web={}
for c in CH:
    n=c['n']; prev=f'<a href="ch{n-1:02d}.html">Back: {CH[n-2]["t"]}</a>' if n>1 else '<a href="index.html">Contents</a>'; nx=f'<a href="ch{n+1:02d}.html">Next: {CH[n]["t"]}</a>' if n<13 else '<a href="memory.html">Next: Memory walk</a>'
    web[f'ch{n:02d}.html']=page(f'{c["t"]}, {TITLE}',NAV+chapter(c,0)+f'<p class="note">The small models and worked examples on this page use invented or rounded numbers for teaching. They are not forecasts.</p><div class="foot">{prev}{nx}</div>',c['q'])
web['index.html']=page(TITLE,NAV+f'<header class="hero"><div><h1>{TITLE}</h1><p>{SUB}</p><p style="font-size:18px">A short graduate book on GCAM, its companion models and MESSAGEix, told in pictures, small sums and things you can move.</p><a class="go" href="ch01.html">Start reading</a><a class="go alt" href="follow-one-car.pdf">Print edition (PDF)</a></div><div class="art">{figs.cover}</div></header><main>{HOW}<h2 id="contents">Contents</h2>{toc(0)}<ol class="toc"><li><a href="memory.html"><b>+</b><span>Memory walk<small>49 pictures, 13 models and a trainer that asks you again</small></span><span></span></a></li><li><a href="reference.html"><b>+</b><span>Project and reference<small>Project brief, equations, glossary and references</small></span><span></span></a></li><li><a href="optional-nlp.html"><b>?</b><span>Optional: ideas from NLP<small>Not well tested, and not needed for the book</small></span><span></span></a></li></ol></main>','A visual, interactive graduate book on integrated assessment models')
web['memory.html']=page(f'Memory walk, {TITLE}',NAV+'<header class="head"><div><h1>Memory walk</h1><p>Thirteen places, 49 facts. Can you give each picture its meaning?</p></div></header><main><p>Start the trainer and answer aloud before you look. Cards you miss return soon. Cards you know return after a day, then three days, a week and a month. Your progress stays in this browser only.</p><div id="trainer"></div><h2>Or walk through all the places</h2>'+''.join(figs.palace(m[0]) for m in figs.MEM)+'</main>','Memory pictures for GCAM, MESSAGEix and their companion models')
web['optional-nlp.html']=page(f'Optional ideas: NLP, {TITLE}',NAV+'<header class="head" style="--p:#50535a"><div><p class="no">Optional, not well tested, not part of the core book</p><h1>Ideas from neuro-linguistic programming</h1><p>What it offers, what the evidence says and how to test it yourself</p></div></header><main>'+body((H/'content/nlp.md').read_text(),0,0)+'</main><div class="foot"><a href="index.html">Contents</a><a href="memory.html">Memory walk</a></div>','Optional page on NLP and its limited evidence')
web['reference.html']=page(f'Project and reference, {TITLE}',NAV+'<header class="head"><div><h1>Project and reference</h1></div></header><main>'+md(proj)+'<h2>Equation sheet</h2>'+md(eqs)+'<h2>Glossary</h2>'+md(glo)+refs()+'</main>','Project, equations, glossary, references')
for k,v in web.items(): (H/k).write_text(v)
def printed(pg):
    KEY.clear(); chs=''.join(f'<section class="chap">{chapter(c,1)}</section>' for c in CH)
    key='';l=0
    for ch,n,a,o,w in KEY: key+=(f'<h3>Chapter {ch}</h3>' if ch!=l else '')+f'<p style="margin:0 0 3px"><b>{n}{a}</b> {o}. {w}</p>'; l=ch
    rec=''.join(f'<tr><td><b>{m[1]}</b><br>{m[2]}</td><td></td><td></td></tr>' for m in figs.MEM)
    return page(TITLE,f'<main><h1>{TITLE}</h1><p style="font-size:14pt;font-weight:600">{SUB}</p>{HOW}</main><section class="chap"><main><h1>Contents</h1>{toc(1,pg)}<ol class="toc"><li><div><b>+</b><span>Empty memory walk, project, equations, glossary, answers, references</span><span>{pg.get("end","")}</span></div></li></ol></main></section>{chs}<section class="chap"><main><h1 id="endm">The empty memory walk</h1><p>Without looking back, write what you remember about each model: eight facts for GCAM and MESSAGEix, three for the others. Then check the memory pages.</p><table class="recall"><tr><th>Model and place</th><th>What I remember</th><th>What I missed</th></tr>{rec}</table></main></section><section class="chap"><main>{md(proj)}<h2>Equation sheet</h2>{md(eqs)}</main></section><section class="chap"><main><h2>Glossary</h2><div class="gl">{md(glo).replace(". <strong>",".</p><p><strong>")}</div></main></section><section class="chap"><main><h2>Answers</h2><div class="gl">{key}</div></main></section><section class="chap"><main>{refs()}<h2>About this edition</h2><p>Text, drawings and small models were prepared with Claude for Syed Masiur Rahman, KFUPM. Facts about the models follow their published documentation (GCAM 9.1 for the GCAM core). Check the current documentation before you use a number in research. The way of teaching was inspired by Dan Roam, Aditya Bhargava, David Macaulay, Barbara Oakley, Graham Shaw, Josh Starmer and Harry Lorayne. No text or drawing by any of these authors is used.</p></main></section>','','print')
if '--pdf' in sys.argv:
    from playwright.sync_api import sync_playwright; import pypdf
    P=H/'_print.html'; cov=H/'_cover.html'; cov.write_text(f'<style>@page{{size:176mm 250mm;margin:0}}@font-face{{font-family:Overpass;font-weight:800;src:url(assets/fonts/overpass-latin-800-normal.woff2)}}@font-face{{font-family:Overpass;font-weight:600;src:url(assets/fonts/overpass-latin-600-normal.woff2)}}body{{margin:0;font-family:Overpass}}svg{{position:absolute;width:176mm;height:249.8mm}}div{{position:absolute;left:15mm;top:14mm;width:130mm}}h1{{font-size:46pt;line-height:1;margin:0;font-weight:800}}p{{font-size:15pt;font-weight:600;margin:4mm 0;line-height:1.25;width:96mm}}</style>{figs.cover}<div><h1>Follow One Car</h1><p>{SUB}</p></div>')
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(); g.on('pageerror',lambda e:print('ERR',e)); pg={}
        g.goto(cov.as_uri()); g.wait_for_timeout(300); g.pdf(path='/tmp/c.pdf',prefer_css_page_size=True,print_background=True)
        for k in (0,1):
            P.write_text(printed(pg)); g.goto(P.as_uri()); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500)
            g.pdf(path='/tmp/b.pdf',width='176mm',height='250mm',print_background=True,margin=dict(top='14mm',bottom='17mm',left='15mm',right='15mm'),display_header_footer=True,header_template='<span></span>',footer_template='<div style="font:8.5px Arial;width:100%;text-align:center;color:#50535a"><span class="pageNumber"></span></div>')
            for i,x in enumerate(pypdf.PdfReader('/tmp/b.pdf').pages,1):
                t=x.extract_text(); m=re.search(r'Chapter (\d+), (?:'+'|'.join(PC)+')',t)
                if m: pg.setdefault(int(m[1]),i)
                if 'The empty memory walk' in t: pg['end']=i
        b.close()
    w=pypdf.PdfWriter(); w.append('/tmp/c.pdf',pages=(0,1)); w.append('/tmp/b.pdf')
    for c in CH: w.add_outline_item(f'{c["n"]}. {c["t"]}',pg[c['n']])
    w.add_metadata({'/Title':TITLE+': '+SUB}); w.write(H/'follow-one-car.pdf'); P.unlink(); cov.unlink(); print('pages',len(w.pages),pg)
