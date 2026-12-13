"""Build 'GCAM in three goes' (static site) from content/m*.json.  Usage: python3 build.py"""
import json, glob, os, html, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "content"))
from qbank import Q as QB
from qhooks import H as QH, PALACE
import extra  # noqa: F401  (adds modules 1.7–1.10 and 3.9 to the mind maps, question bank and palace)
from threads import THREADS
from challenges import CH
from models import MODELS
from family import FAMILY, WIDER
from concepts import GROUPS as CGROUPS
from loops import MODELS as CLOOPS
ICONS = json.load(open(os.path.join(ROOT, "content", "icons.json")))
SYSICON = dict(economy="people", energy="bolt", land="leaf", water="drop", climate="thermo", policy="scale", neutral="market", data="chart")
LEAFKW = [("price", "coin"), ("cost", "coin"), ("$", "coin"), ("co2", "cloud"), ("emission", "cloud"), ("warm", "thermo"), ("°c", "thermo"), ("land", "leaf"), ("forest", "tree"),
          ("crop", "wheat"), ("food", "wheat"), ("water", "drop"), ("basin", "drop"), ("solar", "sun"), ("wind", "wind"), ("car", "car"), ("transport", "car"), ("truck", "truck"), ("freight", "truck"),
          ("air", "plane"), ("people", "people"), ("population", "people"), ("gdp", "chart"), ("income", "coin"), ("market", "market"), ("solver", "gear"), ("logit", "dice"), ("share", "dice"),
          ("xml", "code"), ("code", "code"), ("query", "search"), ("model", "layers"), ("scenario", "map"), ("ssp", "map"), ("policy", "scale"), ("tax", "scale"), ("cap", "scale"),
          ("loop", "loop"), ("feedback", "loop"), ("uncertain", "dice"), ("run", "gear"), ("time", "clock"), ("year", "clock"), ("paper", "pen"), ("report", "pen"), ("literature", "book"), ("energy", "bolt"), ("electric", "bolt")]


def leaf_icon(t):
    tl = t.lower()
    return next((ic for k, ic in LEAFKW if k in tl), None)


FIGDIR = os.path.join(ROOT, "assets", "img", "fig")
FIGCAP = json.load(open(os.path.join(FIGDIR, "captions.json"))) if os.path.exists(os.path.join(FIGDIR, "captions.json")) else {}


def figure_html(mid):
    f = os.path.join(FIGDIR, f"m{mid}.svg")
    if not os.path.exists(f): return ""
    t, cap = FIGCAP.get(mid, ["", ""])
    return (f'<figure class="figure-card">{open(f, encoding="utf-8").read()}<figcaption><b>Picture it: {esc(t)}.</b> <span>{esc(cap)}</span>'
            f'<button class="btn quiet fig-play" type="button">Pause animation</button></figcaption></figure>')


def icon_svg(name, cls=""):
    return f'<svg viewBox="0 0 24 24" class="{cls}" aria-hidden="true"><path d="{ICONS.get(name, "")}"/></svg>'


def threads_html(mid):
    out = []
    for t in THREADS:
        stops = t["stops"]
        idx = next((i for i, st in enumerate(stops) if st[0] == mid), None)
        if idx is None: continue
        steps = "".join(f'<div class="thread-step g{i + 1}{" here" if i == idx else ""}"><div class="tgo">Go {i + 1} · <a href="{slug_of(st[0])}.html">{st[0]}</a></div>{esc(st[1])}</div>' for i, st in enumerate(stops))
        rec = ""
        if idx > 0:
            q, a = stops[idx - 1][2], stops[idx - 1][3]
            rec = f'<div class="thread-recall"><b>Recall from Go {idx}:</b> {esc(q)} <button class="btn quiet" type="button">Show answer</button><div class="ans">{esc(a)}</div></div>'
        else:
            rec = f'<div class="thread-recall"><b>Looking ahead:</b> this idea returns in Go 2 (module {stops[1][0]}) and Go 3 (module {stops[2][0]}), each time deeper.</div>'
        out.append(f'<div class="thread"><h4>{icon_svg(t["icon"])}Concept thread: {esc(t["name"])}</h4><div class="thread-steps">{steps}</div>{rec}</div>')
    if not out: return ""
    return '<h3>The same idea in three goes</h3><p class="small muted">Every core idea comes back in each go, one level deeper. <a href="../spiral.html">See all concept threads</a>.</p>' + "".join(out)


SLUGS = {}


def slug_of(mid):
    return SLUGS.get(mid, "")
SYS = ["economy", "energy", "land", "water", "climate", "policy"]
SYSNAME = dict(economy="Economy and people", energy="Energy", land="Land and food", water="Water", climate="Emissions and climate", policy="Policy")
SITE = "GCAM in three goes"
VER = "20261204b"  # cache-busting tag for CSS/JS
esc = lambda s: html.escape(str(s), quote=True)

# ------------------------------------------------------------------ the three goes
GO = {
    1: dict(name="Foundations", short="Foundations", depth="Introductory",
            promise="Understand what GCAM and other integrated assessment models are for, what goes in, what comes out, and how to read a scenario.",
            style="Pictures first. Every idea is a diagram you can click and a small explorer where you predict an answer, then check it. No code needed and no maths beyond percentages.",
            need="Nothing. Curiosity about climate and energy, and comfort reading a simple chart.",
            produce=["A one-page explanation, in your own words, of what an IAM is and is not",
                     "Your own reading of one IPCC scenario chart: what the labels mean and what the band shows",
                     "A first walk through GCAM: its regions, markets, land, water and climate model"],
            entry=[("An integrated assessment model is best described as…", ["A forecast of the future", "A consistent what-if machine", "A weather model run longer", "A tool that chooses climate policy"], 1, "It works out what follows from assumptions, consistently. It does not predict or decide."),
                   ("Warming depends mostly on…", ["This year's emissions", "The running total of CO2 emitted", "The price of oil", "The number of models"], 1, "Warming tracks cumulative CO2: about 0.45 °C per 1,000 Gt."),
                   ("In 'SSP2-4.5', the 4.5 is…", ["4.5 °C of warming", "Forcing of 4.5 W/m² in 2100", "4.5 billion people", "4.5 Gt of CO2"], 1, "SSP is the story about society; the number is the radiative forcing in 2100.")],
            exit=["I can explain in two sentences what an IAM is and is not", "I can explain why warming follows cumulative emissions, and use a carbon budget",
                  "I can split CO2 into people, income, energy per $ and CO2 per energy", "I can explain what a carbon price does and why the discount rate matters",
                  "I can decode an SSP-RCP label and an AR6 category", "I can describe GCAM's main parts and why results are read as Policy minus Reference"],
            handbook="downloads/Go1-Study-Guide-See-the-Whole-Picture.pdf", kit=None),
    2: dict(name="Build and Implement", short="Build and Implement", depth="Intermediate",
            promise="Open each GCAM component, see the rule it follows and the numbers it needs, and trace how it pushes on the others.",
            style="Every module starts from a connections map, explains the mechanism with a worked calculation, and ends with a small model you build and run, in Python in the browser or in R on your machine.",
            need="Go 1, or its exit check. Basic Python or R: variables, functions, a loop.",
            produce=["Nine small working models of GCAM's mechanisms, in Python and R", "A note tracing one feedback between components through real GCAM output",
                     "Your first GCAM run read into R or Python with rgcam or gcamreader"],
            entry=[("In GCAM, the marketplace…", ["Sets prices by government rule", "Adjusts prices until supply equals demand in every market", "Uses perfect foresight", "Only covers energy"], 1, "The solver moves prices until all markets clear at once, period by period."),
                   ("A logit share rule means that…", ["The cheapest option takes everything", "Cheaper options get larger, but not all, shares", "Shares are fixed", "Shares follow population"], 1, "The logit spreads the market by relative cost; the exponent sets how sharply."),
                   ("A carbon price and an emissions cap are…", ["Unrelated", "Two ways to reach the same outcome", "Only used for land", "Inputs to Hector"], 1, "A cap is met by finding the carbon price that delivers it.")],
            exit=["I can describe each GCAM component, its main rule and its inputs and outputs", "I can calculate logit shares and calibrate share weights by hand",
                  "I can explain how GCAM's solver clears many markets in each period", "I can trace at least three feedbacks, such as bioenergy to land to food prices",
                  "I can run the toy models and change an assumption", "I can read GCAM output into R or Python and compare a policy run with the Reference"],
            handbook="downloads/Go2-Component-Handbook-Open-the-Boxes.pdf", kit="downloads/go2-kit.zip"),
    3: dict(name="Research Frontier", short="Research Frontier", depth="Advanced",
            promise="Design, build and defend a research study with GCAM, using the transport sector as the running case.",
            style="Each module reads like a research brief: the question, the method, the implementation in GCAM's XML and code, the evidence from the literature, and the pitfalls.",
            need="Go 2, or its exit check. A GCAM 9.x installation for the implementation steps, plus R or Python.",
            produce=["A research proposal with a scenario design matrix and an uncertainty plan", "Add-on XML scenarios for transport technologies and policies, run as a batch",
                     "A reproducible analysis: decomposition, sensitivity and scenario discovery", "A short paper and talk following the GCAM community guidelines"],
            entry=[("Passenger mode choice in GCAM includes…", ["Only fuel cost", "Money cost plus the value of time", "Only vehicle price", "Only speed"], 1, "The generalised cost adds wage-based time cost to money cost."),
                   ("An add-on XML file…", ["Replaces GCAM's source code", "Changes selected inputs and is loaded after the base files", "Is a query", "Must contain every region"], 1, "Add-ons override the base inputs they name; load order matters."),
                   ("Scenario discovery finds…", ["The single best scenario", "Which combinations of inputs lead to an outcome of interest", "The base year", "The solver tolerance"], 1, "It searches an ensemble for the input ranges that explain, say, high emissions.")],
            exit=["I can explain how GCAM represents passenger and freight transport, including value of time", "I can write and load add-on XML for costs, load factors, share weights and policies",
                  "I can design a scenario matrix with an uncertainty plan", "I can decompose a change in transport CO2 and run scenario discovery",
                  "I can place my question in the literature and state what GCAM cannot see", "I can report results reproducibly and in IAMC format"],
            handbook="downloads/Go3-Research-Handbook-GCAM-Transport.pdf", kit="downloads/go3-transport-kit.zip"),
}

# module page section names differ by go: the same content, a different reading order and voice
LABELS = {
    1: dict(overview="Start here", picture="Look", explore="Predict, then check", challenge="Simulation challenges", parts="The parts", code="Try a quick calculation", take="Remember", quiz="Check yourself", more="Words and links"),
    2: dict(overview="Start here", picture="Connections map", explore="Play with it", challenge="Simulation challenges", parts="The parts", code="Build it", take="Remember", quiz="Check yourself", more="Words and links"),
    3: dict(overview="Research brief", picture="The system under study", explore="Stress-test it", challenge="Research challenges", parts="Key elements", code="Implement it", take="Research notes", quiz="Check yourself", more="Reading list"),
}
ORDER = {1: ["overview", "picture", "explore", "challenge", "sections", "parts", "code", "mindmap", "take", "quiz", "more"],
         2: ["overview", "picture", "parts", "sections", "code", "explore", "challenge", "mindmap", "take", "quiz", "more"],
         3: ["overview", "picture", "sections", "parts", "code", "explore", "challenge", "mindmap", "take", "quiz", "more"]}


def load():
    mods = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, "content", "m*.json")))]
    mods.sort(key=lambda m: (m["go"], [int(x) for x in m["id"].split(".")]))
    return mods


def head(title, desc, depth=0, extra=""):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&family=Atkinson+Hyperlegible+Mono:wght@400;600&family=Atkinson+Hyperlegible+Next:wght@400;600;700&family=Noto+Naskh+Arabic:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/css/site.css?v={VER}">
<link rel="icon" href="{up}assets/img/icon.svg" type="image/svg+xml">
<script src="{up}assets/js/icons.js?v={VER}"></script>
{extra}</head>
"""


def topbar(depth, current, bodyattr=""):
    up = "../" * depth
    items = [("go1.html", "Foundations"), ("go2.html", "Build and Implement"), ("go3.html", "Research Frontier"), ("models.html", "Model atlas"), ("gcam-family.html", "GCAM family"), ("concepts.html", "Concepts"), ("causal-loops.html", "Causal loops"), ("spiral.html", "Concept spiral"), ("questions.html", "Questions"), ("papers/index.html", "Paper studies"), ("toolkit.html", "Toolkit"), ("glossary.html", "Glossary")]
    nav = "".join(f'<a href="{up}{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in items)
    dots = "".join(f'<i class="c-{s}"></i>' for s in SYS)
    return f"""<body{bodyattr}>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="{up}index.html"><span class="dots" aria-hidden="true">{dots}</span>GCAM in three goes</a>
<nav class="nav" aria-label="Main">{nav}<button class="iconbtn" id="theme" type="button" aria-label="Switch between light and dark theme">Light / dark</button></nav>
</div></header>
"""


def foot(depth, scripts=True):
    up = "../" * depth
    s = f'<script src="{up}assets/js/diagrams.js?v={VER}"></script><script src="{up}assets/js/widgets.js?v={VER}"></script><script src="{up}assets/js/widgets2.js?v={VER}"></script><script src="{up}assets/js/site.js?v={VER}"></script><script src="{up}assets/js/challenges.js?v={VER}"></script>' if scripts else ""
    return f"""<footer class="site"><div class="wrap">An open course on the Global Change Analysis Model (GCAM), taught in three goes. GCAM is developed by the Joint Global Change Research Institute (PNNL); this is independent teaching material. GCAM facts follow the GCAM v8.2 documentation and the gcam-core v9.1 source; explorers and toy models are teaching versions with illustrative numbers.</div></footer>
{s}
</body></html>"""


def sysdots(systems):
    return '<span class="sysdots" aria-hidden="true">' + "".join(f'<i class="c-{s}"></i>' for s in systems) + "</span>"


def chips(systems):
    return "".join(f'<span class="sys-chip"><i class="c-{s}"></i>{SYSNAME[s]}</span>' for s in systems)


def module_list(mods, depth=0):
    up = "../" * depth
    out = ['<ol class="mlist">']
    for m in mods:
        out.append(f'<li><a href="{up}modules/{m["slug"]}.html"><span class="num">{m["id"]}</span>'
                   f'<span><span class="t">{esc(m["title"])}</span>{sysdots(m["systems"])}<span class="state" data-progress-for="{m["id"]}" aria-hidden="true"></span>'
                   f'<span class="d">{esc(m["summary"])}</span></span><span class="meta">{m["minutes"]} min<br>{esc(m["tag"])}</span></a></li>')
    out.append("</ol>")
    return "".join(out)


def code_html(c, mid, depth=1):
    up = "../" * depth
    src = c.get("source")
    if c.get("file"):
        src = open(os.path.join(ROOT, c["file"]), encoding="utf-8").read()
    runnable = c.get("runnable") and c.get("lang") == "python"
    lang = {"python": "Python", "r": "R", "xml": "XML", "bash": "Shell"}.get(c.get("lang"), c.get("lang", ""))
    btns = '<button class="btn quiet code-copy" type="button">Copy</button>'
    if c.get("file"): btns += f'<a class="btn quiet" href="{up}{c["file"]}" download>Download</a>'
    if runnable:
        btns = '<button class="btn code-run" type="button">Run in browser</button><button class="btn quiet code-reset" type="button">Reset</button>' + btns
        body = f'<textarea spellcheck="false" aria-label="Editable Python code">{esc(src)}</textarea>'
    else:
        body = f"<pre><code>{esc(src)}</code></pre>"
    exp = f'<div class="expected"><p class="small muted" style="margin:0 0 4px">Expected output</p><pre>{esc(c["expected"])}</pre></div>' if c.get("expected") else ""
    runs = '<span class="runs">Runs in your browser</span>' if runnable else ""
    return (f'<div class="codeblock" data-module="{mid}"><div class="codehead"><b>{esc(c["title"])}</b><span class="lang">{lang}</span>{runs}{btns}</div>'
            f'{body}<div class="explain-code">{c.get("explain", "")}</div>{exp}<div class="code-out" hidden aria-live="polite"></div></div>')


def module_page(m, prev, nxt, diagrams):
    mid, depth, g = m["id"], 1, m["go"]
    L = LABELS[g]
    diagrams[f"m{mid}"] = m["diagram"]
    toc, body = [], []

    def sec(anchor, title, content):
        toc.append(f'<li><a href="#{anchor}">{esc(title)}</a></li>')
        body.append(f'<section id="{anchor}"><h2>{esc(title)}</h2>{content}</section>')

    narr = (f'<div class="narration" data-module="{mid}"><div class="narr-bar"><button class="btn narr-play" type="button">Listen</button>'
            f'<button class="btn quiet narr-stop" type="button">Stop</button><span class="muted small">Spoken overview</span>'
            f'<button class="narr-lang" type="button" data-lang="en" aria-pressed="true">English</button><button class="narr-lang" type="button" data-lang="ar" aria-pressed="false">العربية</button>'
            f'<span class="narr-status" aria-live="polite"></span></div><details><summary>Read the transcript</summary>'
            f'<p class="narr-en">{esc(m["narration_en"])}</p><p class="narr-ar" lang="ar" dir="rtl" hidden>{esc(m["narration_ar"])}</p></details></div>')
    lead = {1: "By the end you can", 2: "By the end you can", 3: "In this module you will"}[g]
    outcomes = "<ul class='outcomes'>" + "".join(f"<li>{esc(o)}</li>" for o in m["outcomes"]) + "</ul>"
    d = m["diagram"]
    blocks = {}
    blocks["overview"] = lambda: sec("start", L["overview"], f'<h3 style="margin-top:0">{lead}</h3>{outcomes}{narr}{threads_html(mid)}')
    intro = {1: "Select any box to see what it is, or play the walkthrough to see the idea unfold.",
             2: "This component and the parts of GCAM it trades with. Select a box for detail, or play the walkthrough to follow the mechanism.",
             3: "Select a box for detail, or play the walkthrough."}[g]
    blocks["picture"] = lambda: sec("picture", L["picture"], figure_html(mid) + f'<p class="prose"><b>{esc(d.get("title", ""))}.</b> {intro}</p>'
                                    f'<div class="diagram-box"><div id="dg-{mid.replace(".", "-")}" data-diagram="m{mid}"><p class="muted">This diagram needs JavaScript. {esc(d.get("caption", ""))}</p></div></div>')

    def parts():
        if not m.get("components"): return
        rows = "".join(f'<tr><td><b>{esc(r["name"])}</b></td><td>{esc(r["purpose"])}</td><td>{esc(r["analogy"])}</td></tr>' for r in m["components"]["rows"])
        sec("parts", L["parts"], f'<p class="prose">{esc(m["components"].get("caption", ""))}</p><div class="tscroll"><table class="tbl"><thead><tr><th>Part</th><th>What it does</th><th>Think of it as</th></tr></thead><tbody>{rows}</tbody></table></div>')
    blocks["parts"] = parts

    def sections():
        callouts = m.get("callouts", [])
        for i, s in enumerate(m["sections"]):
            extra = "".join(f'<div class="callout {c["kind"]}"><h4>{esc(c["title"])}</h4>{c["html"]}</div>' for c in callouts if c["after"] == i)
            sec(f"s{i + 1}", s["heading"], f'<div class="prose">{s["html"]}</div>{extra}')
    blocks["sections"] = sections

    def explore():
        if not m.get("explorer"): return
        e = m["explorer"]
        pr = f'<div class="predict"><b>Predict first:</b> {esc(e.get("predict", ""))}</div>' if e.get("predict") else ""
        sec("explore", L["explore"], f'<div class="explorer" data-widget="{e["widget"]}" data-module="{mid}"><p class="prose">{esc(e.get("intro", ""))}</p>{pr}<div class="explorer-box"><p class="muted">This explorer needs JavaScript.</p></div></div>')
    blocks["explore"] = explore

    def challenge():
        if mid not in CH: return
        lead3 = {1: "Steer a small model to a goal. Predict first, then move the sliders until the gauge turns green, and press Check. Stars reward first-try solves.",
                 2: "The same ideas as Go 1, one level deeper: hit each target with the mechanism you just studied.",
                 3: "Research-style tasks: reproduce, calibrate or stress-test a result with a toy version of the method."}[g]
        sec("challenges", L["challenge"], f'<p class="prose">{lead3}</p><div class="challenges" data-module="{mid}"><noscript>These challenges need JavaScript.</noscript></div>'
            f'<script>window.CHALLENGES = window.CHALLENGES || {{}}; window.CHALLENGES[{json.dumps(mid)}] = {json.dumps(CH[mid], ensure_ascii=False)};</script>')
    blocks["challenge"] = challenge

    def code():
        if not m.get("code"): return
        lead2 = {1: "A few lines of Python that do the arithmetic above. Press Run: nothing to install.",
                 2: "Examples marked 'Runs in your browser' run here; edit a number and run again. The R version is identical; download it for RStudio.",
                 3: "Real files from the Go 3 transport kit. XML and analysis scripts are for your own GCAM installation; Python marked 'Runs in your browser' runs here."}[g]
        sec("code", L["code"], f'<p class="prose">{lead2}</p>' + "".join(code_html(c, mid) for c in m["code"]))
    blocks["code"] = code
    def mmap():
        tip = {1: "The whole module on one zooming map. Use it to preview before reading, or to recall afterwards with Test yourself.",
               2: "Each branch is a section of this module; each box an idea to recall. Try Test yourself before the quiz.",
               3: "A map of the research module: each branch a section, each box a point to be able to defend."}[g]
        sec("mindmap", "Mind map", f'<p class="prose">{tip}</p>' + mm_markup(f"m{mid}", "", embed=True, label=f"Mind map of module {mid}"))
    blocks["mindmap"] = mmap
    def take():
        st = next((x for x in PALACE[g]["stations"] if x[0] == mid), None)
        box = (f'<div class="callout try remember"><h4>Remember it: memory palace, {esc(PALACE[g]["place"].lower())} · {esc(st[1].lower())}</h4>'
               f'<p>{esc(st[2])}</p><p class="small">Picture the scene for ten seconds. Then <a href="../questions.html?m={mid}">test yourself on this module</a>, with an intuition and a memory hook for every answer, or <a href="../questions.html?go={g}&amp;view=palace">walk the whole Go {g} palace</a>.</p></div>') if st else ""
        sec("takeaways", L["take"], "<ul class='takeaways'>" + "".join(f"<li>{esc(t)}</li>" for t in m["takeaways"]) + "</ul>" + box)
    blocks["take"] = take

    def quiz():
        qs = []
        for i, q in enumerate(m["quiz"]):
            opts = "".join(f'<button class="opt" type="button">{esc(o)}</button>' for o in q["options"])
            qs.append(f'<div class="q" data-answer="{q["answer"]}"><p>{i + 1}. {esc(q["q"])}</p><div class="opts">{opts}</div><p class="fb" hidden><b class="verdict"></b>{esc(q["explain"])}</p></div>')
        sec("check", L["quiz"], f'<div class="quiz" data-module="{mid}">{"".join(qs)}<p class="quiz-result" hidden aria-live="polite"></p><button class="btn quiet quiz-again" type="button">Try the questions again</button></div><p class="prose">More practice: <a href="../questions.html?m={mid}">{sum(1 for q in QB if q[0] == mid)} short-answer questions with model answers</a> for this module in the question bank.</p>')
    blocks["quiz"] = quiz

    def more():
        words = "<dl class='glist'>" + "".join(f'<div class="gterm"><dt>{esc(x["term"])}</dt><dd>{esc(x["def"])}</dd></div>' for x in m["glossary"]) + "</dl>"
        res = "<ul class='reslist'>" + "".join(f'<li><a href="{esc(r["url"])}" target="_blank" rel="noopener">{esc(r["title"])}</a><span class="why">{esc(r["why"])}</span></li>' for r in m["resources"]) + "</ul>"
        dls = ("<h3>Downloads</h3><div class='dl'>" + "".join(f'<a class="btn quiet" href="../{esc(x["path"])}">{esc(x["label"])}</a>' for x in m["downloads"]) + "</div>") if m.get("downloads") else ""
        sec("more", L["more"], f"<h3 style='margin-top:0'>New words</h3>{words}<h3>Read further</h3>{res}{dls}")
    blocks["more"] = more
    for k in ORDER[g]: blocks[k]()

    pager = '<nav class="pager" aria-label="Module navigation">'
    pager += f'<a href="{prev["slug"]}.html"><span class="dir">Previous</span>{prev["id"]} {esc(prev["title"])}</a>' if prev else f'<a href="../go{g}.html"><span class="dir">Back to</span>Go {g}: {esc(GO[g]["name"])}</a>'
    pager += f'<a class="next" href="{nxt["slug"]}.html"><span class="dir">Next</span>{nxt["id"]} {esc(nxt["title"])}</a>' if nxt else f'<a class="next" href="../go{g}.html#exit"><span class="dir">End of Go {g}</span>Take the exit check</a>'
    pager += "</nav>"
    page = head(f'{mid} {m["title"]} · {SITE}', m["summary"], depth) + topbar(depth, f"go{g}.html", f' data-module="{mid}" data-go="{g}"')
    page += f"""<main id="main" class="wrap">
<p class="crumbs"><a href="../index.html">Home</a> / <a href="../go{g}.html">Go {g}: {esc(GO[g]["name"])}</a> / Module {mid}</p>
<header class="mhead go{g}"><p class="eyebrow"><span class="golevel">Go {g} · {GO[g]["depth"]}</span> Module {mid}, {m["minutes"]} minutes, {esc(m["tag"].lower())}</p><h1>{esc(m["title"])}</h1><p class="summary">{esc(m["summary"])}</p><div>{chips(m["systems"])}</div></header>
<div class="mlayout"><nav class="outline" aria-label="On this page"><p>On this page</p><ol>{"".join(toc)}</ol><p><a href="#mindmap">This module's mind map</a><br><a href="../mindmap-go{g}.html">Go {g} mind map</a></p></nav>
<div class="mmain">{"".join(body)}
<div class="done-row"><button class="btn" id="mark-done" type="button" aria-pressed="false">Mark this module as studied</button><span class="muted small">Saved in this browser only.</span></div>
{pager}</div></div></main>
""" + mm_script(f"m{mid}", module_mindmap_data(m), depth) + foot(depth)
    return page


# ------------------------------------------------------------------ the GCAM system, seen at three depths
def node(id, label, sub, x, y, sys, d1, d2, d3, w=200):
    return {"id": id, "label": label, "sub": sub, "x": x, "y": y, "w": w, "h": 64, "sys": sys, "detail": {"1": d1, "2": d2, "3": d3}}


HERO = {
    "title": "The GCAM system", "caption": "People, energy, land and water trade through one marketplace every five years; emissions go to the Hector climate model. Choose a depth, then select a box.",
    "nodes": [
        node("soc", "People and economy", "population, GDP", 130, 80, "economy",
             "How many people, and how rich. More people and higher incomes mean more demand for energy, food and water.",
             "Population and labour productivity per region come from the Shared Socioeconomic Pathways; GDP drives every demand through income elasticities. GCAM 9.0 added the KLEAM macro module.",
             "Research angle: income and wage growth set the value of travel time, so they shift transport mode choice. Test faster and slower GDP paths as a sensitivity."),
        node("en", "Energy", "resources, power, fuels, demand", 450, 80, "energy",
             "Coal, oil, gas, sun, wind and biomass become electricity and fuels that homes, factories and vehicles use.",
             "Graded resource supply curves; electricity with a value-factor adjustment for wind and solar; refining, hydrogen; buildings, industry and transport demands. Technologies compete by nested logit.",
             "Research angle: transport sits here, as passenger and freight sectors nested by mode, size class and technology, with costs from OTAQ_trn_data_EMF37.csv and absolute-cost logits inside modes."),
        node("mk", "Marketplace", "prices clear every market", 450, 250, "neutral",
             "Every good has a price. The model keeps adjusting prices until what is supplied equals what is wanted.",
             "Recursive-dynamic partial equilibrium: in each 5-year period the solver (Broyden's method) adjusts all prices until excess demand is below tolerance in every market. No foresight.",
             "Research angle: check the solver log for unsolved markets before you trust a run; constraints (caps) add markets whose prices are shadow prices."),
        node("land", "Land and food", "crops, forests, bioenergy", 130, 250, "land",
             "Land is shared between crops, animals, forests and energy crops, depending on what earns the most.",
             "More than 300 land units; nested logit on expected profit per hectare; yields, land carbon, and a land-carbon price when carbon is priced.",
             "Research angle: biofuels for aviation and shipping pull on this land; trace the land and food-price side effects of transport policy."),
        node("wat", "Water", "235 basins", 130, 420, "water",
             "Farms, power plants, factories and towns all need water; each river basin has only so much.",
             "Withdrawals and consumption by sector in 235 basins; supply from renewable water, then groundwater, then desalination, with a basin water price.",
             "Research angle: electrifying transport raises power demand, and power plants need cooling water in water-stressed basins."),
        node("em", "Emissions", "CO2 and other gases", 450, 420, "climate",
             "Burning fuel, clearing land and some industries release CO2 and other gases.",
             "Emissions are activity × emission factor, with marginal abatement cost curves for non-CO2 gases and land-use change emissions from the land model.",
             "Research angle: tailpipe CO2 vs upstream emissions in power and hydrogen; report both, and decompose changes into activity, structure, intensity and carbon."),
        node("cl", "Climate (Hector)", "concentrations, warming", 770, 420, "climate",
             "Emissions add up in the air and warm the planet.",
             "Hector, a simple climate model run inside GCAM each period, turns emissions into concentrations, radiative forcing and temperature.",
             "Research angle: climate targets can be imposed as constraints; for uncertainty, pair GCAM with an emulator such as FaIR or MAGICC."),
        node("pol", "Policy", "carbon price, limits, standards", 770, 165, "policy",
             "A policy changes the rules: a price on carbon, a limit on emissions, or a standard on technologies.",
             "Carbon prices (in 1990$ per tonne of carbon), emissions constraints solved as markets, climate targets, and portfolio standards built as credit markets.",
             "Research angle: a zero-emission-vehicle standard can be built as a credit market in add-on XML; test it against a carbon price that gives the same emissions.")],
    "edges": [
        {"from": "soc", "to": "en", "label": "energy demand"}, {"from": "soc", "to": "land", "label": "food demand"},
        {"from": "en", "to": "mk", "label": "supply, demand"}, {"from": "land", "to": "mk", "label": "crops, biomass"},
        {"from": "mk", "to": "en", "label": "prices", "sys": "neutral"}, {"from": "wat", "to": "land", "label": "irrigation"},
        {"from": "en", "to": "em", "label": "fuel CO2"}, {"from": "land", "to": "em", "label": "land-use CO2"},
        {"from": "em", "to": "cl", "label": "emissions"}, {"from": "pol", "to": "mk", "label": "carbon price"}, {"from": "wat", "to": "em", "sys": "water", "label": "cooling water"}],
    "tour": [
        {"focus": ["soc"], "text": "Start with people: how many, and how rich. These come from the Shared Socioeconomic Pathways."},
        {"focus": ["soc", "en", "land"], "edges": [["soc", "en"], ["soc", "land"]], "text": "People need energy services and food, so demand flows into the energy system and onto the land."},
        {"focus": ["en", "land", "mk"], "edges": [["en", "mk"], ["land", "mk"], ["mk", "en"]], "text": "Every good is traded in a market. The solver moves prices until supply meets demand everywhere at once."},
        {"focus": ["wat", "land", "em"], "edges": [["wat", "land"], ["wat", "em"]], "text": "Water links farms and power plants: irrigation and cooling compete for each basin's supply."},
        {"focus": ["en", "land", "em", "cl"], "edges": [["en", "em"], ["land", "em"], ["em", "cl"]], "text": "Activities release emissions, and Hector turns them into warming."},
        {"focus": ["pol", "mk"], "edges": [["pol", "mk"]], "text": "A policy changes prices. Run the same world with and without it: the difference is the policy's effect."}]}


# ------------------------------------------------------------------ zooming mind maps (Prezi-style)
def short(t, n=46):
    t = re.sub(r"<[^>]+>", "", t).strip()
    return t if len(t) <= n else t[:n - 1].rsplit(" ", 1)[0] + "…"


def mindmap_data(g, mods):
    return {"title": f"Go {g}: {GO[g]['name']}", "center": f"Go {g}", "subtitle": GO[g]["name"], "promise": GO[g]["promise"],
            "branches": [{"id": m["id"], "title": m["title"], "sys": m["systems"][0], "href": f"modules/{m['slug']}.html", "summary": m["summary"], "hrefLabel": f"Open module {m['id']}",
                          "img": f"assets/img/fig/m{m['id']}.svg" if os.path.exists(os.path.join(FIGDIR, f"m{m['id']}.svg")) else None,
                          "leaves": [b[0] for b in __import__("mindmaps").MM[m["id"]]][:6], "notes": m["takeaways"][:4]} for m in mods]}


MM_HELP = "Press Start, then Next (or the arrow keys) to zoom into each branch. Select any box to zoom to it, and any idea for its explanation. Scroll or pinch to zoom, drag to move, F for full screen. Test yourself hides the ideas until you select them."


def mm_markup(key, title_html, extra_btn="", embed=False, label="Zooming mind map"):
    return f"""<div class="mm{' embed' if embed else ''}" data-mm="{key}">
<div class="mm-bar{'' if embed else ' wrap'}"><div>{title_html}<p class="muted small">{MM_HELP}</p></div>
<div class="btnrow"><button class="btn mm-start" type="button">Start</button><button class="btn quiet mm-prev" type="button">Back</button><button class="btn quiet mm-next" type="button">Next</button><button class="btn quiet mm-all" type="button">Whole map</button><button class="btn quiet mm-recall" type="button" aria-pressed="false">Test yourself</button><button class="btn quiet mm-full" type="button">Full screen</button>{extra_btn}</div></div>
<div class="mm-stage" tabindex="0" aria-label="{esc(label)}"><svg class="mm-svg" role="img" aria-label="{esc(label)}"></svg>
<aside class="mm-notes" aria-live="polite"></aside><p class="mm-step"></p></div></div>"""


def mm_script(key, data, depth):
    up = "../" * depth
    return f'<script>window.MINDMAPS = window.MINDMAPS || {{}}; window.MINDMAPS[{json.dumps(key)}] = {json.dumps(data, ensure_ascii=False)};</script><script src="{up}assets/js/mindmap.js?v={VER}"></script>'


def module_mindmap_data(m):
    from mindmaps import MM
    branches = []
    for i, (title, sysk, summary, leaves) in enumerate(MM[m["id"]]):
        branches.append({"id": str(i + 1), "title": title, "sys": sysk or m["systems"][0], "href": f"#s{i + 1}",
                         "hrefLabel": "Read this section: " + re.sub(r"<[^>]+>", "", m["sections"][i]["heading"]),
                         "summary": summary, "leaves": [dict({"t": t, "n": n}, **({"i": leaf_icon(t + " " + n)} if leaf_icon(t + " " + n) else {})) for t, n in leaves]})
    return {"title": f"Module {m['id']}: {m['title']}", "center": m["title"], "subtitle": f"Go {m['go']} · Module {m['id']}", "icon": SYSICON.get(m["systems"][0], "globe"),
            "promise": m["summary"], "branches": branches}


def mindmap_page(g, data):
    page = head(f"Go {g} mind map · {SITE}", f"Zooming mind map of Go {g}: {GO[g]['name']}", 0) + topbar(0, f"go{g}.html", ' class="mm-page"')
    page += f"""<main id="main" class="mm-main">
{mm_markup(f"go{g}", f'<h1 class="mm-title">Go {g} mind map</h1>', f'<a class="btn quiet" href="downloads/mindmaps/Go{g}-mind-map-path.pdf">PDF (for Prezi import)</a>', label=f"Mind map of Go {g}")}
</main>
{mm_script(f"go{g}", data, 0)}
""" + foot(0)
    return page


# ------------------------------------------------------------------ question bank
def questions_page(mods):
    import csv
    titles = {m["id"]: m["title"] for m in mods}
    slugs = {m["id"]: m["slug"] for m in mods}
    seen = {}
    data = []
    for i, (m, k, q, a) in enumerate(QB):
        j = seen.get(m, 0); seen[m] = j + 1
        it, hk = QH[m][j]
        data.append({"i": i, "m": m, "g": int(m.split(".")[0]), "k": k, "q": q, "a": a, "it": it, "hk": hk})
    os.makedirs(os.path.join(ROOT, "downloads"), exist_ok=True)
    with open(os.path.join(ROOT, "downloads", "GCAM-question-bank.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["number", "go", "module", "module title", "kind", "question", "model answer", "intuition", "memory hook"])
        for d in data: w.writerow([d["i"] + 1, d["g"], d["m"], titles[d["m"]], d["k"], d["q"], d["a"], d["it"], d["hk"]])
    counts = {g: sum(1 for d in data if d["g"] == g) for g in (1, 2, 3)}
    modopts = "".join(f'<option value="{m["id"]}" data-go="{m["go"]}">{m["id"]} {esc(m["title"])}</option>' for m in mods)
    gobtns = '<button class="narr-lang qb-go" type="button" data-go="0" aria-pressed="true">All goes</button>' + "".join(
        f'<button class="narr-lang qb-go" type="button" data-go="{g}" aria-pressed="false">Go {g} · {esc(GO[g]["short"])} ({counts[g]})</button>' for g in (1, 2, 3))
    kinds = "".join(f'<label class="qb-kind"><input type="checkbox" value="{k}" checked> {k}</label>' for k in ("Recall", "Explain", "Calculate", "Apply"))
    meta = {"titles": titles, "slugs": slugs, "goes": {g: GO[g]["name"] for g in (1, 2, 3)}}
    page = head(f"Question bank · {SITE}", f"{len(data)} short-answer questions with model answers across the three goes of the GCAM course.", 0) + topbar(0, "questions.html")
    page += f"""<main id="main" class="wrap qb">
<header class="gohead"><p class="eyebrow">Practice</p><h1>Question bank</h1>
<p class="summary">{len(data)} short-answer questions with model answers, covering every module of the three goes: {counts[1]} for Go 1, {counts[2]} for Go 2 and {counts[3]} for Go 3. Answer in your own words first, then reveal the model answer with its intuition and a memory hook, and mark how you did. Marked questions come back on a spaced-repetition schedule; your marks are saved in this browser.</p>
<div class="cta"><a class="btn quiet" href="downloads/GCAM-question-bank.csv">Download all questions (CSV)</a><button class="btn quiet qb-print" type="button">Print with answers</button></div></header>
<details class="qb-howto"><summary><b>How to make it stick:</b> six memory techniques built into this page</summary>
<div class="qb-howto-grid">
<div><h3>1. Retrieve before you read</h3><p>Answer from memory first, aloud or with <i>Write my answer first</i>. Struggling to recall is what strengthens memory; rereading feels productive but fades fast.</p></div>
<div><h3>2. Space it out</h3><p>Mark each question honestly. <i>I knew it</i> sends it away for longer (1, 3, 7, 14, then 30 days); <i>Review again</i> brings it back tomorrow. Choose <i>Due for review</i> to see only what is due today.</p></div>
<div><h3>3. Understand the why</h3><p>Every answer comes with an <b>intuition</b>: one line on why it must be so. A fact you can rebuild from a reason is a fact you cannot lose.</p></div>
<div><h3>4. Picture it</h3><p>Every answer also has a <b>memory hook</b>, a vivid and slightly absurd image. Strange pictures stick; dry sentences slide off. Use <i>Hint</i> to see the hook as a cue before the answer.</p></div>
<div><h3>5. Place it</h3><p>The <b>memory palace</b> view parks each module in a room of a place you know. Walk the route in your head and each room hands you its module.</p></div>
<div><h3>6. Mix it up</h3><p><i>Shuffle</i> across modules and goes. Mixing topics forces you to decide which idea applies, which is exactly what an exam or a research problem asks of you.</p></div>
</div></details>
<section class="qb-controls" aria-label="Filter questions">
<div class="btnrow" role="group" aria-label="Go">{gobtns}</div>
<div class="qb-row"><label>Module <select class="qb-module"><option value="">All modules</option>{modopts}</select></label>
<label>Search <input class="qb-search" type="search" placeholder="e.g. logit, Hector, LMDI"></label>
<label>Show <select class="qb-status"><option value="all">All questions</option><option value="due">Due for review (spaced)</option><option value="new">Not yet marked</option><option value="review">Marked 'review again'</option><option value="known">Marked 'I knew it'</option></select></label></div>
<div class="qb-row"><span class="muted small">Kind:</span>{kinds}</div>
<div class="qb-row"><div class="btnrow" role="group" aria-label="View"><button class="narr-lang qb-view" type="button" data-view="list" aria-pressed="true">List</button><button class="narr-lang qb-view" type="button" data-view="cards" aria-pressed="false">Flashcards</button><button class="narr-lang qb-view" type="button" data-view="palace" aria-pressed="false">Memory palace</button></div>
<button class="btn quiet qb-shuffle" type="button">Shuffle</button><button class="btn quiet qb-expand" type="button">Reveal all answers</button><button class="btn quiet qb-reset" type="button">Clear my marks</button></div>
<p class="qb-summary" aria-live="polite"></p><div class="qb-bar" aria-hidden="true"><span class="qb-bar-known"></span><span class="qb-bar-review"></span></div>
</section>
<section class="qb-list" aria-label="Questions"></section>
<section class="qb-cards" hidden aria-label="Flashcards"></section>
<section class="qb-palace" hidden aria-label="Memory palace"></section>
<noscript><p>This page needs JavaScript; the <a href="downloads/GCAM-question-bank.csv">CSV</a> has every question and answer.</p></noscript>
</main>
<script>window.QBANK = {json.dumps(data, ensure_ascii=False)}; window.QBMETA = {json.dumps(meta, ensure_ascii=False)}; window.QBPALACE = {json.dumps(PALACE, ensure_ascii=False)};</script>
<script src="assets/js/qbank.js?v={VER}"></script>
""" + foot(0)
    return page


# ------------------------------------------------------------------ build
def build():
    mods = load()
    SLUGS.update({m["id"]: m["slug"] for m in mods})
    open(os.path.join(ROOT, "assets/js/icons.js"), "w").write("window.GCAM_ICONS = " + json.dumps(ICONS) + ";\n")
    os.makedirs(os.path.join(ROOT, "modules"), exist_ok=True)
    for f in glob.glob(os.path.join(ROOT, "modules", "*.html")): os.remove(f)
    diagrams = {"hero": HERO}
    for i, m in enumerate(mods):
        same = [x for x in mods if x["go"] == m["go"]]
        j = same.index(m)
        open(os.path.join(ROOT, "modules", m["slug"] + ".html"), "w").write(module_page(m, same[j - 1] if j else None, same[j + 1] if j + 1 < len(same) else None, diagrams))
    open(os.path.join(ROOT, "questions.html"), "w").write(questions_page(mods))
    open(os.path.join(ROOT, "assets/js/diagrams.js"), "w").write("window.GCAM_DIAGRAMS = " + json.dumps(diagrams, ensure_ascii=False) + ";\n")
    for f in ("progress.html", "labs.html", "resources.html", "downloads.html"):
        p = os.path.join(ROOT, f)
        if os.path.exists(p): os.remove(p)

    ncode = sum(len(m.get("code", [])) for m in mods); nrun = sum(1 for m in mods for c in m.get("code", []) if c.get("runnable"))
    terms = {}
    for m in mods:
        for x in m["glossary"]: terms.setdefault(x["term"].strip(), (x["def"], m))

    # ---- home
    bands = []
    for g in (1, 2, 3):
        ms = [m for m in mods if m["go"] == g]
        hrs = round(sum(m["minutes"] for m in ms) / 60, 1) if ms else 0
        bands.append(f"""<a class="goband go{g}" href="go{g}.html"><span class="gb-n">Go {g}</span><span class="gb-body"><span class="gb-depth">{GO[g]["depth"]}</span>
<span class="gb-name">{esc(GO[g]["name"])}</span><span class="gb-promise">{esc(GO[g]["promise"])}</span>
<span class="gb-meta">{(str(len(ms)) + " modules · about " + str(hrs) + " hours") if ms else "Modules being added"} · you need: {esc(GO[g]["need"].split(".")[0].lower())}</span></span></a>""")
    try:
        paper_list = sorted(json.load(open(os.path.join(ROOT, "papers", "papers.json"))), key=lambda p: p["date"], reverse=True)
    except Exception:
        paper_list = []
    paper_items = "".join(f'<li><a href="papers/{p["pages"][-1]}">{esc(p["title"])}</a><span class="why">{esc(p["citation"].split(").")[0] + ")")} · {esc(p["iam"])} · {esc(p["date"])}</span></li>' for p in paper_list[:5])
    idx = head(f"{SITE}: learn the Global Change Analysis Model", "Learn GCAM three times, each time deeper: the big picture, the components and how they interact, and research with the model.", 0) + topbar(0, "index.html")
    idx += f"""<main id="main">
<section class="hero3"><div class="wrap">
<h1>Learn GCAM three times, each time deeper</h1>
<p class="lede">GCAM links people, energy, land, water and climate in one model of the world. You will meet the whole system three times: first as a picture, then as working parts that push on each other, then as a research tool you change and test.</p>
<div class="gobands">{"".join(bands)}</div>
</div></section>
<section class="section" id="papers"><div class="wrap"><h2>Latest paper studies</h2>
<p class="prose muted">One peer-reviewed journal article on GCAM and transport, studied each day: plain summary, animated model diagram, a toy explorer, exercises and a quiz.</p>
<ul class="reslist">{paper_items}</ul>
<p><a class="btn" href="papers/index.html">All {len(paper_list)} paper studies</a></p>
</div></section>
<section class="section"><div class="wrap">
<h2>The same system, three depths</h2>
<p class="prose muted">Every go covers the whole model. Choose a depth and select any part of GCAM to see how the course treats it at that level.</p>
<div class="levels"><div class="btnrow" role="group" aria-label="Choose a depth">
<button class="narr-lang lv" type="button" data-level="1" aria-pressed="true" data-blurb="Go 1: what each part is and why it matters.">Go 1 · Foundations</button>
<button class="narr-lang lv" type="button" data-level="2" aria-pressed="false" data-blurb="Go 2: the rule each part follows and what it trades with the others.">Go 2 · Build and Implement</button>
<button class="narr-lang lv" type="button" data-level="3" aria-pressed="false" data-blurb="Go 3: what a transport researcher changes, measures or worries about here.">Go 3 · Research Frontier</button></div>
<p class="lv-blurb muted">Go 1: what each part is and why it matters.</p>
<div class="diagram-box"><div id="dg-hero" data-diagram="hero" data-intro="1" data-level="1" data-hint="Select a part of GCAM."><p class="muted">GCAM connects people, energy, land, water, emissions and climate through markets.</p></div></div></div>
</div></section>
<section class="section"><div class="wrap"><h2>How the goes fit together</h2>
<div class="cols3">
<div><h3>Start where you are</h3><p>Each go opens with a three-question check. If you already know the answers, skip ahead. Each go closes with an exit check: tick off what you can do before moving on.</p></div>
<div><h3>Each go works differently</h3><p>Go 1 is pictures and predict-then-check explorers. Go 2 is connection maps and small models you build. Go 3 is a research brief for each step of a real study, with GCAM files and code.</p></div>
<div><h3>Real model, honest toys</h3><p>GCAM facts follow the v8.2 documentation and the gcam-core v9.1 source. Explorers and toy models are small teaching versions; their numbers are illustrative and say so.</p></div></div>
<p style="margin-top:18px"><a href="models.html">Model atlas: seven IAMs with animations, simulators and mind maps</a> · <a href="gcam-family.html">GCAM family: eight component models as animated decks</a> · <a href="concepts.html">Concept atlas: {sum(len(g["items"]) for g in CGROUPS)} GCAM ideas with equations, worked examples and calculators</a> · <a href="causal-loops.html">Causal loop atlas: {sum(len(m["loops"]) for m in CLOOPS)} feedback loops in GCAM and its family, one diagram per model</a> · <a href="spiral.html">Concept spiral: {len(THREADS)} ideas traced through all three goes</a> · <a href="mindmap-go1.html">Go 1 mind map</a> · <a href="mindmap-go2.html">Go 2 mind map</a> · <a href="mindmap-go3.html">Go 3 mind map</a> · <a href="toolkit.html">Toolkit: {ncode} code examples, handbooks and slides</a> · <a href="glossary.html">Glossary: {len(terms)} terms</a></p>
</div></section>
</main>
""" + foot(0)
    open(os.path.join(ROOT, "index.html"), "w").write(idx)

    # ---- go landing pages
    for g in (1, 2, 3):
        ms = [m for m in mods if m["go"] == g]
        info = GO[g]
        def rot(opts, a, i):
            k = (i * 2 + g) % len(opts)
            o = opts[k:] + opts[:k]
            return o, (a - k) % len(opts)
        eq = ""
        for i, (q, opts, a, ex) in enumerate(info["entry"]):
            opts, a = rot(opts, a, i)
            eq += f'<div class="q" data-answer="{a}"><p>{i + 1}. {esc(q)}</p><div class="opts">' + "".join(f'<button class="opt" type="button">{esc(o)}</button>' for o in opts) + f'</div><p class="fb" hidden><b class="verdict"></b>{esc(ex)}</p></div>'

        seen, res = set(), []
        for m in ms:
            for r in m["resources"]:
                if r["url"] in seen: continue
                seen.add(r["url"]); res.append(f'<li><a href="{esc(r["url"])}" target="_blank" rel="noopener">{esc(r["title"])}</a><span class="why">{esc(r["why"])} <span class="muted">· module {m["id"]}</span></span></li>')
        mats = [f'<a class="btn" href="{info["handbook"]}">Go {g} handbook (PDF)</a>', f'<a class="btn quiet" href="mindmap-go{g}.html">Zooming mind map</a>', f'<a class="btn quiet" href="questions.html?go={g}">Question bank ({sum(1 for q in QB if q[0].startswith(str(g) + "."))} questions)</a>']
        if info["kit"]: mats.append(f'<a class="btn quiet" href="{info["kit"]}">Go {g} code kit (zip)</a>')
        if g == 3: mats.append('<a class="btn quiet" href="models.html">Model atlas: 7 IAMs</a>')
        mats.append('<a class="btn quiet" href="spiral.html">Concept spiral</a>')
        prev_go = f'<a href="go{g - 1}.html">Go {g - 1}</a>' if g > 1 else ""
        nxt = f'<a class="btn" href="go{g + 1}.html">Go on to Go {g + 1}: {esc(GO[g + 1]["name"])}</a>' if g < 3 else '<a class="btn" href="toolkit.html">Start your project with the toolkit</a>'
        skip = f'All three right? You could <a href="go{g + 1}.html">skip ahead to Go {g + 1}</a>, or use this go as revision.' if g < 3 else "All three right? You are ready for the research modules."
        exitl = "".join(f'<li><label><input type="checkbox"> {esc(x)}</label></li>' for x in info["exit"])
        first = ms[0]["slug"] if ms else ""
        page = head(f"Go {g}: {info['name']} · {SITE}", info["promise"], 0) + topbar(0, f"go{g}.html", f' data-go="{g}"')
        page += f"""<main id="main" class="wrap">
<header class="gohead go{g}"><p class="eyebrow"><span class="golevel">Go {g} · {info["depth"]}</span></p><h1>{esc(info["name"])}</h1><p class="summary">{esc(info["promise"])}</p>
<div class="cta">{"<a class='btn' href='modules/" + first + ".html'>Start module " + str(g) + ".1</a>" if first else ""}{"".join(mats)}</div></header>
<div class="go-grid">
<section><h2>Is this go for you?</h2><p class="prose"><b>You need:</b> {esc(info["need"])}</p><p class="prose"><b>How it works:</b> {esc(info["style"])}</p>
<h3>Quick entry check</h3><div class="quiz" data-module="go{g}-entry">{eq}<p class="quiz-result" hidden aria-live="polite"></p></div><p class="small muted">{skip} {("Not sure? Revisit " + prev_go + ".") if prev_go else ""}</p></section>
<section><h2>What you will produce</h2><ul class="prose">{"".join(f"<li>{esc(x)}</li>" for x in info["produce"])}</ul>
<h2>The path</h2>{module_list(ms)}</section></div>
<section id="exit"><h2>Exit check</h2><p class="prose muted">Tick each statement you can honestly say. Your ticks are saved in this browser.</p>
<ul class="exitcheck checklist" data-key="go{g}-exit">{exitl}</ul><p class="exit-msg muted"></p><div class="cta">{nxt}</div></section>
<section><h2>Readings and tools for Go {g}</h2><ul class="reslist">{"".join(res)}</ul></section>
</main>""" + foot(0)
        open(os.path.join(ROOT, f"go{g}.html"), "w").write(page)
        open(os.path.join(ROOT, f"mindmap-go{g}.html"), "w").write(mindmap_page(g, mindmap_data(g, ms)))

    # ---- toolkit (code, handbooks, kits, slides, tools, progress)
    rows = []
    for m in mods:
        for c in m.get("code", []):
            run = c.get("runnable") and c.get("lang") == "python"
            tags = f'go{m["go"]} {c.get("lang", "")} {"browser" if run else "local"}'
            where = '<span class="runs">Runs in your browser</span>' if run else ("Download" if c.get("file") else "Copy from the page")
            fl = f' · <a href="{esc(c["file"])}" download>file</a>' if c.get("file") else ""
            rows.append(f'<tr class="labrow" data-tags="{tags}"><td>Go {m["go"]} · {m["id"]}</td><td><a href="modules/{m["slug"]}.html#code">{esc(c["title"])}</a>{fl}</td><td>{ {"python": "Python", "r": "R", "xml": "XML", "bash": "Shell"}.get(c.get("lang"), c.get("lang"))}</td><td>{where}</td></tr>')
    flt = "".join(f'<button class="lab-filter" type="button" data-filter="{f}" aria-pressed="{"true" if f == "all" else "false"}">{t}</button>' for f, t in [("all", "All"), ("go1", "Go 1"), ("go2", "Go 2"), ("go3", "Go 3"), ("browser", "Runs in browser"), ("python", "Python"), ("r", "R"), ("xml", "GCAM XML")])

    def size(p):
        try: return f'{os.path.getsize(os.path.join(ROOT, p)) / 1e6:.1f} MB'
        except OSError: return ""

    def item(p, t, d):
        return f'<li><a href="{p}">{esc(t)}</a> <span class="muted small">{size(p)}</span><span class="why">{esc(d)}</span></li>' if os.path.exists(os.path.join(ROOT, p)) else ""
    hand = "".join([item("study-guide/index.html", "GCAM from Zero: beginner study guide (web page)", "One guide built from all course materials and the 2025 GCAM training: how GCAM thinks, its components, scenarios, the toolbox (rgcam, Hector, Demeter, Tethys...), downscaling, a transport case, worked calculations, memory route, quiz and cheat sheet."),
                    item(GO[1]["handbook"], "Go 1 study guide: Foundations (35 pages)", "Visual overview with predict-then-check activities, a quiz and a cheat sheet."),
                    item(GO[2]["handbook"], "Go 2 handbook: Build and Implement (48 pages)", "Each GCAM component, its links to the others, and the toy models."),
                    item(GO[3]["handbook"], "Go 3 handbook: Research Frontier (68 pages)", "GCAM transport in full, literature review, scenario building, analysis, downscaling."),
                    item("downloads/Course-Structure-3-Goes.pdf", "Course structure in three goes", "Modules, outcomes, assessment, and how the original 15 weeks map onto the goes.")])
    kits = "".join([item("downloads/go2-kit.zip", "Go 2 kit: toy models in Python and R", "Nine toy models with identical Python and R versions, plus GCAM reader scripts."),
                    item("downloads/go3-transport-kit.zip", "Go 3 transport research kit", "Transport toy model, add-on XML templates, batch file, queries, decomposition, scenario discovery, downscaling, templates."),
                    item("downloads/iam-course-labs.zip", "R lab project (labs 1 to 14)", "RStudio project with lab scripts, solutions and GCAM files.")])
    papers = "".join(['<li><a href="papers/index.html">All paper studies (one journal article a day)</a><span class="why">Searchable list of every paper study, with key takeaways and a studied checkbox.</span></li>',
                      '<li><a href="papers/bev-plca-basics.html">Cars across 1.5–3 °C futures, part 1: the basics</a><span class="why">Animated car types and energy flows, grid and hydrogen mixers, a sorting game, life cycle assessment and IAM scenarios, with practice problems.</span></li>',
                      '<li><a href="papers/bev-plca.html">Cars across 1.5–3 °C futures, part 2: the paper hands-on (Šimaitis et al. 2025)</a><span class="why">Time machine, footprint calculator, breakeven race, 5,000-car Monte Carlo and sensitivity explorer, with worked exercises and a quiz.</span></li>',
                      item("downloads/papers/BEV-pLCA-Simaitis2025-slides.pptx", "Beginner slides (PowerPoint)", "21 slides with speaker notes; a PDF version sits beside it."),
                      item("downloads/papers/BEV-pLCA-Simaitis2025-study-guide.pdf", "Brief study guide (PDF)", "Three pages: build-up of ideas, numbers to remember, self-test and glossary."),
                      '<li><a href="labs/papers/bev_plca_toy.py" download>bev_plca_toy.py</a><span class="why">The teaching model behind the explorers, with worked solutions.</span></li>',
                      '<li><a href="papers/bev-plca-implementation-guide.md">Implementation guide: replicate the study with Claude Code in VS Code</a><span class="why">Three tracks: teaching model, full premise + ecoinvent replication, and a GCAM variant.</span></li>',
                      '<li><a href="papers/ev-materials-china/index.html">Battery metal prices and China\'s EVs in GCAM (Wang et al. 2023)</a><span class="why">Animated cost-to-choice chain, a toy logit car market with metal price scenarios, predict-then-check, a logit-by-hand exercise and a quiz.</span></li>',
                      '<li><a href="papers/hydrogen-transport/index.html">Where would hydrogen get used? Trucks, ships and factories in GCAM (O\'Rourke et al. 2023)</a><span class="why">Animated make-move-use hydrogen chain, a toy two-logit hydrogen market with delivery and cost levers, a six-case supply-vs-demand test, a three-way truck logit exercise and a quiz.</span></li>',
                      '<li><a href="papers/ev-grid-usa/index.html">When the US goes electric, what happens to the grid? Cars, power plants and refineries in GCAM-USA (Sadavarte et al. 2025)</a><span class="why">Animated car-to-grid chain, a toy US car-and-grid system with BEV scenarios and a responsive or fixed grid, predict-then-check, a carbon breakeven exercise and a quiz.</span></li>',
                      '<li><a href="papers/zero-transport-global/index.html">Zero-emission transport worldwide, planes and ships included, in GCAM 6.0 (Speizer et al. 2024)</a><span class="why">Animated demand-to-carbon-price loop, a toy five-way technology race for six modes with ambition rules and carbon price, break-even bars, predict-then-check, a break-even carbon price exercise and a quiz.</span></li>',
                      '<li><a href="papers/freight-global/index.html">Why freight is the hardest part of transport to clean up, in GCAM (Muratori et al. 2017)</a><span class="why">Animated GDP-to-freight-to-carbon-price chain, a toy freight sector with demand futures, climate targets and a three-lever decomposition bar, predict-then-check, a decomposition exercise and a quiz.</span></li>',
                      '<li><a href="papers/biojet-aviation/index.html">Can biojet fuel clean up flying? Aviation and a carbon price in GCAM (Wise et al. 2017)</a><span class="why">Animated demand-to-jet-fuel-logit chain with biomass and CCS, a toy aviation sector with Reference and Mitigation worlds, three fuel menus and price sliders, predict-then-check, a net-CO2 exercise and a quiz.</span></li>',
                      '<li><a href="papers/decompose-passenger/index.html">What cuts passenger CO2? Eleven IAMs, GCAM included, split into four factors (Edelenbosch et al. 2017)</a><span class="why">Animated activity-structure-intensity-fuel chain across eleven models, a toy Laspeyres decomposition with presets and a mode-mix widget, predict-then-check, a residual exercise and a quiz.</span></li>',
                      '<li><a href="papers/zev-subsidy-korea/index.html">Do electric car subsidies clean Korea\'s air? A ZEV subsidy in GCAM-Korea with 16 provinces (Roh et al. 2020)</a><span class="why">Animated subsidy-to-logit-to-pollutant chain across 16 provinces, a toy REF/Sunset/NoSunset subsidy model with stock turnover and pollution bars, a province widget, predict-then-check, a logit-by-hand exercise and a quiz.</span></li>',
                      '<li><a href="papers/rail-shift-global/index.html">What if half of all travel went by electric train? Mode shift to rail with and without a carbon tax in GCAM (Chaturvedi &amp; Kim 2015)</a><span class="why">Animated demand-to-mode-logit-to-power-plant chain with moving travellers, a toy 2095 world with rail share, carbon tax and grid sliders, predict-then-check, a car-versus-train CO2 exercise and a quiz.</span></li>',
                      '<li><a href="papers/bev-cost-global/index.html">Do electric cars make the whole climate goal cheaper? BEVs, the carbon price and the cost of 2.6 W/m² in GCAM (Kim, Waldhoff &amp; Edmonds 2023)</a><span class="why">Animated demand-to-technology-to-fuels-to-carbon-price chain with moving road energy, a toy marginal abatement cost curve with BEV share, climate goal and CCS switches, predict-then-check, a MAC-area exercise and a quiz.</span></li>',
                      '<li><a href="papers/transport-models-compare/index.html">Four transport models, one climate goal: why do they disagree? GCAM, MESSAGE, MoMo and Roadmap compared (Yeh et al. 2017)</a><span class="why">Animated GCAM transport chain beside the transport-only models, a toy four-lever passenger CO₂ waterfall with LMDI split, IAM and transport-model presets and three starting-data worlds, predict-then-check, a multiply-not-add exercise and a quiz.</span></li>',
                      '<li><a href="papers/ira-ev-credits-usa/index.html">Does a $7,500 EV tax credit cut CO₂ in every US state? EV and clean power credits from the Inflation Reduction Act in GCAM-USA (Wang &amp; Shittu 2023)</a><span class="why">Animated two-chain diagram (EV credit and clean power credits meeting at the grid) across 50 states, a toy state with three grid types and a four-bar synergy chart, per-km EV versus petrol bars, predict-then-check, a grid break-even exercise and a quiz.</span></li>',
                      '<li><a href="papers/ev-grid-pathways-usa/index.html">Same electric cars, four kinds of grid: which one makes EVs pay off? EV adoption under four power-sector pathways, with CO₂, NOx, SO₂ and PM2.5, in GCAM-USA (Ou et al. 2021)</a><span class="why">Animated EV-to-grid-to-industry chain diagram, a toy USA with four grid pathways and a sector waterfall for each pollutant, net-change bars, predict-then-check, a sector add-up exercise and a quiz.</span></li>',
                      '<li><a href="papers/netzero-transport-usa/index.html">When the whole US economy goes net zero by 2050, how much does transport have to do? Twelve models, including GCAM and GCAM-USA, compared in EMF-37 (Hoehne et al. 2025)</a><span class="why">Animated net-zero-cap-to-carbon-price-to-transport chain, a toy USA with carbon price, technology, behaviour, policy and biofuel levers, range bars across 12 models, predict-then-check, an EV electricity exercise and a quiz.</span></li>',
                      '<li><a href="papers/ethanol-freight-links/index.html">Fuel has to be grown, dug up and shipped: does counting that change what more corn ethanol does? Farm energy, extraction energy and freight tonne-km linked inside GCAM (Sampedro et al. 2021)</a><span class="why">Animated corn-to-car-fuel-to-oil-field-to-freight chain with the three new links, a toy energy ledger with links switched on and off, predict-then-check, a farm-vs-extraction exercise and a quiz.</span></li>',
                      '<li><a href="papers/ksa-land-transport/index.html">Cheap fuel, big cars, long roads: how far can policy cut Saudi Arabia\'s road and rail CO2 by 2060? Four policy packages in GCAM-KSA (Kamboj et al. 2026)</a><span class="why">Animated demand-to-mode-to-technology-to-stock chain with fuel price, public transport, clean-vehicle and scrappage levers, a toy 2060 policy-package builder compared with the paper\'s four scenarios, predict-then-check, a policy-overlap exercise and a quiz.</span></li>',
                      '<li><a href="papers/india-winwin-transport/index.html">Cleaner air and less CO2 from India\'s roads: which transport policies win twice? GCAM and four other models (Dharmala et al. 2022)</a><span class="why">Animated demand-to-mode-to-fuel chain splitting into tailpipe CO2, PM2.5 and power-plant CO2, a toy win-win map with efficiency, electrification, grid, bus, travel and biofuel levers and a BS IV/VI switch, predict-then-check, an EV break-even grid exercise and a quiz.</span></li>',
                      '<li><a href="papers/korea-transport-calibration/index.html">Before you run a policy: how do you make GCAM match a country\'s real transport numbers? Calibrating Korea\'s transport sector in GCAM (Jeon &amp; Kim 2017)</a><span class="why">Animated demand-to-logit-to-energy chain with a calibration loop against national statistics, a two-tab toy calibrator (demand constant and income elasticity; logit share weights with a fuel price shock), predict-then-check, a passenger-km to vehicle-km exercise and a quiz.</span></li>',
                      '<li><a href="papers/cafe-korea/index.html">Can Korea\'s carmakers meet the fuel economy standard? CAFE targets, efficiency scenarios and credits for electric and hydrogen cars, checked on GCAM\'s projected sales (Jeon et al. 2020)</a><span class="why">Animated demand-to-size-class-to-technology-logit chain feeding a CAFE scorecard outside the model, a toy regulator explorer (efficiency scenario, credit, zero-emission share) with real versus CAFE averages and a pass/fail grid, predict-then-check (harmonic mean), a CAFE average exercise and a quiz.</span></li>',
                      '<li><a href="papers/urban-demand-usa/index.html">Fewer, shorter, slower, shared trips: how much can city travel policies cut US transport CO₂ and ease the grid? Six demand-side policies with EVs and a carbon price in GCAM 8.2 with an urban split (Fu, Bertram &amp; Kyle 2026)</a><span class="why">Animated demand-to-urban-split-to-mode-logit chain with time cost and policy levers, a toy 2050 US city with six demand policies, EVs and a carbon price, tailpipe versus power-plant CO₂ and grid TWh bars, a sum-versus-together overlap readout, predict-then-check, a shared-ride electricity exercise and a quiz.</span></li>',
                      '<li><a href="papers/carbon-tax-transport-lag/index.html">Under the same carbon tax, why does transport clean up 10–30 years later than the rest of the economy? GCAM and four other models under three rising carbon taxes (Pietzcker et al. 2014)</a><span class="why">Animated tax-to-sectors and demand-to-mode-to-vehicle-to-fuel chain, a toy lag meter with three tax paths and three transport levers (travel response, electric and hydrogen vehicles, biofuels with CCS), model-style presets, predict-then-check, a tax-per-litre exercise and a quiz.</span></li>'])
    mm = "".join(item(f"downloads/mindmaps/Go{g}-mind-map-path.pdf", f"Go {g} mind map, zoom path (PDF)", "Each zoom step as a page; import into Prezi or present as is.") for g in (1, 2, 3))
    slides = "".join(item(f"downloads/slides/{os.path.basename(p)}", os.path.basename(p)[:-4].replace("-", " ").replace("Week", "Week "), "Lecture and lab slides (PDF); the editable PowerPoint has the same name.") for p in sorted(glob.glob(os.path.join(ROOT, "downloads", "slides", "*.pdf"))))
    trs = "".join(f'<tr data-id="{m["id"]}"><td>{m["id"]}</td><td><a href="modules/{m["slug"]}.html">{esc(m["title"])}</a></td>' + '<td class="k">–</td>' * 7 + "</tr>" for m in mods)
    page = head(f"Toolkit · {SITE}", "Code, handbooks, kits, slides and tools for learning GCAM in three goes.", 0) + topbar(0, "toolkit.html")
    page += f"""<main id="main" class="wrap"><header class="page-head"><h1>Toolkit</h1><p>Everything you can run, download or install, in one place. The GCAM XML templates and reader scripts have not yet been run against a live GCAM installation; test them on your setup first.</p></header>
<h2>Code examples</h2><p class="prose muted">{ncode} examples. Python marked "Runs in your browser" runs on its module page with nothing to install.</p>
<div class="filters" role="group" aria-label="Filter code examples">{flt}</div>
<div class="tscroll"><table class="tbl"><thead><tr><th>Where</th><th>Example</th><th>Language</th><th>How to use</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<h2>Handbooks</h2><ul class="reslist">{hand}</ul>
<h2>Code kits</h2><ul class="reslist">{kits}</ul>
<h2>Paper studies</h2><ul class="reslist">{papers}</ul>
<h2>Mind maps</h2><ul class="reslist">{mm}<li><a href="mindmap-go1.html">Zooming mind maps in the browser</a><span class="why">Go 1, Go 2 and Go 3, presentable full screen.</span></li></ul>
<h2>GCAM itself</h2><ul class="reslist">
<li><a href="https://jgcri.github.io/gcam-doc/toc.html" target="_blank" rel="noopener">GCAM v8.2 documentation</a><span class="why">The official documentation: overview, every component, policies, the data system and user guides.</span></li>
<li><a href="https://github.com/JGCRI/gcam-core/releases" target="_blank" rel="noopener">GCAM releases on GitHub</a><span class="why">Download GCAM; version 9.1 was released on 2 June 2026.</span></li>
<li><a href="https://jgcri.github.io/gcam-doc/user-guide.html" target="_blank" rel="noopener">How to get started running GCAM</a><span class="why">Install, configure, run and read results.</span></li>
<li><a href="https://github.com/JGCRI/gcamreader" target="_blank" rel="noopener">gcamreader (Python)</a> · <a href="https://github.com/JGCRI/rgcam" target="_blank" rel="noopener">rgcam (R)</a><span class="why">Read GCAM output databases into data frames.</span></li></ul>
<h2>Weekly slides from the 15-week version</h2><ul class="reslist">{slides}</ul>
<h2 id="progress">Your progress</h2><p class="prose muted">Saved only in this browser on this device; nothing is sent anywhere.</p>
<p id="progress-summary" class="muted"></p><div class="meter"><i id="progress-meter" style="width:0"></i></div>
<div class="tscroll"><table class="tbl" id="progress-table"><thead><tr><th>Module</th><th>Title</th><th>Opened</th><th>Listened</th><th>Walkthrough</th><th>Explorer</th><th>Ran code</th><th>Quiz</th><th>Studied</th></tr></thead><tbody>{trs}</tbody></table></div>
<div class="btnrow"><button class="btn quiet" id="progress-export" type="button">Download my progress</button><button class="btn quiet" id="progress-reset" type="button">Clear my progress</button></div>
</main>""" + foot(0)
    open(os.path.join(ROOT, "toolkit.html"), "w").write(page)

    # ---- glossary
    gl = "".join(f'<div class="gterm"><dt>{esc(t)}</dt><dd>{esc(d)} <a class="small" href="modules/{m["slug"]}.html#more">Go {m["go"]}, module {m["id"]}</a></dd></div>' for t, (d, m) in sorted(terms.items(), key=lambda x: x[0].lower()))
    page = head(f"Glossary · {SITE}", "Plain-language glossary of GCAM and integrated assessment terms.", 0) + topbar(0, "glossary.html")
    page += f"""<main id="main" class="wrap"><header class="page-head"><h1>Glossary</h1><p>Every new word in the three goes, in plain language, with the module where it first appears.</p>
<input class="searchbox" id="glossary-search" type="search" placeholder="Search the glossary" aria-label="Search the glossary"><p class="small muted" id="glossary-count">{len(terms)} terms</p></header>
<dl class="glist" style="margin-top:20px">{gl}</dl></main>""" + foot(0)
    open(os.path.join(ROOT, "glossary.html"), "w").write(page)
    open(os.path.join(ROOT, "models.html"), "w").write(models_page(mods))
    open(os.path.join(ROOT, "spiral.html"), "w").write(spiral_page(mods))
    open(os.path.join(ROOT, "gcam-family.html"), "w").write(family_page())
    open(os.path.join(ROOT, "concepts.html"), "w").write(concepts_page())
    open(os.path.join(ROOT, "study-guide", "GCAM-Concept-Atlas.md"), "w").write(concepts_markdown())
    open(os.path.join(ROOT, "causal-loops.html"), "w").write(loops_page())
    open(os.path.join(ROOT, "study-guide", "GCAM-Causal-Loops.md"), "w").write(loops_markdown())
    os.makedirs(os.path.join(ROOT, "decks"), exist_ok=True)
    for m in CLOOPS:
        open(os.path.join(ROOT, "decks", f"loops-{m['key']}.html"), "w").write(loop_deck_page(m))
    print(f"built {len(mods)} modules, {ncode} code blocks ({nrun} runnable), {len(terms)} terms")




# ------------------------------------------------------------------ model atlas and concept spiral (Nov 2026)
def models_page(mods):
    tabs, panels, maps = [], [], {}
    for i, M in enumerate(MODELS):
        k = M["key"]
        tabs.append(f'<button class="narr-lang atlas-tab" type="button" data-k="{k}" aria-pressed="{"true" if i == 0 else "false"}">{icon_svg(M["icon"])}{esc(M["name"])}</button>')
        facts = "".join(f'<div><b>{esc(a)}</b>{esc(b)}</div>' for a, b in M["facts"])
        anim = open(os.path.join(FIGDIR, f"model-{k}.svg"), encoding="utf-8").read()
        disc = "".join(f"<p>{esc(x)}</p>" for x in M["discussion"])
        maps[f"model-{k}"] = {"title": M["name"], "center": M["name"], "subtitle": "Model atlas", "icon": M["icon"], "promise": M["discussion"][0],
                              "branches": [{"id": "", "title": t, "sys": sy, "summary": su, "leaves": [dict({"t": a, "n": b}, **({"i": leaf_icon(a + " " + b)} if leaf_icon(a + " " + b) else {})) for a, b in lv]} for t, sy, su, lv in M["mm"]]}
        panels.append(f"""<section class="atlas-panel" data-k="{k}"{"" if i == 0 else " hidden"}><div class="atlas-card">
<p class="eyebrow">{esc(M["inst"])}</p><h2 style="margin-top:0">{esc(M["name"])}</h2><div class="atlas-facts">{facts}</div>
<h3>How it solves (animation)</h3><figure class="figure-card">{anim}<figcaption><b>Watch the solution concept.</b> <span>A teaching animation of the idea, not model output.</span><button class="btn quiet fig-play" type="button">Pause animation</button></figcaption></figure>
<h3>Discussion</h3><div class="prose">{disc}</div>
<h3>Simulate it</h3><div class="explorer" data-widget="{M["widget"]}" data-module="atlas-{k}"><div class="explorer-box"><p class="muted">This simulator needs JavaScript.</p></div></div>
<h3>Mind map</h3>{mm_markup(f"model-{k}", "", embed=True, label=f"Mind map of {M['name']}")}
</div></section>""")
    rows = "".join(f'<tr><td><b>{esc(M["name"])}</b></td>' + "".join(f"<td>{esc(dict(M['facts']).get(c, '–'))}</td>" for c in ("Solution", "Foresight", "Regions", "Transport")) + "</tr>" for M in MODELS)
    whoq = [("I solve one big linear programme with perfect foresight.", 1), ("I clear markets every five years and never look ahead.", 0), ("My regions play a game against each other.", 5),
            ("I weigh abatement costs against climate damages for one global region.", 6), ("I allocate land to grid cells by suitability.", 3), ("Every market in the economy, labour included, clears each year in me.", 4),
            ("A planner maximises welfare in me, and my transport module began as a fork of GCAM's.", 2)]
    names = [M["name"] for M in MODELS]
    quiz = ""
    for j, (q, a) in enumerate(whoq):
        opts = [a] + [x for x in ((a + 1) % 7, (a + 3) % 7, (a + 5) % 7)]
        rot = j % 4; opts = opts[rot:] + opts[:rot]; ans = opts.index(a)
        quiz += f'<div class="q" data-answer="{ans}"><p>{j + 1}. "{esc(q)}" Who am I?</p><div class="opts">' + "".join(f'<button class="opt" type="button">{esc(names[o])}</button>' for o in opts) + f'</div><p class="fb" hidden><b class="verdict"></b>It is {esc(names[a])}.</p></div>'
    page = head(f"Model atlas · {SITE}", "Seven integrated assessment models compared: how each solves, animated, with a simulator, a mind map and a discussion.", 0) + topbar(0, "models.html")
    page += f"""<main id="main" class="wrap">
<header class="gohead go3"><p class="eyebrow"><span class="golevel">Go 3 · Research Frontier</span> Companion to module 3.9</p><h1>Model atlas</h1>
<p class="summary">GCAM and six relatives, each with an animation of how it solves, a toy simulator you can run, a zooming mind map and a discussion of strengths and limits. Read <a href="modules/the-iam-family.html">module 3.9</a> first for the big picture.</p></header>
<section><h2>All seven at a glance</h2><div class="tscroll"><table class="tbl atlas-cmp"><thead><tr><th>Model</th><th>Solution</th><th>Foresight</th><th>Regions</th><th>Transport</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small muted">From the IAMC model documentation and each model's own documentation. Model versions change: check the version you cite. The simulators are teaching toys that show each solution concept, not the models themselves.</p>
<div class="explorer" data-widget="modelcompare" data-module="atlas-compare"><div class="explorer-box"></div></div></section>
<section><h2>Explore one model</h2><div class="atlas-tabs" role="group" aria-label="Choose a model">{"".join(tabs)}</div>{"".join(panels)}</section>
<section><h2>Quiz: who am I?</h2><div class="quiz" data-module="atlas-quiz">{quiz}<p class="quiz-result" hidden aria-live="polite"></p><button class="btn quiet quiz-again" type="button">Try again</button></div>
<p class="prose">Then try the <a href="modules/the-iam-family.html#challenges">research challenges in module 3.9</a>: the Hotelling price, the WITCH game and the DICE optimum.</p></section>
</main>
<script>window.MINDMAPS = window.MINDMAPS || {{}}; Object.assign(window.MINDMAPS, {json.dumps(maps, ensure_ascii=False)});
document.querySelectorAll(".atlas-tab").forEach((b) => b.addEventListener("click", () => {{ document.querySelectorAll(".atlas-tab").forEach((x) => x.setAttribute("aria-pressed", x === b)); document.querySelectorAll(".atlas-panel").forEach((p) => (p.hidden = p.dataset.k !== b.dataset.k)); }}));</script>
<script src="assets/js/mindmap.js?v={VER}"></script>
""" + foot(0)
    return page


def spiral_page(mods):
    titles = {m["id"]: m["title"] for m in mods}
    data = [dict(id=t["id"], name=t["name"], icon=t["icon"], sys=t["sys"], stops=[dict(m=a, slug=SLUGS.get(a, ""), title=titles.get(a, ""), what=b, q=c, a=d) for a, b, c, d in t["stops"]]) for t in THREADS]
    chips_ = "".join(f'<button class="narr-lang sp-chip" type="button" data-t="{t["id"]}" aria-pressed="false">{esc(t["name"])}</button>' for t in THREADS)
    page = head(f"Concept spiral · {SITE}", "Every core idea of the course met three times, one level deeper each time.", 0) + topbar(0, "spiral.html")
    page += f"""<main id="main" class="wrap">
<header class="gohead"><p class="eyebrow">Spiral curriculum</p><h1>Concept spiral</h1>
<p class="summary">The course is a spiral: each core idea appears in Go 1 as a picture, returns in Go 2 as a mechanism, and again in Go 3 as a research tool. Select a thread to follow it outward, then test yourself with questions from every level.</p></header>
<div class="spiral-wrap"><div><svg class="spiral-svg" viewBox="-430 -340 860 680" role="img" aria-label="Concept spiral"></svg>
<p class="small muted">Inner ring: Go 1 · middle: Go 2 · outer: Go 3. Each coloured line is one idea; select it or a dot.</p></div>
<div><div class="thread-list" role="group" aria-label="Threads">{chips_}</div><div class="sp-panel atlas-card"><h3 style="margin-top:0">Pick a thread</h3><p>Or press <b>Quiz me</b> for a random question from any go.</p></div>
<div class="btnrow"><button class="btn sp-quiz" type="button">Quiz me</button><button class="btn quiet sp-play" type="button">Animate all threads</button></div><div class="sp-q"></div></div></div>
</main>
<script>
(function(){{
const T = {json.dumps(data, ensure_ascii=False)}, NS = "http://www.w3.org/2000/svg", R = [95, 185, 275], svg = document.querySelector(".spiral-svg");
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim(), col = (s) => css("--" + (s === "neutral" ? "ink-soft" : s));
const el = (t, a, p) => {{ const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); p && p.append(e); return e; }};
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]));
R.forEach((r, i) => {{ el("circle", {{ cx: 0, cy: 0, r, class: "ring" }}, svg); const t = el("text", {{ x: 0, y: -r + 16, "text-anchor": "middle", style: "font-size:12px;opacity:.6" }}, svg); t.textContent = "Go " + (i + 1); }});
const lines = {{}};
T.forEach((t, k) => {{
  const a0 = (2 * Math.PI * k) / T.length, pts = t.stops.map((s, i) => {{ const a = a0 + i * 0.32; return [R[i] * Math.cos(a), R[i] * Math.sin(a)]; }});
  const d = `M0,0 Q${{pts[0][0] * 0.5}},${{pts[0][1] * 0.5 - 10}} ${{pts[0][0]}},${{pts[0][1]}} ` + pts.slice(1).map((p, i) => `Q${{(pts[i][0] + p[0]) / 2 * 1.08}},${{(pts[i][1] + p[1]) / 2 * 1.08}} ${{p[0]}},${{p[1]}}`).join(" ");
  const pth = el("path", {{ d, class: "thr", stroke: col(t.sys) }}, svg); lines[t.id] = pth; pth.addEventListener("click", () => pick(t.id));
  pts.forEach((p, i) => {{ const g = el("g", {{ class: "stop", tabindex: 0 }}, svg); el("circle", {{ cx: p[0], cy: p[1], r: 9, fill: col(t.sys) }}, g); g.addEventListener("click", () => pick(t.id)); if (i === 2) {{ const tx = el("text", {{ x: p[0] * 1.1, y: p[1] * 1.1 + 4, "text-anchor": p[0] > 0 ? "start" : "end" }}, svg); tx.textContent = t.name; }} }});
}});
el("circle", {{ cx: 0, cy: 0, r: 26, fill: css("--ink") }}, svg); const c = el("text", {{ x: 0, y: 5, "text-anchor": "middle", style: `fill:${{css("--paper")}};font-weight:700` }}, svg); c.textContent = "GCAM";
const panel = document.querySelector(".sp-panel");
function pick(id) {{
  const t = T.find((x) => x.id === id);
  Object.entries(lines).forEach(([k, p]) => p.classList.toggle("on", k === id));
  document.querySelectorAll(".sp-chip").forEach((b) => b.setAttribute("aria-pressed", b.dataset.t === id));
  panel.innerHTML = `<h3 style="margin-top:0">${{esc(t.name)}}</h3>` + t.stops.map((s, i) => `<div class="thread-step g${{i + 1}}" style="margin-bottom:8px"><div class="tgo">Go ${{i + 1}} · <a href="modules/${{s.slug}}.html">${{s.m}} ${{esc(s.title)}}</a></div>${{esc(s.what)}}<div class="thread-recall"><b>Recall:</b> ${{esc(s.q)}} <button class="btn quiet" type="button">Show answer</button><div class="ans">${{esc(s.a)}}</div></div></div>`).join("");
  panel.querySelectorAll(".thread-recall button").forEach((b) => b.addEventListener("click", () => {{ const r = b.closest(".thread-recall"); r.classList.toggle("open"); b.textContent = r.classList.contains("open") ? "Hide" : "Show answer"; }}));
}}
document.querySelectorAll(".sp-chip").forEach((b) => b.addEventListener("click", () => pick(b.dataset.t)));
document.querySelector(".sp-play").addEventListener("click", () => {{ T.forEach((t, i) => setTimeout(() => pick(t.id), i * 900)); }});
document.querySelector(".sp-quiz").addEventListener("click", () => {{
  const t = T[Math.floor(Math.random() * T.length)], i = Math.floor(Math.random() * 3), s = t.stops[i], box = document.querySelector(".sp-q");
  box.innerHTML = `<div class="thread-recall" style="margin-top:12px"><b>Go ${{i + 1}} · ${{esc(t.name)}}:</b> ${{esc(s.q)}} <button class="btn quiet" type="button">Show answer</button><div class="ans">${{esc(s.a)}} <a href="modules/${{s.slug}}.html">Open module ${{s.m}}</a></div></div>`;
  box.querySelector("button").addEventListener("click", (e) => {{ const r = e.target.closest(".thread-recall"); r.classList.toggle("open"); e.target.textContent = r.classList.contains("open") ? "Hide" : "Show answer"; }});
  pick(t.id);
}});
}})();
</script>
""" + foot(0)
    return page


# ------------------------------------------------------------------ GCAM family decks (Nov 2026)
def family_page():
    decks, tabs = [], []
    for i, M in enumerate(FAMILY):
        k = M["key"]; slides = []
        slides.append(f"""<div class="fslide f-title" data-kind="title"><p class="eyebrow"><span class="sys-chip"><i class="c-{M['sys']}"></i>{esc(M['tag'])}</span></p><h2>{esc(M['name'])}</h2><p class="summary">{M['role']}</p><div class="f3d f3d-hero" data-scene="{k}" data-mini="1" aria-hidden="true"></div><p class="small muted">Use the arrows or the ← → keys. Every deck has the same seven stops: one sentence, steps, a 3D view, inputs and outputs, where it plugs in, try it, quiz.</p></div>""")
        for sl in M["slides"]:
            kd = sl["kind"]
            if kd == "sentence":
                slides.append(f"""<div class="fslide" data-kind="sentence"><p class="eyebrow">In one sentence</p><p class="f-big">{sl['text']}</p><ul class="f-bullets">{''.join(f'<li>{b}</li>' for b in sl['bullets'])}</ul></div>""")
            elif kd == "steps":
                items = "".join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in sl["steps"])
                slides.append(f"""<div class="fslide" data-kind="steps"><p class="eyebrow">How it works</p><h3>{esc(sl['title'])}</h3><div class="f-steps"><div class="f-anim" data-anim="{sl['anim']}" data-n="{len(sl['steps'])}"></div><ol class="f-steplist">{items}</ol></div><div class="btnrow"><button class="btn quiet f-prev-step" type="button">Previous step</button><button class="btn f-next-step" type="button">Next step</button><button class="btn quiet f-play-steps" type="button">Play all</button></div></div>""")
            elif kd == "three":
                slides.append(f"""<div class="fslide" data-kind="three"><p class="eyebrow">In 3D</p><h3>{esc(sl['title'])}</h3><div class="f3d" data-scene="{k}" role="img" aria-label="{esc(sl['title'])}"><p class="muted f3d-fallback">The 3D view needs JavaScript and WebGL.</p></div><p class="f-cap">{sl['caption']}</p><ul class="f-look">{''.join(f'<li>{x}</li>' for x in sl['look'])}</ul></div>""")
            elif kd == "table":
                rows = "".join(f'<tr><th scope="row">{esc(a)}</th><td>{b}</td></tr>' for a, b in sl["rows"])
                slides.append(f"""<div class="fslide" data-kind="table"><p class="eyebrow">Inputs and outputs</p><h3>{esc(sl['title'])}</h3><table class="tbl f-tbl"><tbody>{rows}</tbody></table></div>""")
            elif kd == "plug":
                slides.append(f"""<div class="fslide" data-kind="plug"><p class="eyebrow">Where it plugs in</p><h3>{esc(sl['title'])}</h3><div class="f-plug"><div class="f-plug-core" data-sys="{M['sys']}"><span>GCAM core</span></div><div class="f-plug-box f-plug-in"><b>Goes in</b><p>{sl['inp']}</p></div><div class="f-plug-box f-plug-out"><b>Comes back</b><p>{sl['out']}</p></div><div class="f-plug-box f-plug-freq"><b>How often</b><p>{sl['freq']}</p></div></div><p class="f-note"><b>Note.</b> {sl['note']}</p></div>""")
            elif kd == "try":
                slides.append(f"""<div class="fslide" data-kind="try"><p class="eyebrow">Try it</p><h3>{esc(sl['title'])}</h3><div class="f-toy explorer-box" data-toy="{sl['toy']}"><p class="muted">This explorer needs JavaScript.</p></div><p class="small muted">{sl['caption']}</p></div>""")
            elif kd == "quiz":
                opts = "".join(f'<button class="opt" type="button">{o}</button>' for o in sl["opts"])
                slides.append(f"""<div class="fslide" data-kind="quiz"><p class="eyebrow">One question</p><div class="quiz" data-module="family-{k}"><div class="q" data-answer="{sl['ans']}"><p class="f-big">{sl['q']}</p><div class="opts">{opts}</div><p class="fb" hidden><b class="verdict"></b>{sl['why']}</p></div><p class="quiz-result" hidden aria-live="polite"></p></div></div>""")
            elif kd == "read":
                its = "".join(f'<li><a href="{esc(u)}">{esc(t)}</a><span class="muted"> {esc(n)}</span></li>' for t, u, n in sl["items"])
                slides.append(f"""<div class="fslide" data-kind="read"><p class="eyebrow">Read more</p><h3>Sources for this deck</h3><ul class="f-read">{its}</ul><p class="small muted">Versions change; check the version you use and cite.</p></div>""")
        n = len(slides)
        tabs.append(f'<button class="narr-lang f-tab" type="button" data-k="{k}" aria-pressed="{"true" if i == 0 else "false"}"><i class="c-{M["sys"]}"></i>{esc(M["name"])}</button>')
        decks.append(f"""<section class="fdeck" data-k="{k}"{"" if i == 0 else " hidden"} aria-label="{esc(M['name'])} deck"><div class="fdeck-bar"><button class="iconbtn f-prev" type="button" aria-label="Previous slide">←</button><span class="f-count"><span class="f-cur">1</span> / {n}</span><button class="iconbtn f-next" type="button" aria-label="Next slide">→</button><span class="f-dots">{''.join('<i></i>' for _ in range(n))}</span><button class="iconbtn f-full" type="button">Full screen</button></div><div class="fstage">{''.join(slides)}</div></section>""")
    wider = "".join(f'<div class="f-card"><span class="sys-chip"><i class="c-{sy}"></i>{esc(nm)}</span><p>{esc(d)}</p></div>' for _, nm, sy, d in WIDER)
    page = head(f"GCAM family · {SITE}", "Eight component models of GCAM (Hector, Xanthos, Tethys, Demeter, moirai, land, economy, gcamdata) as beginner-friendly animated decks with 3D views.", 0,
                extra='<script src="assets/js/vendor/three.min.js"></script>') + topbar(0, "gcam-family.html")
    page += f"""<main id="main" class="wrap">
<header class="gohead go2"><p class="eyebrow"><span class="golevel">Go 2 · Build and Implement</span> Companion to modules 2.1 to 2.8</p><h1>The GCAM family</h1>
<p class="summary">GCAM is a core plus a family of smaller models around it: a climate model inside it, a hydrology model before it, downscalers after it, and a data system that builds its inputs. Each deck below teaches one member in seven stops, with a step animation and a 3D view you can orbit.</p></header>
<section><h2>The family at a glance</h2><div class="f3d f3d-wide" data-scene="family" role="img" aria-label="The GCAM family in 3D"><p class="muted f3d-fallback">The 3D view needs JavaScript and WebGL.</p></div>
<p class="small">See also the <a href="causal-loops.html">causal loop atlas</a>: the feedback loops inside each member, one diagram per model.</p>
<p class="small muted">Orbit the family: the core in the middle; models that run <b>before</b> it on the left, <b>inside</b> it in the ring, and <b>after</b> it on the right. Select a member to open its deck.</p>
<div class="f-tabs" role="group" aria-label="Choose a model">{''.join(tabs)}</div></section>
<section id="decks">{''.join(decks)}</section>
<section><h2>The wider family</h2><p class="prose muted">Smaller tools you will meet in papers. Each does one job for GCAM.</p><div class="f-cards">{wider}</div>
<p class="small muted">Model facts follow each model's documentation and papers, listed on the last slide of every deck. Animations, 3D scenes and explorers are teaching pictures with illustrative numbers, not model output.</p></section>
</main>
<script src="assets/js/family3d.js?v={VER}"></script>
""" + foot(0)
    return page


# ------------------------------------------------------------------ Concept atlas (Nov 2026)
def _plain(t):
    t = re.sub(r"<sub>(.*?)</sub>", r"_\1", t); t = re.sub(r"<sup>(.*?)</sup>", r"^\1", t)
    t = re.sub(r"<br\s*/?>", " ", t); t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t).replace(" ", " ").strip()


def concepts_page():
    n = sum(len(g["items"]) for g in CGROUPS)
    chain = [("Before GCAM", ["gcamdata", "moirai", "emulators", "xanthos"]),
             ("Inside GCAM", ["core", "economy", "choice", "supply", "demand", "land", "food", "trade", "water", "policy", "hector"]),
             ("After GCAM", ["tethys", "demeter"])]
    gname = {g["key"]: g for g in CGROUPS}
    chain_html = "".join(f'<div class="cx-stage"><p class="eyebrow">{esc(st)}</p><div class="cx-chips">' + "".join(
        f'<a class="cx-chip" href="#g-{k}"><i class="c-{gname[k]["sys"]}"></i>{esc(gname[k]["short"])} <span class="muted">{len(gname[k]["items"])}</span></a>' for k in ks) + "</div></div>" for st, ks in chain)
    filters = '<button class="narr-lang cx-f" type="button" data-g="all" aria-pressed="true">All</button>' + "".join(
        f'<button class="narr-lang cx-f" type="button" data-g="{g["key"]}" aria-pressed="false"><i class="c-{g["sys"]}"></i>{esc(g["short"])}</button>' for g in CGROUPS)
    secs = []
    for g in CGROUPS:
        cards = []
        for c in g["items"]:
            parts = [f'<p class="cx-plain">{c["plain"]}</p>']
            if c["eq"]: parts.append(c["eq"])
            if c["syms"]:
                parts.append('<table class="tbl cx-syms"><tbody>' + "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in c["syms"]) + "</tbody></table>")
            if c["ex"]: parts.append(f'<div class="callout try"><h4>Worked example</h4><p>{c["ex"]}</p></div>')
            if c["calc"]:
                ins = "".join(f'<label><span>{esc(lb)}</span><input type="number" data-v="{vid}" value="{dv}" step="{stp}"></label>' for vid, lb, dv, stp in c["calc"]["inputs"])
                outs = "".join(f'<div class="cx-out" data-js="{esc(js)}" data-d="{d}"><span>{esc(lb)}</span><b>…</b></div>' for lb, js, d in c["calc"]["outs"])
                parts.append(f'<div class="cx-calc" aria-live="polite"><p class="eyebrow">Try it · illustrative numbers</p><div class="cx-ins">{ins}</div><div class="cx-outs">{outs}</div></div>')
            if c["why"]: parts.append(f'<p class="cx-why"><b>Intuition.</b> {c["why"]}</p>')
            if c["gcam"]: parts.append(f'<div class="callout gcam"><h4>Where it lives in GCAM</h4><p>{c["gcam"]}</p></div>')
            if c["trap"]: parts.append(f'<div class="callout trap"><h4>Watch out</h4><p>{c["trap"]}</p></div>')
            if c["check"]:
                q, opts, a, why = c["check"]
                ob = "".join(f'<button class="opt" type="button">{o}</button>' for o in opts)
                parts.append(f'<div class="quiz" data-module="concept-{c["key"]}"><div class="q" data-answer="{a}"><p><b>Check yourself.</b> {q}</p><div class="opts">{ob}</div><p class="fb" hidden><b class="verdict"></b>{why}</p></div><p class="quiz-result" hidden aria-live="polite"></p></div>')
            if c["link"] and c["link"] in SLUGS.values():
                parts.append(f'<p class="small"><a href="modules/{c["link"]}.html">Course module that teaches this →</a></p>')
            words = esc(_plain(c["name"] + " " + c["plain"] + " " + c["gcam"]).lower())
            cards.append(f'<details class="cx-card" id="c-{c["key"]}" data-words="{words}"><summary><span class="cx-name">{c["name"]}</span><span class="cx-tags">{"<span class=cx-t>equation</span>" if c["eq"] else ""}{"<span class=cx-t>calculator</span>" if c["calc"] else ""}</span></summary><div class="cx-body">{"".join(parts)}</div></details>')
        secs.append(f'<section class="cx-group" id="g-{g["key"]}" data-g="{g["key"]}"><h2><span class="sys-chip"><i class="c-{g["sys"]}"></i>{esc(g["where"])}</span><br>{esc(g["name"])}</h2><p class="prose muted">{esc(g["intro"])}</p>{"".join(cards)}</section>')
    page = head(f"Concept atlas · {SITE}", f"Every basic idea in GCAM and its family of models: {n} concepts with plain explanations, equations, worked examples and calculators.", 0) + topbar(0, "concepts.html")
    page += f"""<main id="main" class="wrap">
<header class="gohead go2"><p class="eyebrow"><span class="golevel">Reference</span> Companion to Go 2 and the GCAM family decks</p><h1>GCAM concept atlas</h1>
<p class="summary">{n} ideas that GCAM and its family of models are built from, from the logit and share weights to the ABCD water balance in Xanthos and the carbon boxes in Hector. Each card gives the idea in plain words, the equation with every symbol explained, a worked example, where it lives in GCAM, and a common mistake. Many have a small calculator.</p>
<p class="small muted">Equations follow the GCAM v9.1 documentation and the models' own code and documentation (sources at the bottom). Worked examples and calculators use illustrative numbers, not GCAM output.</p></header>
<section><h2>How the pieces fit</h2><div class="cx-chain">{chain_html}</div></section>
<section class="cx-tools"><label class="cx-search"><span>Search concepts</span><input type="search" id="cx-q" placeholder="for example: logit, runoff, vintage, Q10"></label>
<div class="btnrow" role="group" aria-label="Filter by model">{filters}</div>
<div class="btnrow"><button class="btn quiet" type="button" id="cx-open">Open all cards</button><button class="btn quiet" type="button" id="cx-close">Close all cards</button><a class="btn quiet" href="study-guide/GCAM-Concept-Atlas.md">Download as Markdown</a></div>
<p class="small muted" id="cx-count" aria-live="polite"></p></section>
{"".join(secs)}
<section><h2>Sources</h2><ul class="reslist">
<li><a href="https://jgcri.github.io/gcam-doc/">GCAM documentation</a><span class="why">Choice, land, energy, water, emissions, policies, solver, economy and trade pages (v9.1).</span></li>
<li><a href="https://github.com/JGCRI/gcam-core">gcam-core source</a><span class="why">C++ files named on each card.</span></li>
<li><a href="https://github.com/JGCRI/hector">Hector</a><span class="why">INI defaults, SimpleNBox vignette and forcing code; Dorheim et al. (2024), GMD 17, 4855.</span></li>
<li><a href="https://github.com/JGCRI/xanthos">Xanthos</a><span class="why">ABCD, PET, MRTM routing, accessible water, hydropower and drought modules.</span></li>
<li><a href="https://github.com/JGCRI/tethys">Tethys</a><span class="why">User guide: spatial and temporal downscaling formulas.</span></li>
<li><a href="https://github.com/JGCRI/demeter">Demeter</a><span class="why">Intensification, expansion, kernel density and transition settings.</span></li>
<li><a href="https://github.com/JGCRI/moirai">moirai</a><span class="why">Land data system: GLUs, land rents, carbon states.</span></li>
<li><a href="https://github.com/JGCRI/ambrosia">ambrosia</a><span class="why">Food demand model of Edmonds et al. (2017) and its parameters.</span></li>
<li><a href="https://github.com/JGCRI/stitches">STITCHES</a><span class="why">Matching archive and distance metric.</span></li></ul></section>
</main>
<script src="assets/js/concepts.js?v={VER}"></script>
""" + foot(0)
    return page


def concepts_markdown():
    n = sum(len(g["items"]) for g in CGROUPS)
    out = ["# GCAM concept atlas", "",
           f"{n} basic ideas, rules and equations used in GCAM and its family of models (Hector, Xanthos, Tethys, Demeter, moirai, ambrosia, gcamdata, STITCHES).",
           "Generated from `content/concepts.py` by `build.py`; the interactive version with calculators is `concepts.html` on the course site.",
           "Equations follow the GCAM v9.1 documentation and each model's own code and documentation. Worked examples use illustrative numbers, not GCAM output.", ""]
    out.append("## Contents"); out.append("")
    for g in CGROUPS:
        out.append(f"- **{g['name']}**: " + ", ".join(_plain(c["name"]) for c in g["items"]))
    out.append("")
    for g in CGROUPS:
        out += [f"## {g['name']}", "", f"*{g['where']}.* {g['intro']}", ""]
        for c in g["items"]:
            out += [f"### {_plain(c['name'])}", "", _plain(c["plain"]), ""]
            if c["eq"]:
                for line in re.findall(r"<div class='eq'>(.*?)</div>", c["eq"]): out.append(f"    {_plain(line)}")
                out.append("")
            if c["syms"]:
                out += ["| Symbol | Meaning |", "| --- | --- |"] + [f"| {_plain(a)} | {_plain(b)} |" for a, b in c["syms"]] + [""]
            for lab, k in (("Worked example", "ex"), ("Intuition", "why"), ("Where it lives in GCAM", "gcam"), ("Watch out", "trap")):
                if c[k]: out += [f"**{lab}.** {_plain(c[k])}", ""]
            if c["check"]:
                q, opts, a, why = c["check"]
                out += [f"**Check yourself.** {_plain(q)}", ""] + [f"{'abcd'[i]}) {_plain(o)}" for i, o in enumerate(opts)] + ["", f"*Answer: {'abcd'[a]}. {_plain(why)}*", ""]
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ causal loop atlas (Dec 2026)
def loops_page():
    nloops = sum(len(m["loops"]) for m in CLOOPS)
    nR = sum(1 for m in CLOOPS for l in m["loops"] if l[0].startswith("R"))
    jump = "".join(f'<a href="#cl-{m["key"]}"><i class="c-{m["sys"]}"></i>{esc(m["name"])}</a>' for m in CLOOPS)
    secs = []
    for m in CLOOPS:
        parts = [f'<p class="prose">{m["intro"]}</p>',
                 f'<p class="cl-present"><a class="btn quiet" href="decks/loops-{m["key"]}.html">Present {esc(m["name"])} as slides</a><span class="small muted">{deck_len(m)} slides, one loop or stage at a time</span></p>',
                 f'<figure class="cl-card"><div class="cl-fig" data-cl="{esc(json.dumps(m["dia"], ensure_ascii=False))}"><p class="muted">The diagram needs JavaScript. The loops are listed below.</p></div><figcaption>{esc(m["cap"])}</figcaption></figure>']
        if m["loops"]:
            parts.append('<ul class="cl-loops">' + "".join(
                f'<li><span class="cl-sw {t[0]}">{t}</span><span><b>{ti}.</b> {tx}<span class="cl-ring">{esc(ring)}</span></span></li>' for t, ti, tx, ring in m["loops"]) + "</ul>")
        if m["note"]: parts.append(f'<div class="callout"><p>{m["note"]}</p></div>')
        if m["check"]:
            q, opts, a, why = m["check"]
            ob = "".join(f'<button class="opt" type="button">{o}</button>' for o in opts)
            parts.append(f'<div class="quiz" data-module="loops-{m["key"]}"><div class="q" data-answer="{a}"><p><b>Check yourself.</b> {q}</p><div class="opts">{ob}</div><p class="fb" hidden><b class="verdict"></b>{why}</p></div><p class="quiz-result" hidden aria-live="polite"></p></div>')
        if m["concepts"]: parts.append(f'<p class="small"><a href="concepts.html#{m["concepts"]}">The rules behind these arrows, in the concept atlas →</a></p>')
        secs.append(f'<section class="cl-model" id="cl-{m["key"]}"><h2><span class="sys-chip"><i class="c-{m["sys"]}"></i>{esc(m["where"])}</span><br>{esc(m["name"])}</h2>{"".join(parts)}</section>')
    page = head(f"Causal loop atlas · {SITE}", f"Causal loop diagrams of GCAM and its family of models: {nloops} feedback loops, one diagram per model, each loop explained in plain words.", 0) + topbar(0, "causal-loops.html")
    page += f"""<main id="main" class="wrap">
<header class="gohead go2"><p class="eyebrow"><span class="golevel">Reference</span> Companion to Go 2, the GCAM family decks and the concept atlas</p><h1>GCAM causal loop atlas</h1>
<p class="summary">One causal loop diagram for the GCAM core and one for each companion model. Each picture shows what pushes on what, and where the model contains a feedback that either corrects itself or feeds itself: {nloops} loops in all, {nR} of them reinforcing.</p>
<p class="small muted">The diagrams show structure, not numbers. Every arrow restates a rule from the <a href="concepts.html">concept atlas</a>, which follows the GCAM v9.1 documentation and each model's own code and documentation. <a href="study-guide/GCAM-Causal-Loops.md">Download the loops as Markdown</a>. Every model also has a slide presentation that lights up one loop at a time: use the Present button in its section.</p>
<nav class="cl-jump" aria-label="Models on this page">{jump}</nav></header>
<section><h2>How to read these diagrams</h2>
<p class="prose">Follow an arrow from cause to effect. Then go round a closed ring of arrows and count the minus signs: an even count (or none) means the ring feeds itself, an odd count means it corrects itself.</p>
<ul class="cl-key">
<li><span class="cl-sw pos">+</span><span><b>Same direction.</b> When the cause goes up, the effect goes up. When it goes down, the effect goes down.</span></li>
<li><span class="cl-sw neg">−</span><span><b>Opposite direction.</b> When the cause goes up, the effect goes down.</span></li>
<li><span class="cl-sw R">R</span><span><b>Reinforcing loop.</b> A change comes back round as more of the same. Growth or collapse.</span></li>
<li><span class="cl-sw">B</span><span><b>Balancing loop.</b> A change comes back round as a push the other way. Settles toward a level.</span></li>
<li><span class="cl-sw box"></span><span><b>Dashed box.</b> An input from outside the model, or an output handed to another model.</span></li>
<li><span class="cl-sw dash"></span><span><b>Dashed arrow.</b> A link that is optional, switched on by a setting, or passes through another model.</span></li>
</ul></section>
{"".join(secs)}
</main>
<script src="assets/js/loops.js?v={VER}"></script>
""" + foot(0)
    return page


def loops_markdown():
    out = ["# GCAM causal loops", "",
           "The feedback loops in GCAM and its family of models (Hector, Xanthos, Tethys, Demeter, moirai, gcamdata, Ambrosia, STITCHES), one section per model.",
           "Generated from `content/loops.py` by `build.py`; the diagrams are in `causal-loops.html` on the course site.",
           "Notation: `A → B (+)` means B moves the same way as A; `(−)` means the opposite way. B = balancing loop, R = reinforcing loop.", ""]
    for m in CLOOPS:
        out += [f"## {m['name']}", "", f"*{m['where']}.* {_plain(m['intro'])}", ""]
        for t, ti, tx, ring in m["loops"]:
            out += [f"- **{t} {_plain(ti)}.** {_plain(tx)}", f"  `{ring}`"]
        if m["loops"]: out.append("")
        if m["note"]: out += [_plain(m["note"]), ""]
        d = m["dia"]; lab = {k: v[2].replace("\n", " ") for k, v in d["n"].items()}
        out.append("Links in the diagram:"); out.append("")
        for e in d["e"]:
            o = e[4] if len(e) > 4 else {}
            sign = {"+": " (+)", "-": " (−)"}.get(e[2], "")
            extra = (f" [{o['l']}]" if o.get("l") else "") + (" (dashed)" if o.get("d") else "")
            out.append(f"- {lab[e[0]]} → {lab[e[1]]}{sign}{extra}")
        out += ["", f"{m['cap']}", ""]
    return "\n".join(out) + "\n"


def deck_len(m):
    return 2 + len(m["steps"]) + 2


def loop_deck_page(m):
    """One presentation: title, the whole diagram, one slide per loop or stage (lit up on the diagram), a question, takeaways."""
    lp = {t: (ti, tx, ring) for t, ti, tx, ring in m["loops"]}
    sl = [f'<section class="ld-slide ld-title" data-kind="text" data-title="{esc(m["name"])}"><p class="eyebrow"><span class="sys-chip"><i class="c-{m["sys"]}"></i>{esc(m["where"])}</span></p><h1>{esc(m["name"])}</h1><p class="summary">{m["intro"]}</p><p class="small muted">Press → or Next to step through. F opens full screen.</p></section>',
          f'<section class="ld-slide" data-kind="dia" data-hl="" data-title="The whole picture"><div class="ld-cap"><span class="cl-sw box"></span><div><h2>The whole picture</h2><p>{esc(m["cap"])}</p></div></div></section>']
    for title, text, edges in m["steps"]:
        if title.startswith("@"):
            t = title[1:]; ti, tx, ring = lp[t]
            kind = "Reinforcing loop" if t.startswith("R") else "Balancing loop"
            sl.append(f'<section class="ld-slide" data-kind="dia" data-hl="{edges}" data-lp="{t}" data-title="{esc(_plain(ti))}"><div class="ld-cap"><span class="cl-sw {t[0]}">{t}</span><div><h2>{ti} <span class="small muted">· {kind}</span></h2><p>{tx}</p><span class="cl-ring">{esc(ring)}</span></div></div></section>')
        else:
            sl.append(f'<section class="ld-slide" data-kind="dia" data-hl="{edges}" data-title="{esc(title)}"><div class="ld-cap"><span class="cl-sw dash"></span><div><h2>{esc(title)}</h2><p>{text}</p></div></div></section>')
    q, opts, a, why = m["check"]
    ob = "".join(f'<button class="opt" type="button">{o}</button>' for o in opts)
    sl.append(f'<section class="ld-slide" data-kind="text" data-title="Check yourself"><div class="quiz" data-module="loopdeck-{m["key"]}"><div class="q" data-answer="{a}"><h2>Check yourself</h2><p>{q}</p><div class="opts">{ob}</div><p class="fb" hidden><b class="verdict"></b>{why}</p></div><p class="quiz-result" hidden aria-live="polite"></p></div></section>')
    extra = (" " + m["note"]) if m["note"] else ""
    sl.append(f'<section class="ld-slide" data-kind="text" data-title="Takeaways"><h2>Three things to remember</h2><ol class="ld-take">{"".join(f"<li>{t}</li>" for t in m["take"])}</ol><p class="small">{extra} <a href="../causal-loops.html#cl-{m["key"]}">Back to the atlas</a> · <a href="../concepts.html#{m["concepts"]}">The rules behind these arrows</a></p></section>')
    others = "".join(f'<li><a href="loops-{o["key"]}.html"{" aria-current=page" if o["key"] == m["key"] else ""}><b>{esc(o["name"])}</b><span>{esc(o["where"])} · {deck_len(o)} slides</span></a></li>' for o in CLOOPS)
    page = head(f"{m['name']} causal loops, presentation · {SITE}", f"Slide presentation of the causal loops in {m['name']}: {_plain(m['intro'])}", 1) + topbar(1, "causal-loops.html")
    page += f"""<main id="main" class="wrap">
<p class="small" style="margin-top:16px"><a href="../causal-loops.html#cl-{m["key"]}">← Causal loop atlas</a></p>
<div class="ld" aria-roledescription="slide deck" aria-label="{esc(m["name"])} causal loops">
<div class="ld-top"><b class="ld-name">{esc(m["name"])}</b><span class="small muted">Causal loops</span><span class="ld-count" aria-live="polite"></span></div>
<div class="ld-stage"><div class="cl-fig" data-cl="{esc(json.dumps(m["dia"], ensure_ascii=False))}"><p class="muted">The diagram needs JavaScript.</p></div></div>
{"".join(sl)}
<div class="ld-bar"><button class="btn quiet ld-prev" type="button">← Back</button><button class="btn ld-next" type="button">Next →</button><div class="ld-dots"></div><button class="btn quiet ld-full" type="button">Full screen</button></div>
</div>
<p class="small muted">The diagram shows structure only: which variable pushes on which, and in which direction. It carries no numbers and is not GCAM output.</p>
<section><h2>All presentations</h2><ul class="ld-list">{others}</ul></section>
</main>
<script src="../assets/js/loops.js?v={VER}"></script><script src="../assets/js/loopdeck.js?v={VER}"></script>
""" + foot(1)
    return page


if __name__ == "__main__":
    build()
