# How far each figure can be trusted

🇬🇧 English · [🇫🇷 CONFIANCE.md](CONFIANCE.md)

Every number in a saggio model has one of four statuses, `measured`,
`estimated`, `placeholder` or `TODO`, defined in
[README.md](README.md#the-one-idea). The tables below take each field in turn.
They give the status it starts with once `saggio audit` has read a repository,
the step that raises it, then the highest status a saggio command can reach for
it. Some fields stop at `estimated` for good, for the reason in the last
column.

A derived figure is never better founded than the weakest of its inputs. The
validator enforces that rule, so the second table follows from the first.

## The assumptions

| Field | After `saggio audit` | What raises it | Highest a command reaches | Why it stops there |
|---|---|---|---|---|
| `scenarios[0].runtime` | `TODO`, always | `saggio audit --run`, or `saggio measure --into` | `measured` | Reading a repository says nothing about how long it runs, so no estimate is offered. |
| `power_draw` | `estimated` from the machine's catalog rows, or `TODO` when its parts are not in the catalog | A run whose power counters answer; `saggio power` says which counters answer here | `measured` | Nothing caps it. Without a readable counter it stays a datasheet figure. |
| `pue` | `estimated` from the provider's row, or `TODO` | `--provider`, or a provider row in the catalog | `estimated` | A run meters the machine, never the building around it. |
| `electricity_price` | `estimated` from the provider or the country tariff, or `TODO` | `--country`, the catalog, `saggio catalog refresh` | `estimated` | A run cannot observe a currency. |
| `grid_carbon_intensity` | `estimated` from the grid catalog, or `TODO` when the country is unknown | `--country` | `estimated` | The factor is a yearly average for a country, not a reading of the hour the code ran. |
| `grid_loss_ratio` | `estimated` from the grid catalog, or `TODO` | `--country` | `estimated` | A published figure for the country's network. |
| `market_carbon_intensity` | `TODO`, written only when you operate the machine yourself | Only you, from your electricity contract or the residual mix | `estimated` | It belongs to a contract, not to a country, so no catalog can hold it. |
| `water_usage_effectiveness` | `estimated` when the provider publishes one, otherwise `TODO` | A provider row, or you | `estimated` | saggio never invents one; for a room you run in Europe, the `TODO` points at the `on-prem-eu` row without taking it. |
| `generation_water_intensity` | `estimated` from the grid catalog, or `TODO` | `--country` | `estimated` | A country's power plants, never stronger than the country. |
| `hardware_embodied_carbon` | `estimated` when a catalog row carries the manufacturer's footprint, otherwise `TODO` with the command that closes it | `saggio catalog add`, `saggio catalog read-pcf` | `estimated` | It is a published cradle-to-gate footprint. No counter reads the making of a chip. |
| `hardware_lifetime` | `TODO`, always | Only you | `estimated` | How long a card stays in service is a fact about your fleet, left open on purpose. |
| `machine_energy` | Derived: runtime times power | Measuring both | `measured` | It follows the weaker of the two. |

You may still edit a model by hand. The validator then asks a `measured` value
for a note saying what measured it, the same way it asks an `estimated`
assumption for its source. A building's meter read by its operator can
therefore make `pue` measured. No saggio command does that on its own.

## The costs

Each cost of `scenarios[0].costs` is computed from the assumptions in the
first table. Its status is therefore the weakest of its inputs.

| Cost | Computed from | Highest it reaches |
|---|---|---|
| `time` | runtime | `measured` |
| `energy` | machine energy × `pue` | `estimated` while `pue` is a published figure |
| `money` | energy × `electricity_price` | `estimated` |
| `carbon` | energy × `grid_carbon_intensity` | `estimated` |
| `carbon_grid_losses` | energy × `grid_loss_ratio` × `grid_carbon_intensity` | `estimated` |
| `carbon_market_based` | energy × `market_carbon_intensity` | `estimated` |
| `embodied_carbon` | `hardware_embodied_carbon` ÷ `hardware_lifetime` × runtime | `estimated` |
| `water` | machine energy × `water_usage_effectiveness` | `estimated` |
| `water_generation` | energy × `generation_water_intensity` | `estimated` |

After a static audit the runtime is `TODO`. Every cost therefore starts as
`TODO` too: a run is what opens them.

## The other blocks

| Field | After `saggio audit` | What raises it | Highest it reaches |
|---|---|---|---|
| `unit_of_work` | `placeholder` when the repository's shape suggests a unit, otherwise `TODO` | Only you can name the unit | `estimated`, or `measured` when you counted it |
| `external_services[].price_per_unit` | `TODO`, always | You, from the price list of the day | `estimated` |
| `models_called[].rates` | `TODO`, or `estimated` with `--fetch-prices` | `--fetch-prices` | `estimated` |
| `models_called[].units_per_unit_of_work` | `TODO`, always | You, from a call you measured | `measured` |
| `projections` | `estimated` at best | A measured run to project from | `estimated` |

A projection carries a figure to a machine or a run nobody measured, which is
why it never claims more than an estimate. The scaling exponent it uses is
`measured`, over the range of sizes that was actually run.

## What a run changes

`saggio audit --run`, after you have agreed to it, runs a capped slice of the
code. `saggio measure --into MODEL` folds a measurement into a model that
already exists. Either one writes the runtime, plus the power draw when this
machine's counters answer. Every cost in the second table is then recomputed: no
`TODO` the run closed stays open downstream. The water, carbon and money
factors keep their own status; a run measures the machine, not the grid
behind it.

[MEASURING.md](MEASURING.md) explains how a run reads the power.
[BOUNDARIES.md](BOUNDARIES.md) lists what saggio declines to model.
