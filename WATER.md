# Water

🇬🇧 English · [🇫🇷 EAU.md](EAU.md)

A package that counts what code costs reports five things. One of them
surprises people: liters. This page explains why. It also concedes the two
objections a careful reader raises immediately. One says cooling water is not
destroyed. The other says it does not necessarily come back undrinkable. Both
are correct. The accounting is still worth doing, for a reason more interesting
than the slogan.

## Why a package about compute reports water at all

A datacenter is a building whose job is to turn electricity into heat and then
get rid of the heat. There are two ways to move heat out of a room: spend more
electricity on chillers, or evaporate water. Evaporation is far cheaper,
because turning a kilogram of water into vapor carries away about six hundred
times more heat than warming that same kilogram by one degree.

Water is therefore not a side effect of computing. It is one of the two bills
a room pays to shed the heat your job made. **A room with a very low water
figure is sometimes just a room paying the other bill**. Dry-cooled halls
exist: they use almost no water but more electricity. That trade is the most
important thing to understand here. It is why this package never shows a
water figure without the energy and power usage effectiveness beside it. A
water number read alone rewards exactly the wrong design.

## What the number is

**WUE (water usage effectiveness)** is liters of water per kilowatt-hour of
energy drawn by the computers themselves. It is a ratio defined on-site. It
counts the water the building moved and **excludes the water used to generate
the electricity the building bought.** That exclusion is not small. Thermal
power stations evaporate water in their own cooling towers. Reservoirs behind
hydroelectric dams evaporate from their surface. A figure that includes that
water is a different quantity, sometimes written WUEsource. This package keeps
it apart: `water` is the building's water, `water_generation` the power
plants', each with its own factor and its own status.

`water_generation` multiplies the building's energy by the water a country's
power plants consume per kilowatt-hour. The factor comes from Appendix 2 of the
World Resources Institute's 2020 guidance, for the thirty-two catalog countries
it covers. Elsewhere the row stays `TODO`.

This repository's figures are per unit of work, so the liters you see are
`machine energy × WUE`, divided down to one invocation, one request, one
training run: whatever you named your unit to be.

## "But the water is not lost"

The objection is correct. The word the field uses is the one that causes the
confusion.

Water accounting distinguishes **withdrawal** from **consumption**. Withdrawal
is what you take out of a river, an aquifer or a municipal main. Consumption is
the part that does not go back into the body it came from. Evaporative cooling
consumes most of what it withdraws, yet *consumption here does not mean
destruction.* The water leaves as vapor, joins the atmosphere and falls again
as rain somewhere. Nothing is annihilated; the hydrological cycle is closed and
always was.

What the number measures is therefore not loss but **relocation, in place and
in time.** The liter is gone from this basin, this summer, for everyone else
who was drawing on it: the farm downstream, the town's reservoir, the river's
own minimum flow. It comes back as rain over an ocean nine hundred kilometers
away and four days later. That rain helps nobody who was queuing for the water
here.

The same relocation makes a water figure without a place attached close to
meaningless. A liter in Ireland and a liter in Arizona are the same liter and
not remotely the same event. **This package reports liters and the country and
deliberately does not weight them by local scarcity.** Scarcity weightings
exist and are respectable. Picking one, though, means making a value judgment.
Whoever reads a weighted figure later cannot un-weight it. The unweighted liter
and the place can always be combined afterwards. The reverse is not true.

## "And it does not necessarily come back non-potable"

The objection holds here too. The chemistry runs the opposite way from
most people's intuition.

Evaporation is distillation. A cooling tower releases pure water vapor while
the dissolved salts and minerals stay behind. The evaporated share is therefore
not degraded at all: the cleanest water in the building has simply moved
somewhere else.

The salts that stayed behind concentrate in the circulating loop with each
pass. Left alone, they would scale and foul the heat exchangers. To prevent
that, a fraction of the loop is bled off and replaced. That fraction, called
**blowdown**, *is* degraded: saltier than what came in and usually laced with
the biocides and anti-scalants that kept the loop from growing things. Its
volume is far smaller than the evaporated share. It is also the part of the
water that actually has an effluent problem.

So the honest summary is three facts, none of which one number can hold:

| The share | What happens to it | Is it degraded? |
|---|---|---|
| Evaporated — the bulk | Leaves the basin as pure vapor | No. Relocated, not ruined. |
| Blowdown — the remainder | Discharged, concentrated, treated | Yes. It is the small part. |

A third fact belongs at neither end of that table: **what was drawn in the
first place.** It is the one that matters most and gets discussed least.

A great deal of cooling water is **potable water**, treated to drinking
standard at public expense and then evaporated to cool servers. The alternative
is reclaimed water or greywater. Operators who use it generally say so. The
equity question about datacenter water is therefore usually at the intake and
not at the outfall: not *"did they ruin it"* but
*"did they drink the town's
supply to do it"*.

Read WUE as **how much water this room moved**, never as *how much water this
room ruined*. The ratio does not know the difference and neither does any
single number.

## What this package does and what it refuses

This package reports liters per unit of work, with the country attached,
derived from a published water usage effectiveness and the measured energy.

**It never invents a water usage effectiveness.** Most operators publish none,
so the field is left open: `TODO` rather than zero, because zero is a claim and
absence is not. A genuinely dry-cooled room has a WUE of zero, stated on
purpose. A room whose operator never published is unknown. The report keeps the
two from looking alike.

Where a way out exists, the refusal names it. A self-run room inside a European
Union Member State is covered by the reporting duty in the recast Energy
Efficiency Directive. The Commission publishes a Union-wide average from what
operators report, recorded here as the `on-prem-eu` provider. The `TODO` for
such a room points at that row and still does not take it. A Union-wide average
over the rooms that reported may be nothing like yours. Substituting it unasked
would mean this package choosing an assumption on your behalf, which it refuses
here as it does everywhere else.

**What it does not model**, stated so nobody assumes otherwise: local scarcity
weighting, the thermal load returned to a river by once-through cooling, the
water embodied in manufacturing the hardware. Three absences, named instead of
silently scoped out.

## Where the figures come from

| Figure | Source |
|---|---|
| The definition of water usage effectiveness | The Green Grid, which defined the ratio |
| `on-prem-eu`, 0.58 L/kWh | [COM(2026) 500 final](https://data.consilium.europa.eu/doc/document/ST-13443-2026-INIT/en/pdf), the Commission's first assessment under Article 12 of the recast Energy Efficiency Directive — a Union-wide average over the 458 data centers that reported water above zero, which excludes dry-cooled rooms and therefore overstates the typical one |
| Power plants' water per country, `water_generation` | [Guidance for Calculating Water Use Embedded in Purchased Electricity](https://www.wri.org/research/guidance-calculating-water-use-embedded-purchased-electricity), World Resources Institute, 2020, Appendix 2, cited per row in `saggio/data/grid.yaml` |
| Cloud providers' figures | Each operator's own sustainability page, cited per row in `saggio/data/providers.yaml` |

Every one of them is in the catalog with its address and the date it was read.
Each also goes stale. `saggio catalog freshness` says which.

See also [STANDARDS.md](STANDARDS.md) for the reporting duty behind the
European row. [BOUNDARIES.md](BOUNDARIES.md) says what this package declines to
model.
