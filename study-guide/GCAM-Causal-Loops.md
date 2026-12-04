# GCAM causal loops

The feedback loops in GCAM and its family of models (Hector, Xanthos, Tethys, Demeter, moirai, gcamdata, Ambrosia, STITCHES), one section per model.
Generated from `content/loops.py` by `build.py`; the diagrams are in `causal-loops.html` on the course site.
Notation: `A → B (+)` means B moves the same way as A; `(−)` means the opposite way. B = balancing loop, R = reinforcing loop.

## Who feeds whom

*Orientation.* Before the loops inside each model, here is how the models hand data to one another. Only Hector runs inside GCAM. The others run before it or after it.

This picture has no plus or minus signs because it shows data hand-overs, not causes. The causes are inside each model, below.

Links in the diagram:

- moirai (land data) → gcamdata (builds XML inputs) [land tables]
- gcamdata (builds XML inputs) → GCAM core (energy, land, water, economy) [inputs]
- Ambrosia (food demand fit) → GCAM core (energy, land, water, economy) [parameters]
- GCAM core (energy, land, water, economy) → Hector (climate, carbon cycle) [emissions]
- Hector (climate, carbon cycle) → GCAM core (energy, land, water, economy) [temperature (climate targets only)] (dashed)
- Hector (climate, carbon cycle) → STITCHES (gridded climate) [warming path]
- STITCHES (gridded climate) → Xanthos (hydrology) [monthly climate]
- Xanthos (hydrology) → GCAM core (energy, land, water, economy) [basin runoff]
- GCAM core (energy, land, water, economy) → Tethys (water demand map) [water withdrawals]
- GCAM core (energy, land, water, economy) → Demeter (land cover map) [land areas]

The only ring across models is GCAM → Hector → STITCHES → Xanthos → GCAM. In a standard run it is walked once, one way: Xanthos runoff is prepared first and GCAM does not send its own climate back into it.

## GCAM core

*The economic model itself.* GCAM searches each period for prices at which every market clears. Almost all of its loops are balancing loops that run through a price. The one reinforcing loop is the reason bioenergy needs a land policy.

- **B1 Market clearing.** More demand raises the price, and a higher price cuts demand. The solver repeats this until supply equals demand.
  `energy demand → energy price (+) → energy demand (−)`
- **B2 Depletion.** Producing fossil fuel uses up the cheap grades, extraction gets dearer, the price rises and demand falls.
  `energy demand → fossil production (+) → cumulative depletion (+) → extraction cost (+) → energy price (+) → energy demand (−)`
- **B3 Emissions cap.** Emissions above the cap push the carbon price up, low-carbon options gain share, fossil production and emissions fall.
  `fossil production → GHG emissions (+) → carbon price (+) → low-carbon share (+) → fossil production (−)`
- **B4 Integration cost.** The more wind and solar on the grid, the more backup and poorer sites they need, which slows their further growth.
  `low-carbon share → wind and solar integration cost (+) → low-carbon share (−)`
- **B5 Food price.** More food demand raises crop prices, and dearer food trims demand, most in poorer regions.
  `food demand → crop price (+) → food demand (−)`
- **B6 Land supply.** A higher crop price raises land profit, cropland expands, supply grows and the price eases.
  `crop price → land profit rate (+) → cropland (+) → crop supply (+) → crop price (−)`
- **B7 Water scarcity.** More cropland needs more irrigation, the basin water price rises, and land profit falls, mostly on irrigated land.
  `cropland → irrigation water demand (+) → water price (+) → land profit rate (−) → cropland (+)`
- **R1 Bioenergy and forest loss.** A carbon price raises bioenergy demand, cropland expands into forest, land-use emissions rise, and the cap needs a still higher carbon price. The dashed arrow is the cure: pricing land carbon makes forest worth keeping.
  `carbon price → bioenergy demand (+) → crop and biomass price (+) → land profit rate (+) → cropland (+) → forest area (−) → GHG emissions (−) → carbon price (+)`

Links in the diagram:

- Population and GDP → Energy service demand (+)
- Population and GDP → Food demand (+)
- Energy service demand → Energy price (+)
- Energy price → Energy service demand (−)
- Energy service demand → Fossil fuel production (+)
- Fossil fuel production → Cumulative depletion (+)
- Cumulative depletion → Extraction cost (+)
- Extraction cost → Energy price (+)
- Fossil fuel production → GHG emissions (+)
- GHG emissions → Carbon price (under an emissions cap) (+)
- Carbon price (under an emissions cap) → Low-carbon share of energy supply (+)
- Low-carbon share of energy supply → Fossil fuel production (−)
- Low-carbon share of energy supply → Wind and solar integration cost (+)
- Wind and solar integration cost → Low-carbon share of energy supply (−)
- Carbon price (under an emissions cap) → Bioenergy demand (+)
- Bioenergy demand → Crop and biomass price (+)
- Food demand → Crop and biomass price (+)
- Crop and biomass price → Food demand (−)
- Crop and biomass price → Land profit rate (+)
- Land profit rate → Cropland area (+)
- Cropland area → Crop supply (+)
- Crop supply → Crop and biomass price (−)
- Cropland area → Forest area (−)
- Forest area → GHG emissions (−)
- Carbon price (under an emissions cap) → Forest area (+) (dashed)
- Cropland area → Irrigation water demand (+)
- Irrigation water demand → Water price (+)
- Water price → Land profit rate (−)

Energy on the left, land and water on the right, emissions and the carbon price in the middle joining them. Drawn for a scenario with an emissions cap and water markets switched on; without them B3, B7 and R1 are inactive.

## Hector

*Runs inside GCAM every period.* Hector turns GCAM's emissions into CO_2 concentration, forcing and temperature. It holds the climate feedbacks: sinks that slow the rise of CO_2 and warming that weakens those sinks.

- **B1 Ocean sink.** More CO_2 in the air drives more into the ocean, which lowers CO_2 in the air.
  `CO2 → ocean carbon uptake (+) → CO2 (−)`
- **B2 CO_2 fertilisation.** More CO_2 makes plants grow faster, and growth takes CO_2 out of the air.
  `CO2 → plant growth (+) → CO2 (−)`
- **B3 Ocean heat uptake.** A warmer surface sends more heat into the deep ocean, which delays surface warming.
  `temperature → ocean heat uptake (+) → temperature (−)`
- **B4 Heat lost to space.** A warmer planet radiates more, which limits how far it warms. Climate sensitivity sets the strength.
  `temperature → heat lost to space (+) → temperature (−)`
- **B5 Soil stock.** More carbon in soil means more decay, and decay draws the stock down.
  `land carbon → soil respiration (+) → land carbon (−)`
- **R1 Soil carbon feedback (Q10).** Warming speeds decay, decay releases CO_2, CO_2 adds forcing and more warming. Permafrost thaw in Hector v3 works the same way.
  `temperature → soil respiration (+) → CO2 (+) → radiative forcing (+) → temperature (+)`
- **R2 Warm ocean.** Warmer water takes up less carbon, so more CO_2 stays in the air and warming grows.
  `temperature → ocean carbon uptake (−) → CO2 (−) → radiative forcing (+) → temperature (+)`

Links in the diagram:

- Fossil and land-use CO₂ (from GCAM) → Atmospheric CO₂ (+)
- Atmospheric CO₂ → Radiative forcing (+)
- Radiative forcing → Global temperature (+)
- Atmospheric CO₂ → Ocean carbon uptake (+)
- Ocean carbon uptake → Atmospheric CO₂ (−)
- Global temperature → Ocean carbon uptake (−)
- Atmospheric CO₂ → Plant growth (NPP) (+)
- Plant growth (NPP) → Atmospheric CO₂ (−)
- Plant growth (NPP) → Land carbon (plants, litter, soil) (+)
- Land carbon (plants, litter, soil) → Soil respiration (decay) (+)
- Soil respiration (decay) → Land carbon (plants, litter, soil) (−)
- Soil respiration (decay) → Atmospheric CO₂ (+)
- Global temperature → Soil respiration (decay) (+)
- Global temperature → Ocean heat uptake (+)
- Ocean heat uptake → Global temperature (−)
- Global temperature → Heat lost to space (+)
- Heat lost to space → Global temperature (−)
- CH₄, N₂O, F-gases (from GCAM) → Radiative forcing (+)
- SO₂ aerosols (from GCAM) → Radiative forcing (−)

Atmospheric CO₂ is the hub. Sinks pull it down on the left, warming acts on the right, and warming reaches back to the sinks through respiration and the ocean.

## Xanthos

*Runs before GCAM, gives basin runoff.* Xanthos is a chain of three leaky stores: soil, groundwater and river channel. Each store drains faster the fuller it is, so each has its own balancing loop. Nothing in Xanthos reinforces itself.

- **B1 Soil drying.** Wetter soil evaporates more, which dries it. Evaporation is capped by potential evapotranspiration.
  `soil water → actual evapotranspiration (+) → soil water (−)`
- **B2 Groundwater drain.** More groundwater releases more baseflow, which empties the store. This keeps rivers flowing in dry months.
  `groundwater → baseflow (+) → groundwater (−)`
- **B3 Channel as a reservoir.** More water in the channel means more outflow, which empties the channel. This delays and smooths the flow.
  `channel storage → streamflow (+) → channel storage (−)`

Links in the diagram:

- Precipitation (climate input) → Soil water storage (+)
- Temperature (climate input) → Potential evapotranspiration (+)
- Potential evapotranspiration → Actual evapotranspiration (+)
- Soil water storage → Actual evapotranspiration (+)
- Actual evapotranspiration → Soil water storage (−)
- Soil water storage → Surplus water (+)
- Surplus water → Direct runoff (+)
- Surplus water → Groundwater storage (+)
- Groundwater storage → Baseflow (+)
- Baseflow → Groundwater storage (−)
- Direct runoff → Total runoff (+)
- Baseflow → Total runoff (+)
- Total runoff → River channel storage (+)
- River channel storage → Streamflow (+)
- Streamflow → River channel storage (−)
- Streamflow → Accessible water (to GCAM) (+)
- Streamflow → Hydropower potential (+)

Water moves left to right: climate, soil (the ABCD model), groundwater, runoff, river routing, then the totals GCAM reads.

## Tethys

*Runs after GCAM.* Tethys spreads GCAM's regional water withdrawals over grid cells and months.

No feedback loops. Tethys never changes GCAM's totals. It only decides where and when they fall, so every arrow points forward.

Links in the diagram:

- GCAM withdrawals (region, sector, year) → Annual demand per grid cell (+)
- Share of proxy in cell (people, irrigated area, livestock) → Annual demand per grid cell (+)
- Annual demand per grid cell → Monthly demand per grid cell (+)
- Monthly temperature, heating and cooling days → Monthly demand per grid cell (+)
- Crop irrigation calendar → Monthly demand per grid cell (+)
- Monthly demand per grid cell → Water scarcity (demand ÷ supply) (+)
- Xanthos runoff per cell → Water scarcity (demand ÷ supply) (−)

A one-way chain. Regional demand is split by space first, then by time. Comparing the result with Xanthos runoff gives a scarcity map.

## Demeter

*Runs after GCAM.* Demeter places GCAM's land-area changes on a grid. Its loops act during the placement itself, cell by cell and time step by time step. They never reach back into GCAM.

- **B1 Meet the target.** Each hectare placed, by intensification or by expansion, reduces what is still to place. Placement stops when GCAM's total is met.
  `change still to place → intensification or expansion (+) → class area (+) → change still to place (−)`
- **B2 Cells fill up.** As a class takes over a cell, less convertible land is left there, so expansion moves elsewhere.
  `class area → convertible land left (−) → expansion (+) → class area (+)`
- **R1 Clustering.** More of a class in a neighbourhood raises its kernel density, which attracts more expansion nearby. Farms grow next to farms.
  `class area → kernel density (+) → expansion (+) → class area (+)`

Links in the diagram:

- GCAM land change per land subregion → Change still to place (+)
- Change still to place → Intensification (cells that already have the class) (+)
- Change still to place → Expansion (new cells) (+)
- Intensification (cells that already have the class) → Class area in grid cells (+)
- Expansion (new cells) → Class area in grid cells (+)
- Class area in grid cells → Change still to place (−)
- Class area in grid cells → Kernel density (same class nearby) (+)
- Kernel density (same class nearby) → Expansion (new cells) (+)
- Class area in grid cells → Convertible land left in cell (−)
- Convertible land left in cell → Expansion (new cells) (+)

Drawn for a land class that is growing, such as cropland. For a shrinking class the same structure runs in reverse.

## moirai

*Builds GCAM's historical land inputs.* moirai turns gridded maps into land tables for each geographic land unit. It is data processing, so the picture is a causal chain.

No feedback loops. moirai runs once and GCAM never writes back to it.

Links in the diagram:

- Gridded land cover, crop and carbon maps → Totals per land unit and land type
- Country and river basin boundaries → Geographic land units (GLU)
- Geographic land units (GLU) → Totals per land unit and land type
- Totals per land unit and land type → Land area
- Totals per land unit and land type → Harvested area and production
- Totals per land unit and land type → Land rent
- Totals per land unit and land type → Carbon density (soil, vegetation)
- Land area → Calibrated yields and profit scalers in GCAM
- Harvested area and production → Calibrated yields and profit scalers in GCAM
- Land rent → Calibrated yields and profit scalers in GCAM
- Carbon density (soil, vegetation) → Land-use change emissions in GCAM (+)

Two choices made here travel far downstream: the carbon density state sets how much CO₂ GCAM emits per hectare converted, and the areas and rents fix the base year that GCAM's land calibration must reproduce.

## gcamdata

*Builds every XML input.* gcamdata is an assembly line of R functions from raw statistics to XML files. The software has no feedback. The loop that matters is the modeller.

- **B1 Check and revise.** Results that disagree with history or expectations prompt an edit to data, assumptions or an add-on XML. The inputs are rebuilt, GCAM is rerun, and the mismatch shrinks.
  `mismatch → analyst edits (+) → inputs rebuilt → GCAM rerun → mismatch (−)`

Links in the diagram:

- Raw statistics (energy, farm, SSP data) → Level 1 tables (cleaned, by region)
- Level 1 tables (cleaned, by region) → Level 2 tables (model structure)
- Level 2 tables (model structure) → XML input files
- XML input files → GCAM run
- GCAM run → Results
- Results → Mismatch with history or expectations [compare]
- Mismatch with history or expectations → Analyst edits data, assumptions or add-on XML (+) (dashed)
- Analyst edits data, assumptions or add-on XML → XML input files [rebuild] (dashed)

The dashed arrows are done by a person, not by code.

## Ambrosia

*Estimates GCAM's food demand model.* The food demand equations have no loop of their own: income and prices go in, demand comes out. The loops close once that demand meets GCAM's crop and livestock markets.

- **B1 Staple price.** More staple demand raises staple prices in GCAM, and higher prices cut demand.
  `staple demand → crop demand in GCAM (+) → staple price (+) → staple demand (−)`
- **B2 Non-staple price.** The same for meat, dairy, fruit and oils. Their feed needs also push up crop prices.
  `non-staple demand → crop and livestock demand in GCAM (+) → non-staple price (+) → non-staple demand (−)`

Food's share of the household budget is a modifier on both loops. Poor households spend a large share on food, so the same price rise cuts their demand more.

Links in the diagram:

- Income per person → Staple demand per person [+ then − past the peak]
- Income per person → Non-staple demand per person (+)
- Income per person → Food share of household budget (−)
- Staple price (GCAM market) → Food share of household budget (+)
- Food share of household budget → Staple demand per person [stronger price response]
- Staple demand per person → Crop and livestock demand in GCAM (+)
- Non-staple demand per person → Crop and livestock demand in GCAM (+)
- Crop and livestock demand in GCAM → Staple price (GCAM market) (+) (dashed)
- Crop and livestock demand in GCAM → Non-staple price (GCAM market) (+) (dashed)
- Staple price (GCAM market) → Staple demand per person (−)
- Non-staple price (GCAM market) → Non-staple demand per person (−)

Staple demand rises with income, peaks, then falls. Non-staple demand keeps rising. Dashed arrows pass through GCAM's markets.

## STITCHES

*Makes gridded climate for Xanthos and others.* STITCHES builds monthly gridded climate for a new scenario by reusing pieces of existing Earth system model runs.

No feedback loops. It is a matching procedure, run once per scenario. A larger archive gives closer matches.

Links in the diagram:

- Global temperature path (Hector) → Target windows: level and rate of warming
- Target windows: level and rate of warming → Distance between target and archive window
- Size of the Earth system model archive → Distance between target and archive window (−)
- Distance between target and archive window → Chance a window is chosen (−)
- Chance a window is chosen → Stitched gridded climate (to Xanthos, Tethys)

Each window of the target temperature path is matched to the nearest archived window by level and rate of warming.

