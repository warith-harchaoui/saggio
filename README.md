<p align="center">
  <img src="https://raw.githubusercontent.com/warith-harchaoui/saggio/master/assets/logo.png" alt="saggio" width="120">
</p>

# saggio

[🇫🇷 LISEZMOI.md](https://github.com/warith-harchaoui/saggio/blob/master/LISEZMOI.md) · 🇬🇧 English

**What does it cost to run your code?** Money, time, energy, carbon, water and
any other dimension you decide to watch, per unit of work, with every number
stating how far it can be trusted.

## What you get

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/warith-harchaoui/saggio/master/assets/readme-report.dark.png">
  <img src="https://raw.githubusercontent.com/warith-harchaoui/saggio/master/assets/readme-report.png" alt="The web report saggio writes for one of its own examples. A banner says the model is only as good as its weakest number, which is TODO. A bar counts the numbers: 4 measured, 10 estimated, 15 still open. Below it, the derivation graph: runtime and power draw, measured, feed the machine's energy; energy, carbon and money are estimated; water and embodied carbon stay TODO." width="900">
</picture>

The picture above is the web report for one of the bundled examples. Every
number shows whether a counter **measured** it or a sourced figure
**estimated** it, with `TODO` for a number still open. The graph links each
number to the numbers it was computed from. Change the country, the provider
or the machine and the page recomputes in your browser.

From one run you get:

- **a model in YAML** (YAML Ain't Markup Language), committed next to your
  code and reviewed in a pull request like any other file;
- **reports rendered from it**: this HTML (HyperText Markup Language) page,
  Markdown for a pull request, Word or PDF (Portable Document Format) for
  people who will never open a terminal;
- **a build gate**: `saggio diff` fails when a cost drifts or a number loses
  its footing.

None of them may state a number without saying where it came from.

## Try it

```bash
pip install saggio

saggio audit . --country FR --run -o cost_of_running.yaml
saggio render cost_of_running.yaml -f html -o cost_of_running.html
```

`audit` reads your repository; `--run` also times a capped slice of it, once
you have agreed. `render` writes the page above.

**On this page:** [the one idea](#the-one-idea) ·
[what it does](#what-it-does) · [install](#install) · [use it](#use-it) ·
[what it never does](#what-it-never-does) ·
[where the numbers come from](#where-the-numbers-come-from) ·
[five ways to reach it](#five-ways-to-reach-it)

## The one idea

Every number carries a **status**:

| Status | What it means |
|---|---|
| `measured` | A counter on the machine said so. |
| `estimated` | A sourced formula or a published figure said so. |
| `placeholder` | The field is being held open. It is not a number. |
| `TODO` | A human has to supply this before the model can be trusted. |

Every derived number also names the numbers it was computed from:

```yaml
costs:
  carbon:
    value: 0.0014
    unit: "gCO2e"
    status: "estimated"
    derived_from: ["scenarios[0].costs.energy", "assumptions.grid_carbon_intensity"]
```

From there the **weakest-link rule** follows, which the validator enforces: a
derived value may never claim to be better founded than the worst of its inputs.
Measure the runtime and the power draw: the machine's energy becomes measured
on its own, while the building's stays estimated as long as its power usage
effectiveness is a published figure. Leave the country unstated and the carbon
figure stays open, because nobody knows it yet. [`TRUST.md`](https://github.com/warith-harchaoui/saggio/blob/master/TRUST.md)
gives each field its starting status, what raises it and how far it can go.

<p align="center">
  <img src="https://raw.githubusercontent.com/warith-harchaoui/saggio/master/assets/readme-weakest-link.svg" alt="A derivation chain for one inference: runtime and power draw, both measured, give the machine's energy; multiplied by an estimated power usage effectiveness it gives the building's energy, which is therefore only estimated; multiplied by an estimated grid carbon intensity it gives the carbon figure. The water branch ends in TODO because no water usage effectiveness is published for a self-run room." width="900">
</p>

The numbers are the ones `saggio init --template annotated` writes. The two
`measured` boxes are what a run fills in when this machine's counters answer;
without them the chain is the same chain, one status weaker throughout.

The derivation is also **checked, not just declared**. The validator parses
every unit down to its base dimensions (a watt *is* a joule per second). It then
recomputes the value from its named inputs, multiplying them, or dividing where
multiplication cannot reach the stated unit. Amortizing an embodied footprint
over a lifetime is a division, so the model names the lifetime among its inputs
just the same. A value more than a percent from what its inputs give is an
error. Where several readings reach the unit and the units leave open which was
meant, a value matching none of them is still an error, because it is wrong
under every reading. A unit no arrangement of the inputs can produce is an error
needing no arithmetic at all. This check closes the worst-looking mistake. A
number orders of magnitude out, listing the perfectly correct inputs it
supposedly came from, reads as better founded than anything else on the page.
Where a unit involved is one the package does not know (a dimension you
registered this morning), the validator says nothing instead of inventing a
rule.

Three properties fall out of writing it this way. They are the reason for the
design:

- **Nothing can hide.** The validator walks the whole file. Any number outside a
  quantity is an error, wherever it is and whatever block it is in, so an extra
  block cannot smuggle a figure past the rules.
- **The rule is general.** Because the derivation is data rather than code, a
  dimension you invented this morning is checked exactly as carefully as carbon.
- **Nothing is invented.** An unresolved country gives a `TODO`, not a zero. A
  provider that publishes no water figure gives a `TODO`, not a plausible one. A
  run that failed projects to nothing at all.

## What it does

<p align="center">
  <img src="https://raw.githubusercontent.com/warith-harchaoui/saggio/master/assets/readme-pipeline.svg" alt="Three sources of fact write one committed YAML model: reading the repository, running a capped slice once you have agreed, the sourced catalogs. The validator checks it. The Markdown report, the self-contained web page, the Word and PDF documents, the team dashboard and the drift gate are all rendered from that one file." width="900">
</p>

Read the diagram from the middle out. Everything on the left writes the
committed model and everything on the right is rendered from it.

**Reads your repository.** Languages, workload shape, frameworks, how much work a
full run performs, which paid APIs you call and on which line. All of it
deterministic, all of it quoting its evidence.

**Runs a slice of it, if you let it.** With `--run`, after you have agreed once,
it executes a capped slice of your real entry point, times it, reads whatever
energy counters the machine publishes to an ordinary user, then profiles where
the time went. On Linux that means the powercap tree, memory zone included, plus
the graphics driver's own sensor. On an Apple Silicon Mac it means the chip's
own counters, read without a password. On any machine with an NVIDIA board it
means the driver. `saggio power` says which of them answer here. It also prints
what opening the others would take, without ever opening them itself. The size
the slice covers is read from your own configuration, so projecting to a whole
run is arithmetic instead of a guess.

**Looks things up rather than assuming them.** What a GPU (graphics processing
unit) draws, what a kilowatt hour emits in Poland, what overhead a datacenter
adds, where an API (application programming interface) publishes its prices:
sourced YAML catalogs hold the answers. Every row records the URL (Uniform
Resource Locator) it came from and the date somebody read it. Each row goes
stale on a schedule that matches how fast that kind of fact moves.

**It projects and says what it assumed, or it measures the assumption away.** The
projection goes from a measured slice to a whole run and from one accelerator to
another, then on to money and carbon instead of stopping at a duration. The first
projection rests on the work being uniform. `--scaling-steps 3` replaces that
assumption with a number: three slices of different sizes, with an exponent
fitted to them. When the fit shows the slices are not measuring one consistent
behavior, it refuses to project at all. The second projection, to another
accelerator, gives a bracket instead of a single number. Work is limited by
arithmetic throughput or by memory bandwidth. Between an A100 and an H100 the two
ratios differ by more than a factor of two, so reporting the compute ratio alone
would understate the bill by a third. That projection refuses outright when the
catalog has no throughput figure for the precision the work runs in.

**Counts the hardware, not only the electricity.** Manufacturing one HGX H100
baseboard emits 1,312 kgCO2e before it computes anything. A model that reports
only the energy is claiming that figure is zero. The `embodied_carbon` dimension
amortizes a published product carbon footprint over the share of the hardware's
life one unit of work reserved. That dimension completes the four terms of the
Software Carbon Intensity standard, whose shape this package already had. The
International Organization for Standardization and the International
Electrotechnical Commission published the standard jointly as [ISO/IEC
21031:2024](https://greensoftware.foundation/standards/sci/).

The arithmetic is complete; **the catalog is not, nor does it pretend to be.**
Nine part footprints ship, five accelerators out of 25 rows and four processors
out of 12. So do 48 whole machines: 33 Apple Silicon Macs and 15 Dell servers
and workstations, each matched on the exact identifier its firmware gives. The
machines outnumber the parts because most vendors publish a footprint for the
product they sell instead of for the chip inside it. Everything else reports
`TODO` beside a note that writes out the command closing it. That status is no
claim that the hardware was free to build. The one open database that covers
processors answers for a chip it does not have by substituting the nearest one
it does. Asked for an Apple M4 Max, it returns an Apple M1 Max, four generations
earlier, with no warning. Those answers are refused by name and never imported.
[`STANDARDS.md`](https://github.com/warith-harchaoui/saggio/blob/master/STANDARDS.md)
has the table, the boundary of every figure and the eight refusals with their
reasons.

**Writes reports that people read.** A pull request gets Markdown. Everyone else
gets a single self-contained HTML (HyperText Markup Language) page that works
offline, in light and dark, in English and French. The page has a panel that
recomputes the model for a different country in the browser and a chart of how
the grid would move the carbon elsewhere. When somebody wants a document,
`md2star` produces Word and PDF, with a title block naming what made them and
the date they were made. The title block also says that this date is not the
date the model last changed. Every known carbon figure is also restated in terms
a reader can feel, with the [Green
Algorithms](https://doi.org/10.1002/advs.202100707) coefficients: tree-months of
sequestration, kilometers in an average car, a fraction of a flight from Paris
to London. The restating gains no confidence. A figure that was open stays open. A
measured one reads `estimated`, because the tree is an average tree.

**Shows the team, not just the project.** `saggio dashboard` renders every
committed cost model on one page. It leads with the one comparison that is honest
across projects — how much of each model is measured, estimated, or still open —
and says plainly that the cost rows, each per its own unit of work, do not
compare with each other.

**Fails your build when a cost drifts.** `diff` compares two models. It fails on
a cost that worsened past a threshold, on a status that weakened and on a
quantity that quietly disappeared.

## Install

```bash
pip install saggio
```

**Linux and macOS.** Windows is out of scope, deliberately and for good. It
publishes no vendor-neutral processor energy counter to an unprivileged process,
no machine-wide processor-time total this package can read and no POSIX
(Portable Operating System Interface) resource accounting for a child. This
package's whole proposition is that each number states how far it can be
trusted. It should not pretend to support a platform where it could only ever
estimate, so `import saggio` raises there rather than half-working.

Five runtime dependencies, on purpose. [`os-helper`](https://pypi.org/project/os-helper/)
answers every question about the machine and the operating system on both of
them. PyYAML parses the models and the catalogs.
`platformdirs` finds the per-user config directory. Babel carries the Unicode
Consortium's database of how each language writes a number, orders a list and
names a country, so those are read rather than guessed. click declares the
command line. Everything else this package does, it does itself.

Word and PDF need one more thing, only if you want them:

```bash
pip install "saggio[office]"
```

For conda:

```bash
conda env create -f environment.yaml
conda activate env-for-saggio
```

### Completion

The command line completes its verbs, its sub-verbs and the values of every
choice (the four report formats, the two languages, the six catalog kinds). The
completion is click's work, with nothing written here behind it. It stays off
until a shell is told where to get it:

```bash
eval "$(_SAGGIO_COMPLETE=bash_source saggio)"      # bash, in ~/.bashrc
eval "$(_SAGGIO_COMPLETE=zsh_source saggio)"       # zsh, in ~/.zshrc
_SAGGIO_COMPLETE=fish_source saggio | source       # fish
```

## Use it

```bash
# Start from a worked example, or from a scaffold with everything left open.
saggio init --template annotated -o cost_of_running.yaml

# Check it against the schema and the honesty rules.
saggio validate cost_of_running.yaml

# Read a repository and write a model for it.
saggio audit . --country FR -o cost_of_running.yaml

# Read it, then run a capped slice to measure what it really costs.
saggio audit . --country FR --run -o cost_of_running.yaml

# What would this cost on an H100, from a measurement taken on a 4090?
saggio audit . --country FR --run \
    --source-accelerator RTX-4090 --target-accelerator H100

# Measure one command of your own.
saggio measure -- python train.py --steps 100

# What is this machine? Does the catalog know its parts?
saggio machine

# Turn the model into something a person reads.
saggio render cost_of_running.yaml -f html -o report.html

# Fail the build when a cost has drifted.
saggio diff main.yaml branch.yaml --threshold 10
```

The library is the same thing without the printing:

```python
import saggio

result = saggio.audit(".", options=saggio.AuditOptions(country="FR"))
print(result.report.summary())
print(saggio.render_markdown(result.model))
```

[`EXAMPLES.md`](https://github.com/warith-harchaoui/saggio/blob/master/EXAMPLES.md)
is the cookbook.
[`MEASURING.md`](https://github.com/warith-harchaoui/saggio/blob/master/MEASURING.md)
lists which counters this machine will let you read and what each of them
covers.
[`GALLERY.md`](https://github.com/warith-harchaoui/saggio/blob/master/GALLERY.md)
shows the audit of nanoGPT, Whisper, DINOv2, FastAPI and Airflow with the files
committed beside it.
[`docs/api.md`](https://github.com/warith-harchaoui/saggio/blob/master/docs/api.md)
lists every name `import saggio` gives you.
[`docs/`](https://github.com/warith-harchaoui/saggio/blob/master/docs/README.md)
maps the rest.

[`ANALYSIS.md`](https://github.com/warith-harchaoui/saggio/blob/master/ANALYSIS.md)
is the investigation behind the division of labor above. It sets out what static
and dynamic analysis have been shown to deliver for complexity and for
consumption, which part of it belongs here and which part is refused and why.

## Running your code and what that means

Measuring what code costs to run means running it. There is no sandbox here and
none is pretended: your repository under study executes as you, with your
permissions and your network access.

Consent is therefore explicit, asked for once and recorded where you can
find and revoke it:

```bash
saggio consent grant
saggio consent revoke
```

Without it, `--run` does nothing and the audit proceeds on reading alone. A
session with no terminal is refused rather than defaulted, so a build server can
never agree on your behalf.

Three things make that a decision rather than a formality. The terms are
**printed before anything is recorded**, by `consent grant` as well as by the
audit's own question, because a yes to terms nobody displayed is not a yes. They
are printed **in your language**, because somebody who cannot read them has not
been asked. The record also states **which terms** were agreed to and in which
language they were read. If the wording is ever edited you are asked again, with
a line saying why.

## What it never does

This package never puts a number in a file that nobody chose. The country is
stated by a person or inferred from the machine's timezone and labeled as an
inference; it is never read off a locale and written down as fact.

It never parses a pricing page, nor asks a model what one says. With
`--fetch-prices` it reads rates from sources published *as data* and records
which model the code names and on which line. It stamps every rate with where
it was read and when. A rate from the vendor's own price API and a rate from
somebody else's transcription are both `estimated`, so each one also holds a
`source_kind` saying which it is; the drift gate fails when that weakens.
Without the flag nothing reaches the network and the price stays open, pointing
at the page where the current number lives.

It never lets a language model supply a number. A local model, when you have one
running, is asked what shape of work your repository does and nothing else. Its
answer is labeled with the model's name and marked low confidence. Every number
comes from a file you can open or a counter you can read.

It speaks your language; it also says where that stops. `--language fr` is on
every verb and on every HTTP (HyperText Transfer Protocol) route that answers
with prose, so the validator's findings, an inventory placement's reasoning, a
report's headings, the notes an audit writes and the question it asks before
running your code all come back in it. Figures are written the way the language
writes them: `17.4 W` in English, `17,4 W` in French. Four hundred sentences
live in translation files; adding a language is those files and no code.

The language support stops at two limits, both measured. A model keeps the
sentences it was written with, so a model audited in English renders in English
however you ask for it, since **51% of a static report's text** comes from the
file itself. The language button on an HTML page switches only the page's
furniture, **6.8%** of it, because the rest is prose the renderer composed
server-side. Ask for the report in a language instead and **30.0%** of it comes
out French, a share that grows with the catalog. Contract tests recompute all
three figures from the report they describe, because a number in a sentence goes
stale without lying.

It also never counts what it cannot count. Making the hardware, the people, the
office: all of it is listed in the report as excluded, because a footprint that
quietly leaves out the largest term is worse than no footprint.

Idle capacity is the one that changed its answer. When the power is a nameplate
rating it really is excluded, as the report says. When the power was read off
this machine's own counters it is **inside** the figure — a counter meters
hardware, not processes, so whatever else the machine was doing is in there —
and the report says *that* instead, with the baseline the machine was drawing
beside it. An exclusions list that read the same either way would be false in
one of the two cases.

It never watches continuously. Every figure here is *per unit of work* and a
daemon has no unit of work. A daemon would have to split a stream across
whatever happened to be running. This package measured that attribution to be
the least reproducible of three, with a range of 67% to 190% across five runs
against 8% to 49% for the metered total. A number whose spread cannot be bounded
has no way to state how far it can be trusted, which is the one thing every
number here is for. `saggio measure` runs a slice you chose and stops.

It reads a vendor's product carbon footprint (PCF). The sentence above does not
contradict this: the same rule reaches opposite answers. A PCF states a figure
*and says what the figure is of*, while an invoice states a total and leaves the
split to whoever wants one. `saggio catalog read-pcf <url>` therefore reads the
document, shows the sentence it took the number from and the line it took the
divisor from, prints a draft row and stops. It writes nothing. Where the
document gives a figure for a baseboard and never says how many accelerators the
board holds, it **refuses** instead of dividing by a number nobody wrote down. A
catalog row is a claim somebody makes. The person making that claim is the one
who can be asked why.

It never reads your cloud invoice. A bill states money for an account over a
month. Splitting that money across units of work needs a key nobody publishes,
which an importer would have to invent. You are free to read the figure yourself
and record it: a quantity takes `source_kind: stated` for that case. A figure a
human took off the vendor's own invoice has **better** provenance than the
`aggregator` tariff the catalog would otherwise use.

## Where the numbers come from

The method is [Green Algorithms](https://doi.org/10.1002/advs.202100707)
(Lannelongue, Grealey and Inouye, 2021): power multiplied by time is energy,
energy multiplied by a grid intensity is carbon, energy multiplied by a tariff
is money, energy multiplied by a water usage effectiveness is water.

One distinction is kept that is easy to lose. The machine draws one amount; the
building draws that amount multiplied by its power usage effectiveness. Carbon and
money follow the building, because that is what the meter counts. Water follows
the machine, because water usage effectiveness is defined per kilowatt-hour of IT (information technology)
load and using the building figure would count the cooling twice.

Hardware wattages, grid intensities, tariffs and datacenter overheads live in
[`saggio/data/`](https://github.com/warith-harchaoui/saggio/tree/master/saggio/data), one row each with its source and its
date. A missing row is a normal outcome. The tool names the one it lacks:

```bash
saggio catalog list gpu
saggio catalog add gpu H300 \
    --source-url https://www.nvidia.com/... --retrieved-date 2026-09-12 \
    --field tdp_w=800 --field peak_bf16_tflops=2400
saggio catalog freshness   # exits 1 when a number has gone stale
```

A row cannot be added without a source and a date. That rule is what keeps the
catalogs worth trusting.

## How it is put together

```
model/      What a cost model means: the taxonomy, the quantity, the dimensions,
            the schema, the validation. No I/O, no network, no subprocess.
catalog/    Sourced facts about the world, with the rule that a row without
            provenance does not enter.
estimate/   Facts and measurements into numbers: the machine, the deployment,
            the Green Algorithms chain, the projections.
analyze/    What a repository is: reading it, running a slice of it, then asking a
            local model about its shape (never about its numbers).
auditor.py  The whole job, in one function.
diff.py     What changed between two models and whether it fails the gate.
templates.py  The starter models the wheel ships.
report/     Markdown, HTML, Word, PDF.
cli/        Argument parsing and printing. Nothing else.
```

The dependency direction only points one way, so the command line can do nothing a
library caller cannot.

The HTML report's own pieces are authored outside the package, in
[`reporting/`](https://github.com/warith-harchaoui/saggio/tree/master/reporting): the document shell with the tokens the
renderer fills, the stylesheet, the script, the translations. They are a
stylesheet and a script there rather than strings quoted inside Python;
`reporting/sync.py` copies them into the package that ships them, with a test
that fails the build if the two ever drift apart. Copy that trio to render
reports of your own shape.

## Five ways to reach it

One engine, five surfaces, because the person who produces a figure is rarely
the person who has to file it; most readers will never install a Python package.

| Surface | For | How |
|---|---|---|
| Library | A script, a notebook, another package | `import saggio` |
| Command line | A terminal and continuous integration | `saggio audit .` |
| HTTP API | A browser, an internal service, a reporting pipeline | `pip install "saggio[api]"`, then `uvicorn saggio.api.app:app` |
| Agent protocol | Asking in your own words, in your own language | `uvicorn saggio.api.mcp:app`, tools at `/mcp` |
| Skill | Claude and any agent that reads Agent Skills | [`skills/saggio/`](https://github.com/warith-harchaoui/saggio/blob/master/skills/saggio/SKILL.md) |

<p align="center">
  <img src="https://raw.githubusercontent.com/warith-harchaoui/saggio/master/assets/readme-surfaces.svg" alt="Five surfaces (a Python library, the command line, an HTTP API, an agent protocol and an Agent Skill) all call the same public functions, so each returns the same model, the same rules and the same report. No surface does what the library cannot. The HTTP surface runs nobody's code." width="900">
</p>

Everything in the left-hand column ends in the same call. That is the rule
rather than a description of the current state: a surface that could do
something the library cannot would fail a test.

Every one of them is an adapter over the same public functions, a rule the tests
enforce. A surface able to do something the library cannot would hand one caller
a capability every other caller is locked out of. The HTTP surface runs nobody's
code, because over a network there is nobody to ask for consent. It clones a
repository only where the operator allowed it.

[`USING.md`](https://github.com/warith-harchaoui/saggio/blob/master/USING.md) is
the whole of it: what each surface is for, what none of them may do and how to
add a sixth.

## Contributing

[`CONTRIBUTING.md`](https://github.com/warith-harchaoui/saggio/blob/master/CONTRIBUTING.md) has the details. The short version: add a
catalog row with its source and its date, or a test that pins a behavior you
care about. [`CODING.md`](https://github.com/warith-harchaoui/saggio/blob/master/CODING.md) is the style this repository is written in.

```bash
pip install -e ".[dev]"
pytest          # 1000+ checks, including every example in every docstring
ruff check .
ruff format --check .
```

## For whoever has to file the number

A cost model answers what one unit of work costs. A greenhouse-gas inventory asks
whose emission it is and under which scope it is declared. The answer turns on one
fact the model already states: who operates the machine. `saggio scopes` prints it.
Every report repeats it.
[`INVENTORY.md`](https://github.com/warith-harchaoui/saggio/blob/master/INVENTORY.md)
sets out what that gives an assurance provider, what the scope 2 figure here is and
is not, plus the six things it does not cover.

## Related work

[`LANDSCAPE.md`](https://github.com/warith-harchaoui/saggio/blob/master/LANDSCAPE.md) places this alongside CodeCarbon,
Green Algorithms, Scaphandre, PowerAPI, Cloud Carbon Footprint and the rest of
the field, saying honestly where each of them is the better tool — plus the
tools a sustainability team already has, which answer a different question
entirely.

## The name

*Saggio* is Italian for the assay of a metal. You draw a sample, determine its
fineness, then stamp the result with who determined it and when. As a noun it
also means an essay. As an adjective, it means *judicious*. This tool works in
all three senses: it draws a capped sample of a real run, reports how well
founded each number is, then records where every figure came from and on what
date somebody read it.

## Citing saggio

GitHub's "Cite this repository" button reads
[`CITATION.cff`](https://github.com/warith-harchaoui/saggio/blob/master/CITATION.cff).
For LaTeX, [`CITATION.bib`](https://github.com/warith-harchaoui/saggio/blob/master/CITATION.bib)
holds the same reference:

```bibtex
@software{harchaoui_saggio_2026,
  author  = {Harchaoui, Warith},
  title   = {saggio: what it costs to run your code, per unit of work},
  year    = {2026},
  version = {1.7.0},
  license = {BSD-3-Clause},
  url     = {https://github.com/warith-harchaoui/saggio},
  note    = {Python package, \url{https://pypi.org/project/saggio/}}
}
```

## Licence

Berkeley Software Distribution, [BSD 3-Clause](https://github.com/warith-harchaoui/saggio/blob/master/LICENSE). Warith Harchaoui, Ph.D.
