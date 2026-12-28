# Cost of running counter

**This model is only as good as its weakest number, which is `TODO`.** A human must supply this before the model can be trusted.

Last updated 2026-10-01. Schema 2.1.

## Honesty

| Status | Count | Meaning |
|---|---|---|
| `measured` | 5 | Recorded from an actual run on the target system. |
| `estimated` | 10 | Computed from a sourced assumption or a published formula. |
| `TODO` | 5 | A human must supply this before the model can be trusted. |

## One unit of work

**one inference on a median-sized input**

Proposed from the repository's shape, which reads as inference. Confirm or replace it: every number below is per one of these, so the whole model means whatever this sentence means.

## Where it runs

|  |  |
|---|---|
| provider | on-prem |
| country | FR |
| country provenance | Stated by the caller. |
| operating system | darwin |
| logical cores | 12 |
| physical cores | 12 |
| cpu | Apple M2 Max |

## What one unit costs

### as-audited

One unit of work as this audit found it, on the machine it ran on.

| Dimension | Per unit | Status | Derived from | Notes |
|---|---|---|---|---|
| Money | 1.812e-06 USD | `estimated` | `scenarios[0].costs.energy`, `assumptions.electricity_price` | Facility energy x price per kilowatt-hour; hardware and staff are not included. |
| Time | 494.1 ms | `measured` | `scenarios[0].runtime` | Wall-clock time of `python3.13 predict.py --num_samples 400`. Measured once, so nothing here bounds how far a second run would move it. Pass `--repeat N` to find out. |
| Energy | 6.564e-06 kWh | `estimated` | `assumptions.machine_energy`, `assumptions.pue` | Machine energy x power usage effectiveness: what the building draws. |
| Carbon (location-based) | 0.0002704 gCO2e | `estimated` | `scenarios[0].costs.energy`, `assumptions.grid_carbon_intensity` | Facility energy x grid carbon intensity, operating emissions only. |
| Embodied carbon | not known | `TODO` | `assumptions.hardware_embodied_carbon`, `assumptions.hardware_lifetime`, `scenarios[0].runtime` | No product carbon footprint is on file for this hardware, so the carbon of building it is open. Nobody has read one for this part; that is not the same as it having been free to build. Add an `embodied_kgco2e` to the catalog row with the footprint's own URL and the date it was read. |
| Water | not known | `TODO` | `assumptions.machine_energy`, `assumptions.water_usage_effectiveness` | Needs the machine's energy and a published water usage effectiveness. |

*A million units emit about 0.295 tree-months · 1.545 km by car (EU average) · 1% of a Paris–London flight — estimated restatements, [Green Algorithms](https://doi.org/10.1002/advs.202100707) coefficients.*

## Where this goes in a GHG inventory

| Cost | Per unit | Status | GHG Protocol |
|---|---|---|---|
| `carbon` | 0.0002704 gCO2e | `estimated` | [Scope 2 (location-based)](https://ghgprotocol.org/scope-2-guidance) |
| `embodied_carbon` | not known | `TODO` | [Scope 3, category 2 — capital goods](https://ghgprotocol.org/corporate-value-chain-scope-3-standard) |

The scope turns on who operates the machine, which is why the same code lands on a different line of a different company's inventory depending on where it runs.

- **`carbon`** — The organization operates the machine, so it bought the electricity. The figure here is location-based: a grid-average emission factor for the country, carrying no adjustment for any contractual instrument.

- **`embodied_carbon`** — The organization operates the machine, so it bought the hardware. Capital goods rather than purchased goods and services, because the asset's useful life is longer than a year — which is the distinction the standard draws between the two categories, and also the reason this figure is amortized rather than counted once.

**Only half of what scope 2 requires is here.** The market-based figure is a different number and is not here. It is built from your supplier's own emission factor, from the contractual instruments you hold — guarantees of origin, RECs, a PPA — or, failing both, from your market's residual mix, which exists precisely so that unclaimed electricity is not counted as clean by default. None of the three can be derived from a grid average, so this package reports neither a market-based figure nor a zero. Record the factor as `assumptions.market_carbon_intensity` and the figure is computed and placed beside this one. Where contractual instruments exist in your market, the GHG Protocol requires both numbers, each labeled with the method that produced it.

How well founded these are: 1 `TODO`, 1 `estimated`. A sustainability disclosure is asked to state how much of an inventory rests on estimates rather than readings; every number in this report already says so.

## What the numbers rest on

| Assumption | Value | Status | Provenance | Notes |
|---|---|---|---|---|
| `power_draw` | 31.88 W | `measured` | — | Read from the machine while the slice ran. The figure covers the chip's processor cores, graphics cores, and neural engine, from the system-on-chip's own energy counters and the chip's memory, from its own energy counter, read from the CPU Energy, GPU Energy, ANE0, DRAM0 counters. Memory is measured rather than estimated here: the machine publishes its own memory energy counter, so the figure is what the memory drew rather than what its installed capacity suggests it would draw. These are the chip's own energy counters, which are a model inside the silicon rather than a meter on the power rail, and Apple says they are not a basis for comparing one machine against another. Left out of them: the display, storage, networking, the fans, and the power supply's own losses. This is the whole machine's draw, not this run's alone: these counters meter hardware and not processes, so whatever else the machine was doing while the command ran is inside the figure. By the run's 10% share of the machine's processor work, 2.9 W of the 31.9 W is attributable to it. Every cost derived from it therefore prices the machine, not the process. Measured once, so nothing here bounds how far a second run would move it. Pass `--repeat N` to find out. |
| `pue` | 1.5 ratio | `estimated` | [source](https://www.uptimeinstitute.com/resources/research-and-reports/uptime-institute-global-data-center-survey-results-2024), read 2026-09-12 | Power usage effectiveness published by On-premises. |
| `electricity_price` | 0.276 USD | `estimated` | [source](https://www.globalpetrolprices.com/electricity_prices/), read 2026-10-02 | Indicative tariff for France. Collected Q3 2026. |
| `grid_carbon_intensity` | 41.2 gCO2e/kWh | `estimated` | [source](https://ember-energy.org/data/yearly-electricity-data/), read 2026-10-02 | Annual average for France, data year 2025. |
| `water_usage_effectiveness` | not known | `TODO` | — | On-premises publishes no water usage effectiveness. Leave this open rather than inventing a figure. |
| `hardware_embodied_carbon` | not known | `TODO` | — | No accelerator was identified, so the carbon of building one is not this model's to carry. A processor's own footprint is not in the catalog yet; it is excluded rather than assumed to be zero. |
| `hardware_lifetime` | not known | `TODO` | — | How long this hardware stays in service, which only you know. The published footprints are cradle-to-gate and exclude the use phase, so none of them states a lifespan. Reported figures cluster between three and six years; choosing within that range moves the embodied carbon by a factor of two, which is why this is asked rather than assumed. |
| `machine_energy` | 4.376e-06 kWh | `measured` | [source](https://doi.org/10.1002/advs.202100707) | runtime in hours x average power in watts / 1000. |

## How it was measured

```
~/miniconda3/bin/python3.13 ~/saggio/examples/walkthrough/counter/predict.py --num_samples 400
```

|  |  |
|---|---|
| exit code | 0 |
| measured on | 2026-10-01 |
| what the counters cover | The figure covers the chip's processor cores, graphics cores, and neural engine, from the system-on-chip's own energy counters and the chip's memory, from its own energy counter, read from the CPU Energy, GPU Energy, ANE0, DRAM0 counters. Memory is measured rather than estimated here: the machine publishes its own memory energy counter, so the figure is what the memory drew rather than what its installed capacity suggests it would draw. These are the chip's own energy counters, which are a model inside the silicon rather than a meter on the power rail, and Apple says they are not a basis for comparing one machine against another. Left out of them: the display, storage, networking, the fans, and the power supply's own losses. |
| counters that answered | system-on-chip, memory |
| processor-seconds used by the run | 0.4714 s |
| share of the whole run this slice covered | 0.001 |
| where the power went, by counter | processor cores 28.525 W, graphics cores 0.123 W, neural engine 0 W, memory 3.234 W |
| the run's share of the machine's processor work | 10.1% (0.471 s of the machine's 4.67 s) |
| attributable to the run | 2.88 W |
| what the attributable figure covers | the processor cores alone, which is the only part a share of processor work can price |
| scaling | {'method': 'Least squares of log(seconds) on log(size) over 3 runs: seconds = 0.007966 × size^0.687.', 'reading': 'The work grew more slowly than the size, by a power of 0.69. Over these sizes the run is dominated by costs that do not grow with the job — start-up, imports, loading a model — so the slices are mostly measuring overhead and a projection from them would overstate the whole run.', 'exponent': {'value': 0.6868470626474811, 'status': 'measured', 'unit': 'exponent', 'notes': 'Fitted over 3 runs of sizes 25 to 400, R² = 0.999.'}, 'coefficient': 0.007966268, 'r_squared': 0.999494, 'observations': [{'size': 25.0, 'seconds': 0.07358683299389668}, {'size': 100.0, 'seconds': 0.18373870798677672}, {'size': 400.0, 'seconds': 0.4941358750074869}], 'limits': ['The exponent was measured between sizes 25 and 400. Outside that range it is an extrapolation like any other.', 'A cost that changes shape partway through a real run — a learning-rate schedule that changes batch size, a dataset that stops fitting in memory — is not visible in slices that all ran before it.']} |

## Projections

A projection is not a measurement of the thing it projects to.

### whole run

What the whole run would cost, projected from the slice that was measured and from the exponent by which its cost was measured to grow with the size of the job.

|  | Value | Status | How it was obtained |
|---|---|---|---|
| time | 56.81 s | `estimated` | Whole run = measured slice / 0.001^0.687. Least squares of log(seconds) on log(size) over 3 runs: seconds = 0.007966 × size^0.687. |
| energy | 0.0007546 kWh | `estimated` | Whole run = measured slice / 0.001^0.687. Least squares of log(seconds) on log(size) over 3 runs: seconds = 0.007966 × size^0.687. |
| money | 0.0002085 USD | `estimated` | Whole run = measured slice / 0.001^0.687. Least squares of log(seconds) on log(size) over 3 runs: seconds = 0.007966 × size^0.687. |
| carbon | 0.03112 gCO2e | `estimated` | Whole run = measured slice / 0.001^0.687. Least squares of log(seconds) on log(size) over 3 runs: seconds = 0.007966 × size^0.687. |

**What it assumes**

- The workload keeps the scaling it was measured to have over the sizes that were run.
- Warm-up, checkpointing, and data loading grow with the size the same way the measured slices did.

**Where it breaks**

- The exponent holds between sizes 25 and 400, and the whole run is about 4e+05 at the same scale, which is 1e+03 times the largest size actually run.
- The exponent was measured between sizes 25 and 400. Outside that range it is an extrapolation like any other.
- A cost that changes shape partway through a real run — a learning-rate schedule that changes batch size, a dataset that stops fitting in memory — is not visible in slices that all ran before it.
- Beyond the largest size measured, the exponent is an extrapolation: it describes how the work grew where it was watched growing, not a law.

*A million runs emit about 33.95 tree-months · 177.8 km by car (EU average) · 62% of a Paris–London flight — estimated restatements, [Green Algorithms](https://doi.org/10.1002/advs.202100707) coefficients.*

## Not counted

- Making the hardware. Only the electricity to run it is counted.
- The people. Salaries, offices, and travel are out of scope.
- Idle capacity is inside these figures, not outside them. The power was read from the machine's own counters, which meter hardware and not processes. The measurement block carries 2.9 W as the run's attributable share, from its 10% of the machine's processor work; the costs below do not use it.

## Rules this model follows

- Every sourced value carries source_url and retrieved_date.
- A derived value names its inputs and never outranks the weakest of them.
- The country is stated by a human, never inferred from a developer's locale.

---

Generated by [saggio](https://github.com/warith-harchaoui/saggio).
