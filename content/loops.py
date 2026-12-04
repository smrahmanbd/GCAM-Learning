"""GCAM causal loop atlas: one causal loop diagram for the GCAM core and one for each companion model.

Built from the concept atlas (content/concepts.py): each arrow restates a rule taught there. The diagrams show
structure only (which variable pushes on which, and in which direction); they carry no numbers.
Rendered to causal-loops.html and study-guide/GCAM-Causal-Loops.md by build.py; drawn by assets/js/loops.js.

Diagram fields: w, h (drawing size), alt (text alternative), n {id: [x, y, label, kind]} where kind is "" (a variable
inside the model), "in" (input from outside) or "out" (output handed to another model), e [[from, to, sign, bend,
options]] where sign is "+", "-" or "" (a data hand-over with no direction of change), bend bows the arrow to the
left of its direction of travel, and options may hold d (dashed: optional, switched on by a setting, or passing
through another model) and l (a label for an unsigned arrow), l [[tag, x, y]] loop markers (R = reinforcing,
B = balancing).

Loop fields: (tag, title, plain explanation, the ring written as a chain with signs).
check: (question, options, answer index, explanation), same format as the concept atlas.
"""

D = {"d": 1}


def M(key, name, where, sys, intro, cap, dia, loops=(), note="", check=None, concepts=""):
    return dict(key=key, name=name, where=where, sys=sys, intro=intro, cap=cap, dia=dia, loops=list(loops), note=note, check=check, concepts=concepts)


MODELS = [
 M("family", "Who feeds whom", "Orientation", "neutral",
   "Before the loops inside each model, here is how the models hand data to one another. Only Hector runs inside GCAM. The others run before it or after it.",
   "The only ring across models is GCAM → Hector → STITCHES → Xanthos → GCAM. In a standard run it is walked once, one way: Xanthos runoff is prepared first and GCAM does not send its own climate back into it.",
   dict(w=1240, h=440, alt="How the GCAM family of models pass data to each other",
        n={"mo": [110, 90, "moirai\n(land data)"], "gd": [340, 90, "gcamdata\n(builds XML inputs)"], "am": [150, 250, "Ambrosia\n(food demand fit)"],
           "gc": [610, 170, "GCAM core\n(energy, land, water, economy)"], "he": [960, 70, "Hector\n(climate, carbon cycle)"], "st": [1110, 230, "STITCHES\n(gridded climate)"],
           "xa": [900, 370, "Xanthos\n(hydrology)"], "te": [600, 370, "Tethys\n(water demand map)"], "de": [320, 370, "Demeter\n(land cover map)"]},
        e=[["mo", "gd", "", 0, {"l": "land tables"}], ["gd", "gc", "", 0, {"l": "inputs"}], ["am", "gc", "", 0, {"l": "parameters"}],
           ["gc", "he", "", 0.18, {"l": "emissions"}], ["he", "gc", "", 0.18, {"d": 1, "l": "temperature (climate targets only)"}],
           ["he", "st", "", 0, {"l": "warming path"}], ["st", "xa", "", 0, {"l": "monthly climate"}], ["xa", "gc", "", 0, {"l": "basin runoff"}],
           ["gc", "te", "", 0, {"l": "water withdrawals"}], ["gc", "de", "", 0, {"l": "land areas"}]], l=[]),
   note="This picture has no plus or minus signs because it shows data hand-overs, not causes. The causes are inside each model, below.",
   concepts="g-core"),

 M("gcam", "GCAM core", "The economic model itself", "policy",
   "GCAM searches each period for prices at which every market clears. Almost all of its loops are balancing loops that run through a price. The one reinforcing loop is the reason bioenergy needs a land policy.",
   "Energy on the left, land and water on the right, emissions and the carbon price in the middle joining them. Drawn for a scenario with an emissions cap and water markets switched on; without them B3, B7 and R1 are inactive.",
   dict(w=1340, h=690, alt="Causal loop diagram of the GCAM core: price-driven balancing loops in energy, land and water, joined by emissions and the carbon price",
        n={"pop": [580, 45, "Population and GDP", "in"], "ed": [300, 150, "Energy service demand"], "ep": [95, 290, "Energy price"], "fp": [420, 300, "Fossil fuel production"],
           "dep": [262, 440, "Cumulative depletion"], "xc": [80, 440, "Extraction cost"], "em": [540, 440, "GHG emissions"], "cp": [540, 610, "Carbon price\n(under an emissions cap)"],
           "lc": [325, 610, "Low-carbon share\nof energy supply"], "bk": [100, 610, "Wind and solar\nintegration cost"], "bio": [660, 290, "Bioenergy demand"],
           "fd": [860, 140, "Food demand"], "cr": [860, 290, "Crop and biomass price"], "lp": [1075, 290, "Land profit rate"], "cl": [1075, 450, "Cropland area"],
           "cs": [860, 450, "Crop supply"], "fo": [800, 590, "Forest area"], "wd": [1245, 560, "Irrigation water\ndemand"], "wp": [1245, 370, "Water price"]},
        e=[["pop", "ed", "+"], ["pop", "fd", "+"], ["ed", "ep", "+", 0.3], ["ep", "ed", "-", 0.3], ["ed", "fp", "+"], ["fp", "dep", "+"], ["dep", "xc", "+"], ["xc", "ep", "+"],
           ["fp", "em", "+"], ["em", "cp", "+"], ["cp", "lc", "+"], ["lc", "fp", "-"], ["lc", "bk", "+", 0.3], ["bk", "lc", "-", 0.3],
           ["cp", "bio", "+", -0.15], ["bio", "cr", "+"], ["fd", "cr", "+", 0.45], ["cr", "fd", "-", 0.45], ["cr", "lp", "+"], ["lp", "cl", "+"], ["cl", "cs", "+"], ["cs", "cr", "-"],
           ["cl", "fo", "-"], ["fo", "em", "-"], ["cp", "fo", "+", 0, D], ["cl", "wd", "+"], ["wd", "wp", "+"], ["wp", "lp", "-"]],
        l=[["B1", 198, 220], ["B2", 245, 345], ["B3", 455, 525], ["B4", 212, 610], ["B5", 860, 215], ["B6", 968, 370], ["B7", 1165, 420], ["R1", 705, 455]]),
   loops=[
    ("B1", "Market clearing", "More demand raises the price, and a higher price cuts demand. The solver repeats this until supply equals demand.",
     "energy demand → energy price (+) → energy demand (−)"),
    ("B2", "Depletion", "Producing fossil fuel uses up the cheap grades, extraction gets dearer, the price rises and demand falls.",
     "energy demand → fossil production (+) → cumulative depletion (+) → extraction cost (+) → energy price (+) → energy demand (−)"),
    ("B3", "Emissions cap", "Emissions above the cap push the carbon price up, low-carbon options gain share, fossil production and emissions fall.",
     "fossil production → GHG emissions (+) → carbon price (+) → low-carbon share (+) → fossil production (−)"),
    ("B4", "Integration cost", "The more wind and solar on the grid, the more backup and poorer sites they need, which slows their further growth.",
     "low-carbon share → wind and solar integration cost (+) → low-carbon share (−)"),
    ("B5", "Food price", "More food demand raises crop prices, and dearer food trims demand, most in poorer regions.",
     "food demand → crop price (+) → food demand (−)"),
    ("B6", "Land supply", "A higher crop price raises land profit, cropland expands, supply grows and the price eases.",
     "crop price → land profit rate (+) → cropland (+) → crop supply (+) → crop price (−)"),
    ("B7", "Water scarcity", "More cropland needs more irrigation, the basin water price rises, and land profit falls, mostly on irrigated land.",
     "cropland → irrigation water demand (+) → water price (+) → land profit rate (−) → cropland (+)"),
    ("R1", "Bioenergy and forest loss", "A carbon price raises bioenergy demand, cropland expands into forest, land-use emissions rise, and the cap needs a still higher carbon price. The dashed arrow is the cure: pricing land carbon makes forest worth keeping.",
     "carbon price → bioenergy demand (+) → crop and biomass price (+) → land profit rate (+) → cropland (+) → forest area (−) → GHG emissions (−) → carbon price (+)"),
   ],
   check=("Loop R1 has two minus signs. Why is it reinforcing?",
          ["Minus signs always mean reinforcing", "Two opposite-direction links cancel, so a change returns in the same direction", "Because it contains a price", "Because it is the longest loop"], 1,
          "Count the minus signs round the ring. An even count means the change comes back as more of the same."),
   concepts="g-core"),

 M("hector", "Hector", "Runs inside GCAM every period", "climate",
   "Hector turns GCAM's emissions into CO<sub>2</sub> concentration, forcing and temperature. It holds the climate feedbacks: sinks that slow the rise of CO<sub>2</sub> and warming that weakens those sinks.",
   "Atmospheric CO₂ is the hub. Sinks pull it down on the left, warming acts on the right, and warming reaches back to the sinks through respiration and the ocean.",
   dict(w=1200, h=680, alt="Causal loop diagram of Hector: carbon sinks balance atmospheric CO2 while warming weakens them",
        n={"emis": [120, 320, "Fossil and land-use\nCO₂ (from GCAM)", "in"], "co2": [500, 320, "Atmospheric CO₂"], "rf": [740, 200, "Radiative forcing"], "T": [930, 340, "Global temperature"],
           "oh": [1100, 200, "Ocean heat\nuptake"], "sp": [1100, 480, "Heat lost\nto space"], "npp": [250, 480, "Plant growth (NPP)"], "lcb": [400, 620, "Land carbon\n(plants, litter, soil)"],
           "rh": [670, 540, "Soil respiration\n(decay)"], "ou": [290, 150, "Ocean carbon\nuptake"], "ghg": [640, 60, "CH₄, N₂O, F-gases\n(from GCAM)", "in"], "aer": [870, 60, "SO₂ aerosols\n(from GCAM)", "in"]},
        e=[["emis", "co2", "+"], ["co2", "rf", "+"], ["rf", "T", "+"], ["co2", "ou", "+", 0.3], ["ou", "co2", "-", 0.3], ["T", "ou", "-", -0.1],
           ["co2", "npp", "+", 0.3], ["npp", "co2", "-", 0.3], ["npp", "lcb", "+"], ["lcb", "rh", "+", 0.3], ["rh", "lcb", "-", 0.3], ["rh", "co2", "+"], ["T", "rh", "+"],
           ["T", "oh", "+", 0.35], ["oh", "T", "-", 0.35], ["T", "sp", "+", 0.35], ["sp", "T", "-", 0.35], ["ghg", "rf", "+"], ["aer", "rf", "-"]],
        l=[["B1", 395, 235], ["B2", 375, 400], ["B3", 1015, 270], ["B4", 1015, 410], ["B5", 535, 580], ["R1", 720, 390], ["R2", 548, 246]]),
   loops=[
    ("B1", "Ocean sink", "More CO<sub>2</sub> in the air drives more into the ocean, which lowers CO<sub>2</sub> in the air.", "CO2 → ocean carbon uptake (+) → CO2 (−)"),
    ("B2", "CO<sub>2</sub> fertilisation", "More CO<sub>2</sub> makes plants grow faster, and growth takes CO<sub>2</sub> out of the air.", "CO2 → plant growth (+) → CO2 (−)"),
    ("B3", "Ocean heat uptake", "A warmer surface sends more heat into the deep ocean, which delays surface warming.", "temperature → ocean heat uptake (+) → temperature (−)"),
    ("B4", "Heat lost to space", "A warmer planet radiates more, which limits how far it warms. Climate sensitivity sets the strength.", "temperature → heat lost to space (+) → temperature (−)"),
    ("B5", "Soil stock", "More carbon in soil means more decay, and decay draws the stock down.", "land carbon → soil respiration (+) → land carbon (−)"),
    ("R1", "Soil carbon feedback (Q10)", "Warming speeds decay, decay releases CO<sub>2</sub>, CO<sub>2</sub> adds forcing and more warming. Permafrost thaw in Hector v3 works the same way.",
     "temperature → soil respiration (+) → CO2 (+) → radiative forcing (+) → temperature (+)"),
    ("R2", "Warm ocean", "Warmer water takes up less carbon, so more CO<sub>2</sub> stays in the air and warming grows.",
     "temperature → ocean carbon uptake (−) → CO2 (−) → radiative forcing (+) → temperature (+)"),
   ],
   check=("Which loop explains why temperature keeps rising for years after forcing stops growing?",
          ["B1, the ocean carbon sink", "B3, ocean heat uptake", "B2, CO2 fertilisation", "B5, the soil stock"], 1,
          "The ocean absorbs heat and releases the surface from it only slowly, so the surface lags behind the forcing."),
   concepts="g-hector"),

 M("xanthos", "Xanthos", "Runs before GCAM, gives basin runoff", "water",
   "Xanthos is a chain of three leaky stores: soil, groundwater and river channel. Each store drains faster the fuller it is, so each has its own balancing loop. Nothing in Xanthos reinforces itself.",
   "Water moves left to right: climate, soil (the ABCD model), groundwater, runoff, river routing, then the totals GCAM reads.",
   dict(w=1300, h=590, alt="Causal loop diagram of Xanthos: soil, groundwater and river channel stores each drain through a balancing loop",
        n={"pr": [110, 140, "Precipitation\n(climate input)", "in"], "tm": [110, 440, "Temperature\n(climate input)", "in"], "pet": [340, 440, "Potential\nevapotranspiration"],
           "et": [340, 290, "Actual\nevapotranspiration"], "so": [340, 140, "Soil water storage"], "su": [570, 140, "Surplus water"], "dr": [790, 90, "Direct runoff"],
           "gw": [650, 290, "Groundwater storage"], "bf": [650, 440, "Baseflow"], "ro": [880, 270, "Total runoff"], "ch": [1080, 200, "River channel\nstorage"], "fl": [1080, 380, "Streamflow"],
           "ac": [1210, 520, "Accessible water\n(to GCAM)", "out"], "hy": [900, 520, "Hydropower\npotential", "out"]},
        e=[["pr", "so", "+"], ["tm", "pet", "+"], ["pet", "et", "+"], ["so", "et", "+", 0.45], ["et", "so", "-", 0.45], ["so", "su", "+"], ["su", "dr", "+"], ["su", "gw", "+"],
           ["gw", "bf", "+", 0.45], ["bf", "gw", "-", 0.45], ["dr", "ro", "+"], ["bf", "ro", "+"], ["ro", "ch", "+"], ["ch", "fl", "+", 0.4], ["fl", "ch", "-", 0.4], ["fl", "ac", "+"], ["fl", "hy", "+"]],
        l=[["B1", 340, 215], ["B2", 650, 365], ["B3", 1080, 290]]),
   loops=[
    ("B1", "Soil drying", "Wetter soil evaporates more, which dries it. Evaporation is capped by potential evapotranspiration.", "soil water → actual evapotranspiration (+) → soil water (−)"),
    ("B2", "Groundwater drain", "More groundwater releases more baseflow, which empties the store. This keeps rivers flowing in dry months.", "groundwater → baseflow (+) → groundwater (−)"),
    ("B3", "Channel as a reservoir", "More water in the channel means more outflow, which empties the channel. This delays and smooths the flow.", "channel storage → streamflow (+) → channel storage (−)"),
   ],
   check=("A river still flows in a month with no rain. Which loop is at work?",
          ["B1, soil drying", "B2, the groundwater drain", "B3, the channel reservoir", "None of them"], 1,
          "Groundwater filled in wet months drains slowly as baseflow, which keeps runoff positive when no rain falls."),
   concepts="g-xanthos"),

 M("tethys", "Tethys", "Runs after GCAM", "water",
   "Tethys spreads GCAM's regional water withdrawals over grid cells and months.",
   "A one-way chain. Regional demand is split by space first, then by time. Comparing the result with Xanthos runoff gives a scarcity map.",
   dict(w=1240, h=420, alt="Causal chain of Tethys: regional water withdrawals are split by grid cell, then by month",
        n={"g": [140, 110, "GCAM withdrawals\n(region, sector, year)", "in"], "px": [140, 310, "Share of proxy in cell\n(people, irrigated area,\nlivestock)", "in"],
           "ca": [460, 200, "Annual demand\nper grid cell"], "cli": [760, 60, "Monthly temperature,\nheating and cooling days", "in"], "ir": [760, 350, "Crop irrigation\ncalendar", "in"],
           "mo": [760, 200, "Monthly demand\nper grid cell"], "xr": [1080, 60, "Xanthos runoff\nper cell", "in"], "sc": [1080, 200, "Water scarcity\n(demand ÷ supply)", "out"]},
        e=[["g", "ca", "+"], ["px", "ca", "+"], ["ca", "mo", "+"], ["cli", "mo", "+"], ["ir", "mo", "+"], ["mo", "sc", "+"], ["xr", "sc", "-"]], l=[]),
   note="No feedback loops. Tethys never changes GCAM's totals. It only decides where and when they fall, so every arrow points forward.",
   concepts="g-tethys"),

 M("demeter", "Demeter", "Runs after GCAM", "land",
   "Demeter places GCAM's land-area changes on a grid. Its loops act during the placement itself, cell by cell and time step by time step. They never reach back into GCAM.",
   "Drawn for a land class that is growing, such as cropland. For a shrinking class the same structure runs in reverse.",
   dict(w=1240, h=630, alt="Causal loop diagram of Demeter: placement stops when the GCAM target is met, cells fill up, and expansion clusters near existing land of the same class",
        n={"gl": [120, 260, "GCAM land change\nper land subregion", "in"], "tg": [370, 260, "Change still\nto place"], "it": [620, 90, "Intensification\n(cells that already\nhave the class)"],
           "ex": [620, 430, "Expansion\n(new cells)"], "ar": [880, 260, "Class area\nin grid cells"], "av": [880, 430, "Convertible land\nleft in cell"], "kd": [1130, 560, "Kernel density\n(same class nearby)"]},
        e=[["gl", "tg", "+"], ["tg", "it", "+"], ["tg", "ex", "+"], ["it", "ar", "+"], ["ex", "ar", "+"], ["ar", "tg", "-"], ["ar", "kd", "+"], ["kd", "ex", "+"], ["ar", "av", "-"], ["av", "ex", "+"]],
        l=[["B1", 620, 200], ["B1", 620, 330], ["B2", 800, 385], ["R1", 995, 455]]),
   loops=[
    ("B1", "Meet the target", "Each hectare placed, by intensification or by expansion, reduces what is still to place. Placement stops when GCAM's total is met.",
     "change still to place → intensification or expansion (+) → class area (+) → change still to place (−)"),
    ("B2", "Cells fill up", "As a class takes over a cell, less convertible land is left there, so expansion moves elsewhere.",
     "class area → convertible land left (−) → expansion (+) → class area (+)"),
    ("R1", "Clustering", "More of a class in a neighbourhood raises its kernel density, which attracts more expansion nearby. Farms grow next to farms.",
     "class area → kernel density (+) → expansion (+) → class area (+)"),
   ],
   check=("New cropland in Demeter's maps appears next to existing cropland. Which loop causes that?",
          ["B1, meet the target", "B2, cells fill up", "R1, clustering through kernel density", "A loop inside GCAM"], 2,
          "Kernel density scores cells by how much of the class is nearby, so each addition makes its neighbours more likely to be chosen."),
   concepts="g-demeter"),

 M("moirai", "moirai", "Builds GCAM's historical land inputs", "land",
   "moirai turns gridded maps into land tables for each geographic land unit. It is data processing, so the picture is a causal chain.",
   "Two choices made here travel far downstream: the carbon density state sets how much CO₂ GCAM emits per hectare converted, and the areas and rents fix the base year that GCAM's land calibration must reproduce.",
   dict(w=1290, h=430, alt="Causal chain of moirai: gridded maps and boundaries become land tables per geographic land unit, which set GCAM calibration and land-use emissions",
        n={"sat": [130, 90, "Gridded land cover,\ncrop and carbon maps", "in"], "bd": [130, 300, "Country and river\nbasin boundaries", "in"], "glu": [400, 300, "Geographic land\nunits (GLU)"],
           "tot": [650, 190, "Totals per land unit\nand land type"], "area": [910, 50, "Land area"], "prod": [910, 140, "Harvested area\nand production"], "rent": [910, 240, "Land rent"],
           "carb": [910, 350, "Carbon density\n(soil, vegetation)"], "cal": [1160, 140, "Calibrated yields and\nprofit scalers in GCAM", "out"], "luc": [1160, 350, "Land-use change\nemissions in GCAM", "out"]},
        e=[["sat", "tot", ""], ["bd", "glu", ""], ["glu", "tot", ""], ["tot", "area", ""], ["tot", "prod", ""], ["tot", "rent", ""], ["tot", "carb", ""],
           ["area", "cal", ""], ["prod", "cal", ""], ["rent", "cal", ""], ["carb", "luc", "+"]], l=[]),
   note="No feedback loops. moirai runs once and GCAM never writes back to it.",
   concepts="g-moirai"),

 M("gcamdata", "gcamdata", "Builds every XML input", "neutral",
   "gcamdata is an assembly line of R functions from raw statistics to XML files. The software has no feedback. The loop that matters is the modeller.",
   "The dashed arrows are done by a person, not by code.",
   dict(w=1290, h=400, alt="Causal chain of gcamdata from raw statistics to GCAM results, with a human check-and-revise loop",
        n={"raw": [125, 110, "Raw statistics\n(energy, farm, SSP data)", "in"], "l1": [375, 110, "Level 1 tables\n(cleaned, by region)"], "l2": [600, 110, "Level 2 tables\n(model structure)"],
           "xml": [815, 110, "XML input files"], "run": [1010, 110, "GCAM run"], "out": [1190, 110, "Results"], "mis": [1110, 300, "Mismatch with history\nor expectations"],
           "edt": [720, 300, "Analyst edits data,\nassumptions or add-on XML"]},
        e=[["raw", "l1", ""], ["l1", "l2", ""], ["l2", "xml", ""], ["xml", "run", ""], ["run", "out", ""], ["out", "mis", "", 0, {"l": "compare"}], ["mis", "edt", "+", 0, D], ["edt", "xml", "", 0, {"d": 1, "l": "rebuild"}]],
        l=[["B1", 940, 215]]),
   loops=[
    ("B1", "Check and revise", "Results that disagree with history or expectations prompt an edit to data, assumptions or an add-on XML. The inputs are rebuilt, GCAM is rerun, and the mismatch shrinks.",
     "mismatch → analyst edits (+) → inputs rebuilt → GCAM rerun → mismatch (−)"),
   ],
   concepts="g-gcamdata"),

 M("ambrosia", "Ambrosia", "Estimates GCAM's food demand model", "land",
   "The food demand equations have no loop of their own: income and prices go in, demand comes out. The loops close once that demand meets GCAM's crop and livestock markets.",
   "Staple demand rises with income, peaks, then falls. Non-staple demand keeps rising. Dashed arrows pass through GCAM's markets.",
   dict(w=1240, h=520, alt="Causal loop diagram of food demand: income and prices set staple and non-staple demand, and GCAM markets close two balancing price loops",
        n={"inc": [120, 260, "Income per person", "in"], "bs": [330, 60, "Food share of\nhousehold budget"], "st": [640, 160, "Staple demand\nper person"], "ns": [640, 380, "Non-staple demand\nper person"],
           "tot": [900, 270, "Crop and livestock\ndemand in GCAM", "out"], "pS": [1040, 60, "Staple price\n(GCAM market)"], "pN": [1040, 470, "Non-staple price\n(GCAM market)"]},
        e=[["inc", "st", "", 0, {"l": "+ then − past the peak"}], ["inc", "ns", "+"], ["inc", "bs", "-"], ["pS", "bs", "+"], ["bs", "st", "", 0, {"l": "stronger price response"}],
           ["st", "tot", "+"], ["ns", "tot", "+"], ["tot", "pS", "+", 0, D], ["tot", "pN", "+", 0, D], ["pS", "st", "-"], ["pN", "ns", "-"]],
        l=[["B1", 860, 160], ["B2", 860, 380]]),
   loops=[
    ("B1", "Staple price", "More staple demand raises staple prices in GCAM, and higher prices cut demand.", "staple demand → crop demand in GCAM (+) → staple price (+) → staple demand (−)"),
    ("B2", "Non-staple price", "The same for meat, dairy, fruit and oils. Their feed needs also push up crop prices.", "non-staple demand → crop and livestock demand in GCAM (+) → non-staple price (+) → non-staple demand (−)"),
   ],
   note="Food's share of the household budget is a modifier on both loops. Poor households spend a large share on food, so the same price rise cuts their demand more.",
   concepts="g-food"),

 M("stitches", "STITCHES", "Makes gridded climate for Xanthos and others", "climate",
   "STITCHES builds monthly gridded climate for a new scenario by reusing pieces of existing Earth system model runs.",
   "Each window of the target temperature path is matched to the nearest archived window by level and rate of warming.",
   dict(w=1290, h=400, alt="Causal chain of STITCHES: a target warming path is matched window by window to an archive of Earth system model runs",
        n={"ht": [130, 110, "Global temperature\npath (Hector)", "in"], "tw": [400, 110, "Target windows:\nlevel and rate of warming"], "arc": [150, 300, "Size of the Earth system\nmodel archive", "in"],
           "di": [680, 200, "Distance between\ntarget and archive window"], "ch": [935, 200, "Chance a window\nis chosen"], "out": [1165, 200, "Stitched gridded climate\n(to Xanthos, Tethys)", "out"]},
        e=[["ht", "tw", ""], ["tw", "di", ""], ["arc", "di", "-"], ["di", "ch", "-"], ["ch", "out", ""]], l=[]),
   note="No feedback loops. It is a matching procedure, run once per scenario. A larger archive gives closer matches.",
   concepts="g-emulators"),
]


# ------------------------------------------------------------------ presentations (decks/loops-<key>.html)
# One slide deck per model. steps: (title, text, edges) where edges is a space-separated list of "from>to" arrows to
# light up on the diagram; a title starting with "@" takes its title and text from the loop with that tag.
# take: three takeaways for the last slide. check: used when the model has no check above.
DECK = {
 "family": dict(
   steps=[("Before GCAM", "moirai and gcamdata build the inputs, Ambrosia supplies the food demand parameters, and Xanthos supplies runoff for every basin.", "mo>gd gd>gc am>gc xa>gc"),
          ("Inside GCAM", "Hector runs every period. GCAM sends it emissions. Temperature comes back, but it steers GCAM only when the scenario sets a climate target.", "gc>he he>gc"),
          ("After GCAM", "Tethys and Demeter take GCAM's regional totals for water and land and place them on a grid.", "gc>te gc>de"),
          ("The outer ring", "GCAM's emissions set the warming path, the warming path sets gridded climate, climate sets runoff, and runoff returns to GCAM as water supply. A standard run walks this ring once.", "gc>he he>st st>xa xa>gc")],
   take=["Only Hector runs inside GCAM. Everything else runs before or after it.",
         "Downscalers (Tethys, Demeter) never change GCAM's totals.",
         "The climate-to-water ring exists, but a standard run does not close it."],
   check=("Which model runs inside GCAM every period?", ["Xanthos", "Hector", "Tethys", "Demeter"], 1, "Hector is called each period to turn emissions into concentrations, forcing and temperature.")),
 "gcam": dict(
   steps=[("The drivers", "Population and income come from outside the model. More people and higher incomes raise demand for energy services and for food.", "pop>ed pop>fd"),
          ("@B1", "", "ed>ep ep>ed"), ("@B2", "", "ed>fp fp>dep dep>xc xc>ep ep>ed"), ("@B3", "", "fp>em em>cp cp>lc lc>fp"), ("@B4", "", "lc>bk bk>lc"),
          ("@B5", "", "fd>cr cr>fd"), ("@B6", "", "cr>lp lp>cl cl>cs cs>cr"), ("@B7", "", "cl>wd wd>wp wp>lp lp>cl"),
          ("@R1", "", "cp>bio bio>cr cr>lp lp>cl cl>fo fo>em em>cp"),
          ("The cure: price land carbon", "When the carbon price also pays for carbon held on land, forest becomes worth keeping. That adds a balancing loop: more emissions, higher carbon price, more forest, fewer emissions.", "em>cp cp>fo fo>em")],
   take=["Nearly every loop in GCAM is a balancing loop that runs through a price.",
         "Energy, land and water are joined by two things: emissions and the carbon price.",
         "Bioenergy without a land policy is the one loop that feeds itself."]),
 "hector": dict(
   steps=[("What GCAM sends", "CO<sub>2</sub> adds to the atmosphere. Other greenhouse gases add forcing directly. Sulphur aerosols cool.", "emis>co2 ghg>rf aer>rf"),
          ("The main chain", "More CO<sub>2</sub> means more radiative forcing, and more forcing means a warmer surface.", "co2>rf rf>T"),
          ("@B1", "", "co2>ou ou>co2"), ("@B2", "", "co2>npp npp>co2"), ("@B5", "", "npp>lcb lcb>rh rh>lcb"),
          ("@B3", "", "T>oh oh>T"), ("@B4", "", "T>sp sp>T"),
          ("@R1", "", "T>rh rh>co2 co2>rf rf>T"), ("@R2", "", "T>ou ou>co2 co2>rf rf>T")],
   take=["Two sinks, ocean and plants, slow the rise of CO<sub>2</sub>.",
         "Ocean heat uptake delays warming. Heat lost to space limits it.",
         "Warming weakens both sinks, so the reinforcing loops grow with temperature."]),
 "xanthos": dict(
   steps=[("Climate in", "Rain fills the soil. Temperature sets potential evapotranspiration, the most the air could take back.", "pr>so tm>pet pet>et"),
          ("@B1", "", "so>et et>so"),
          ("The soil spills", "Water the soil cannot hold becomes surplus. Part runs off directly and part recharges groundwater.", "so>su su>dr su>gw"),
          ("@B2", "", "gw>bf bf>gw"),
          ("Runoff reaches the river", "Direct runoff and baseflow add up to total runoff, which enters the river channel.", "dr>ro bf>ro ro>ch"),
          ("@B3", "", "ch>fl fl>ch"),
          ("What GCAM reads", "Streamflow totals per basin become accessible water for GCAM. The same flow gives hydropower potential.", "fl>ac fl>hy")],
   take=["Three stores in a row: soil, groundwater, river channel.",
         "Each store drains faster the fuller it is, so every loop is balancing.",
         "GCAM reads annual basin totals, so routing changes timing but not the total."]),
 "tethys": dict(
   steps=[("Split by place", "Each grid cell gets the share of the regional withdrawal that matches its share of a proxy: people, irrigated area or livestock.", "g>ca px>ca"),
          ("Split by month", "Annual demand per cell is spread over twelve months using temperature, heating and cooling days, and the crop irrigation calendar.", "ca>mo cli>mo ir>mo"),
          ("Compare with supply", "Monthly demand divided by Xanthos runoff shows where and when water is scarce.", "mo>sc xr>sc")],
   take=["Tethys shares out a fixed total. It never changes how much GCAM withdraws.",
         "The proxy decides the map, so a poor proxy puts water in the wrong cells.",
         "There is no feedback: every arrow points forward."],
   check=("Tethys assigns twice as much water to one grid cell. What happens to GCAM's regional total?", ["It doubles", "It stays the same", "It halves", "GCAM runs again"], 1, "Tethys only shares out the regional total. Other cells get less, and the total is unchanged.")),
 "demeter": dict(
   steps=[("The target", "GCAM says how much each land class grows or shrinks in each land subregion. That amount is what Demeter has to place.", "gl>tg"),
          ("@B1", "", "tg>it it>ar tg>ex ex>ar ar>tg"), ("@B2", "", "ar>av av>ex ex>ar"), ("@R1", "", "ar>kd kd>ex ex>ar")],
   take=["Demeter decides where land changes, never how much.",
         "Intensification comes first, then expansion into new cells.",
         "Kernel density makes new land appear next to existing land of the same class."]),
 "moirai": dict(
   steps=[("Define the land units", "Country borders are crossed with river basin borders to make geographic land units. Gridded maps are then added up inside each unit.", "bd>glu glu>tot sat>tot"),
          ("Four tables", "For every land unit and land type moirai reports area, harvested area and production, land rent, and carbon density.", "tot>area tot>prod tot>rent tot>carb"),
          ("Into GCAM's calibration", "Area, production and rent fix the base year. GCAM's land calibration solves for yields and profit scalers that reproduce it.", "area>cal prod>cal rent>cal"),
          ("Into GCAM's emissions", "A higher carbon density means more CO<sub>2</sub> released for every hectare converted.", "carb>luc")],
   take=["moirai is a one-way pipeline from maps to land tables.",
         "Its areas and rents define the base year GCAM must reproduce.",
         "Its carbon density choice changes land-use emissions noticeably."],
   check=("GCAM is given a higher carbon density for forest. What changes?", ["Base-year forest area", "Emissions per hectare of forest cleared", "Crop yields", "Nothing"], 1, "Land-use change emissions are area times the change in carbon density, so a denser forest releases more when cleared.")),
 "gcamdata": dict(
   steps=[("The assembly line", "Raw statistics are cleaned to GCAM's regions (level 1), shaped into model structures (level 2), and written as XML files.", "raw>l1 l1>l2 l2>xml"),
          ("The run", "GCAM loads the XML files, runs, and writes its results to a database.", "xml>run run>out"),
          ("@B1", "", "out>mis mis>edt edt>xml xml>run run>out")],
   take=["The software is a one-way assembly line with no feedback.",
         "The loop is the modeller: compare, edit, rebuild, rerun.",
         "Change the data or add an add-on XML. A hand-edited generated XML is lost at the next build."],
   check=("You edit a generated XML file by hand, then run gcamdata again. What happens to your edit?", ["It is kept", "It is overwritten", "GCAM refuses to run", "It becomes an add-on file"], 1, "gcamdata rewrites its XML files every time it runs. Put changes in the data or in an add-on XML.")),
 "ambrosia": dict(
   steps=[("Income", "As income rises, staple demand rises, peaks and then falls. Non-staple demand keeps rising, more and more slowly.", "inc>st inc>ns"),
          ("@B1", "", "st>tot tot>pS pS>st"), ("@B2", "", "ns>tot tot>pN pN>ns"),
          ("The budget share", "Higher income lowers the share of the budget spent on food. Higher food prices raise it. The larger the share, the more a price rise cuts demand.", "inc>bs pS>bs bs>st")],
   take=["The demand equations have no loop. GCAM's markets close the loops.",
         "Staples peak with income. Non-staples keep growing.",
         "Price rises hit hardest where food takes a large share of the budget."],
   check=("As income per person keeps rising, what happens to staple demand per person?", ["It rises forever", "It rises, peaks, then declines", "It stays constant", "It falls from the start"], 1, "The staple income elasticity falls with income and turns negative past a peak.")),
 "stitches": dict(
   steps=[("Describe the target", "The temperature path from Hector is cut into windows. Each window is described by two numbers: how warm it is and how fast it is warming.", "ht>tw"),
          ("Measure the distance", "Every window in the archive of Earth system model runs is compared with the target window. A bigger archive gives smaller distances.", "tw>di arc>di"),
          ("Choose and stitch", "The nearest window is chosen. Its monthly gridded fields become those years of the new scenario.", "di>ch ch>out")],
   take=["STITCHES reuses pieces of existing Earth system model runs.",
         "Windows are matched on two things: level of warming and rate of warming.",
         "It can only reproduce climates that exist somewhere in its archive."],
   check=("What can STITCHES not produce?", ["Monthly gridded fields", "A climate that appears nowhere in its archive", "Fields for a Hector temperature path", "Temperature data"], 1, "It stitches together archived windows, so it cannot invent a climate no archived run contains.")),
}
for _m in MODELS:
    _d = DECK[_m["key"]]
    _m["steps"], _m["take"] = _d["steps"], _d["take"]
    if not _m["check"]: _m["check"] = _d.get("check")
