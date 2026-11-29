# GCAM concept atlas

76 basic ideas, rules and equations used in GCAM and its family of models (Hector, Xanthos, Tethys, Demeter, moirai, ambrosia, gcamdata, STITCHES).
Generated from `content/concepts.py` by `build.py`; the interactive version with calculators is `concepts.html` on the course site.
Equations follow the GCAM v9.1 documentation and each model's own code and documentation. Worked examples use illustrative numbers, not GCAM output.

## Contents

- **GCAM core: how the model runs**: Partial equilibrium, Recursive dynamics (no foresight), Sector, subsector, technology (the nesting tree), Calibration (matching the base year), The solver: Broyden's method and bisection, Spatial and time resolution
- **Choice: utility, logit and share weights**: Random utility (where the logit comes from), Absolute-cost logit (the standard logit), Relative-cost logit (GCAM's 'modified logit'), Share weight, Nested logit, Generalised cost and the value of time
- **Economy and people**: GDP from population and labour productivity, Income and price elasticity, GCAM-Macro (KLEM, KLEAM) and open GDP, CES production function
- **Energy supply and technologies**: Total technology cost, Levelised cost and the capital recovery factor, Vintages and the S-curve shutdown, Profit shutdown, Depletable resources: graded supply curves, Renewable supply curves (wind, rooftop PV), Intermittency and backup capacity, Carbon capture and secondary outputs
- **Energy demand: transport, buildings, industry**: Transport service demand, Transport technology cost and load factor, Floorspace demand (Gompertz curve), Satiation demand function (building services), Traditional fuels decline with income, Industry demand
- **Land, agriculture and land carbon**: Profit rate of land, Land sharing logit and profit scalers, Node profit (passing value up the tree), Yield and agricultural productivity growth, Intensification: irrigated/rainfed, high/low management, Ghost share (new land uses such as bioenergy crops), Comparative advantage, Land-use change emissions, Forest regrowth (sigmoid uptake), Soil carbon: exponential response, Land policies: protection and valuing land carbon
- **Food demand (Ambrosia)**: Staple and non-staple food demand, Non-food, non-feed demand
- **Trade**: Heckscher-Ohlin: one global market, Armington trade (logit between domestic and imports)
- **Water**: Accessible renewable water, Water supply curve: renewable, groundwater, desalination, Withdrawal versus consumption, Municipal water demand
- **Emissions and climate policy**: CO2 from fuels, Non-CO2 gases and MAC curves, Air pollutants and emission controls, Carbon price: how every policy becomes a price, Emissions and climate constraints (target finder), Linked GHG markets and GWPs, Negative-emissions budget and biomass externality cost
- **Hector (climate and carbon cycle)**: Carbon boxes and fluxes, CO2 fertilisation of plant growth, Respiration and Q10 (soil carbon feedback), Radiative forcing, Climate sensitivity and ocean heat uptake (DOECLIM)
- **Xanthos (global hydrology)**: Potential evapotranspiration (PET), The ABCD water-balance model, River routing (MRTM, linear reservoir), Hydropower potential, Drought statistics
- **Tethys (water demand downscaling)**: Spatial downscaling by proxy, Temporal downscaling (monthly profiles)
- **Demeter (land downscaling)**: Base map and class mapping, Intensification versus expansion, Kernel density, constraints and transition rules
- **moirai (land data system)**: Geographic land units (GLUs), What moirai produces: areas, production, land rent, carbon states
- **gcamdata (data system)**: Chunks, levels and the driver, Add-on XML and the configuration file
- **Climate emulation (STITCHES)**: Stitching Earth system model output

## GCAM core: how the model runs

*The C++ model itself.* Before any sector: what kind of model GCAM is, how it is arranged and how it finds an answer each period.

### Partial equilibrium

GCAM finds prices at which supply equals demand for every good it models (energy, crops, land, water, emissions permits), but it does not model the whole economy. Labour markets, most manufactured goods and government budgets stay outside (unless the optional macro module is switched on).

    for every market m: excess demand_m(p) = demand_m(p) − supply_m(p) = 0

| Symbol | Meaning |
| --- | --- |
| p | the vector of all prices in the period |
| m | one market, such as 'crude oil, global' or 'electricity, India' |

**Worked example.** Toy market: supply S = 10p, demand D = 100 − 5p. At p = 5, D − S = 75 − 50 = 25 > 0, so the price must rise. Setting 100 − 5p = 10p gives p = 6.67 and quantity 66.7: the market clears.

**Intuition.** Think of an auctioneer calling out prices for hundreds of goods at once until no pile is left over and nobody is left short.

**Where it lives in GCAM.** The marketplace (marketplace.md) collects supplies and demands; the solver changes prices. Markets exist per region (electricity, refined liquids) or globally (oil, coal, gas, bioenergy).

**Watch out.** Partial equilibrium is not 'part of the world'. Every region is included; what is partial is the set of goods.

**Check yourself.** A market in GCAM is solved when…

a) its price equals cost
b) supply equals demand at the price found
c) emissions reach zero
d) the share weights equal one

*Answer: b. The solver looks for prices that drive every excess demand to (nearly) zero.*

### Recursive dynamics (no foresight)

GCAM solves one period at a time, in order. Decisions in 2030 use 2030 prices only; nobody in the model knows 2050 prices. What carries forward is the state: installed power plants (vintages), land carbon, cumulative resource depletion.

    state_t = f(state_t−1, prices_t, assumptions_t)

**Worked example.** A coal plant built in 2025 still runs in 2040 even if, by then, solar is far cheaper: it was a sensible choice with 2025 prices and its capital is sunk.

**Intuition.** A driver who sees only the road just ahead, not the whole map; the opposite is a perfect-foresight optimisation model such as MESSAGE or REMIND.

**Where it lives in GCAM.** Release versions are calibrated to history through 2021 (since v8.0) and run to 2100 in five-year steps; step length can be changed.

**Watch out.** Do not read GCAM pathways as 'optimal'. They are the outcome of many myopic, price-driven choices.

**Check yourself.** Why can GCAM show stranded assets?

a) It plans the whole century at once
b) Earlier vintages stay installed after cheaper options appear
c) It ignores capital costs
d) It has no technologies

*Answer: b. Recursive dynamics plus vintages means past investments persist even when later prices change.*

### Sector, subsector, technology (the nesting tree)

Every supply chain in GCAM is a tree. A sector (electricity) contains subsectors (coal, gas, solar…), and each subsector contains technologies (coal conventional pulverised, coal IGCC, coal with CCS). Shares are decided level by level, cheapest-tends-to-win, with a logit at each level.

    output_tech = demand_sector × share_subsector × share_tech | subsector
    cost_subsector = Σ share_tech × cost_tech (new installations only)

**Worked example.** Electricity demand 100 EJ; gas takes 40 % of the sector; within gas, combined cycle takes 75 %. Gas combined cycle produces 100 × 0.40 × 0.75 = 30 EJ.

**Intuition.** Like a family tree of choices: first 'which fuel?', then 'which machine for that fuel?'.

**Where it lives in GCAM.** XML path scenario / world / region / supplysector / subsector / technology (en_technologies.md). Costs pass up the tree; demands pass down.

**Watch out.** Subsector cost is the share-weighted average of new technologies, not of the whole installed stock.

### Calibration (matching the base year)

GCAM is tuned so that, in the historical years, it reproduces observed data exactly: energy flows, land areas, crop production, water use. It does this by solving for share weights (energy) or profit scalers (land) that make the model's choice equations return the observed shares.

    α_i ∝ s_i^observed / c_i^γ   (invert the relative-cost logit)

| Symbol | Meaning |
| --- | --- |
| α_i | share weight found by calibration |
| s_i | observed share |
| c_i | observed cost |
| γ | logit exponent |

**Worked example.** Costs 4, 5, 6 and observed shares 0.5, 0.3, 0.2 with γ = −3: α ∝ 0.5/4^−3, 0.3/5^−3, 0.2/6^−3 = 32, 37.5, 43.2. Relative to the first: 1, 1.17, 1.35. The dearer options get larger weights because people use them more than cost alone predicts.

**Intuition.** Share weights soak up everything the cost does not explain: habits, infrastructure, policy, data quirks.

**Where it lives in GCAM.** Calibrated values are read from the XML as calOutputValue or calibrated-value; future share weights usually converge toward neutral values over time.

**Watch out.** A large calibrated share weight is not a 'preference' you can interpret causally; it is a residual.

**Check yourself.** What does calibration in GCAM solve for?

a) Future prices
b) Share weights or profit scalers that reproduce base-year data
c) The discount rate
d) Population

*Answer: b. Calibration inverts the choice functions so the base year matches observations.*

### The solver: Broyden's method and bisection

Each period GCAM must find the price vector p that makes F(p) = 0 (all excess demands). It starts with bisection on hard markets to get close, then uses Broyden's method, a Newton-like method that updates an approximate Jacobian instead of recomputing it, with backtracking.

    B(p) · δp = −F(p)    then    p ← p + λ δp,   0 < λ ≤ 1
    converged when max_m |F_m(p)| < ftol

| Symbol | Meaning |
| --- | --- |
| F(p) | vector of (normalised) excess demands |
| B | secant approximation to the Jacobian ∂F/∂p |
| λ | backtracking step scale |
| ftol | solution tolerance |

**Worked example.** One market, F(p) = 100 − 15p. At p = 5, F = 25 and F′ = −15, so the Newton step is δp = −25/−15 = +1.67 and p = 6.67, where F = 0. With hundreds of linked markets the same step is done with matrices.

**Intuition.** Newton's method is 'slide down the tangent'; Broyden learns the tangents as it goes because measuring them all is expensive.

**Where it lives in GCAM.** solver.md and the solver configuration XML. Broyden must always be in the configuration: it is the only algorithm that can finish the job. A run that 'fails to solve' leaves some markets above tolerance.

**Watch out.** An unsolved period still writes output. Always check the log for unsolved markets before reading results.

**Check yourself.** Why does GCAM use Broyden rather than plain Newton?

a) Newton cannot handle prices
b) Computing an exact Jacobian for hundreds of markets is very expensive
c) Broyden needs no starting point
d) Bisection is always faster

*Answer: b. Broyden reuses information to approximate the Jacobian, saving many costly model evaluations.*

### Spatial and time resolution

GCAM works at different scales for different systems: 32 geopolitical regions for economy and energy, about 400 land subregions (each region split by water basin), 235 water basins, and one global climate. Time runs in five-year steps from the calibration years to 2100.

    land subregion (GLU) = geopolitical region ∩ water basin

**Worked example.** A basin such as the Nile crosses several GCAM regions; each region's piece of the basin becomes its own land subregion with its own crops, yields and carbon.

**Intuition.** Each system gets the scale at which its key differences show up: fuels trade between countries, crops depend on basins, CO_2 mixes globally.

**Where it lives in GCAM.** The v9.1 documentation lists 396 land subregions (earlier releases had 384). Regions and basins are listed in common_assumptions.md.

**Watch out.** Results are not country results unless you downscale; 'Africa_Eastern' is 13 countries.

## Choice: utility, logit and share weights

*Every sector and the land allocator.* GCAM never gives the whole market to the single cheapest option. These cards explain why, and the equations it uses instead.

### Random utility (where the logit comes from)

Each buyer values an option by a part the model sees (cost) plus a part it cannot see (taste, location, habit), which is treated as random. The option chosen is the one with the highest total. Adding up millions of buyers turns 'highest wins' into smooth market shares.

    U_i = V_i + ε_i,    V_i = β p_i  (β < 0 for a cost)
    s_i = Prob(U_i > U_j for all j ≠ i)

| Symbol | Meaning |
| --- | --- |
| U_i | total utility of option i |
| V_i | observed part (from cost or profit) |
| ε_i | unobserved, random part |
| s_i | market share |

**Worked example.** If ε follows an extreme-value (Gumbel/GEV) distribution, the probability works out exactly to the logit formula on the next card (McFadden 1973). If instead the random part scales with cost (Weibull), you get GCAM's 'relative-cost' logit (Clarke and Edmonds 1993).

**Intuition.** Two people facing the same prices choose differently; the random term is how the model admits it does not know everything about them.

**Where it lives in GCAM.** choice.md: 'the fitness of a choice alternative is a sum of two components', one from the choice indicator and one random. The indicator is cost (energy, transport) or profit rate (land).

**Watch out.** 'Utility' here is not happiness; it is just a score used to rank options.

**Check yourself.** In the random-utility view, why does a dearer option still get some share?

a) The model has a bug
b) Unobserved factors make it the best choice for some buyers
c) Prices are random
d) Share weights are zero

*Answer: b. The random part of utility differs across buyers, so some prefer the dearer option.*

### Absolute-cost logit (the standard logit)

Shares depend on cost differences. Adding the same amount to every option (for example a flat fee) does not change the shares.

    s_i = α_i exp(β p_i) / Σ_j α_j exp(β p_j)
    s_i / s_j = (α_i/α_j) · exp(β (p_i − p_j))

| Symbol | Meaning |
| --- | --- |
| β | logit coefficient (negative for costs) |
| α | share weight |
| p | cost (choice indicator) |

**Worked example.** Costs 4, 5, 6 with β = −0.6 and equal weights give shares 0.54, 0.30, 0.16. Add 2 to every cost: shares stay 0.54, 0.30, 0.16.

**Intuition.** Good when a cost shift (such as a carbon tax) should move the whole distribution without changing its spread.

**Where it lives in GCAM.** XML tag <absolute-cost-logit>. You still enter a <logit-exponent>; GCAM converts it to a coefficient using a base cost (calibration-period costs, or <base-cost>) so the two logit types agree near that cost.

**Watch out.** A large |β| means near winner-takes-all; a β near zero means shares barely respond to cost.

### Relative-cost logit (GCAM's 'modified logit')

Shares depend on cost ratios. This is the default in most GCAM energy sectors and the only form in the land model (with profit instead of cost).

    s_i = α_i p_i^γ / Σ_j α_j p_j^γ
    s_i / s_j = (α_i/α_j) · (p_i/p_j)^γ

| Symbol | Meaning |
| --- | --- |
| γ | logit exponent (negative for costs, positive for profits) |
| α | share weight |
| p | cost or profit |

**Worked example.** Costs 4, 5, 6 with γ = −3: 4^−3 = 0.0156, 5^−3 = 0.0080, 6^−3 = 0.0046, so shares are 0.55, 0.28, 0.16. Add 2 to every cost (6, 7, 8): shares become 0.49, 0.31, 0.21. The ratios shrink, so a flat carbon tax pulls shares together, and uncompetitive options take a long time to disappear.

**Intuition.** Being 1 dollar dearer matters a lot when everything costs 2 dollars and little when everything costs 100.

**Where it lives in GCAM.** XML <relative-cost-logit><logit-exponent>. Reference examples from choice.md: electricity sector −3 (moderate switching), coal subsector technologies −10 (aggressive). Costs below 0.001 are floored to 0.001 in energy.

**Watch out.** Exponent values are not comparable to absolute-logit coefficients without a base cost.

**Check yourself.** Under the relative-cost logit, what does a carbon tax added equally to all options do?

a) Leaves shares unchanged
b) Moves shares closer together
c) Gives everything to the cheapest
d) Makes shares negative

*Answer: b. Adding the same amount shrinks cost ratios toward 1, so shares converge.*

### Share weight

A number in front of each option in the logit. Calibration sets it so the base year matches data; scenario builders change it to represent things cost does not capture: slow uptake of a new technology, consumer acceptance, policy mandates.

    share weight = 0 → option unavailable    share weight > 0 → available

**Worked example.** A new hydrogen truck enters in 2030 with share weight 0.1, rising to 1.0 by 2050: even at equal cost it starts with a small share and grows.

**Intuition.** A dial for 'how welcome is this option, apart from its price?'.

**Where it lives in GCAM.** <share-weight> on subsectors and technologies; interpolation rules carry them from calibration values to future targets. New technologies are phased in by starting low.

**Watch out.** Changing share weights changes results directly; report them as assumptions, not outputs.

### Nested logit

Logits stacked in a tree: first choose among groups, then within the chosen group. Options inside a group are closer substitutes (higher exponent) than options in different groups.

    s_tech = s_subsector × s_tech | subsector

**Worked example.** Passenger transport: mode (road, rail, air) → sub-mode (car, bus) → size class → drivetrain (petrol, battery electric, hydrogen). Battery and petrol cars compete hard with each other, much less with trains.

**Intuition.** It stops a new car type from stealing riders equally from trains and other cars.

**Where it lives in GCAM.** Energy: separate logit exponents at sector and subsector level. Land: nests from 'all land' → agro-forestry vs other → crops / pasture / forest → crop types → irrigated/rainfed → high/low management.

**Watch out.** The exponent at each level matters: a low top-level exponent means little switching between groups even if inner options change cost.

### Generalised cost and the value of time

For passenger modes, travel time is turned into money and added to the money cost. Time is worth more as incomes rise, so richer people move to faster modes.

    P_mode = Σ_j s_j P_j + W · V / S
    W = GDP per capita / working hours per year

| Symbol | Meaning |
| --- | --- |
| P_j | cost of technology j in the mode (per passenger-km) |
| W | wage rate |
| V | time value multiplier |
| S | average door-to-door speed (km/h) |

**Worked example.** GDP per capita $40,000 and 2,000 working hours: W = $20/h. With V = 0.5, a bus at 25 km/h adds 20 × 0.5 / 25 = $0.40 per km and a car at 50 km/h adds $0.20. If the money costs are bus $0.10 and car $0.30, both generalised costs are $0.50.

**Intuition.** An hour on a slow bus costs you an hour you could have spent earning or resting.

**Where it lives in GCAM.** tran_subsector.cpp, getGeneralizedPrice and getTimeValue. Used only between passenger modes, never between technologies or in freight. Uses the relative-cost logit, because the time term shifts with income.

**Watch out.** Double-doubling income does not double mode shares toward planes; the logit and other costs damp it.

## Economy and people

*Socioeconomic module, GCAM-Macro.* Population and income drive almost every demand in GCAM. These are the ideas that set the size of the world economy.

### GDP from population and labour productivity

In the standard set-up, GDP is an input: population times GDP per capita, usually taken from a Shared Socioeconomic Pathway (SSP). Growth in GDP per capita is driven by labour productivity growth.

    GDP_r,t = population_r,t × GDP per capita_r,t

**Worked example.** 50 million people with $20,000 each gives $1 trillion. If productivity grows 2 % a year, GDP per capita is 1.02^5 = 1.104 times higher one five-year step later.

**Intuition.** People and their income are the engine; energy, food, land and water demands are the wheels.

**Where it lives in GCAM.** economy.md. 32 regions; SSP1–SSP5 population and GDP are processed in gcamdata. Money units are mostly 1975 US$ (energy) or 1990 US$ (macro outputs).

**Watch out.** In fixed-GDP mode a carbon tax does not change GDP; you need GCAM-Macro (open GDP) for that feedback.

### Income and price elasticity

An elasticity is a percentage response: how many percent demand changes when income (or price) changes by 1 %. GCAM uses them for transport, industry, non-food crops, water and more.

    D_t = D_t−1 · (Y_t/Y_t−1)^α · (P_t/P_t−1)^β

| Symbol | Meaning |
| --- | --- |
| α | income elasticity (positive) |
| β | price elasticity (negative) |
| Y | income per person |
| P | price |

**Worked example.** Income elasticity 0.8: income up 10 % → demand up about 1.1^0.8 − 1 = 7.9 %. Price elasticity −0.4: price up 5 % → demand down about 1.9 %.

**Intuition.** A rubber band: elastic demand stretches a lot when pulled, inelastic demand barely moves.

**Where it lives in GCAM.** minicam_price_elasticity_function.cpp (calcDemand). Elasticities may change over time and by SSP.

**Watch out.** The ratio form means elasticities act on growth from the previous period, so errors compound over the century.

### GCAM-Macro (KLEM, KLEAM) and open GDP

Since v7, an optional macroeconomic module makes GDP respond to what happens in energy (and, from v9.1, agriculture). Capital (K), labour (L), energy (E), agriculture (A) and materials (M, the rest of the economy) are linked by national accounts and a savings–investment balance.

    GDP = C + G + INV + NX
    materials output = F(K_M, L_M, E_M, A_M)  (nested CES)
    INV_Ag + INV_En + INV_Ma = S + NX_K

| Symbol | Meaning |
| --- | --- |
| C, G, INV, NX | consumption, government, investment, net exports |
| S | savings |
| NX_K | capital net exports |
| CES | constant elasticity of substitution production function |

**Worked example.** If a policy makes energy services dearer, the materials sector gets less energy per dollar, its output falls a little, and so does GDP; dearer capital also raises the cost of capital-heavy power plants.

**Intuition.** It closes a loop the standard model leaves open: energy affects the economy, not only the reverse.

**Where it lives in GCAM.** economy.md, national_account.cpp. Fixed-GDP mode follows the SSP; open-GDP mode calibrates total factor productivity so reference runs reproduce the SSP, then lets policy runs differ.

**Watch out.** A reference run in open-GDP mode should match the fixed-GDP path; differences appear only in perturbation runs.

### CES production function

A recipe that says how inputs combine into output and how easily one input can replace another. The elasticity of substitution σ measures that ease.

    Y = A [ δ K^ρ + (1 − δ) L^ρ ]^1/ρ,    σ = 1 / (1 − ρ)

| Symbol | Meaning |
| --- | --- |
| A | total factor productivity |
| δ | share parameter |
| ρ | substitution parameter |
| σ | elasticity of substitution |

**Worked example.** σ = 0 means fixed recipes (no substitution); σ = 1 is the Cobb-Douglas case; large σ means inputs are near-perfect substitutes.

**Intuition.** Can a factory use more machines and fewer workers? σ says how much more.

**Where it lives in GCAM.** Used in the Materials sector of GCAM-Macro (CMP-332, CMP-411). Not used in the energy technology choice, which is logit-based.

**Watch out.** Do not confuse the CES substitution elasticity with the logit exponent; they play similar roles in different parts of the model.

## Energy supply and technologies

*Resources, electricity, refining, hydrogen.* How GCAM prices a technology, how resources get scarcer, and how old capital retires.

### Total technology cost

A technology's cost per unit of output is its own non-fuel cost plus what it pays for inputs, plus the price of its emissions, minus the value of anything useful it co-produces.

    C = t + Σ_j i_j + Σ_k g_k − Σ_l v_l
    i_j = price_j × coefficient_j    (coefficient = 1 / efficiency)

| Symbol | Meaning |
| --- | --- |
| t | non-energy cost (capital, O&M) |
| i_j | cost of input j |
| g_k | GHG value (emissions × carbon price) |
| v_l | value of secondary output l |

**Worked example.** Gas power: non-energy cost $3/GJ, gas $6/GJ at 55 % efficiency → 6/0.55 = $10.9/GJ, carbon price adds $2.5/GJ. Total $16.4/GJ of electricity.

**Intuition.** An itemised bill: the machine, the fuel, the pollution charge, minus any by-product you can sell.

**Where it lives in GCAM.** technology.cpp: calcCost, getTotalInputCost, calcSecondaryValue. minicam-non-energy-input/input-cost is in 1975$ per GJ for EJ-output sectors.

**Watch out.** Efficiency and coefficient are inverses; mixing them up doubles or halves fuel costs.

### Levelised cost and the capital recovery factor

To compare a plant that is cheap to build but costly to run with one that is the opposite, capital is spread over its life as an annual payment, then divided by annual output.

    CRF = r (1 + r)^n / ((1 + r)^n − 1)
    non-fuel cost = (capital × CRF + fixed O&M) / (8760 × capacity factor) + variable O&M

| Symbol | Meaning |
| --- | --- |
| r | interest rate |
| n | payback years |
| capacity factor | actual output ÷ output at full power all year |

**Worked example.** Capital $1000/kW, r = 10 %, n = 30: CRF = 0.106, so $106/kW/yr; plus fixed O&M $20 → $126/kW/yr. At capacity factor 0.35, one kW makes 3,066 kWh a year: $41/MWh, or $11.4/GJ.

**Intuition.** Like turning a house price into a monthly mortgage, then dividing by how many nights you actually sleep there.

**Where it lives in GCAM.** input-capital (capital-overnight, interest-rate, payback-years, capacity-factor), input-OM-fixed, input-OM-var. With GCAM-Macro the interest rate is scaled by the regional capital price.

**Watch out.** A low capacity factor (for example a peaking plant) makes the same capital far dearer per MWh.

### Vintages and the S-curve shutdown

Capital built in a period is a 'vintage' that keeps producing for years. Its output fades out along an S-shaped curve around a half-life, rather than all at once.

    output fraction = 1 / (1 + exp(steepness × (t − half-life)))

| Symbol | Meaning |
| --- | --- |
| t | years since installation |
| half-life | age at which half the cohort is retired |
| steepness | how sharp the retirement is |

**Worked example.** Half-life 30 years, steepness 0.1: after 20 years 73 % of the vintage still runs, after 30 years 50 %, after 40 years 27 %.

**Intuition.** Not every car from 2010 is scrapped on the same day; retirements spread out.

**Where it lives in GCAM.** s-curve-shutdown-decider (steepness, half-life), lifetime. Exogenous-shutdown-decider can force early retirement, as in a coal phase-out.

**Watch out.** Vintaging is why near-term emissions respond slowly even to large carbon prices.

### Profit shutdown

Existing plants also cut output when they barely make money: when variable cost (fuel plus emissions) approaches the price they sell at.

    marginal profit = (marginal revenue − variable cost) / |variable cost|
    output fraction = 1 − max × (mid + 1)^k / ((mid + 1)^k + (marginal profit + 1)^k)

| Symbol | Meaning |
| --- | --- |
| max | maximum shutdown fraction |
| mid | median shutdown point |
| k | steepness |

**Worked example.** Max 1, mid −0.1, k = 6: at marginal profit +0.2 the plant runs at 85 %; at marginal profit −0.1 (the midpoint) at 50 %.

**Intuition.** An old coal plant facing a carbon price idles before it is scrapped.

**Where it lives in GCAM.** profit-shutdown-decider (median-shutdown-point, steepness). Can be combined with the exogenous shutdown decider.

**Watch out.** This is how a carbon price strands existing assets in GCAM; it is not a separate 'stranding' module.

### Depletable resources: graded supply curves

Fossil fuels and uranium are stocks. Each region has grades: amounts available at rising extraction costs. As price rises, more grades become worth producing; what is produced is gone.

    price ↑ → move resource into reserve → produce reserve over a well/mine lifetime

**Worked example.** Grades: 100 EJ at $2/GJ, 200 EJ at $4, 400 EJ at $8. At a price of $5, grades 1 and 2 (300 EJ) are economic; grade 3 waits for higher prices or technical change.

**Intuition.** Pick the low-hanging fruit first; the ladder gets taller as you go.

**Where it lives in GCAM.** supply_energy.md 'Resource / Reserve' model. Technical change can lower extraction costs over time. Oil, coal and gas trade in global markets.

**Watch out.** Cumulative stock is tracked, so early overuse raises later prices; renewables, by contrast, are annual flows.

### Renewable supply curves (wind, rooftop PV)

Wind and distributed solar are annual flows with region-specific limits. The best sites are used first, so the cost rises with deployment along a smooth curve.

    Q = maxSubResource × P^b / (MidPrice^b + P^b)

| Symbol | Meaning |
| --- | --- |
| Q | annual electricity from the resource |
| P | resource price |
| MidPrice | price at which half the maximum is produced |
| b | curve exponent |

**Worked example.** Maximum 50 EJ, mid-price $3/GJ, exponent 4: at $1.5 → 2.9 EJ; at $3 → 25 EJ; at $6 → 47 EJ.

**Intuition.** The windiest hilltops and sunniest roofs go first.

**Where it lives in GCAM.** smooth_renewable_subresource.cpp (annualsupply); data from Eurek et al. (2017) for wind. Central solar is treated as unlimited and cheap; hydropower is a fixed output.

**Watch out.** The resource price is only the part of cost that rises with deployment; technology and backup costs are added in the electricity sector.

### Intermittency and backup capacity

Wind and solar do not produce on demand. In GCAM, as their share of grid capacity grows, so does the backup capacity they need, and its cost is added to theirs.

    cost_wind = resource + technology + backup(share of intermittent capacity)

**Worked example.** At a 5 % share almost no backup is charged; near the capacity-limit midpoint the backup requirement climbs steeply, which slows further growth.

**Intuition.** The more you rely on the weather, the more you pay for a plan B.

**Where it lives in GCAM.** Intermittent-technology parameters: backup-capacity-factor, backup-capital-cost, capacity-limit-backup-calculator/capacity-limit. Direct wind/solar electrolysis avoids backup costs.

**Watch out.** This is a simple, aggregate integration cost, not an hourly dispatch model.

### Carbon capture and secondary outputs

A capture technology removes a fraction of its CO_2 and sends it to a storage market. Technologies that make two products (combined heat and power, biofuels with feed by-products) earn credit for the second.

    emitted CO_2 = fuel carbon × (1 − remove-fraction)
    credit = output-ratio × price_secondary × pMultiplier

**Worked example.** A coal plant emitting 0.9 tCO_2/MWh with remove-fraction 0.9 emits 0.09 t. At $50/tCO_2, its carbon cost falls from $45 to $4.50 per MWh (plus capture and storage costs).

**Intuition.** Pay to clean up, or pay for what you dump; sell what you co-produce.

**Where it lives in GCAM.** standard-capture-component (remove-fraction, storage-market), secondary-output (output-ratio, pMultiplier).

**Watch out.** BECCS gives negative emissions because the captured carbon came from the air via plants; fossil CCS only reduces emissions.

## Energy demand: transport, buildings, industry

*End-use sectors.* How GCAM turns people and income into demand for travel, floorspace, heat and industrial goods.

### Transport service demand

Passenger-km and tonne-km grow with population and income and fall with the average price of travel.

    D_r,t = D_r,t−1 · (Y_t/Y_t−1)^α · (P_t/P_t−1)^β · (N_t/N_t−1)

| Symbol | Meaning |
| --- | --- |
| Y | GDP per capita |
| P | service price averaged over all modes |
| N | population |
| α, β | income and price elasticities |

**Worked example.** 1,000 billion pkm; income +10 % (α = 0.8), price +5 % (β = −0.4), population +2 %: 1000 × 1.079 × 0.981 × 1.02 = 1,080 billion pkm.

**Intuition.** More people, richer people and cheaper trips all mean more travel.

**Where it lives in GCAM.** demand_energy.md; four final demands: passenger air (long distance), other passenger, international shipping, other freight.

**Watch out.** The price P includes the time-value term, so faster modes and rising wages feed back on total travel.

### Transport technology cost and load factor

A vehicle's cost per passenger-km (or tonne-km) is its fuel cost plus its non-fuel cost per vehicle-km, divided by how many people or tonnes it carries.

    P_tech = (P_fuel × I + N) / L

| Symbol | Meaning |
| --- | --- |
| P_fuel | fuel price |
| I | fuel intensity (energy per vehicle-km) |
| N | levelised non-fuel cost per vehicle-km |
| L | load factor (persons or tonnes per vehicle) |

**Worked example.** Fuel $20/GJ, intensity 0.0025 GJ/vkm → $0.05; non-fuel $0.25/vkm; load factor 1.5 → (0.05 + 0.25) / 1.5 = $0.20 per passenger-km.

**Intuition.** Sharing a car splits the bill.

**Where it lives in GCAM.** tran_technology.cpp (calcCost); loadFactor tag. Non-fuel costs come from vehicle capital, O&M, financing and annual km for cars, and from reported total costs for buses, rail and freight.

**Watch out.** Raising the load factor lowers cost per pkm and energy per pkm: a powerful, often forgotten lever.

### Floorspace demand (Gompertz curve)

Residential floorspace per person rises with income along an S-shaped Gompertz curve to a satiation level, which is lower where population density is high.

    f = (UnadjSat − a · ln(PD)) · exp(−b · exp(−c · ln(GDPpc))) + k

| Symbol | Meaning |
| --- | --- |
| UnadjSat | maximum floorspace per person |
| PD | population density on habitable land |
| a, b, c | estimated parameters |
| k | regional bias adder (calibration) |

**Worked example.** Illustrative: UnadjSat 100 m², a = 5, PD = 100 → ceiling 77 m². With b = 20, c = 1 (GDP in thousand $): at 10 → 10 m², at 40 → 47 m², at 100 → 63 m² per person.

**Intuition.** Richer households buy bigger homes, but nobody wants an endless mansion, and cities are crowded.

**Where it lives in GCAM.** demand_energy.md; parameters estimated in zenergy_L144.building_det_flsp.R; residential sector split into ten income deciles. Commercial floorspace uses the satiation function.

**Watch out.** The bias adder k is held constant forever: base-year quirks persist to 2100.

### Satiation demand function (building services)

Demand for a building service per m² rises with affordability (income ÷ service price) and levels off at a satiation level. Halfway there is reached when affordability equals μ.

    d = k · [1 − exp(−(ln 2 / μ) · I / P)]

| Symbol | Meaning |
| --- | --- |
| k | satiation level (calibrated) |
| μ | satiation impedance |
| I | income per capita |
| P | service price |

**Worked example.** k = 100, μ = 20: affordability 20 → 50; 40 → 75; 60 → 87.5. Each extra μ of affordability closes half the remaining gap.

**Intuition.** The first air conditioner changes your life; the fifth hardly matters.

**Where it lives in GCAM.** demand_energy.md. Heating and cooling multiply this by thermal load: (HDD or CDD) × shell conductance × floor-to-surface ratio − internal gains × scaler.

**Watch out.** Because heating uses degree-days, a warmer climate cuts heating demand and raises cooling demand in the same run, if you supply climate-adjusted degree-days.

### Traditional fuels decline with income

Demand for services from coal and traditional biomass in homes falls as affordability rises.

    d = X / (I/P + Y) + k

**Worked example.** X = 10, Y = 2: affordability 3 → 2.0; affordability 18 → 0.5 (bias adder k = 0).

**Intuition.** As households get richer they switch from wood and coal stoves to gas and electricity.

**Where it lives in GCAM.** demand_energy.md, traditional services; X and Y calibrated by fuel and service.

**Watch out.** Because affordability uses price, a carbon price on coal speeds the phase-out.

### Industry demand

Nine detailed industrial sectors (iron and steel, chemicals, aluminium, cement, fertiliser, other industry, construction, mining, agricultural energy) grow with GDP, income and price elasticities; each sector has competing production routes.

    output_t = output_t−1 · (GDP ratio)^income elasticity · (price ratio)^price elasticity

**Worked example.** Steel: blast furnace (BOF), scrap electric arc (EAF) and direct reduced iron (EAF-DRI) routes compete by logit; hydrogen DRI gains share as carbon prices rise.

**Intuition.** A growing economy needs more cement and steel until it is 'built', then demand flattens.

**Where it lives in GCAM.** demand_energy.md; physical outputs in Mt where data allow; steel income elasticities follow a non-linear inverse with time function (Van Ruijven et al. 2016).

**Watch out.** Industrial goods are not traded between regions in GCAM's current representation.

## Land, agriculture and land carbon

*AgLU module, land allocator.* How GCAM shares out land among crops, pasture, forests and bioenergy, and how it counts carbon when land changes.

### Profit rate of land

Land goes to the use that earns most per hectare. For a crop that is (price − costs) × yield.

    profit rate = 10^9 × (price + subsidy − varCost − inputCosts + secondaryValue) × yield

| Symbol | Meaning |
| --- | --- |
| varCost | non-land variable cost |
| inputCosts | fertiliser, water and other inputs |
| 10^9 | converts to 1975$ per billion m² (per 1000 km²) |

**Worked example.** Margin $150 per tonne × yield 5 t/ha = $750 per hectare per year.

**Intuition.** A farmer compares what each field could earn.

**Where it lives in GCAM.** ag_production_technology.cpp (calcProfitRate). Unmanaged land gets a profit (land value) from inputs. Calibration may add an implied subsidy so profits stay above a threshold.

**Watch out.** Raising variable costs can push profit below zero, and land with zero profit gets zero share.

### Land sharing logit and profit scalers

Within each node of the land tree, the share of each use follows a logit on profit rate (bigger is better, exponent ρ > 0). Calibrated profit scalers λ make the base year match observed land.

    s_i = (λ_i π_i)^ρ / Σ_j (λ_j π_j)^ρ
    area_i = area_parent × s_i

| Symbol | Meaning |
| --- | --- |
| π | profit rate |
| λ | profit scaler (calibration) |
| ρ | logit exponent of the node |

**Worked example.** Profits 300, 200, 150 with ρ = 3 and λ = 1: shares 0.70, 0.21, 0.09. If the crop profit rises 20 % to 360: 0.80, 0.14, 0.06.

**Intuition.** Land is shared, not handed to one use, because every hectare differs in soil, slope and distance; the logit stands for that spread.

**Where it lives in GCAM.** land.md, calcLandShares in land_leaf.cpp / land_node.cpp. Within a node exponents are higher (easier switching); between nodes lower. Diminishing returns arise naturally, so no hard land constraints are needed.

**Watch out.** This is the relative-cost logit with profit as indicator; a use with zero or negative profit gets zero share.

### Node profit (passing value up the tree)

A node's profit, which it uses to compete with its siblings higher up, is a power mean of the profits inside it. A node with one great option and several poor ones is still valuable.

    π_node = [ Σ_j λ_j^ρ π_j^ρ ]^1/ρ

**Worked example.** Profits 300, 200, 150 with ρ = 3: (300³ + 200³ + 150³)^1/3 = 337, higher than any single member.

**Intuition.** The more good options a type of land offers, the more it is worth as a whole.

**Where it lives in GCAM.** calculateNodeProfitRates in land_node.cpp.

**Watch out.** Adding a new option to a node (such as bioenergy) raises the node's profit and so pulls land from other nodes too.

### Yield and agricultural productivity growth

Historical yield is production divided by land. Future yields grow at an exogenous rate (APG) for each crop, region and management type.

    yield_t = yield_t−1 × (1 + APG)^Δt    supply = yield × land

**Worked example.** APG 1 % a year over a five-year step: yield × 1.051.

**Intuition.** Better seeds and practices keep raising output per hectare; how fast is an assumption.

**Where it lives in GCAM.** supply_land.md, initCalc in ag_production_technology.cpp. Climate impacts on yields enter as multipliers (for example from crop-model emulators).

**Watch out.** Yield growth is one of the most powerful land assumptions: slower growth means more cropland and more land-use emissions.

### Intensification: irrigated/rainfed, high/low management

Each crop in each land subregion is split into four technologies: irrigated or rainfed, each with high or low fertiliser. Their shares follow the same profit logit, so rising crop prices can raise yields by shifting to intensive options.

    crop leaf → {irrigated, rainfed} × {high, low management}

**Worked example.** Irrigated-high yields 8 t/ha but pays for water and fertiliser; rainfed-low yields 3 t/ha cheaply. When prices rise, the high-yield option's profit grows faster and its share rises.

**Intuition.** Farmers can grow more on the same field if it pays.

**Where it lives in GCAM.** land.md 'Intensification'. Water and fertiliser are inputs priced by their own markets.

**Watch out.** Water scarcity raises water prices and pushes land back toward rainfed management.

### Ghost share (new land uses such as bioenergy crops)

Purpose-grown bioenergy has no land in the base year, so calibration cannot find its scaler. A 'ghost' unnormalised share sets how competitive it would be when it appears.

    λ_new chosen so the new leaf would take the ghost share at base-year profits

**Worked example.** A ghost share of 0.25 says: at base-year conditions, biomass grass would be a quarter as attractive as the existing crops in that node.

**Intuition.** A placeholder seat at the table for someone who has not arrived yet.

**Where it lives in GCAM.** ghost-unnormalized-share in details_land.md, for BiomassGrass and BiomassTree.

**Watch out.** If updated data change food-crop profits, the same ghost share implies different bioenergy competitiveness.

### Comparative advantage

Regions produce more of what they are relatively best at, not only what they are absolutely best at. A rich, high-yield region may still import bioenergy because its land is even more valuable for other crops.

    specialise where (your profit for A ÷ your profit for B) beats the other region's ratio

**Worked example.** Region A out-yields B in both corn and wheat, but its advantage in corn is far larger; A grows more corn, B more wheat, and both trade.

**Intuition.** A lawyer who types faster than her assistant still hires the assistant.

**Where it lives in GCAM.** details_land.md, 'Regional Production and Comparative Advantage' (Ricardo 1817).

**Watch out.** 'Highest yield' does not predict where GCAM puts a crop; relative profit across uses does.

### Land-use change emissions

When land changes use, GCAM compares carbon stocks before and after: area × carbon density for vegetation and for soil.

    E_t = ΔC_t = A_t D_t − A_t−1 D_t−1  (for vegetation and for soil)

**Worked example.** Clearing 100,000 ha of forest (150 tC/ha in vegetation) for cropland (5 tC/ha) releases 145 × 100,000 = 14.5 MtC of vegetation carbon at once.

**Intuition.** Carbon bookkeeping: what was stored on the land is either kept or emitted.

**Where it lives in GCAM.** land.md, asimple_carbon_calc.cpp. Carbon densities come from moirai (SoilGrids soil 0–30 cm, Spawn et al. vegetation), using the 'q3' state by default.

**Watch out.** Vegetation losses are released at once, but gains (regrowth) and soil changes are spread over decades; see the next two cards.

### Forest regrowth (sigmoid uptake)

When land becomes forest, vegetation carbon is taken up gradually along an S-curve that depends on the forest's mature age M.

    cumulative fraction taken up after y years = [1 − exp(−3 y / M)]^2

**Worked example.** Mature age 50 years: 20 % of the eventual carbon after 10 years, 60 % after 25 years, 90 % after 50 years.

**Intuition.** A planted forest stores little at first, then a lot, then levels off as it matures.

**Where it lives in GCAM.** precalc_sigmoid_helper in land_carbon_densities.cpp; mature age by region, GLU and land type.

**Watch out.** Afforestation therefore removes carbon slowly; its full value appears long after planting.

### Soil carbon: exponential response

Soil carbon changes are released or taken up exponentially. The soil time scale s (by region; longer in cold regions) is the time for the change to be essentially complete: its half-life is s/10.

    κ = ln 2 / (s / 10),    fraction released after y years = 1 − exp(−κ y)

**Worked example.** s = 50 years → half-life 5 years: 50 % after 5 years, 75 % after 10, 99.9 % after 50.

**Intuition.** Soils respond slowly and smoothly, like a cooling cup of tea.

**Where it lives in GCAM.** calcBelowGroundCarbonEmission in asimple_carbon_calc.cpp; soil time scale from inputs_land.

**Watch out.** Because of these lags, today's land-use emissions partly reflect conversions made decades ago.

### Land policies: protection and valuing land carbon

Land can be removed from competition (protected), and a carbon price can be extended to land so that holding carbon earns a subsidy. Bioenergy can be bounded and gets an externality cost at high levels.

    profit_land += carbon price × land-carbon multiplier × carbon density (above a threshold)

**Worked example.** With a land-carbon multiplier of 1, a forest holding 150 tC/ha gains value as the carbon price rises, so less forest is cleared and more is planted.

**Intuition.** Pay landowners to keep carbon in the ground.

**Where it lives in GCAM.** land.md 'Policy options'. Default protection uses suitability (Zabel et al. 2014) and IUCN status, seven categories; global_uct.xml values land carbon; since v7.1 only carbon above a threshold (cropland density) is credited.

**Watch out.** Valuing land carbon with a high carbon price can cause large, rapid afforestation; check land results whenever you run a carbon policy.

## Food demand (Ambrosia)

*Food demand model, estimated with the ambrosia R package.* GCAM splits food into staples and non-staples and lets each respond to income and prices in a consistent way.

### Staple and non-staple food demand

Per-capita demand for staples (cereals, roots) and non-staples (meat, dairy, fruit, oils…) depends on income relative to the price of everything else, and on food prices. Staple demand rises with income, peaks and then falls; non-staple demand keeps rising but more slowly.

    q = A · x^h(x) · w_self^e_self(x) · w_cross^e_cross(x)
    e_self = g_self − α · f(x)    e_cross = g_cross − α_cross · f(x)

| Symbol | Meaning |
| --- | --- |
| x | income ÷ price of materials (non-food) |
| h(x) | income elasticity, which changes with income |
| w | food price ÷ price of materials (scaled) |
| α | budget share of the good |
| g | price elasticity parameters |

**Worked example.** Ambrosia's published values include a staple own-price elasticity ξ_ss = −0.19; the staple income elasticity is built so demand peaks at an income set by k_s.

**Intuition.** Poor households first eat more bread; richer households swap bread for meat and vegetables.

**Where it lives in GCAM.** demand_land.md, food_demand_input.cpp and food_demand_function.cpp; framework of Edmonds et al. (2017); parameters estimated by MCMC in ambrosia (11 parameters).

**Watch out.** Because elasticities depend on budget shares, price effects are larger for poor regions where food takes a big share of spending.

**Check yourself.** What happens to staple demand per person as income keeps rising?

a) It rises forever
b) It rises, peaks and then declines
c) It is constant
d) It falls from the start

*Answer: b. The staple income elasticity falls with income and turns negative past a peak.*

### Non-food, non-feed demand

Other uses of crops and forest products follow the simple elasticity form with GDP per capita and price.

    D_t = D_t−1 · (pcGDP_t/pcGDP_t−1)^αi · (P_t/P_t−1)^αp

**Worked example.** Same arithmetic as any elasticity: income +10 % with elasticity 0.5 raises demand about 4.9 %.

**Intuition.** Wood, fibre and industrial uses grow with the economy.

**Where it lives in GCAM.** minicam_price_elasticity_function.cpp. Feed demand comes from the livestock sector's technologies (feed sources compete by logit).

**Watch out.** SSP1 assumptions change food preferences (less meat), which shifts land use a lot.

## Trade

*Markets for fuels, crops and livestock.* Three ways goods move between GCAM's regions.

### Heckscher-Ohlin: one global market

The good is identical wherever it comes from. One world price; each region decides how much to supply and demand at that price; net trade is what is left over.

    Σ_regions supply(p_world) = Σ_regions demand(p_world)

**Worked example.** Coal, oil, gas, bioenergy and fodder herbs trade this way: a supply shock in one region spreads to every region through the single price.

**Intuition.** A barrel of oil is a barrel of oil.

**Where it lives in GCAM.** details_trade.md. Gross trade flows are not tracked, only net positions.

**Watch out.** You cannot ask 'who exports to whom' in a single global market.

### Armington trade (logit between domestic and imports)

Domestic and imported goods are imperfect substitutes. Each region's consumers split between domestic and imports by a logit; imports come from a global pool that is itself shared among exporters by a logit.

    s_import = α_m P_m^γ / (α_d P_d^γ + α_m P_m^γ)

**Worked example.** Domestic price 100, import price 110, γ = −4, equal weights: (110/100)^−4 = 0.68, so imports take 0.68 / 1.68 = 41 %.

**Intuition.** People often prefer local rice even when imported rice is a bit cheaper.

**Where it lives in GCAM.** details_trade.md (Zhao et al. 2020, 2022). Used for most crops, livestock and forest products; regional and international exponents tied by the 'rule of two'. Regional prices differ and gross flows are tracked.

**Watch out.** Electricity and refined liquids are not traded between regions at all.

## Water

*Water supply and demand in 235 basins.* Where water comes from in GCAM, how much is accessible, and what sets demand.

### Accessible renewable water

Not all runoff can be used. GCAM takes Xanthos runoff for each basin and subtracts environmental flows, limited by how much baseflow and reservoir storage can deliver.

    QA = max(0, min(QT − EFR, QB − EFR + RS))

| Symbol | Meaning |
| --- | --- |
| QA | accessible renewable water (km³/yr) |
| QT | total streamflow |
| QB | baseflow |
| EFR | environmental flow requirement |
| RS | reservoir storage capacity |

**Worked example.** QT = 100, QB = 30, EFR = 20, RS = 25: min(80, 35) = 35 km³/yr. Without reservoirs only 10 km³ would be accessible.

**Intuition.** Floods rush past unused; reservoirs and steady baseflow make water usable.

**Where it lives in GCAM.** supply_water.md (Kim et al. 2016); accessible_water in xanthos/accessible/accessible.py. Water up to QA is cheap; beyond it, renewable water is available only at much higher cost.

**Watch out.** Reservoir storage is held constant over time in default runs.

### Water supply curve: renewable, groundwater, desalination

Each basin has three sources stacked by cost: cheap accessible renewable water, graded non-renewable groundwater (deeper means dearer, including pumping electricity), and desalination (expensive, mainly for cities and industry).

    water price = cost of the marginal source needed to meet basin demand

**Worked example.** A basin using 80 km³ with 35 km³ accessible renewable water draws the rest from groundwater grades; if those run short, its water price rises toward the desalination cost.

**Intuition.** Use the tap first, then dig wells, then build a desalination plant.

**Where it lives in GCAM.** supply_water.md; groundwater curves from Superwell (Niazi et al. 2024, 2025), 20 graded points per region-basin. Desalination uses electricity.

**Watch out.** Water constraints only bite if the scenario turns on water markets; otherwise water is tracked but not priced.

### Withdrawal versus consumption

Withdrawal is water taken from a source; consumption is the part that does not return (evaporated or built into products). A power plant with once-through cooling withdraws a lot but consumes little.

    consumption = withdrawal × consumptive fraction

**Worked example.** Once-through cooling might withdraw 100 m³/MWh and consume 1; a recirculating tower withdraws 3 and consumes 2.

**Intuition.** Borrowing water versus using it up.

**Where it lives in GCAM.** Six demand sectors: irrigation, livestock, municipal, electricity, manufacturing, primary energy. Cooling-system shares follow share weights unless water prices bite (demand_water.md).

**Watch out.** Always say which one you report; they can differ by a factor of 10 or more.

### Municipal water demand

Water use per person grows with income, falls with price, and drops by an assumed rate of technical improvement.

    pcW_t = pcW_t−1 · (pcGDP ratio)^0.37 · (P ratio)^−0.33 · (1 − Tech_t)

**Worked example.** 100 m³ per person; income +20 %, water price +50 %, technical improvement 5 %: 100 × 1.070 × 0.875 × 0.95 = 88.9 m³.

**Intuition.** Richer cities use more water, but higher bills and better fixtures pull the other way.

**Where it lives in GCAM.** demand_water.md, minicam_price_elasticity_function.cpp.

**Watch out.** Elasticities 0.37 and −0.33 are fixed values, not region-specific estimates.

## Emissions and climate policy

*Emissions drivers, MAC curves, policy markets.* How GCAM counts each gas and how every climate policy becomes a price.

### CO2 from fuels

CO_2 emissions follow the carbon in the fuels burned, minus anything captured or locked into products.

    CO_2 = Σ fuel input × carbon content × (1 − captured − non-energy-use fraction)

**Worked example.** Burning 1 EJ of coal (about 25 MtC per EJ, roughly 92 MtCO_2) with no capture emits about 92 MtCO_2.

**Intuition.** What goes in as carbon comes out as CO_2 unless you catch it.

**Where it lives in GCAM.** Carbon contents by fuel; standard-capture-component and non-energy-use-capture-component (feedstocks).

**Watch out.** Electricity and hydrogen have no direct CO_2 at the point of use; emissions sit where they are made.

### Non-CO2 gases and MAC curves

Methane, nitrous oxide and F-gases scale with an activity (rice area, cattle, gas production, industry), multiplied by an emission factor and reduced by a marginal abatement cost (MAC) curve when there is an emissions price.

    E_t = A_t × F_t0 × (1 − MAC(price_t))
    R_t2,p = R_t1,p × (1 + TC)^t2 − t1

| Symbol | Meaning |
| --- | --- |
| A | driver activity |
| F | base emission factor |
| MAC(price) | fraction abated at that price |
| TC | technical change in abatement potential |

**Worked example.** Activity 100, factor 2, MAC 30 % at the current price: 100 × 2 × 0.7 = 140. With TC = 2 % a year, the 30 % becomes 36.6 % ten years later at the same price.

**Intuition.** A menu of fixes, from cheapest to dearest; a higher price buys more of the menu.

**Where it lives in GCAM.** emissions.md; MAC curves mapped from EPA (2019), piecewise linear, phased in over mac-phase-in-time (default 25 years). Zero-cost reductions apply even in the reference.

**Watch out.** MAC curves respond to the CO_2 price by default, even when non-CO_2 gases are not in the policy basket.

### Air pollutants and emission controls

SO_2, NO_x and other pollutants scale with activity, but their emission factors fall as countries get richer and adopt controls.

    E_t = A_t × EF_t0 × (1 − EmCtrl)
    EmCtrl = 1 − 1 / (1 + (pcGDP_t − pcGDP_t0) / steepness)

**Worked example.** Steepness 10 (thousand $): income rises from 5 to 25, so EmCtrl = 1 − 1/3 = 0.67 and the emission factor is one third of its base value.

**Intuition.** Rich countries clean up their smokestacks.

**Where it lives in GCAM.** emissions.md. SSP runs use region-, sector- and fuel-specific emission-factor pathways instead.

**Watch out.** This is a global stylised trend, not a model of specific air-quality laws.

### Carbon price: how every policy becomes a price

A carbon price adds emissions × price to each technology's cost. The cost change flows through every logit: dirty options lose share, prices of goods rise, demand falls.

    g = emission coefficient × carbon price  (added to technology cost)

**Worked example.** $50/tCO_2 on a coal plant emitting 0.9 tCO_2/MWh adds $45/MWh; on a gas plant at 0.35 t, $17.5/MWh.

**Intuition.** Make polluting expensive and let millions of choices adjust.

**Where it lives in GCAM.** policies.md; three approaches, all priced: (1) set the price, (2) cap emissions and let the solver find the price, (3) cap a climate variable (concentration, forcing, temperature) and find the least-cost path. Units in input files are 1990$/tC.

**Watch out.** Convert carefully: $/tC = 3.667 × $/tCO_2, and check the dollar year.

**Check yourself.** In GCAM, an emissions cap is implemented by…

a) deleting coal plants
b) an extra market whose price (the carbon price) the solver adjusts until emissions meet the cap
c) lowering GDP
d) setting all share weights to zero

*Answer: b. A constraint becomes a market; its clearing price is the carbon price.*

### Emissions and climate constraints (target finder)

An emissions constraint adds a market with 'supply' equal to the cap; its price is the carbon price. A climate target uses Hector inside the loop and searches for the price path that hits the target at least cost.

    find carbon price τ_t such that emissions_t(τ_t) = cap_t

**Worked example.** Cap 30 GtCO_2 in 2040: the solver raises the price until the sum of all emissions is 30 Gt; if the cap is above reference emissions, the price is zero.

**Intuition.** Instead of guessing the right tax, tell the model the goal and let it find the tax.

**Where it lives in GCAM.** policies.md; configuration_policy.xml with 2025_target_finder.xml; climate targets increase run time a lot.

**Watch out.** A tight cap in an early period can make the model fail to solve; a smooth price path is easier.

### Linked GHG markets and GWPs

Non-CO_2 gases can be linked to the CO_2 market: their price is the CO_2 price times a conversion (usually a 100-year global warming potential), and their quantities are added in CO_2-equivalents.

    price_gas = price_CO2 × price-adjust    quantity_CO2e = quantity_gas × demand-adjust

**Worked example.** $50/tCO_2 with a GWP of 25 (illustrative) puts methane at $1,250 per tonne.

**Intuition.** One basket, one price, many gases.

**Where it lives in GCAM.** linked-ghg-policy object (linked_ghg_policy.xml). Setting price-adjust to 0 removes the economic feedback for that gas while MAC curves still respond to CO_2 prices.

**Watch out.** The default set-up charges agricultural methane fully, which many real policies do not.

### Negative-emissions budget and biomass externality cost

Two default guard-rails: the total value of subsidies paid for negative emissions is capped at a share of GDP, and purpose-grown bioenergy faces a rising externality cost at high production.

    Σ value of negative emissions ≤ budget % × GDP

**Worked example.** If BECCS would earn more subsidy than the budget allows, the subsidy per tonne is scaled back, slowing BECCS growth.

**Intuition.** Stops the model from relying on unlimited, unpaid-for carbon removal.

**Where it lives in GCAM.** energy.NEG_EMISS_GDP_BUDGET_PCT in constants.R; biomass externality curve in A27.GrdRenewRsrcCurves.csv (supply_land.md).

**Watch out.** These limits strongly affect deep-mitigation results; report whether you changed them.

## Hector (climate and carbon cycle)

*Runs inside GCAM every period.* Hector turns GCAM's emissions into concentrations, forcing and temperature. Default in GCAM v9.1 is Hector v3.2.

### Carbon boxes and fluxes

Carbon sits in boxes (one atmosphere, three land pools, four ocean pools, plus an 'earth' pool for fossil carbon) and flows between them. The atmosphere changes by what comes in minus what goes out.

    dC_atm/dt = F_A + F_LC − F_O − F_L

| Symbol | Meaning |
| --- | --- |
| F_A | fossil and industrial emissions |
| F_LC | land-use change emissions |
| F_O | net ocean uptake |
| F_L | net land uptake |

**Worked example.** Emissions 10 PgC/yr fossil + 1 land-use, ocean uptake 3, land uptake 3.5: the atmosphere gains 4.5 PgC/yr, about 2.1 ppm/yr (1 ppm ≈ 2.12 PgC).

**Intuition.** A bathtub with several drains: the level rises when the tap runs faster than the drains.

**Where it lives in GCAM.** hector.md; GCAM passes emissions of CO_2, CH_4, N_2O, F-gases, SO_2, BC, OC and ozone precursors every period.

**Watch out.** Hector is a global model; there is no regional climate in it.

### CO2 fertilisation of plant growth

More CO_2 makes plants grow faster, so net primary production (NPP) rises with the logarithm of the concentration ratio.

    NPP = NPP_0 × [1 + β ln(C_atm / C_0)] × f(LUC)

| Symbol | Meaning |
| --- | --- |
| NPP_0 | pre-industrial NPP (default 56.2 PgC/yr) |
| β | fertilisation factor |
| C_0 | pre-industrial CO_2 |

**Worked example.** β = 0.65 (the value in Hector's SSP2-4.5 input file), CO_2 420 vs 277 ppm: ln(1.516) = 0.416, so NPP = 56.2 × 1.27 = 71.4 PgC/yr.

**Intuition.** Extra CO_2 is extra food for plants, with diminishing returns.

**Where it lives in GCAM.** simpleNbox.cpp; beta and q10_rh in the INI file (calibrated in Hector v3). The LUC multiplier f(LUC) is new in v3.

**Watch out.** A larger β means the land absorbs more CO_2 and warming is lower: it is a key uncertain parameter.

### Respiration and Q10 (soil carbon feedback)

Soil and detritus carbon decompose faster when it is warmer. Q10 says how many times faster per 10 °C of warming.

    RH_soil = (C_soil / 50) × Q_10^T/10    RH_detritus = (C_det / 4) × Q_10^T/10

| Symbol | Meaning |
| --- | --- |
| 50, 4 | residence times in years (hard-coded) |
| T | biome temperature anomaly |
| Q_10 | temperature sensitivity |

**Worked example.** Soil 1,500 PgC, T = 1.2 °C, Q_10 = 1.2: 30 × 1.2^0.12 = 30.7 PgC/yr, about 2 % above the unwarmed rate.

**Intuition.** Food rots faster in a warm kitchen.

**Where it lives in GCAM.** simpleNbox.cpp; soil warming uses a 200-year running mean and only ratchets up. Hector v3 adds permafrost that thaws and releases CO_2 and CH_4.

**Watch out.** This is a positive feedback: warming → more respiration → more CO_2 → more warming.

### Radiative forcing

Each gas and aerosol changes the energy balance of the planet in watts per square metre. For CO_2 the effect grows with the logarithm of concentration.

    F_CO2 ≈ 5.35 × ln(C / C_0) W/m²  (simple teaching form)

**Worked example.** 420 vs 278 ppm: 5.35 × 0.413 = 2.21 W/m². Doubling CO_2 gives 5.35 × ln 2 = 3.71 W/m².

**Intuition.** Each extra tonne of CO_2 thickens the blanket a little less than the one before.

**Where it lives in GCAM.** forcing_component.cpp uses a more detailed formula (Meinshausen et al. style, with CO_2–N_2O overlap); SO_2, BC and OC aerosols have their own forcings, mostly cooling.

**Watch out.** Aerosols mask part of greenhouse warming; cleaning the air removes that mask.

### Climate sensitivity and ocean heat uptake (DOECLIM)

Equilibrium climate sensitivity (ECS) is the eventual warming from doubled CO_2. The ocean absorbs heat and mixes it downward, so the surface approaches equilibrium only over decades.

    ΔT_equilibrium = S × F / F_2×

| Symbol | Meaning |
| --- | --- |
| S | ECS (default 3.0 °C) |
| F_2× | forcing from doubled CO_2 (≈ 3.7 W/m²) |
| diff | ocean heat diffusivity (default about 1.04 cm²/s) |

**Worked example.** With S = 3 °C and CO_2 forcing of 2.21 W/m², equilibrium warming from CO_2 alone would be 3 × 2.21 / 3.71 = 1.79 °C; the realised warming is lower today because the ocean lags.

**Intuition.** A pot on the stove: the burner is set, but the water takes time to heat.

**Where it lives in GCAM.** Hector's DOECLIM energy-balance model; S and diff in the INI file (AR6 best estimate of ECS is 3 °C).

**Watch out.** Temperature keeps rising for years after forcing stabilises: committed warming.

## Xanthos (global hydrology)

*Runs before GCAM; gives basin runoff.* Xanthos turns monthly climate on about 67,000 half-degree land cells into runoff and river flow, then totals it by GCAM basin.

### Potential evapotranspiration (PET)

How much water the air could take back from a wet surface. Xanthos offers Hargreaves, Hargreaves-Samani, Penman-Monteith and Thornthwaite methods; Hargreaves needs only temperature and its daily range.

    PET (Hargreaves) = 0.0023 × R_a × (T + 17.8) × √(T_max − T_min)

| Symbol | Meaning |
| --- | --- |
| R_a | top-of-atmosphere radiation in evaporation units (mm/day) |
| T | mean temperature (°C) |
| T_max − T_min | daily temperature range |

**Worked example.** R_a = 15 mm/day, T = 25 °C, range 12 °C: 0.0023 × 15 × 42.8 × 3.46 = 5.1 mm/day, about 153 mm in a 30-day month.

**Intuition.** Hot, sunny, dry days evaporate more.

**Where it lives in GCAM.** xanthos/pet/hargreaves.py (evap = m × 0.0023 × ra × (temp + 17.8) × sqrt(dtr)); Penman-Monteith also needs humidity, radiation, wind and land cover.

**Watch out.** PET is a ceiling; actual evapotranspiration is lower when the soil is dry.

### The ABCD water-balance model

A monthly bucket model per cell with four parameters. Rain plus soil water gives available water W; part becomes evapotranspiration and soil storage, the rest splits into direct runoff and groundwater recharge; groundwater drains slowly as baseflow.

    W = P + S_t−1    Y = (W + b)/(2a) − √[((W + b)/(2a))² − W b / a]
    S = Y e^−PET/b    ET = Y − S    recharge = c (W − Y)    direct runoff = (1 − c)(W − Y)
    G = (G_t−1 + c (W − Y)) / (1 + d)    runoff = (1 − c)(W − Y) + d G

| Symbol | Meaning |
| --- | --- |
| a | propensity for runoff before the soil fills (0–1) |
| b | upper limit of ET + soil storage (mm) |
| c | fraction of surplus that recharges groundwater |
| d | groundwater release rate |
| Y | 'evapotranspiration opportunity' |

**Worked example.** a = 0.98, b = 250, c = 0.5, d = 0.3; soil 100 mm, rain 80 mm, PET 60 mm, groundwater 50 mm: W = 180, Y = 172.3, S = 135.6, ET = 36.8, surplus 7.7 → recharge 3.8 and direct runoff 3.8; G = 41.4, baseflow 12.4; total runoff 16.2 mm.

**Intuition.** A sponge (soil) above a slowly leaking tank (groundwater).

**Where it lives in GCAM.** xanthos/runoff/abcd.py (Liu et al. 2018; Martinez and Gupta 2010). A fifth parameter m melts snow: precipitation falls as snow below a temperature threshold. Parameters are calibrated per basin against observed flows.

**Watch out.** Most rain never becomes runoff in a dry month; runoff can stay positive from baseflow alone.

### River routing (MRTM, linear reservoir)

Runoff from each cell enters its river channel, which drains to the downstream cell. Each channel behaves like a linear reservoir: outflow is storage divided by travel time.

    F = S · v / L    dS/dt = inflow from upstream + local runoff − F

| Symbol | Meaning |
| --- | --- |
| S | channel storage (m³) |
| v | channel velocity (m/s) |
| L | flow distance (m) |
| F | outflow (m³/s) |

**Worked example.** Storage 1,000,000 m³, velocity 1 m/s, length 50 km: travel time 50,000 s (about 14 hours), outflow 20 m³/s.

**Intuition.** Water takes time to travel down a river; big basins smooth and delay the flow.

**Where it lives in GCAM.** xanthos/routing/mrtm.py (Modified River Transport Model): sub-daily time steps within each month on a flow-direction network.

**Watch out.** Routing changes timing, not the annual total; GCAM uses annual basin totals.

### Hydropower potential

Power from falling water is density × gravity × flow × head × efficiency.

    P = ρ g Q H η

| Symbol | Meaning |
| --- | --- |
| ρ | water density (1000 kg/m³) |
| g | 9.81 m/s² |
| Q | flow (m³/s) |
| H | head, the height drop (m) |
| η | efficiency |

**Worked example.** Q = 100 m³/s, H = 50 m, η = 0.9: 1000 × 9.81 × 100 × 50 × 0.9 = 44.1 MW, or about 387 GWh a year if it ran all year.

**Intuition.** More water falling further makes more power.

**Where it lives in GCAM.** xanthos/hydropower (potential.py uses cell flow and elevation differences; actual.py simulates existing dams). In GCAM itself hydropower is a fixed output.

**Watch out.** Potential is a physical ceiling, not what is economic or built.

### Drought statistics

Xanthos can turn runoff or soil moisture into drought indicators: how often, how long and how severely a cell falls below a low threshold of its own history.

    drought month: value < threshold (a low percentile of that calendar month's history)

**Worked example.** If soil moisture falls below the 20th percentile for six months in a row, that is one drought event of duration 6; severity sums how far below the threshold it fell.

**Intuition.** A dry spell is judged against what is normal for that place and month.

**Where it lives in GCAM.** xanthos/drought/drought_stats.py, following Sheffield and Wood (2008).

**Watch out.** Drought indicators are outputs for analysis; GCAM does not read them by default.

## Tethys (water demand downscaling)

*Runs after GCAM.* Tethys spreads GCAM's regional water withdrawals over a grid and over the months of the year.

### Spatial downscaling by proxy

Within a region, each sector's water demand is shared among grid cells in proportion to a proxy: population for municipal, electricity, manufacturing and mining; livestock density for livestock; irrigated area for irrigation.

    demand_cell = demand_region × proxy_cell / proxy_region

**Worked example.** A region withdraws 10 km³ for municipal use; a cell with 1 % of the region's population gets 0.1 km³.

**Intuition.** Water is used where the people, animals and irrigated fields are.

**Where it lives in GCAM.** tethys user guide; proxies are regridded and interpolated in time; subsector mappings (for example beef → buffalo + cattle from GLW 3).

**Watch out.** The proxy decides the map; a poor proxy (population for power plants) puts water in the wrong cells.

### Temporal downscaling (monthly profiles)

Annual demand is split into months by sector-specific rules: temperature for municipal use, heating and cooling degree-days for electricity, crop-model irrigation profiles for irrigation, and an even split for the rest.

    municipal: demand_month = demand_year/12 × [ (T_m − T_mean) / (T_max − T_min) × R + 1 ]
    electricity: demand_month = demand_year × ( p_heat HDD_m/HDD_y + p_cool CDD_m/CDD_y + p_other/12 )

**Worked example.** Municipal, 12 units a year, July 28 °C, mean 18, max 30, min 6, R = 0.5: 1 × (10/24 × 0.5 + 1) = 1.21 units in July. Electricity with p_heat 0.2, p_cool 0.1, p_other 0.7 in a January with a quarter of the year's HDD and no CDD: 0.05 + 0.058 = 10.8 % of the year.

**Intuition.** People use more water in hot months; power plants cool more when demand for heating or cooling peaks.

**Where it lives in GCAM.** Wada et al. (2011) for municipal; Voisin et al. (2013) for electricity, with rules when HDD < 450 or CDD < 650; irrigation from user-supplied monthly profiles.

**Watch out.** Livestock, manufacturing and mining are flat by month, which is a simplification.

## Demeter (land downscaling)

*Runs after GCAM.* Demeter turns GCAM's land areas per land subregion into gridded land cover that Earth system models can read.

### Base map and class mapping

Demeter starts from an observed gridded land-cover map (observed spatial data) and a table that maps its classes and GCAM's land types to common 'final' classes.

    GCAM land type ↔ final class ↔ observed map class

**Worked example.** GCAM's 'Corn', 'Wheat' and 'OtherGrain' may all map to a final 'cropland' class matched to the map's cropland pixels.

**Intuition.** Before you can move land around on a map you need to agree what each colour means.

**Where it lives in GCAM.** Demeter README: spatial and GCAM land-class allocation files, observed spatial data, projected GCAM land allocation.

**Watch out.** Coarse class mappings lose detail that GCAM itself has.

### Intensification versus expansion

Demeter meets GCAM's change in each land class in two passes: first by intensifying cells that already have that class, then by expanding into new cells. A ratio sets the target split.

    change = intensification_ratio × change (existing cells) + (1 − ratio) × change (new cells)

**Worked example.** GCAM adds 1,000 km² of cropland in a land subregion; with intensification_ratio 0.8, 800 km² is added in cells that already have crops and 200 km² in new cells.

**Intuition.** Farms tend to grow next to farms before they jump to new places.

**Where it lives in GCAM.** Demeter PARAMS: intensification_ratio, stochastic_expansion, selection_threshold.

**Watch out.** The ratio is a modelling choice; results near forest edges are sensitive to it.

### Kernel density, constraints and transition rules

A kernel density filter scores cells by how much of a class is nearby, so expansion happens next to existing land of that type. Constraint weights (0 to 1, such as soil quality) reduce suitability. Transition priorities and a treatment order decide which classes give way and in which order classes are processed.

    likelihood_cell ∝ kernel density_class × Π constraint weights

**Worked example.** Crops prefer to expand into grassland rather than forest (transition priority); if crops are treated first and take the grassland, shrubs processed later cannot.

**Intuition.** Neighbours and rules shape where change lands on the map.

**Where it lives in GCAM.** Demeter README: kernel_distance (radius in cells), kernel density weighting, constraint weighting, transition priority and treatment order files.

**Watch out.** A constraint weight of 0 excludes land GCAM expects to use, which can make the target impossible to meet.

## moirai (land data system)

*Builds GCAM's historical land inputs.* moirai turns global gridded data into the land tables gcamdata needs: areas, production, land rents and carbon by land subregion.

### Geographic land units (GLUs)

moirai intersects country boundaries with water-basin boundaries to make geographic land units; aggregated to GCAM's regions they give the land subregions.

    GLU = country ∩ basin  → aggregated to region ∩ basin

**Worked example.** Egypt's part of the Nile basin is one GLU; Sudan's part is another.

**Intuition.** Land is managed by countries but watered by basins; GLUs respect both.

**Where it lives in GCAM.** moirai README (Di Vittorio, Narayan and others; version 3.2, May 2025).

**Watch out.** Basin boundaries do not follow political borders, so some GLUs are tiny.

### What moirai produces: areas, production, land rent, carbon states

For each GLU and land type: land cover areas, harvested area and production by crop (irrigated and rainfed), land rents, and soil and vegetation carbon densities, with suitability and protection categories.

    carbon density options: weighted average, median, min, max, q1, q3 (default q3)

**Worked example.** GCAM uses the third quartile (q3) of pixel carbon densities as the 'steady-state' density for each GLU and land type, because it best represents mature, undisturbed carbon.

**Intuition.** The model needs not today's average carbon but what the land holds when left to mature.

**Where it lives in GCAM.** land.md (aglu.CARBON_STATE, aglu.CARBON_DATA_SOURCE in constants.R); eight suitability/protection categories including unknown (moirai v3.1+).

**Watch out.** Switching carbon state or source changes land-use emissions noticeably; report it.

## gcamdata (data system)

*Builds every XML input.* The R package that turns raw statistics into the XML files the C++ core loads.

### Chunks, levels and the driver

gcamdata is a chain of small R functions ('chunks'), each declaring its inputs and outputs. Level 0/1 chunks read and clean raw data at GCAM's regions; level 2 chunks build model structures; XML chunks write files. The driver runs them in dependency order.

    raw CSV → L1 tables → L2 tables → XML → configuration file → GCAM run

**Worked example.** Changing an SSP population file reruns only the chunks that depend on it, then rewrites the socioeconomics XML.

**Intuition.** An assembly line where every station says exactly what it takes and what it hands on.

**Where it lives in GCAM.** A separate R package since GCAM 5.1 (JGCRI/gcamdata), shipped in gcam-core/input/gcamdata; constants.R holds many switches (carbon state, land protection, negative-emissions budget).

**Watch out.** Editing a generated XML by hand is lost the next time gcamdata runs; change the data or use an add-on XML.

### Add-on XML and the configuration file

A scenario is the reference set of XML files plus extra 'add-on' files that change only what you need (a carbon tax, cheaper batteries, new share weights). The configuration file lists them in order; later files overwrite earlier values.

    scenario = reference XMLs + add-ons (read in order)

**Worked example.** A file with <technology name='BEV'> and a lower input-cost for 2030–2050 makes a 'cheap batteries' scenario without touching anything else.

**Intuition.** A transparent overlay instead of a new copy of the whole model.

**Where it lives in GCAM.** configuration.xml (ScenarioComponents), batch files for many scenarios; outputs go to a BaseX database queried with ModelInterface, rgcam or gcamreader.

**Watch out.** If two add-ons set the same value, the last one read wins.

## Climate emulation (STITCHES)

*Feeds climate fields to Xanthos and other impact models.* How to get monthly, gridded climate for a GCAM scenario without running a full Earth system model.

### Stitching Earth system model output

STITCHES cuts existing climate-model runs into windows (9 years by default), describes each by its global mean temperature and its rate of change, and, for a new temperature pathway (for example from Hector), picks the closest matching windows and stitches them together.

    distance = √[(fx_target − fx_archive)² + (window × (dx_target − dx_archive))²]

| Symbol | Meaning |
| --- | --- |
| fx | window mean global temperature |
| dx | window rate of temperature change |
| window | window length in years (default 9) |

**Worked example.** A GCAM pathway reaching 2.4 °C in the 2070s, warming 0.03 °C/yr, is matched to a 9-year piece of an archived run with similar temperature and trend; its gridded monthly fields become those years of the new scenario.

**Intuition.** Making a new quilt from pieces of existing ones, matched by colour and pattern.

**Where it lives in GCAM.** stitches/make_matching_archive.py (smoothing_window = 9, chunk_window = 9), fx_match.py (Euclidean distance in °C).

**Watch out.** It can only reproduce climates that exist somewhere in the archive.

