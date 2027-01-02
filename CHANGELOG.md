# Changelog

[🇫🇷 JOURNAL.md](JOURNAL.md) · 🇬🇧 English

This project follows [semantic versioning](https://semver.org/). The cost-model
schema is versioned separately, in its own `schema_version` field: within a major
line it only grows, so a model written today keeps validating against every later
release of that line.

Every initialism below is written out in [GLOSSARY.md](GLOSSARY.md). This file is
appended to and read newest-first, so an initialism's first use is in the oldest
entry at the bottom — the one place a reader starting here will never reach, which
is why the vocabulary is one click away instead.

## 1.8.0 — 2027-01-02

### A frozen Mac counter no longer charges one run with hours of energy

On macOS 27.2 the processor's energy counter freezes, then pays out its whole
backlog in one step. A five-second run that met this step was reported as drawing
23,216 W. Before each run, saggio now checks for half a second that the counter
is moving. The same check follows the run. When the counter stands still, saggio
gives the reason instead of a power figure.

### The tariff refresh works again with Chrome 159

`saggio catalog refresh grid --column price` renders the tariff page in a
headless browser. On macOS, Chrome 159 prints the whole page and exits, but one
of its helper processes holds the output open for minutes. Until now, saggio
waited for the output to close. After 90 seconds the refresh gave up and told
the reader to install Chrome. The browser now writes into a file, which saggio
reads only when the page is complete. Any process the browser left running is
stopped. A missing browser and an incomplete page each have their own message.

### Electricity prices for the fourth quarter of 2026

The tariffs move from the third quarter to the fourth. Romania rises by 6.9%,
from 0.233 to 0.249 USD per kWh. In the other 37 countries, prices move by less
than 3%. Ember's carbon intensities and the time zones, re-read on the same day,
have not changed.

### `measure --into` updates the manufacturing carbon

`embodied_carbon` divides the hardware's footprint by its lifetime, times the
runtime. A fold measured the runtime but left this row as it was, so it kept a
`TODO` the measurement had just closed. It is now recomputed with the other costs.

### Each field's status, from audit to ceiling

[`TRUST.md`](TRUST.md) takes the fields of a model one at a time. It gives the
status each starts with after `saggio audit`, the step that raises it, then the
highest status a command reaches for it. The water pages now count the power
plants' water as `water_generation`, which they had left out.

### A local catalog row can be offered upstream

`saggio catalog offer KIND KEY`, run in a clone of saggio, inserts a row of your
local catalog into the matching file under `saggio/data/`. The file's comments
stay in place. The row is committed on a branch of its own, under your git
identity. Only `--submit` pushes the branch and opens the pull request with
`gh`. CONTRIBUTING.md no longer says that no verb reads a product carbon
footprint: `saggio catalog read-pcf` drafts a row and writes nothing.

### saggio is citable

`CITATION.cff` feeds GitHub's "Cite this repository" button. `CITATION.bib`
gives the same reference for LaTeX. A test holds both to the shipped version.

## 1.7.0 — 2026-12-31

### The tree is walked through os-helper

The detectors read the tree through `osh.recursive_glob`, dot files included, in
the order the file system lists them. On saggio, os-helper and standpoint, the
findings match those of the old walk.

### Each module logs under its own name

A message now comes from `saggio.cli.commands` or `saggio.catalog.pricing` instead
of `os_helper`. It still prints where it printed before. saggio runs its commands,
downloads its pages and looks for its programs through os-helper (`system`,
`http_request`, `which`, `temporary_file`). The dependency becomes
`os-helper>=5.2.0`, with no upper bound. Both Ember requests stay on the standard
library: the API's URL holds the key, which an error message from os-helper would
quote, while the yearly file is parsed as it downloads.

### A Python under Rosetta is no longer taken for an Intel Mac

The energy counters asked the processor architecture whether the chip was Apple
Silicon. A Python built for Intel and run through Rosetta answers x86_64, so it was
told it ran on an Intel Mac. os-helper's `apple_silicon()` reads the chip instead.

## 1.6.1 — 2026-12-30

### os-helper answers the file and platform questions

saggio now asks os-helper whether a file or folder exists, how large a file
is, which system it runs on and where a temporary folder goes. The dependency
is `os-helper>=4.3.0,<5`. The CI used to install 2.10.0, which lacks these
functions. A few calls stay in the standard library on purpose: the platform
guard that runs before anything is imported, the consent fingerprint and the
architecture check, where `platform.machine()` answers without starting
`system_profiler`.

### The CI runs on this machine

The pre-push hook runs the workflow's own steps from a clean checkout of the
commit and refuses the push when one of them fails. GitHub Actions no longer
runs. A green run shows on GitHub as the commit status `local CI / checks`,
with its test counts.

### The prose reads plainer

Every document went through the rewrite chain of unllm, the changelog
included. No comma stands before "and" outside quotations. Dashes became
commas, colons or full stops. Long sentences were split. English text uses
American spelling. Identifiers keep the names they had. The glossary
gains the project's own vocabulary, with a first architecture decision record
on the two languages.

## 1.6.0 — 2026-12-27

### Measuring a watt against things a reader knows

MEASURING.md gains a figure on a logarithmic axis. It puts the H100 and the T4
of the hardware catalog beside a horse, a human body, a nuclear reactor and
every data center on Earth. Each bar names its source. The horse draws 11 kW,
the peak measured by Stevenson and Wassersug in 1993, where the slide this
replaces gave it 40 kW.

### A French help page is French down to its frame

`saggio --language fr … --help` printed French sentences inside an English
frame: "Usage:", "Options", "Show this message and exit.", the exit codes, the
template descriptions and a dozen closing notes. Click looks up its own words
through gettext. saggio ships no translation for them. The frame now comes from
the message catalog like everything else, with the French colon and semicolon
spacing.

### A first run says what to do next, once, in its own language

`saggio init -o FILE` now prints the command that checks the model it wrote.
Logged at the info level, the hint showed only under `-v`. A missing model is
reported once instead of twice, in the language asked for, with the
`saggio init` command that writes one. A first audit no longer asks for a
refresh of the wattage and the PUE it copied from the catalog: the validator
holds each to its catalog's own window, a year, where a tariff keeps the
90-day mark.

### The grid's losses are counted, apart from the electricity bought

saggio now counts the emissions of the electricity lost in the lines and
transformers between the power plant and the meter, as a new dimension,
`carbon_grid_losses`. They stand beside `carbon` instead of inflating it: the
GHG Protocol files them under scope 3 category 3, fuel- and energy-related
activities. The loss rate is the World Bank's indicator EG.ELC.LOSS.ZS, which
republishes the International Energy Agency's statistics with theft included for
the 38 catalog countries. A run's carbon grows by 6.9 % in France. In the
United States it grows by 5.6 %, in India by 17 %.
`saggio catalog refresh grid --column losses` re-reads the rate, as
`--column all` now does. The model shows the ratio as
`assumptions.grid_loss_ratio`, in kilowatt-hours lost per kilowatt-hour
delivered.

### The expiry notice counts each column against its own window

`saggio catalog freshness` announced a grid row as expiring in 25 days when
its carbon had 31 left. The water, good for a year, was older, but the notice
measured it against a month. The gate that fails the build counted right
throughout.

### The power plants' water is counted, beside the data center's

A new dimension, `water_generation`, counts the water that power plants
evaporate to generate the electricity a run draws. It is often larger than the
cooling water of the data center itself, which `water` keeps counting. It
multiplies the building's energy by a factor per country, read from the World
Resources Institute's 2020 table: 3.67 L/kWh in France, 3.13 in the United
States, 18.6 in Brazil, whose dams lose water to evaporation. Thirty-two of the
catalog's countries are covered. The other six, among them Singapore and the
United Arab Emirates, stay `TODO`. The model also shows the factor itself as
`assumptions.generation_water_intensity`.

### Scaleway is a known provider, with its Paris AI hall apart

`--provider scaleway` applies the fleet's 2024 PUE (power usage effectiveness)
of 1.37, as Scaleway publishes it. Water stays open for the fleet, because
Scaleway gives one water usage effectiveness per hall, from 0.00002 L/kWh to
1.64, without an average. `--provider scaleway-par2` is DC5, in zone fr-par-2,
where the rented H100s run: PUE 1.25 and 0.25 L/kWh, because that hall cools
with water sprayed into outside air.

### A Mac whose processor counters froze is refused, not read as 0 W

On macOS 27.2 the power manager's energy totals stopped moving while the
graphics counter beside them kept counting. Over a run, the difference came back
as 0 J for the processor cores. A calculation running them flat out was printed
at 0 W. A processor that drew exactly nothing now makes the reading
absent with its reason. The availability probe now takes its two samples a
quarter of a second apart, long enough for a healthy Mac's idle cores to register.

### No upper bound on Python any more

`requires-python` was capped at `>=3.10,<3.14` with no recorded reason, which
refused every newer Python at install time. It is now `>=3.10`, in
`pyproject.toml` and in the conda `environment.yaml` alike.

### Forty-eight machines with a footprint and four read without one

The `machines` section ships its first rows: 33 Apple Silicon Macs from
Apple's product environmental reports, plus 15 Dell PowerEdge servers and
Precision workstations from Dell's product carbon footprints. Each row is the
manufacturing phase of the maker's own figure, usually its total times its
production share, with the configuration and the arithmetic written in
`embodied_scope`. Three Macs were left out after reading, because their
report ties the production share to its phase only by a chart's color. The
PowerEdge R750 was left out too, because its two Dell sheets disagree on the
total by a factor of two. The Max and Ultra Macs stay `TODO`; Apple gives
them a total and no phase split.

### A machine is allowed an open footprint that says how to close it

The embodied `TODO` used to say a footprint was missing and stop. It now gives
the two places one can go, with the command written out and this machine's
names filled in: the model in front of you
(`assumptions.hardware_embodied_carbon`), or the catalog every later audit
reads (`saggio catalog add cpu apple-m2-max ...`). Where the firmware names the
product, it also offers the whole-machine route, because Apple, Dell, HPE and
Lenovo publish footprints for the products they sell far more often than for
the chips inside them.

That route is new. The hardware catalog has a `machines` section, matched on
the identifier the firmware gives (`sysctl hw.model` on a Mac,
`/sys/class/dmi/id/product_name` on Linux), exactly and never by resemblance.
The embodied assumption reads it after the accelerator and before the
processor. `saggio machine` prints the identifier and the row it matched.

`saggio catalog add` with only `embodied_*` fields now files the link and the
date as the footprint's own, `embodied_source_url` and
`embodied_retrieved_date`. It leaves a known row's datasheet source alone.
The overlay merges column by column, so the footprint's link used to replace
the source of the wattage beside it.

### No Mermaid left: the analysis page shows a drawn figure

`ANALYSIS.md` and `ANALYSE.md` described their two families of analysis in a
Mermaid block, which the website then had to swap for an SVG because its
renderer needs a headless browser that had stopped closing on the build
machine. The SVG is now the figure itself, in `assets/`, in both languages,
checked by `sprezzature-figures check` in light and dark: one drawing instead of
a diagram source and a copy of it.

### A report opens in the language it was written in

A report rendered with `--language fr` opened half in English for anyone whose
browser was set to English. Its script followed the browser or a choice
remembered from another report and rewrote only its own labels. The renderer's
sentences stayed French. The same happened the other way round. Now the page
opens in its own language, which `<html lang>` finally states instead of always
saying `en`; the button still switches the labels. The team dashboard had the
same `lang="en"` and is fixed with it.

### The front page shows the report before it describes it

`README.md` and `LISEZMOI.md` open on a picture of the web report for one of
the bundled examples, in the reader's language and theme, then say in four
lines what a run gives you and how to try it, with a list of the sections
below. `assets/make_readme_report.py` takes the four pictures by rendering the
example with the package and photographing it in a browser, so they are
regenerated rather than retouched.

### The film's tools are a development requirement, not a dependency

`film/requirements.txt` lists what rebuilding the film needs from the Python
Package Index and `requirements-dev.txt` pulls it in. `requirements.txt` and
the `dev` extra continuous integration installs stay free of Sprezzature. The
film's README says what pip cannot bring: the suite's generator and its
licensed music.

### Nine footprints instead of eight, plus the six that looked close enough to be the tenth

The embodied catalog was searched again for every accelerator and processor it
lacks a footprint for. One row came of it. `H100-SXM` now holds 164.0 kgCO2e,
NVIDIA's 1,312 for the HGX H100 baseboard divided by its eight GPUs. The
document and the division are those of the `H100` row, because the summary's
own specification table names its part as "8x NVIDIA H100 SXM", 80 GB each,
which is that row exactly. The contract test that checks the division now runs
on both keys.

Everything else stays `TODO`. `STANDARDS.md` gives the reason part by part.
NVIDIA still publishes only two product carbon footprints. AMD publishes none
for an Instinct accelerator. `A100-40GB` is not the torn-down SXM card,
because detection files a PCIe A100 40 GB under it too. `A100-80GB`, `H200`,
`B100` and `MI325X` are each only a neighbor of a part with a footprint.
Intel's per-processor figures are confidential letters a reader cannot open.
Apple's reports cover a whole Mac. Boavizta, asked again for the eight
processors it was refused on, gave the same eight answers.

### Water, which the documentation had already fixed and the code had not

`STANDARDS.md` has said since the Commission's first assessment under Article 12
that for a self-run room inside the Union,
*"On-premises publishes no water
usage effectiveness"* is no longer true: the
Union-wide average is in the catalog as `on-prem-eu`. The code never knew.
Nothing in the package read that row or pointed a reader at it. A French room
got the same bare `TODO` as a room in a country with no reporting duty at all. A
page claiming a fix while the engine skips it is the drift this repository
exists to refuse. The repository had that drift.

The grid catalog now holds `in_european_union` on its sixteen Member States. The
water refusal names the row when it applies. **It still does not take it.** A
Union-wide average over the rooms that reported may be nothing like yours, so
the figure is offered and the field stays open. Naming a way out is not walking
through it on the caller's behalf. The flag is membership, not geography.
Britain, Norway and Switzerland are in Europe and get nothing, because the duty
binds Member States. A guess shaped like the continent would have been plainly
wrong.

### A year with a thousands separator, in every report the package wrote

`i18n.number` groups the whole part of a figure. Its docstring names the hazard
precisely:
*"A blanket substitution over a report would have rewritten
dates, schema versions, dotted field paths and URLs; this is called on the
digits and on nothing else — audited call site by call site before the grouping
was added, because a year grouped as `2 025` is the exact failure that docstring
warns about, and no caller passes one."*

One did. `measurement_rows` ends in a catch-all for every scalar field it has no
special handling for. `measured_on` arrives through it, so `2,026-10-19`
appeared in every rendered report. Reading the call sites could not have found
it, because the key that breaks is not written there. The measurement block
supplies it. The separator is now applied to numbers and to nothing else.

### The eleven examples and what regenerating them does not do

Re-rendering a report does not refresh the sentences stored in a model. `render`
formats what is stored. A note was written into the model when it was audited,
so the water refusals in `examples/` still read as they did before the European
row was reachable. Running `saggio render` over all eleven changed only a
thousands separator and one column label.

The note is therefore refreshed in the models themselves, taken from the engine
rather than retyped, so there is one source for the sentence. Ten models carry
the European hint now; `uncertainty.yaml` has no water field at all, being the
interval demonstration.

That lengthened an English sentence stored in every model, which moved three
figures the documentation quotes about itself. The contract tests caught all
three. A report's switchable share went from 6.9% to 6.8%, the share supplied
by the model file from 50% to 51% and the French share of a report asked for in
French from 30.4% to 29.9%. The first and third moved the wrong way for a real
reason. Text recorded in a model stays as it was written, so adding English
prose to a model makes a report slightly less translatable. Worth knowing
before the next note is written.

### `WATER.md` and `EAU.md`: why liters, when the water is neither lost nor spoiled

Water was the one dimension nobody had explained. The two objections a careful
reader raises are both correct. Cooling water is not destroyed: it evaporates
and falls again as rain. It does not come back undrinkable either, since the
evaporated share leaves as pure vapor (a distillation) while the salts stay
behind.

The page concedes both and says what the number measures: **relocation, in place
and in time.** The liter is gone from this basin, this summer, for the farm
downstream. It returns over an ocean four days later, which helps nobody who was
queuing for it here. A water figure without a place is therefore close to
meaningless. This package reports the liter and the country and refuses to
weight them by scarcity, because a weighted figure cannot be un-weighted by
whoever reads it next while the unweighted one can always be combined
afterwards.

It also names the part that gets discussed least. The degraded share is the
**blowdown** — the loop bled off because the salts concentrated — and it is
small. The real equity question is at the intake, where a great deal of cooling
water is drinkable municipal supply treated at public expense. Read the ratio as
*how much water this room moved*, never as *how much water this room ruined*.

One trade goes unmentioned: a room with a very low water figure may simply be a
dry-cooled room paying the bill in electricity instead. A water number read
alone rewards exactly the wrong design, which is why this package never shows
one without the energy beside it.

Four absences are named instead of being quietly scoped out: the water used to
generate the electricity, scarcity weighting, thermal load returned to a river
and the water embodied in making the hardware.

### The film, recut to eight beats, with the two lines it is now built around

The film was nine scenes describing a mechanism. It is eight now, eight beats
instead of topics: the opening punchline, what the thing is, the problem, the
solution, the one rule nobody else enforces, the best example of it working,
what to do next and the closing punchline.

Both punchlines are lifted from prose the package already defends itself with
rather than written for the camera. The opener — *any tool will give you a
number; this one will tell you when it has no business giving you one* — is the
refusal machinery said out loud. The closer — *a figure that refuses to exist is
worth more than one that was invented* — is the last section of `LANDSCAPE.md`,
tightened.

**The best example is a failure, which is the only kind of guarantee worth
filming.** The new sixth scene puts `examples/uncertainty.yaml` on screen: a
sourced French grid intensity that is still only good to a fifth either way,
with the carbon figure that is consequently not allowed to be a single number.
Deleting the interval makes the model stop validating, as the narration states.

The call to action now asks for the two things it actually wants: the page and
a star on the repository. Both are on screen and both are spoken.

As before, four gates hold it. All four are green: 14 of 14 claims verified
against the files that decide them, no undeclared number on screen in either
language, no hard prose findings in either language and the
problem-then-solution-then-secret-sauce ordering recognized. The two figures of
the example scene are checked against `examples/uncertainty.yaml` itself, so the
film cannot go on quoting an interval the model no longer holds.

**The French cut was a translation and the gate that says so cannot say so
here.** `make-film calque` scores how far one language cut corresponds to the
other and reports a suspicion above 0.75. It scored this film 0.86, which looks
damning until the input is read. The measure compares, position by position, how
many sentences a line holds and which numerals it has. This film's narration is
already split one sentence to a line with no numerals anywhere (26 of 27 English
lines and 25 of 25 French ones reduce to the same `(1, ())`). The gate was
comparing two near-constant sequences, which is the escape its own documentation
names: *a film whose lines are each one sentence with no numbers will score high
and may be perfectly composed.* The score was therefore set aside and the French
was read instead, which is what the gate asks for anyway.

Reading it found three things the score could not have. `relisible` is a
transparent coinage instead of a dictionary word. `relu en pull request` says
the same thing in ordinary French. `le modèle ne valide plus` puts a transitive
verb to work with no object, tolerable in speech and wrong in a narration the
captions also print, where the model does not validate anything but fails
validation. *Ni cerner la réponse plus étroitement qu'eux* is an English
elliptical fragment wearing French words, where French wants the `ni … ni …`
correlative. The cut is rewritten: `relu en pull request comme le reste`,
`le modèle ne passe plus la
validation` and
`il ne peut ni surclasser le plus faible de ces chiffres-là, ni
cerner la réponse de plus près qu'eux`.
The French film is 92 seconds now instead of 89.

The rewrite's first draft introduced four `, et` constructions, which the prose
gate names and refuses. They were removed instead of argued with. Both tracks
come back with no hard findings.

The caption audit's numbers are re-measured rather than re-asserted. The ceiling
is now derived instead of chosen: the English cut averages 15.5 characters a
second and peaks at 16.6, inside the audit's default 17. The French averages
17.7 and peaks at 19.9, which is what `--cps 20` is for. At 17 the audit reports
forty-seven findings over fifty-five cues.

### A render that spliced two films together and looked like one

`render_film.py` skipped any frame already on disk, so a render that died at
frame 900 resumed at frame 900. That is sound only while the page is the same
page. The code never read that second condition. Re-rendering the recut French
found 2139 frames from the previous cut and shot only the 63 the longer cut had
added. It assembled all 2202 into a film that played and had a plausible
duration, yet showed the previous script for its first eighty-nine seconds. It
announced this in plain sight (*63 frames taken, 2202 on disk*) and nothing
treated it as an error.

Nothing downstream could have caught it. Every gate here reads the composition
or the spec; none of them reads the pixels. It surfaced only because a poster
frame pulled at a timecode inside the example scene came back showing the call
to action.

The frames are now stamped with a hash of the composition they were taken from
and dropped when it changes. Resuming an interrupted render still works, because
an interruption does not change the page.

### Two refusals, re-read, both wider than they needed to be

`LANDSCAPE.md` listed two ideas taken from other tools and declined. Pushed on
them, both turned out to be one narrow thing that genuinely cannot be done
hiding inside a broad thing that can.

**A quantity can carry an interval.** `low` and `high` beside the value, which
is the shape EcoLogits reaches for when the model behind a closed interface has
an unknown size. The rule that justifies it is the one the status already had,
applied to precision: **a derived value may not out-resolve the numbers it came
from.** A carbon figure computed from an intensity known within a fifth is not a
single number. Writing it as one is now an error. The bound is found by walking
the corners of each input's interval through the arrangements the validator
already uses to recompute the value. Finding it needs no new arithmetic and no
new unit rules. Wider than the inputs force is a modeling judgment and passes;
narrower is a claim nobody earned.

What stays refused is the narrow part: a bundled table of provider energy
regressions, which is only honest while somebody keeps it current.

**The pedigree matrix is implemented.** Five indicators, each scored one to
five (how reliable the source, how complete, how recent, how close in
geography, how close in technology), combine into the square of a geometric
standard deviation, which gives the interval. The transformation table and the
formula are published (Frischknecht and Jungbluth 2004, pages 46 and 44) and
are implemented exactly as published; `saggio/model/pedigree.py` cites both. A
unit test holds every cell against a second copy typed from the paper, because
two copies that must agree is how a typo is caught.

The refusal that was general is now specific and smaller: `basic_uncertainty`
must be stated. In the source it comes from a table indexed by kind of
industrial flow, whose rows do not describe these dimensions. Without it the
scores produce no interval at all, which the report states.

**The source handed over a refusal of its own.** Two cells of the published
table are blank (geographical correlation at four, further technological
correlation at two). A blank is not 1.00: the matrix defines no such mode. A
model that scores one is an error rather than a figure quietly given the benefit
of a doubt nobody extended. That is this package's doctrine, met in somebody
else's paper.

**`examples/uncertainty.yaml`** is a shipped model doing all of it: a grid
intensity scored on the matrix, the interval those scores give and a carbon
figure that needs an interval because its input has one. Take the interval off
and the model fails, which is the point.

Every report shows an interval where one exists, because all four render through
one formatter. The ends are joined by an en dash and carry no words, so the
interval needs no sentence that would have to exist twice and agree with itself
forever.

### Eighteen tools, ten criteria and a column this package comes last in

`LANDSCAPE.md` and `PAYSAGE.md` were read against the field again. Four tools
join the scored table (JoularJX and PowerJoular, CEEMS, Green Metrics Tool and
Eco-CI, Carbonifer) and four more are described without being scored: the AI
Energy Score, Electricity Maps and WattTime, Carbonlog and the FinOps Open Cost
and Usage Specification.

**A tenth criterion, the one this package is worst at.** Every other column asks
what comes out of a tool. The new one asks what the number is *of*: a counter
meters hardware, so whose work does the figure describe? Scaphandre, JoularJX,
Kepler and CEEMS attribute power to a process, a method, a container, a
scheduled job. This package does not. It now scores last for it, tied with three
tools that do not measure at all. The gap was already written in prose at the
bottom of the page and scored nowhere, which is the comfortable way to live with
a weakness.

**What the page took from the others, said out loud.** A new section records
six ideas. One changed the page, since a rating has to say which cohort and
which date it is relative to, as the AI Energy Score does in its own first
lines and this page did not. Another changed what the table measures (the
column above). Two refusals come with their reasons written down: EcoLogits'
`RangeValue`, plus the ecoinvent pedigree matrix, strictly richer than four
statuses, which would need a calibration this package does not have. The last
are one limit now named on a projection and one vocabulary this package will
have to learn when carbon lands in OpenTelemetry.

**The French page now shows a French map.** Both halves had been showing the
same English-labeled positioning map. There are two now, named in their own
languages from the same numbers rather than translated from each other. The
site's two home pages show one each.

**The map's numbers are derived, not transcribed.**
`assets/make_landscape_map.py` reads the star rows off each page and writes the
numeric table `standpoint` is run on, so the map cannot quietly describe a
cohort the page no longer rates. A contract test holds the committed
coordinates to the ratings themselves, not merely to the names.

**One more figure, in both languages.** `assets/make_landscape_figure.py` draws
the four links of the question (what ran, what it drew, what that costs, per
what and how well founded) with the tools that answer each best underneath. The
drawing applies this package's own four statuses to itself: `measured`, `TODO`,
`estimated`, `measured`. The `TODO` is the second link, the point of the
drawing.

**A defect in the figure machinery, found while using it.** `wrap()` broke lines
with `str.split()`, which treats every Unicode space alike, including the
no-break space this package's own `saggio.i18n` writes before a French per-cent
sign and the narrow one it groups French digits with. A line could have broken
at the character written to stop it. The halves would then have been rejoined
with an ordinary space, deleting it. No committed figure carried such a number;
the first French figure to quote a grouped one would have carried the defect.


### Three figures on the front page, each drawn from the file it describes

The two front pages spell out in prose three things that are hard to follow in
prose: where a figure comes from, why a derived figure may not outrank the
numbers it was computed from and why one engine answers through five surfaces.
Each now has a drawing, in both languages, placed in the section that was
already explaining it.

`assets/make_readme_figures.py` writes all six files, for the reason
`make_gallery_figure.py` writes its two: hand-edited translations drift the
first time a row changes and a figure that disagrees with its translation
leaves nobody able to tell which one is right. Cards are sized from their
wrapped text rather than fixed, so the French ones grow where French is longer
instead of clipping.

**Two things are read rather than restated.** The palette comes from
`reporting/report.css`, so the color the figures draw `estimated` in is the
color the reader meets again in their own report. The drawing and the badge
cannot disagree about what a status looks like. The numbers in the derivation
figure come from the model `saggio init --template annotated` writes, through
the package's own `saggio.i18n.number`, so the chain cannot quietly stop
matching the template. `0,1 s` in French follows the same localization rule as
the reports.

**What the derivation figure shows and what it does not.** Its numbers are the
template's; its two `measured` boxes are what a run fills in when this machine's
counters answer, which the template's own power row is not (it is a nameplate
sum and says so). The figure's footer and the caption under it both say which is
which, because a drawing that let the two be confused would be teaching the
wrong lesson about the thing it exists to teach.

**Eight checks, in `tests/contract/test_readme_figures.py`.** Regenerating must
reproduce the committed bytes, so a hand-edit cannot survive. Each page's alt
text must *be* the figure's own `<desc>`, word for word, so neither can be
improved while the other goes stale. The two languages must draw the same number
of boxes and arrows. Every arrow in the chain must match the `derived_from` list
of the quantity it points at, in both directions: an arrow the template does not
state would be an invented derivation and a missing one would show a value
resting on less than it does. Every function named on the engine card must be in
`saggio.__all__`. The five surfaces drawn must also be the five the table above
them lists.

### argparse out, click in, a fifth runtime dependency said out loud

A decision, not a discovery. argparse is in the standard library and therefore
free; click is a fifth runtime dependency and a real cost. What it buys:

- **A mistyped verb names the nearest one.** `saggio vlaidate` answers *No such
  command 'vlaidate'. Did you mean 'validate'?* where argparse answered with the
  list of all thirteen. **Click does this itself**. An override that added it was
  written here, found to be restating click 8.4 word for word and deleted. The
  move bought this feature without this package writing it.
- **Completion**, which this surface did not have at all. It covers verbs,
  sub-verbs and the values of every choice: the four report formats, the two
  languages, the six catalog kinds. Both READMEs document it. It stays off until
  a shell is told where to get it.
- **The verbs are public.** A contract test used to read
  `parser._subparsers._group_actions`, with a comment apologizing that argparse
  offered no public reader and that the alternative was a second hand-maintained
  list of verbs (the thing that test exists to stop). `click.Group.commands` is
  published, so the apology is gone.

Every verb, flag, default and exit code is unchanged. The 1,689 lines of
handlers were not touched: they read their arguments off an object's
attributes and `_verb` builds one from what click parsed.

#### What the move cost and what the gates caught

**Three regressions, all three found by tests rather than by reading.**

1. **Twelve positional arguments lost their help.** argparse listed one line
   each. This surface had twelve written *and translated*: what a `model` is,
   what `before` and `after` mean, that `measure`'s command goes after `--`. The
   gate that refuses wording nothing reaches caught it, since the twelve catalog
   keys went dead the moment the arguments stopped asking for them.

   **The first fix was wrong and continuous integration said so.** `click.argument`
   took no `help=` in 8.4, so a `DescribedArgument` carried it and a
   `DescribedCommand` rendered it. That passed here and failed on the runner,
   which resolved **click 8.5 — where `argument(..., help=...)` is a feature**
   and `Argument.__init__` takes `help` itself, setting the shim's to None. The
   floor is 8.5 now and the shim is deleted — and it is a floor rather than a
   preference: under 8.4 this package does not start at all, because
   `argument(..., help=...)` raises `TypeError` while the commands are being
   declared. It is the second override in this
   move to turn out to be restating click, after the one suggesting a nearest
   verb; the section header is click's own wording, *Positional arguments*.
2. **`--help` came out in English however it was asked for.** Every help string
   comes from the catalog through `say`. A decorator evaluates its arguments at
   import, so declaring the commands at module level froze all of them in the
   authored language. `build_cli()` is a function for that reason, called inside
   the language context on every run, which is what `build_parser()` did.
   Measured, because rebuilding per invocation sounds expensive and is not: **0.36
   ms a build against a 240 ms startup** dominated by imports, with startup
   unchanged at 0.24 to 0.25 s.
3. **`main` stopped raising and started returning.** Under argparse a usage
   error and `--version` exited from inside the call, so four tests were written
   as `pytest.raises(SystemExit)` and the `-> int` on `main` was untrue for
   exactly the paths a caller most wants an integer from. Only `run` exits now.
   The four tests assert the code instead, which is the stronger claim.

#### The count of dependencies was already wrong

Four were declared and all four pages that count them said **three**. Babel
arrived and the declaration grew, but the sentences did not follow. Babel was
not even named in the two that name them. The prose was never compared
against `pyproject.toml`. For a package whose whole argument is that an
unchecked number should not be believed, the number of things it makes you
install was one nobody checked.

Now five, named, with three gates: the written count equals the declared
count, every declared dependency is named where they are counted and **click
is imported under `saggio/cli/` and nowhere else**. That keeps the four others
the whole cost of `import saggio`.

`build_parser()` is gone and `build_cli()` replaces it. The rename is the honest
part: the object is a `click.Group`, so a caller holding one would have found a
different thing behind the same name. `accepts(argv)` is new and public. The
documentation gate parses every command the pages show and the one subtlety that
needs getting right lives there instead of in the test.


### The same hole, in the file that tests for it

The entry below closed the description's French gap. The cases that are supposed
to catch that gap had it too: of twelve firing cases, three were French and all
three were the sustainability wording. Of eight refusals, one was French, again
at the sustainability end (a whole corporate inventory).

The engineer's French was therefore missing from both the thing being tested and
the test, which is why nothing noticed. Four firing cases and one refusal were
added: the engineer's French questions and the nearest wrong one, a cloud bill,
which was refused in English only.

Two gates replace the count that adding anything French would have satisfied.
The first names **four quadrants** (the two ends of an organization times the
two languages) and fails naming the empty one. The second pins that the
nearest wrong question is refused in both languages. The evals have no
1024-character ceiling, so unlike the description there was never a budget
reason for the gap.


### The skill's French loaded for one of its two audiences

The description's own gate says it plainly: this skill is asked one question
from two ends, by an engineer who says *cost per request* and by a
sustainability team that says *scope* and *CSRD*. A description written for
either alone never loads for the other. That gate then required French of the
second audience and never of the first.

Counted: **8 English triggers against 3 French.** Every French one belonged to
the sustainability end (*empreinte carbone de notre service*, *bilan carbone du
numérique*, *un chiffre pour la CSRD ou ESRS E1*). A French engineer asking the
skill's own first question, *combien coûte une requête chez nous*, got nothing.
The two capabilities added most recently (the projection onto other hardware and
the country swap) were English-only, so *combien sur un H100* loaded nothing
either.

Two triggers close both: `coût par requête` and `combien sur un H100`. Thirteen
triggers now, five of them French.

**The reason the French was short is a budget, which is worth a number.**
The ceiling is 1024 characters, past which the frontmatter is not shortened but
refused. The description was at 966 and is now at 1009. A trigger costs about
twenty characters, so **there is no longer room for one**: the next capability
this skill learns needs a trigger that will not fit, which means choosing what
leaves. A test says so, so that it is a decision somebody makes rather than one
they discover through a refused frontmatter.

#### What did not hold, said out loud

The method that found the last defect here did not generalize. Iteration 14
measured a capability against the description and got 33% where the others
scored above 60%. Run again as term overlap over each workflow step, it rated
*Audit the repository* at **9%**, although that is the skill's central
capability and a literal trigger in the description. The overlap was counting
words like *Belgium* and *accident* out of the prose around the step. Term
overlap measures prose incidentals, not reachability. This entry quotes no
number from it.

Reading replaced it: list the asks the body serves, then check each against the
triggers. Reading also killed the first candidate it produced. The catalog step
looked unreachable, since nothing in the description mentions catalogs, vendor
datasheets or a product carbon footprint, until the step's first line said
*when the audit says a device is not in the catalog*. That step is a remedy
inside the workflow, not a thing a user arrives asking for. The description is
right not to trigger on it.


### Fifty-five per cent of what the agent surface said was written for somebody reading the source

The protocol's tool descriptions are generated from the routes' own docstrings,
which is the right design: one text, no second copy free to drift from the
endpoint it describes. It also handed the agent the *whole* docstring.

Over the eleven tools, the measure found **3,398 characters of usable prose inside 7,523 delivered, 45%.** The rest was numpydoc sections and doctests, plus
the protocol's own `### Responses: … Content-Type: application/json` block. For `render_report` the usable share was 22%, two sentences followed by three
hundred and ninety characters of scaffolding.

**The waste is not the defect.** `render_report`'s only worked example read

    >>> out = render_route(RenderIn(cost_model={...}))

— a function and a class that do not exist on the agent's side of the protocol,
where that tool takes `cost_model`, `format`, `language` and `yaml_text`. An
agent that patterns off examples was being shown the wrong shape of call by the
very text meant to teach it the right one. Seven of the eleven named a Python
request class this way.

`agent_prose()` now trims each generated description to the summary and the
prose explaining when to reach for that tool, which is the only thing a caller
choosing between eleven of them needs. The arguments were never the loss: they
reach the agent **typed**, in each tool's own input schema, where `format`
carries `enum: [markdown, html]` and the numpydoc version said `request :
RenderIn`. Trimmed at the protocol rather than at the routes, so the one
docstring keeps serving both readers and neither is handed the other's half.

### Three arguments an agent had to supply with nothing telling it what to put

Found by the same pass, one level down: the descriptions were being fixed while
the schema beside them had holes.

- **`read_catalogue.name`** said `string`. The valid values are a known finite
  set, so an agent had to guess, read the 404 that names them and try again. The
  description is built from `BUNDLED_CATALOGS`, so a catalog added to the
  package cannot leave the sentence behind. Deliberately not an `enum`: that
  would make a wrong name a framework 422 instead of the route's 404, which
  names the ones that do exist.
- **`place_in_inventory.scenario`**: which scenario's costs to place and what
  happens when it is omitted.
- **`read_product_carbon_footprint.document`** wants an `https` link and said
  `string`.

In all three the explanation already existed, in a docstring, which is the one
place the agent cannot see. That is the same shape as the entry above: prose
written for a source reader with the machine-readable surface left bare.

Two gates now hold both. One forbids a doctest, a numpydoc section or a
response block in any tool description. The other refuses any argument an
agent fills that has no description. Both were put to `bites.py` and both
bite.

One figure moved because of this: `USING.md` and `UTILISER.md` counted 209
prose literals where there are now 211, the two field descriptions above. The
gate that recomputes it named the real number, which is what it is for.


### Twelve of sixteen commands died on a narrow output stream, in English too because of the em dash

Measured across eight verbs in both languages, writing to a stream whose
encoding is ASCII: **all eight failed in French and four of the eight in
English.** The
command raised `UnicodeEncodeError` from inside the write and printed nothing
at all — not a truncated report, not a warning, nothing.

The first reading of that was wrong and worth recording, because it was the
comfortable one: *French output breaks on a narrow stream*. The characters say
otherwise. The one that broke `render`, `scopes`, `audit` and
`catalog list` in **English** is `\u2014`, the em dash, which this project's prose uses in both
languages. French merely fails sooner, on its accents and its `œ`. The defect
is not about French; it is about typography this package writes everywhere and
only ever wrote to a stream that could carry it. Under `latin-1` the pattern
holds with a different cast: `œ` falls, the accents survive, the em dash still
takes everything.

This is not an exotic environment. A container with no language set, a wrapper
that exports `PYTHONIOENCODING`, a log collector reading a pipe: any of them
produces it without the operator making a mistake.

The streams now use `backslashreplace`, so an unencodable character arrives as
the escape that names it and the report arrives with it.

**Keeping the declared encoding is the whole decision.** Forcing the stream to
UTF-8 would print the prose correctly far more often, yet it is the wrong thing
to do: `PYTHONIOENCODING=ascii` is something the operator *stated*. Replacing a
stated input with a more plausible one is the defect this package exists to
refuse. `local_timezone_name` was fixed for that same defect two entries ago,
when a stated `TZ` was quietly answered with the machine's own. The escape is
therefore visible and reversible rather than quietly correct. `?` was refused
for the opposite reason. It loses which character it stood for. A report that
cannot be read back unambiguously is the thing being prevented.

Output on a stream that *can* encode the prose is byte-identical to before —
checked, because a safety net that changes the ordinary case is not a safety
net.


### The same defect in the consent gate, which answered a question by writing to disk

The entry below removed a directory-creating side effect from
`overlay_directory()`. Asking where else that shape existed found it once more,
in the one place where failing to answer matters most.

`consent_path()` returns the file that records whether running downloaded code
has been agreed to. It also created its directory on the way out, as its
docstring promised: *the file, with its directory created*. Of its callers,
only one writes (`record_consent`). The other callers only read the file.
`has_consent` is asked **on every run of downloaded code**.

The consent question therefore could not be answered without a write. On a
filesystem that refuses one, the check raised a permission error. **The gate
failed by crashing rather than by reporting that nothing had been agreed to**,
an outcome a reader cannot distinguish from a bug, in the mechanism whose
entire job is to be unambiguous about permission.

`consent_path()` now only names the file. `record_consent` makes the directory
it writes into. A missing file was already the same answer as a file saying no,
so nothing else ever needed the directory to exist.

The test fixture was leaning on the side effect too: it handed out
`consent/decision.json` in a directory that did not exist and let the function
under test create it. The fixture makes its own directory now. The case it
thereby stopped covering (no directory at all) is held by a test of its own.

Both this and the entry below were put to `bites.py`: the new tests fail when
the side effect is put back.


### Asking where the catalog overlay lives created its directory, which killed seven commands on a read-only filesystem

`overlay_directory()` returned the per-user directory that holds local
catalog additions, creating it on the way out. Its docstring gave the
reason: a caller about to write there should not have to check first.

The lookup has two callers. `add_row` writes and creates the directory itself
on the next line, so it never needed the convenience. `Catalog.load` reads and
asks for this path only to look for a file that is usually absent. `_read_yaml`
already answers a missing overlay with an empty mapping. The bundled catalog
stands alone without one. The side effect could serve only the caller that had
already served itself. Meanwhile **the reader was made to write in order to be
allowed to read.**

On a filesystem that refuses the write (a container with a read-only root among
them), the result is no degraded path and no warning. It is a permission error
raised from inside a path lookup, with a traceback. Measured over the eleven
commands tried, **seven died**: `machine`, `scopes`, `render`, `audit`,
`catalog freshness` and `catalog list` for either kind tried. `saggio
machine`,
whose whole job is to report what this machine is, was one of them. The four
that lived (`power`, `validate`, `next`, `consent status`) are the four that
never reach a catalog.

`overlay_directory()` now only names the directory and the writer keeps the
one line that makes it. **Naming a location is not the same act as making
one.**

Worth recording about the method rather than the defect: this was not found by
reading the function. Four consecutive rounds of reading had passed over it.
It was found by running the read-only commands with the configuration
directory locked — the register that keeps producing real defects after reading
has stopped producing them.


### Four locale rules read from a database instead of kept by hand, two of them wrong

Babel is the fourth runtime dependency. The comment in `pyproject.toml` that
said there were deliberately three now says why there is a fourth. Babel ships
the Common Locale Data Repository (CLDR), the Unicode Consortium's database of
how each language writes a number, orders a list, pluralizes a count and names a
country. This package had four of those written by hand.

**Two were wrong and nothing here could have caught either.**

- The space before a per-cent sign in French is the **no-break space**, U+00A0.
  This had the **narrow** no-break space, U+202F, which I had chosen two
  commits earlier on the strength of typographers preferring it for thousands.
  It is right for thousands and the database says so; it is not what the
  per-cent pattern asks for. The two are a width apart and invisible in a
  report.
- The plural rule was two forms and a key saying which one zero took. It is
  right for English and French and wrong for the third language: Polish has
  four plural forms and Arabic six. `plural` now takes the forms keyed by the
  category the database returns, so a language with four needs four keys rather
  than a rule this package invented for two.

**One was out of date rather than wrong.** Thirty-eight country names, of which
thirty-seven agreed with the database. The thirty-eighth read Turkey. The
country asked the United Nations to be called **Türkiye** in 2022, the sort of
thing a hand-kept list never hears about. The thirty-eight keys are gone. The
grid catalog's `name` column stays, because thirty-two of the thirty-eight rows
are still matched to the tariff source by it. The six that are not are named in
`PRICE_NAME_OF_KEY`, Türkiye among them, because the source lists it as Turkey.
The gate that used to pin the English key to its row now pins the *database* to
its row. When it fails, it tells you to correct the row or name it in that map.

**One was simply right**, which is worth recording: the decimal and grouping
separators I wrote agreed with the database exactly, including the narrow
no-break space for French thousands.

#### What came back

A conjunction. `' and '.join` was the only translated conjunction in this
source. I removed it three commits ago in favor of a comma and a sentence shaped
around it, because a conjunction key is the kind of fragment that reads wrong in
the next language. The database has the conjunction *and* the comma rule that
goes with it: English puts a comma before *and* in a list of three and France
does not. The refusal therefore reads `'A100' and 'H100'` again, or
`'A100' et
'H100'`. This package has no business knowing either form.

#### Including the prompts, which is where the answer was no

The question was whether a model should be told how to write a figure. It should
not, because the prompt three paragraphs below where the instruction would have
gone forbids the model to produce any number at all: every figure here is
measured. A decimal separator rule there would contradict it. A test pins the
premise rather than the conclusion (no prompt states a figure), so if one ever
does, the question reopens where it was asked.

What the prompt did take is the language's **autonym**: the name a language
gives itself. `Écris … en français`, not `en French`. The name is read from the
database instead of from a translator who would otherwise have to know how a
third language writes its own name in its own script.

#### What the database does not carry

Collation. `sort_key` is still this package's own and says so where it is
defined: it folds accents, which is right for French and wrong for a language
whose alphabet ends in the letters another one accents. Babel does not implement
collation and the alternative is a much heavier dependency, so this stays
hand-rolled and stays labeled.

Dates and currency stay as they were, which is a choice and not an omission. The International Organization for Standardization's ISO 8601 for
a date and the three-letter currency code of its ISO 4217 for an amount are unambiguous, sortable and checkable. A provenance record wants
those more than it wants *18 octobre 2026*.

The three symbols are no longer in `reporting/i18n.yaml`. The page still carries
them, because the what-if panel recomputes in the browser and has to write a
figure the way the renderer did, so `translations()` adds them on the way out
and a gate refuses a page whose three disagree with the database.

### The thousands separator we never had and four recommendations we already beat

A guide to internationalization in Python (i18n, the numeronym for the word,
counts the eighteen letters between its first and last), read against what this
package does. One of its recommendations named a defect that was measurably
here. The others named problems this package does not have, one of them a limit
of mine that turned out not to exist.

**Taken: grouping.** The guide files it under `babel.format_number` and the Common Locale Data Repository
(CLDR), the Unicode Consortium's database of how each language writes dates, numbers and names. We had simply
omitted it. A French report read `10870,6 s` and `3638 mois-arbre`, with the decimal separator applied and
the grouping rule never written down, the same omission the per-cent space was in the last entry.
`number.group` is the third sibling of `number.decimal` and `number.percent`. It is a comma in English and a
narrow no-break space in French, the convention both the Imprimerie nationale and the International
Organization for Standardization's ISO 31-0 give, which will not let a line break inside a figure. The
browser applies it too. A gate pins that both do.

**Audited before it was switched on**, because a year written `2 025` is exactly
the failure `number`'s docstring warns about: no call site passes a year, a
schema version or an identifier through it. The four-digit figures in a report
that are *not* measurements (`2025`, `7742`, `9000`) are taken from a web
address, a processor's model name and a fixture's. The formatter never sees any
of them. The figures it does see are watts, seconds, shares, ratios, sizes and
counts, which all group.

English groups too, so four tests and two doctests pinned ungrouped spellings
and now pin grouped ones. One of them is worth quoting, because its comment is
the objection: *a reader checking the report against the model needs the figure
the model holds*. They still do — the file holds a float for a machine to read
and the report holds a number for a person to read, which is the ruling already
made about the decimal separator.

The measurement gate from the last entry caught its own figure moving within
minutes: the French share went 30.3% to **30.4%** and the test said so, naming
the new number.

#### What the guide recommends that this package already answers

- **`pgettext(context, msgid)`** — the same word in two senses. Our keys are
  contextual by construction: `column.value` and `whatif.energy` cannot collide
  because they are not the same key.
- **`%(name)s` named placeholders** — so a translator cannot swap arguments. We
  go further: numbers reach a sentence **already formatted, as strings**, so a
  format specification cannot crash inside a translated string. A `%(count)d`
  in a `.po` file is the classic crash gettext does not prevent.
- **`pybabel extract`**, to find the strings nobody translated. We answer the same
  question with gates instead of a report. Every key the code asks for must be
  written, every written key must be reachable and the count of prose literals is
  pinned to what the docs quote. A gate beats a tool somebody remembers to run.
- **`format_date` and `format_currency`** — our dates follow ISO 8601
  (`2026-10-20`) and our amounts carry the three-letter currency code of ISO
  4217 (`EUR`), both from the same standards body as above. For a provenance record that is deliberate and better:
  unambiguous, sortable, checkable. Written down as a choice now rather than
  left to look like an omission.

#### A limit of ours that was a misdiagnosis

`gettext_lazy` answers "fixed at import". This repository has recorded for five iterations
that the web interface's route descriptions are fixed at import because FastAPI builds its
interface description before a language is in force. **Measured: `create_app()` is a
function and calling it under `language("fr")` returns the same English summary**, because
those twenty-nine strings are plain literals that were never passed through `say()`.
FastAPI blocks nothing here.

The real limit is smaller and worth stating correctly: `app = create_app()` at
module scope runs at import and FastAPI caches `openapi_schema` per instance,
so **one app carries one language's schema**. Serving two means two instances,
which is a design decision rather than a wall.

#### Three limits of ours that are real and bite at the third language

With two languages these are not problems yet. They are named so the third does
not meet them by surprise. For one, **pluralization does not follow the
repository's rules** (`plural(count, one, many)` plus a zero-form key is right
for English and French, wrong for Polish's four forms and Arabic's six). Then
**sorting does not either** (`sort_key` folds accents, which is right for French
and wrong for Swedish, where å ä ö sort after z). Finally, **the locale data is
hand-written**: three keys we maintain where the repository has them for seven
hundred locales.

Adopting Babel as a *locale-data* dependency (plural categories, grouping,
collation) without touching the catalog or the gates is the move if a third
language arrives. With two, hand-rolled is correct and the gates are the
valuable part.

### Three figures the docs quoted, remeasured with the method written down

`README.md` said a model file writes **48%** of a static report and that asking
for one in French gives **29.4%** of it in French. `USING.md` and `i18n.py` said
an audit's prose is **709 literals across 51 modules**. All three were dated
2026-10-19 and therefore not false, yet all three had moved under four rounds of
work with nothing watching them. A dated number goes stale without lying, which
is the quietest way for a page to stop being true.

Each is now defined in `tests/contract/test_languages.py`, recomputed there from
the report it describes and compared against the number the page quotes. The
gate fails naming the real figure, so correcting a page is a copy-paste rather
than an investigation.

| Claim | Was | Is | How |
|---|---|---|---|
| a model file's share of a static report | 48% | **50%** | every string in the model, longest first and matched once, against the Markdown report's visible text |
| the share that comes out French when asked | 29.4% | **30.3%** | a word-level diff of the two renders of one model |
| prose literals of four words or more | 709 across 51 modules | **209 across 35** | a written definition of prose, with each exclusion a rule |

**Reproducing the old number mattered more than replacing it.** My first method
for the model share gave 13.4%, nowhere near 48, because it measured the HTML
page. The claim is about a *static* report, which in this project means the
Markdown one. On Markdown it gives 50.0%. The French share was the same story:
a character-level diff reports 18%, because `difflib` matches stray substrings
between unrelated sentences; word-level reports 30.3%, next door to the 29.4%
that was there. A method that cannot land near the figure it replaces is
measuring something else. Swapping the number would have hidden that.

The literal count is the one I could not reproduce: run against the tree that
first quoted 709, my definition counts **801**. Those two are therefore not a
trend. The docs give instead the comparison a reader can check (the same
definition on both trees, **801 to 209** and **53 modules to 35**).

#### The twins, which nothing was comparing

Three of these figures live in a French page as well and nothing checked that the two
halves quote the same number. `test_the_two_languages_quote_the_same_figures` does
now, as the sibling of the commands check beside it and for the same reason: a figure
remeasured in English and not in French leaves one audience reading last month's
number with this month's confidence.

Writing it found nothing wrong with the pages and three things wrong with my own
extraction, each worth the rule it bought:

- **English groups thousands with a comma and France with a space.** `1,312`
  and `1 312` are one figure written twice. Without a separator rule per
  language the check reported three pairs in disagreement, all three its own
  doing.
- **A number inside a code span is a notation, not a measurement.** The entry
  about the decimal separator reads **`17.4 W` in English, `17,4 W` in French**
  in both halves — one sentence showing two notations.
- **A digit inside a word is not a count.** **The structural a11y gate finds
  nothing** is a numeronym for *accessibility*. That numeronym was the last
  thing the check reported before it was right.

### Germany is Allemagne, plus the column that could not be translated

Thirty-eight country names, in both languages. A French report printed `Germany`
because the name came off the grid catalog row. I had written that translating
it was a decision about data, not about a renderer. It is such a decision. It
turns on one measurement: **thirty-two of the thirty-eight rows are matched to
the tariff source by that very field.** `PRICE_NAME_OF_KEY` exists for the six
that disagree, `Czechia` against `Czech Republic` and `United
Kingdom` against
`UK`. Translating the column would have broken the refresh silently, for
thirty-two countries, in a code path nobody runs weekly.

The column keeps its job. The words a reader sees are `country.<ISO2>` in the
message catalog. The English of each key is then a copy of its row. That copy
is the defect this project keeps finding, so **a contract test pins them
together** and states which is authoritative. A second test refuses a grid row
with no name in any language, because the next row somebody adds is the one it
is for: a country nobody named reads as `ZZ`.

`country_name(key, row)` reads the key, falls back to the row for a country an
overlay added and falls back to the code for neither. Three places used the raw
field: the what-if dropdown, the location figure's rows with their tooltips and
`DeploymentContext.country_name`, whose sentence about an indicative tariff was
already translated around a name that was not.

#### Two faults in one `sorted()`

The dropdown was ordered by `str`, which is code-point order, so the French list
ran `… Turquie, Ukraine, Égypte, Émirats arabes unis, États-Unis` (three
countries past the end of the alphabet) and put `Suisse` before `Suède`. An
accent is a mark on a letter, not a different letter. `saggio.i18n.sort_key`
takes the mark off for the comparison and leaves it on the word; the list is
alphabetical in both languages now. A test checks it against the code-point sort
it replaced.

Not full Unicode collation, as the docstring states: that is a table per
language and a dependency. The sort here orders Latin script for the two
languages this package writes.

#### A gate that was right about everything except how many dots a prefix has

`test_no_sentence_is_dead` recognizes a family of keys by the literal a module
leaves behind, as `say(f"boundary.field.{key}")` leaves `boundary.field.` in
the source. It asked for two dots in that literal, which let `boundary.field.`
through and kept `country.` out. Thirty-eight names were left as unreachable
wording by a rule that was counting where it meant to match a shape. The rule
now matches a key prefix. Seventeen prefixes qualify, of which the nine that
actually cover message keys are all genuine families, checked rather than
assumed.

Four of the thirty-eight are the same word in French — Canada, France, Portugal,
Ukraine — and are on the identity check's allow-list with that reason. Not five:
Singapore is Singapour, which the test found by disagreeing with a comment I had
just written above it.

### The page stops writing its own copy of the table, in fourteen nodes and a table helper

`report/html.py` had no English prose of its own worth the name. What it had was
**fourteen `data-i18n` nodes each carrying a second copy of the words beside the
key** (the four what-if labels, its four readouts and its note, the six
equivalence spans, the inventory caveat). They matched, so nothing failed. A
failure would have waited until one of them was edited. `_node(tag, key)` takes
no text: the words are not the caller's to supply, which is what `_heading`
settled for headings in #34 and what this settles for everything else.

**Two catalog values carried their own markdown emphasis**, which is why this
page wrote its own copy of them instead of reading the table. `report.weakest`
was `**…which is \`{status}\\`.** {meaning}`, with asterisks, backticks and a
second sentence inside one translated value, usable by only one of the two
renderers. It is a plain sentence now. Markdown adds its asterisks, the page
adds its `<code>` and both get the meaning from `status_meaning`. The same
holds for `report.not_placed`.

**`_table` took a header list and a key list side by side.** That is the shape
the test `test_every_label_the_button_swaps_says_what_the_server_wrote` was
written about, caught once with the two lists disagreeing. Six callers passed
`_label(key)` as the heading *and* the key; the dashboard passed literal
English. A keyed column takes no words now, which deleted six redundant
`_label` calls, the dashboard's three literals and the English half of
`_COLUMNS`, where five column names sat beside the five keys that already said
them.

**`markdown.py` is the third renderer and had the same family.** Its felt-size
lead was built by string arithmetic (`f"A million {per}s emit about"`) from
the four sentences the labels table has held all along. Its flight equivalence
composed `{route} flights` while the page read `vols New York–San
Francisco`
from the table. One sentence, two reports, two wordings: the exact thing
`_label` exists to prevent, as its docstring states.

A text-node escaper, because the last one of these was unreachable without it.
`_escape` escapes quotes, which is right for an attribute and wrong for a text
node. It made the server write `l&#x27;énergie` where the table says
`l'énergie`, the same sentence in two spellings, rendering identically. Nine
French labels and two English ones hold an apostrophe. `dashboard.lede` had
been hardcoded in English for precisely this reason. It reads the table now.

#### Three things reading the page in both languages found, in a file nobody asked me to open

- **A per-cent sign set tight against its figure.** French puts a space there
  while nine call sites wrote `f"{share:.0%}"`, so a French report printed
  `21,9%`. This is the decimal separator's sibling and had been missing for as
  long. `number.percent` is a key beside `number.decimal`, empty in English and
  a narrow no-break space in French: the one typographers use, which will not
  let a line break between the figure and the sign. Two gates pin it, both
  confirmed against a sabotage.
- **`to` composed in Python.** `_spread_row` built `f"{low} to {high}"` out of
  reach of any translation and kept the authored decimal point: a French report
  read `temps 1.31 s to 1.371 s`. It reads `temps de 1,31 s à 1,371 s` now.
- **One branch of three that forgot to localize.** `boundary.idle_included`
  has three branches; two wrapped their watts in `number()` and the middle one
  did not.

Everything that remains English in these four files says why in a comment: a
`KeyError` about an unfilled shell token, raised at whoever is editing the
shell; a `NOT_KNOWN` constant kept for callers that import it; two route names
and a proper noun.

### The five figures and three of their sentences the tables already held

`report/figures.py` drew five pictures whose words were all English literals.
Six catalog keys and three reused ones took their place, leaving the module
with none.

**Three were second copies, found before a line was written.** The overview
figure's title *was* `dashboard.honesty` ("How well founded each model is",
word for word), which the labels table had held all along. The honesty bar's
empty-model sentence *was* `report.no_numbers`. `_DOMAIN_LABEL` held all four
subsystem names that `boundary.domain.*` already listed and the measurement
table already read, differing only in a capital letter. That is the #30 and #34
family again, two layers on: a duplicate survives because both copies are
English and both are right.

**A figure's title switches live; its description does not, which is the rule.**
A `<title>` is fixed wording, so it gets `data-i18n` and the browser rewrites it
in place. `querySelectorAll` reaches inside SVG. The words are taken from the
table instead of from an argument, so the sentence the server writes and the
sentence the button writes cannot differ. A `<desc>` is composed from the model,
so it is written in the language in force at render time. The same split as the
rest of the page. The one caption that states a measured total is two `<tspan>`s
for this reason: the button swaps the words without eating the number.

**The button now switches 6.9% of a report**, up from 5.4%. The four pages
that quote the figure state it.

Three defects that only reading both languages side by side found:

- **A colon composed in Python.** Three figures built their hover text as
  `f"{name}: {value}"`, so French read `Cœurs processeur: 18,50 W`. The French
  typography check could not see it, because that check reads the catalog while
  this separator was in the source. It is `figure.tooltip` now, one key and four
  uses. The honesty overview's description had the same literal.
- **Numbers that never reached the separator.** `location_impact` wrote
  `{value:g}` straight into three places, so a French report said `48.2`.
- **An apostrophe that made one caption two strings.** `_escape` escaped quotes,
  so the server wrote `model&#x27;s` where the table says `model's` (the same
  words in two spellings, one of which the button would overwrite with the
  other). Quotes are left alone now: every call site in that module is a text
  node between a `>` and a `<`, where nothing escapes but `<`. The page rendered
  identically either way, which is why only a test found it. The same
  invisibility explains why `dashboard.lede` is hardcoded in the dashboard rather
  than read from the table, the next entry's problem.

Country names stay as the grid catalog spells them, so a French report says
`Germany`. Translating them means a translated catalog column for
thirty-eight rows that each cite a source, which is a decision about data and
not about this module.

### A run is an `exécution`, not a `course`

`course` is a footrace or an errand. A computation that runs is an `exécution`.
The catalog already said so in places, including in `scaling.refuse.bad_fit`,
inside the same sentence that also used `course`:
*« la variation sur {count} exécutions … aucun exposant tiré d'elles ne
décrirait la course »*.
The same thing had two words, one sentence apart.

Thirty entries renamed, across the projection, folding and scaling chapters.
`exécution` is feminine like `course`, so no agreement moved, though the
elision did (`la course` became `l'exécution`). Two words that merely contain
the letters were left alone. `en cours` is "in progress" and `parcours` is a
path. `en cours de course réelle` loses its stutter as a side effect.

Flagged in the previous entry as a rename instead of a proofread, then left for
a human to rule on. The ruling was to translate for the meaning.

### Reading the ninety-six French sentences as French, not as translations

Thirty-five of the ninety-six entries this round added were rewritten after
reading them aloud against nothing (not against the English). What a check can
see is an absence: a dropped clause, a forgotten translation, a missing space.
What it cannot see is a sentence that is correct and complete yet audibly a
translation. These were the latter.

The classes, each with its tell:

- **Calques of an English preposition.** *by quoi mettre à l'échelle* for "to
  scale by" (French wants `par lequel`); *noté contre* for "scored against"
  (`noté au banc`); *saisies depuis* for "entered from" (`d'après`); *tombe entre
  les deux* for "lands between" (`se situe entre`); *lu comme limité* for "read
  as bound" (`tenu pour limité` — and "read as" is deliberately weaker than
  "declared", which `tenu pour` keeps and `lu comme` loses).
- **Pronouns with no antecedent.** English "this" can point at the situation;
  French `ceci` and `l'` need a noun. *rien ne l'encadre* became *rien n'encadre
  le chiffre*; *Renseignez-la*, four clauses after its antecedent, became
  *Renseignez cette colonne*; *Ceci modifie un catalogue ; ceci ne le crée pas*
  became *Cette commande modifie un catalogue ; elle n'en crée pas*.
- **A sentence that contradicted itself in French only.** "will not gain from
  either ratio, and may gain nothing at all" distinguishes not following the
  ratio from gaining no speed-up; `ne gagnera rien à … et peut-être rien du
  tout` collapses the two and says the same thing twice. Now `ne suivra ni l'un
  ni l'autre rapport, et peut n'y gagner rien du tout`.
- **An adjective that does not agree with what follows it.**
  `Absent du
  catalog : 'A100', 'H100'` puts a singular adjective before
  a plural list. `Pas au
  catalogue` has no agreement to get wrong.
- **A term of art translated rather than used.** "working set" is `ensemble de
  travail`, not `jeu de travail`. `au dossier` for "on file" is a filing-cabinet
  metaphor French does not use for a data row: `enregistré`.

Two findings that were not about French:

- **A message printed a Python dict.** `apply_timezone_check` raised
  `{'FR': ['Europe/Paris-old']} are not zones the database publishes`, the
  mapping's own `repr`, in both languages, at a reader who is about to go look
  these up. It names them row by row now. The list also moved behind the colon
  in English, where it had been reading as the sentence's subject.
- **A sentence claimed more than it meant.** "this package's own mistake, in
  miniature" is about the mistake this package exists to object to; both
  languages now say so rather than leaving it to be inferred.

One term left alone and worth a human's opinion: `course` for *run*, used across
the whole catalog since the projection work. It is consistent, but changing it
means a catalog-wide rename, which a proofread has no business doing.

### Refreshing a catalog in the reader's language, with two sentences that stay English

The four refresh modules and the verbs that print them — grid, hardware,
tariffs, timezones — held the last English prose outside the hardware half of
`extrapolate.py` and the API's route descriptions. Fifty-two keys: twenty-one
for what the sources answer and refuse, thirty-one for what the command prints.
`catalog/refresh/` and `cli/commands.py` have no reader-facing English left.

**Two sentences stay English on purpose. The code now says why.**
`embodied_scope` is written *into* a catalog file: a reader opens the file,
not the terminal of whoever last ran the refresh. A data file in the language
of its last writer is a worse artifact than an English one.
`OPERATING_EMISSIONS` defines what the carbon column means and is read by
whoever maintains the catalog, without ever being printed, since it is a
definition and not output. Both now have a comment stating the boundary,
because the next person to sweep for English strings will find them and should
find the reason with them.

**A constant cannot be in the reader's language.** `GPU_REFUSAL` was a module
constant holding a paragraph. A constant is fixed at import, before the language
is chosen. It is `accelerators_refused()` now, following
`missing_key_message()`, which took that shape first in the same package for the
same reason. The API's route descriptions are behind the same wall. There the
descriptions are argparse's to own, so the wall stays a real limit.

Two faults reading the output caught, both pre-existing:

- `1 countries`. The other headings in this verb already said `zone(s)` and
  `processor(s)`; the two country headings now say `country(ies)`.
- `collected March 2026` became *relevé en March 2026* in French. The month is
  scraped from the page and is English for every reader, so neither language
  puts a preposition in front of it now — a colon does the work.

Every figure these verbs print goes through the decimal separator in force:
footprints, tariffs, intensities. `575.1 kgCO2e` reads `575,1 kgCO2e` in French,
inside the paragraph that refuses it.

### The hardware half of a projection and the three French faults English never had

`project_to_machine` and `project_to_processor` held the last English prose in
`estimate/extrapolate.py`: forty-seven strings, now none. They became forty-four
catalog keys. Twenty serve the accelerator projection, nineteen the processor,
three are shared by the two because they say the same thing and two are shared
with the slice projection that was already translated (`Refused.`, plus the
runtime that has no number).

Not a translation but a rewrite, because the sentences were assembled from
fragments. One phrase, *the slower of the two ratios (the memory bandwidth
ratio, 3350 / 1555 GB/s)*, names the source of a ratio. That phrase is built in
one place and embedded in four others. English does not care what is embedded in
what, but French does. Reading the output caught three faults no check could
have:

- **`pris de` + `le plus lent…`** is not French: `de` + `le` contracts to `du`.
  The host sentence now says `d'après`, which takes any article unchanged —
  the fix is to pick a preposition that does not inflect, not to inflect it.
- **`les mêmes taille de lot et parallélisme`** does not agree. Each noun
  carries its own determiner now.
- **`toute la course`** for *every part of the run* is a weaker claim than the
  one being made: that no stage of it falls short of the ratio.

Two refusals changed shape to be translatable at all.
`'A100' and 'H100' not in
the catalogue` joined its keys with a conjunction,
which is a word; they are now named after a colon and joined with a comma, the
way every other list in this package already was. The `and` was the only
translated conjunction in the codebase, which now has none.

Four fragments did not become arguments, because a bare noun phrase dropped into
a sentence is where the above goes wrong: *single-threaded* and *all-core
throughput* each got their own whole sentence in both of the two places they
appear. Eight keys instead of four, with no grammar assembled at runtime.

Every number the two functions print now goes through the decimal separator in
force: ratios, core counts, memory sizes, throughputs. `2.15x` reads `2,15x` in
French, as the rest of the report already did.

### Three things a machine can check in a translation and the one fault they found

No test reads a French sentence and judges it — a human reviewer is still owed
one. These are the defects a machine *can* find, measured over some five hundred
and twenty entries before any of them became a gate:

| Check | Hits |
|---|---|
| a translation under four fifths of the English length | **1**, a real one |
| identical to the English | 12, all of them legitimate |
| French punctuation spaced the English way | 1, a false positive (`https:`) |

The real one: `cli.help.scopes.scenario` said *"which scenario to place"* in
French where the English says *"which scenario's **costs** to place"*. A dropped
clause in a help line, invisible to every check that existed — the keys matched,
the arguments matched, the language was French. Only the **length** gave it away.

- The twelve identical entries are an allow-list with the reason attached.
  `Dimension`, `Notes`, `Provenance`, `Source`, `GHG Protocol`, `Service`,
  `Projections`, `Machine` are the same word in French.
  `Scope 2
  (location-based)` is the standard's own wording. `bar.language.*` are
  deliberately written in the language they offer. A thirteenth identical entry
  now fails, because a forgotten translation is the likeliest translation defect
  there is and the hardest to see by reading.
- The spacing check guards URLs, times and ratios. The first version lacked the
  guard and `https:` was its only finding.
- Three sabotages confirm all three: a clause removed, a sentence left in
  English, a colon with no space before it.

### The HTML page reads the table too and eleven headings stop holding their own copy

`_heading(level, text, key)` took both the words and the key, so eleven headings
held a second copy of wording the translation table already had. That repeats
the fault of the twenty-nine in the markdown report, one layer in. The helper
ignores the text when a key is given now. The two section helpers that passed a
title beside a key no longer take one.

With them, every sentence the page kept to itself while the markdown report read
it from the catalog: the services and models ledes, the scenario with no costs,
the projection headings and the bracket note, the profile table, the rate nobody
published, the what-if machine's own two labels, the derivation figure's caption
and the page title.

- **An emphasis moved out of a sentence.** `_This scenario states no costs yet._`
  carried markdown's underscores *inside the translated string*, which the HTML
  page could not use. The catalog holds the sentence; the markdown renderer
  adds its own emphasis.
- **A key in the wrong table, caught by a test.** `column.why` went into the
  message catalog and onto a `<th data-i18n>`, where the page's script resolves
  against the *label* table, so the button would have blanked the column. The
  contract test that compares a key's wording to the text beneath it found the
  fault immediately.
- The button now switches **5.4%** of a report. The docs state the share and
  **nothing else**. They used to pin the two character counts as well, which
  churn on every edit anywhere in the report and had me chasing a figure my own
  changes kept moving. Three numbers to keep true where one says the thing.

### What this machine will let you read and what each counter covers

Two modules whose sentences a reader meets before any figure: the probe behind
`saggio power` and the boundary each counter brings into the model beside its
own number.

- **The probe** (`analyze/capability.py`): eight interfaces, each with what it
  covers, what state it is in and why — including the one that explains why
  Linux keeps the processor counter root-only (CVE-2020-8694) and prints the
  remedy rather than performing it. The **interface names keep the product's own
  spelling** — powercap, IOReport, nvidia-smi — because renaming a kernel
  interface would leave a reader with nothing to search for; only the words
  around them move.
- **What a counter covers** (`analyze/power/tables.py`): the eleven boundary
  sentences that end up in a model file — the package-only undercount, the
  accelerator board read exactly or sampled, the memory counter that replaces an
  estimate, the wrap recovered and the wattage above which it would not have
  been.
- Eleven module constants became functions and `RAPL_SCOPE_NOTE` with them.
  The shell lines in the remedy are **not** translated and never will be: a
  command is typed, not read.

### The README says what the i18n does and where it stops

Rewritten rather than patched, because the paragraph had gone out of date twice
over. It still said "adding a language is two files" when there are three. It
also described the language button as the whole of what a language does.

What it says now, every number in it measured: `--language` on every verb and on
every HTTP route that answers with prose; figures written as the language writes
them; four hundred sentences in translation files. Beyond the feature come two
limits that matter more. One is that **a model carries the sentences it was
written with**, so 48% of a static report's text comes from the file itself
whatever you ask for. The other is that the language button switches the page's
furniture, 4.9%, while asking for the report in a language gives 29.4% of it in
French (on 2026-10-19, a share that grows as the catalog does; the date is there
because the number moves).

### Projecting a slice onto a whole run, in the reader's language

The half of `estimate/extrapolate.py` that every gallery model holds: the two
refusals, the linear projection with its two assumptions and three limits, the
scaled one with its measured exponent and the sentence that says how far past
the measured sizes the whole run reaches.

The hardware half (projecting a runtime from one accelerator or processor onto
another) is **not** done. That half is the one piece of this chantier that is a
rewrite rather than a translation: its fifty-odd pieces are spliced around
values by concatenation. Whole sentences with named arguments are a different
shape of code. Left for its own iteration instead of hurried.

### `--help` in the reader's language, which needed reading the argument twice

Eighty-five help sentences into the catalog, with a problem of order to
solve first: **`--help` is rendered from strings the parser already holds.
The parser is built before anything is parsed.** The language is
therefore read off the arguments by hand, once, before the parser exists
(`requested_language()`), falling back to `SAGGIO_LANGUAGE` for a container
that states it once.

- `saggio --language fr audit --help` reads in French and so does
  `saggio audit --help --language fr`: the pre-scan does not care where the
  option appears.
- **Two spellings, one of them winning.** The option is on the top-level parser
  *and* on every verb. The per-verb one is declared with
  `default=argparse.SUPPRESS`. That is not a flourish: a default there is written
  into the namespace before the verb is parsed, so it would overwrite a global
  `--language fr` with the authored language every time the verb's own was absent.
  A contract test pins the suppression and both spellings, including which wins
  when both are given (the nearer word to the thing it describes).
- Keys are derived from the parser that owns the option, so a reader of the YAML
  can tell which `--help` a sentence belongs to: `cli.help.audit.country` is the
  country option of `saggio audit`, `cli.help.catalog.refresh.json` the `--json`
  of `saggio catalog refresh`.

- **The two tests that were missing.** Converting the clone refusal I wrote
  `raise HTTPException(...) if request.language == DEFAULT_LANGUAGE else None`,
  which raises nothing at all for a French caller. I caught it by rereading the
  line; nothing in the suite would have, because no test asked a refusal for a
  language. Both gates have one now. A sabotage confirms they fall when the
  language context around the `raise` is removed.

### A language on every route that answers with prose

The command line has had `--language` on every verb since the catalog existed.
The HTTP surface had it on **one route**, `/audit`, for the local model's
sentence. Meanwhile `/validate`, `/scopes`, `/next`, `/render`, `/diff` and
`/catalog/read-pcf` all answer with prose that now follows the language in
force, with no way to ask for one.

- One field definition, four request models, six routes, each handler running
  inside the language its request named.
- **The agent tools come with it**: they are generated from the routes, so seven
  of the eleven now take a `language` argument without anybody writing it twice.
  The other four, which answer with data instead of prose, are the version, the
  two catalog readers and the freshness report.
- **The two refusals answer in the caller's language too.**
  "This deployment
  does not clone repositories… it is off unless SAGGIO_API_ALLOW_CLONE is set"
  is the sentence a caller reads most often from this surface, yet it could not
  be read in French.

### What the verbs print and zero as each language counts it

- **Every line the daily verbs print** (`cli/commands.py`): `init`'s next step,
  `validate`'s weakest number, `scopes` with its dual-reporting note and the
  sentence a filer needs, `next`'s arithmetic of what closes what, `measure`'s
  power lines (the floor, what the slice added, what is attributable and the
  share it rests on), `audit`'s two warnings and `measure --into`'s refusal to
  fold a failed run.
- **The validator's verdict** (`model/results.py`):
  `Valide : 0 erreur, 0
  avertissement.` The severity labels go with it.
  The column width is computed from the longest label **this language has**,
  so the paths stay aligned where the word is longer.
- **Zero is not plural in every language.** *0 errors* is plural in English;
  *0 erreur* is singular in French. That is a property of the language, not a
  rule the code can hold, so it is a key like every other wording —
  `number.plural.zero` — and `saggio.i18n.plural()` reads it.

### Numbers written as the language writes them, with the validator's 55 refusals

- **`17.4 W` in English, `17,4 W` in French.** Warith's call, against my own
  first answer, which was to keep the point everywhere; the argument I gave for
  it — that two reports stay comparable — was not one, because a machine reading
  a figure reads the model file, where it is a float either way. A report is for
  people.

  One function does it. `saggio.i18n.number()` takes an **already formatted**
figure and moves the separator **between two digits and nowhere else**. That
narrowness is the point, since a pass over a rendered page would have rewritten
`2026-10-18`, `schema 2.1`, `example.invalid` and every dotted field path. The
key lives with the page's labels instead of the engine's sentences, because both
halves need it: the renderer writes a figure server-side while the what-if panel
recomputes in the browser. A contract test pins that the script reads the same
key the renderer reads, so the two formatters cannot disagree.
- **Every refusal the validator makes** (`model/validate.py`), 55 of them: the
  schema versions, the required blocks, every quantity rule, the derivation rules
  (the circle, the unit that cannot come from its inputs, the arithmetic that does
  not follow), the dimension declarations, the scenarios, the market-based pair.
  Each one follows the field's own path, so it begins mid-phrase. The French keeps
  that shape, because the path is the subject and a translation that repeated it
  would read twice.
- Converted by matching **AST source segments** rather than hand-typed copies:
  the literals are at four different indentations. A patch that guesses one of
  them fails halfway through a file. Five of them turned out to have tails I had
  paraphrased from memory. The catalog now holds the authored wording, the one a
  test can check.

### The spread, the embodied half and the odds a reader can hold

- **What repeating a measurement says** (`analyze/repeat.py`): the sentence that
  bounds how far a figure would move again, the wide-spread warning and `2/(n+1)`
  put as *"one time in 3"* rather than a decimal, in French too, because a reader
  counts occasions in whatever language they count in.
- **The embodied half and the SCI score** (`estimate/embodied.py`): the calendar
  amortization the standard defines, the four reasons the figure stays open and
  the refusal to publish half an SCI under the standard's name.
- `MEASURED_ONCE` and `_SPREAD_LABELS` were constants; a constant holds one
  language. They are `measured_once()` and a catalog family now.

### What an audit writes, in the language it was asked in

Three modules whose sentences are composed while the measurement happens and
**written into the model file**. That is the half of the catalog that does
not change how an existing report reads, because a model carries the
sentences it was written with. Running the audit in French is what produces a
French model.

- **How every quantity was computed** (`estimate/energy.py`): the six method
  lines — facility energy, carbon, the market-based twin, water, money, the
  total — and the twelve refusals beside them, each of which says what is
  missing rather than returning a zero.
- **What the figures rest on** (`auditor/assumptions.py`): the hardware
  lifetime that moves embodied carbon by a factor of two, the market-based
  factor nobody else can check, the two reasons an embodied figure stays open,
  what a measured power and runtime are.
- **Where the code runs** (`estimate/context.py`): seventeen sentences, each
  about a catalog row that is there or is not (the country stated or inferred,
  the tariff standing in, the water effectiveness nobody publishes, the instance
  shape nobody named).

### The measurement block, the honesty statuses and the static report's own prose

Three more modules into the catalog, in the order of how much of a report they
write. A static report renders **26.9%** French now, up from 11% when the
catalog held one module.

- **What a power figure covers** (`analyze/power/boundary.py`): the whole-machine
  sentence, the floor, the attributable share, the twelve row labels of a
  measurement block, the counters, the spread. The two **recognizers** that read
  prose back now check **every language** instead of English alone. The fold has to
  know whether an exclusion line is about idle capacity and whether it says idle is
  in or out. A line written during a French audit was invisible to both, which is
  the defect the fold exists to prevent, one translation away.
- **What each honesty status means** (`model/taxonomy.py`): `STATUS_MEANING` was a
  mapping and a mapping holds one language. It is `status_meaning(status)` now.
  The markdown report's private copy of it is gone (there were two).
- **The static report's own prose** (`report/markdown.py`): the title, the
  weakest-link sentence, the date line, the three section ledes, the projection
  headings, the profile table, the warning heading, the footer. Twenty
  sentences.

### The static report's structure in the reader's language, plus 29 duplicated strings

`render_markdown` had **fourteen headings and every table header written out in
English**, while the HTML report's translation file already held the same words
for the same sections. Twenty-nine strings were a second copy, free to drift.
The duplicate went unnoticed because both copies were English.

- The markdown report reads the **same table** the HTML page embeds, so the two
  reports cannot word one section differently again. Every heading and every
  table header of a static report now comes out in the language asked for:
  `saggio render model.yaml --language fr`.
- Both renderers were also writing the same table headers independently —
  `Assumption`, `Value`, `Status`, `Provenance`, `Notes` in one, the same five in
  the other, neither translated. They share seven new keys now.
- **A defect the unification found.** The projections table held
  `i18n_keys=["column.dimension", "column.value", …]` while the server wrote
  `["", "Value", …]`: pressing the language button wrote **"Dimension" into a
  deliberately blank header** and relabeled a whole-run figure **"Per unit"**,
  which is the one thing a column header must not do. The page looked right
  until somebody pressed the button, which no test did. A contract test now
  reads every `data-i18n` node on both pages and fails when its key's English
  wording is not the text the server wrote.
- The share the button switches went from 4.8% to **4.9%** — three more tables —
  and a static report is **14%** French, from the inventory module and this one.

### A message catalog, so the engine can say what it says in another language

The decision was Warith's, after the measurement in the entry above: a full
catalog rather than a narrowed promise. This is the mechanism and the first
module.

- **`saggio/data/messages/*.yaml`, one file per language.** A sentence names its
  arguments in braces (`{dimension}`, `{method}`), so each language puts the
  figures where its own grammar wants them, the whole difference between a catalog
  and a concatenation.
- **`say("key", **arguments)` reads the language in force**, held in a
  `ContextVar` that the command line sets around every verb. A parameter would
  have had to be threaded through every function that composes a sentence
  between the edge and the measurement, across dozens of modules. Whichever
  function was forgotten would have been the defect.
- **`--language` is on every verb, from one definition**, attached by walking
  the sub-parsers rather than written out sixteen times: a verb added later gets
  it without anybody remembering to.
- **Four contract tests**, because a catalog rots quietly: a key the code asks for
  that nothing answers (which renders as `[the.key]` in a report instead of
  crashing), a key one language has and another does not, wording nothing in the
  package reaches and a translation that renames or drops an argument.
- **First module: where a cost lands in a greenhouse-gas inventory.** Twenty-four
  sentences, including the scope labels and the dual-reporting note the Scope 2
  Guidance turns on. `saggio scopes examples/render.yaml --language fr` reads in
  French; **11% of a static report** comes out in French from this module alone.
- The five sentence constants it used to export (`LOCATION_BASED`,
  `MARKET_BASED_MISSING` and their neighbors) are functions now
  (`location_based()`, `market_based_missing()`, …). A constant holds one
  language by construction. Leaving one beside the catalog would have opened a
  second way to get the sentence, one that ignores the language.

### Consent asked in a language the reader has, with two defects in the asking

The one place in this package where a translation is not a convenience: before
an audit runs a line of somebody else's code, it asks. Somebody who cannot read
what they are agreeing to has not been asked. The terms now live in the
translation file with the rest of what this package says.
`saggio audit --language fr` and `saggio consent grant --language fr` show them
in French.

- **`saggio consent grant` recorded consent without ever showing the terms.**
  Eleven lines of wording
  (*"There is no sandbox. Anything the program can do,
  it will be able to do."*)
  were displayed by the interactive question and by nothing else. The verb wrote
  `granted: true` and printed, at the default verbosity, **absolutely nothing**:
  its only output was an info log, invisible unless `-v`. Yet the cookbook
  recommends it as the first step of measuring somebody else's repository. It
  prints the terms first now, then says where the decision went, both at normal
  verbosity.
- **The record did not say what had been agreed to.** `granted: true`,
  `decided_on`, `tool`. Nothing about which wording answered. That is latent
  rather than live (the terms have not changed since the first commit, which is
  checkable with `git log -S`), but a `true` that outlives the text it answered is
  consent to whatever the text says next. The record now holds `terms_version`, a
  digest of the **English** terms, with `language`, the one they were read in.
- **A digest of the authored wording, deliberately.** Rewording a translation for
  fluency says the same thing and must revoke nobody; editing the English says
  something else and must revoke everybody. The version therefore follows the
  English whatever language was shown. A record whose digest no longer matches is
  asked again *with a line saying the terms changed*. Without that line the
  question reads as a tool that forgot the answer. A record from before the field
  existed counts as no, which costs one extra question, once, on a terminal where
  there is somebody to ask.
- **The word that grants it is the word of the language shown** (`oui` under the
  French terms) and the English `yes` is accepted too. Typing a whole word is what
  makes it deliberate, whichever language the word is in: somebody who reads the
  French terms and types the English yes has not pressed a key by accident.
  Refusing them would be a usability bug dressed as a safety feature.
- Contract tests cover the wording itself, because more depends on that prose
  than on any other here. The tests require every language to state the terms in
  **the same number of paragraphs** as the English, since a hurried translation
  truncates and still passes every other check. The word is one lowercase word.
  The question names `{word}` instead of spelling it out a second time. Every
  sentence about the record names `{path}`, because deleting that file is how
  consent is revoked.

- **The honest size of what that does not cover, measured.** Pressing the
  report's language button exchanges **929 of the 19,337 characters** of visible
  text on a rendered report, **4.8%**. The structure switches while the substance
  stays, because an audit's prose is composed where the measurement happens: **709
  prose literals of four words or more across 51 modules** on 2026-10-19, only 8%
  of them under `report/`. The docs now state this in both languages. A contract
  test recomputes the share from the page and fails if what the docs state stops
  being true, in either direction.

### Asked in the reader's language, after measuring what actually works

`USING.md` has promised an agent surface for
"a colleague who asks in their own
words, in their own language" since the
surface existed. The report's labels have always been read from a translation
file. But **one sentence of a cost model is written rather than read**: a local
model is asked what shape of work the repository does and it writes the answer
into the `analysis` block. The prompt never mentioned a language, so that
sentence was always English, inside a report somebody was reading in French.

- **Measured before building anything.** Two local models (`qwen3-vl:8b`,
  `gemma3:12b`), two seeds each, this repository's own summary:

  | how the model was asked | prose came back in French |
  |---|---|
  | English prompt + one sentence asking for French | **4/4** |
  | the prompt translated to French, asking nothing | **0/4** |
  | French prompt + the same sentence | **4/4** |

  The obvious move, translating the prompt, does nothing at all. A model answers
in English unless it is **asked**. Asking works whichever language the asking is
written in. The prompt body therefore stays in one language in the code, where
it is got right once. What a translator adds is the request.
- **The language is now taken the same way by all five surfaces.** `saggio audit
  --language fr`, `AuditOptions(language=...)`, a `language` field on `POST
  /audit`, the same argument on the agent tool — generated from the route, so it
  could not have been forgotten — and `saggio.languages()` for anything building
  a picker, so a GUI asks the library instead of hard-coding a list that goes
  stale.
- **The closed set of workload kinds is never translated.** Those values are
  matched literally on the way back in, so a translated `training` would be
  discarded as an unrecognized answer: the model would have been asked a question
  whose right answer this package rejects. A contract test reads the offered set
  out of the built prompt, in every language.
- **`prose_language` is recorded beside the sentence.** Otherwise an English
  sentence in a French model file is indistinguishable from a bug, as a French one
  in an English file is from a model wandering off on its own.
- **A tag nothing is written in falls back to English and says so in the notes**,
  next to every other missing catalog row. An audit must not fail over a language.
  It must not silently answer in one nobody asked for either.
- **Two translation files, one loader.** `saggio/i18n.py` reads both and answers
  for the package as a whole: a language counts as available only when the
  labels *and* the prompt have it. A contract test refuses a language only one of
  them has. The easy argument for two files does not hold and is not used — the
  prompt table is 375 bytes, 0.30% of a rendered page. What keeps them apart is
  that a label is free text and the prompt sentence is load-bearing.
- **A language is not a country**, stated in the skill where an agent will read
  it: `--language fr` says how to write a sentence and nothing about which grid
  the code runs on. Reading `--country FR` out of it would put a number in the
  model that nobody established.

- **The static half of pressing the language button.** The script replaces the
  text of every `data-i18n` node from the table; a key with no entry is not an
  error anywhere — the node keeps the English it was rendered with, so the page
  half-switches and looks like it worked. A contract test renders both pages and
  checks every key on them has a wording in every language: **37 keys on a
  report, 14 on the dashboard, none missing**. Removing one French wording fails
  it.

### Two defects found by running the thing rather than reading the diff

- **The dashboard's language control was broken by the commit before this one.**
  The report's control became a button reading a comma-separated `data-languages`
  attribute; the dashboard went on filling the same shell with `<option>` markup,
  so the dashboard rendered `data-languages="<option value="`. Two renderers, one
  template, one of them updated. Both ask the library now. A contract test renders
  both pages and compares the attribute.
- **`docs/sync_api.py` described a cached function by its repr**, which carries a
  memory address — so the generated reference page would have differed on every
  run, failing its own `--check` for a reason nobody reading the diff could
  explain. It unwraps `__wrapped__` now and documents the real signature.

### The formatter's gate was red on master and is in the suite now

`ruff format --check .` exited 1 over **nine files**, every one of them last
touched the same day by this project's own iterations. Ruff is pinned exactly in
`[dev]`, so the version failing locally is the version failing in continuous
integration: the build was red and nobody looked, because the routine before a
commit here is the test suite and the formatter was not in it. Two contract tests
run `ruff format --check .` and `ruff check .` now, so the gate fails where
somebody is already looking.

### Two toggles and a star, where a reader's hand already is

- **The theme control is a button showing the theme it would give you**, not a
  `<select>` listing three words: 🌛 while the page is light, 🌞 while it is dark.
  One press, no menu. The glyph shows which way it goes.
- **A flag button switches language** (🇬🇧 / 🇫🇷) beside it. A flag is not a
  language, so the accessible name says it in words. A language code with no
  flag in the table falls back to its own letters rather than borrowing a
  country that does not speak it.
- **Built from whatever `i18n.yaml` contains**, not hard-coded to two. The
  translation file promises that adding a top-level language code is enough;
  a two-state toggle wired to `en`/`fr` would have quietly broken that promise,
  so the button cycles through the languages the file actually has.
- **`⭐ on GitHub`** beside them, linking to the project, translated like
  everything else in the bar.
- Both emoji buttons get an `aria-label` **in the static HTML** as well as
  from the script, because a button whose only content is an emoji has no
  accessible name at all and the page is readable before the script runs.
  `sprezzature-accessibility-lint` on the rendered report: **0 findings**.

### Measured what sprezzature would bring to the web report, before rebuilding anything

- **The structural a11y gate finds nothing.** `sprezzature-accessibility-lint`
  runs twenty static rules over the generated HTML: the report scores **0
  findings**, as does the dashboard. Whatever a rewrite would be for, it is not
  that.
- **The contrast audit found four real failures, the worst four the palette
  could have had.** `--ink-faint` was 3.55:1 against the page, below the
  4.5:1 WCAG AA asks for text at that size. It colors `th`, `td.unknown`,
  `.muted` and the what-if labels, which made **the color marking a figure as
  uncertain the hardest one on the page to read.** The `estimated` badge
  was 4.21:1 against its own background, the same fault in the same place.
- Fixed by moving four values, hue and saturation held: `#86867c` → `#707068`
  (light), `#82806f` → `#8c8a78` (dark), `#9a6a12` → `#936511`. They were solved
  against the **sunken** surface instead of the page, because that is the
  darkest of the three backgrounds the color appears on. A first attempt
  calibrated on the page passed there and still failed at 4.28:1 on a sunken
  card.
- A test pins the floor at 4.5:1 and reads the shipped stylesheet rather than a
  copy of the values; putting `#86867c` back fails it.
- **A finding about the linter rather than this package.** The published
  site scores 260 `aria-hidden-interactive` findings, every one of them the
  heading-permalink pattern `<a href="#id" aria-hidden="true" tabindex="-1">#</a>`.
  That pattern is correct: `tabindex="-1"` is what makes the anchor
  unfocusable, which is the condition the rule exists to enforce. Probed with a
  two-line file — the rule fires with and without the `tabindex`, so it does
  not look at it. All 260 are one false positive.

### A machine cursor on the web report and durations a reader can hold

- The HTML report already recomputed a model somewhere else: two cursors,
  country and provider. It now has a third, **the machine** — and that one is
  different in kind. Changing the country rescales a figure; changing the
  machine **recomputes** it, because energy is runtime times power and only the
  power moved.
- **It also changes what the figure is.** This model's own power may be a
  counter reading. Every catalog row is a datasheet rating. The moment a
  different machine is chosen, the note under the panel states it:
  *"at its
  datasheet rating of 350 W. That rating is estimated, not measured: these
  figures are no longer this machine's."*
  A panel that let a nameplate wear a measurement's status would be the worst
  number on the page.
- The default is the static report's own constant, the only option there that
  may be a measurement. Twenty-five accelerators and six processors are offered
  beside it, each with the rating it will be computed at. A processor row states
  watts per core and a core count, so the two factors are multiplied here and
  both travel with the figure.
- **`1.087e+04 s` is three hours and one minute**. A package whose argument is
  that a figure should be legible had no business printing the first spelling.
  Durations now read as a reader says them (`3 h 1 min (10870.4 s)`, `27.2 ms`,
  `250 ns`) with the exact seconds kept beside the long ones, because somebody
  checking the report against the model needs the number the model holds. Both
  reports spell them the same way, as a test checks.

### Reading a vendor's product carbon footprint and refusing to guess

- The previous release argued there should be **no** verb that reads a PCF,
  because the figure a document states is for a baseboard while this catalog's
  unit is one accelerator, with the divisor on another page. That was a reason
  to build it carefully, not a reason to refuse. The design that makes it safe
  was already written down in the refusal itself.
- `saggio catalog read-pcf <url>` fetches the document, extracts its text and
  **shows its working**: the sentence that gave the figure, the line that gave the
  divisor and the arithmetic between them. Then it prints a draft row and stops.
- **It lands on the committed numbers without being told them.** Run against the
  two documents this package cites, it reads 1,312 and 2,274 kgCO2e for the HGX
  H100 and HGX B200 baseboards, finds `Form Factor 8x …` on another page and
  produces 164.0 and 284.25. A human had put those figures in the catalog by hand
  a month earlier.
- **Three refusals make it safe.** A figure must come from a *sentence*: the
  parser is an OCR engine, so a bar chart becomes text like everything else, yet
  a number lifted off a chart is what this package refuses to hold. A board
  figure with no form factor is **refused**, not divided by a guess. The command
  writes nothing either. There is no `--into`, because a catalog row is a claim
  somebody makes and the person making it is the one who can be asked why. The
  draft also has no `key`, since a document does not know what this catalog calls
  things.
- The draft's `embodied_scope` is written for it and satisfies the contract
  added last release: it begins by naming one unit and states the division.
- Five surfaces, as the rule requires: the library, the command line,
  `POST
  /catalog/read-pcf`, the agent tool that derives from it and both
  cookbooks. The route is **off unless `SAGGIO_API_ALLOW_FETCH` is set**.
  Fetching an address the client chose is the hazard cloning is, gated
  separately because an operator who will let the server read a PDF has not
  thereby agreed to let it clone a repository.
- The parser is an optional extra, `pip install 'saggio[pcf]'`. The three
  runtime dependencies stay three. The verb names what to install rather than
  failing on an import three frames deep.

### Why there is no verb that reads a product carbon footprint

- Since October, the working list has held the idea of a verb that reads a
  vendor's PCF PDF and **proposes** a catalog row for a human to accept. The two
  documents this package already cites were opened and worked through by hand to
  find out whether that is a good idea. It is not, on grounds of arithmetic
  rather than taste.
- Both summaries state their figure in prose a parser would find on the first
  try:
  *"the carbon footprint from cradle-to-gate for one HGX H100 GPU
  baseboard is 1,312 kg CO₂e"*,
  plus 2,274 for the HGX B200. **This catalog's unit is one accelerator.** The
  divisor is on a different page, in a spec table reading
  *"Form Factor: 8x NVIDIA H100 SXM"*. The knowledge that a division is needed
  at all comes from the schema. The document says nothing about it.
- A row holding `embodied_kgco2e: 1312` under the key `H100` would be **wrong by
  a factor of eight and would look impeccable** (real vendor URL, real date, a
  number genuinely printed in the document). That is the worst output this
  package can produce. Reading the number is the easy half; knowing what one
  unit of the destination is and writing down that you divided is the half that
  has to be done by somebody who can be asked why.
- Both committed figures were verified against their documents while this was
  being settled: 164.0 is 1312/8 and 284.25 is 2274/8. Both rows already said
  so in their own `embodied_scope`.
- **That discipline was a convention and is now a rule.** Every row stating a
  footprint must name a scope, a source and a date. The scope must *begin by
  naming one unit* (`One SXM 40GB card…`,
  `One of the eight GPUs on an HGX
  H100 baseboard…`). Eight rows carry a
  footprint today and all eight pass; removing a scope makes the suite fail.
- `CONTRIBUTING.md` / `CONTRIBUER.md` say all of this where somebody about to
  add a row will read it.

### A regulation that publishes numbers back and the water TODO it closes

- The working notes said the EU data center reporting scheme would turn the PUE
  and WUE `TODO`s into catalog rows with provenance. **Half of that was wrong**,
  as the report itself states:
  *"All data have been anonymized to
  avoid disclosing personal, company, or location-specific details pursuant to
  Article 5(5) of Delegated Regulation (EU) 2024/1364."*
  There is no facility-level figure to put anywhere, nor will there be.
- What **is** published is Union-wide and worth having. [COM(2026) 500
  final](https://data.consilium.europa.eu/doc/document/ST-13443-2026-INIT/en/pdf) of 21 September
  2026 gives a 2024 **PUE of 1.36**, energy-weighted over the 681 data centers whose figure passed
  the quality review. It gives a **WUE of 0.58** L/kWh over the 458 that reported water above
  zero. Both are now the `on-prem-eu` provider.
- **It closes a `TODO` that every self-run model has carried since the first
  release.** Water was permanently open because
  *"On-premises publishes no
  water usage effectiveness"*. For a room inside
  the Union that sentence is no longer true. A measured EU audit now closes five
  of seven dimensions instead of four.
- The row records what the report states about **itself**: only about 36% of the
  data centers in scope reported at all, 70.1% of what they reported passed the
  quality review and the WUE average excludes dry-cooled rooms and so overstates
  the typical one. A catalog row is read in place of the document it came from,
  so the document's own limits have to travel with it.
- **National averages are refused** under the package's own rule. They exist in
  the report (1.15 to 1.66), but only as labels on a bar chart. The Commission
  also flags the four Member States with fewer than three reporting facilities
  as possibly unrepresentative. Transcribing a figure off a chart is how a
  number stops being able to say where it came from.
- The Commission's own page for the report redirects to EUR-Lex, which serves
  an empty body to anything that is not a browser. The citation is the Council's
  copy of the identical document, which answers 200 — chosen for the same reason
  the Ember citation was moved two releases ago: a source a reader cannot reach
  is not a source.

### Two refusals decided, two that were never refusals and a claim that was false

- **The headline page contradicted every measured model, for twelve releases.**
  `README.md` listed idle capacity among what the package never counts;
  `examples/render.yaml` and `examples/request.yaml` have said the opposite
  since the exclusions list stopped being a constant — *"Idle capacity is
  inside these figures, not outside them."* The same sentence was wrong in
  `LISEZMOI.md`.
- **No sonde could see it.** It is not a figure, not an arithmetic and not a
  link, so the three prose checks and the link checker all looked past it. A
  new one binds the two: a page may not list among its exclusions a subject a
  committed model says is inside. Aimed at the **enumeration**, not the page —
  the first version banned the phrase outright and would have forbidden the
  page from explaining the nuance.
- Both pages now say the true thing, which is more interesting than the false
  one: idle capacity is excluded when the power is a nameplate rating and
  **inside** when it was read off this machine's counters. An exclusions list
  that read the same either way would be false in one of the two cases.
- **Refused by name: continuous monitoring.** Every figure here is per unit of
  work and a daemon has no unit of work; it would have to split a stream across
  whatever happened to be running, which is the attribution measured two
  iterations ago as the least reproducible of three — 67% to 190% across five
  runs against 8% to 49% for the metered total. A number whose spread cannot be
  bounded cannot say how far it can be trusted.
- **Refused by name: reading a cloud invoice.** A bill states money for an
  account over a month. Splitting it across units of work needs a key nobody
  publishes. The refusal names the allowed path beside it, which is to read the
  figure yourself and record it with `source_kind: stated`, **better** provenance
  than the `aggregator` tariff the catalog would otherwise use.
- **Two entries on the working list were not refusals at all.** Extra
  dimensions are accepted. The registry takes them, the annotated template
  ships `egress` and a contract test exercises it. A sixth surface has a
  documented procedure in `USING.md`. Private notes had listed both as
  refusals without anybody checking them against the code.

### What a range of five runs is worth, exactly

- `--repeat 5` records a range and nothing said what a range *is*. The module
  said it was not a confidence interval; the gate said a movement was
  "inside
  the noise the models measured", which sounds like the noise was
  measured. A reader was left to guess. The guess a width invites is "bound".
- It is not a bound and the figure is exact. For **any** continuous distribution
  the next run falls outside the range of the `n` before it with probability **2
  / (n + 1)**. Among `n + 1` exchangeable draws each is equally likely to be the
  largest, so the new one is a fresh maximum with probability `1/(n+1)` and a
  fresh minimum with the same, never both. No shape assumed, none fitted.
  Checked against normal, exponential and uniform draws over 200 000 trials
  each: 0.3334, 0.3329, 0.3337 against a predicted 0.3333 at n = 5.
- **Five runs are exceeded by unchanged work one time in three**. The lever is in
  the arithmetic: to halve the surprise, roughly double the runs.
- Said where it matters rather than only on a page. A quantity's notes end
  *"A range from 5 runs is not a bound: the next run lands outside it about one
  time in 3, whatever the shape of the variation, and nothing need have changed
  for it to."* When `saggio diff` excuses a movement for landing inside a band,
  it now adds *"a 5-run range, exceeded by unchanged work one time in 3"*. A
  gate that excuses something owes the reader how often the excuse is wrong.
- A band built from two ranges reports the **thinner** of the two run counts: a
  product is no better founded than its weakest factor.
- This also settles how the previous iteration's result may be quoted. The three
  attributions kept their **ranking** across three independent series; the
  **factor** between them did not, moving from about four to about fifteen. A
  ranking survives a wide range where a ratio of two ranges does not. The pages
  quote the ranking.

### Which attribution this package uses, decided on measurements rather than taste

- A measured power figure has three readings and the package held all three
  without saying which it stood behind: the metered total, the share of the
  processor domain and the total minus the idle floor. `MEASURING.md` ended that
  section with
  *"which of the two belongs in a cost model is not settled
  here"* for nine
  releases.
- **It is settled now and the numbers settled it.** The three were measured
  side by side over five runs of one command, three separate times:

  | | Range over five runs | Spread |
  |---|---|---|
  | The metered total | 15.25 W to 23.16 W | 49% |
  | Attributed by processor work | 3.209 W to 3.646 W | **13%** |
  | Active power, total minus floor | 1.64 W to 9.83 W | **190%** |

- **The subtraction is refused by name.** It is a small difference between two
  readings that each move, so it inherits both and keeps almost none of the
  signal — five to fifteen times less reproducible than either input across the
  three series. **The domain attribution turned out to be the steadiest figure
  of the three**, steadier than the metered total it derives from, because a
  domain counter does not move when something else on the machine wakes up.
  That was not the expected result.
- **The costs still use the metered total**. The page gives the reason: it is
  the only one a meter produced. Substituting a modeled figure would put an
  estimate under a field marked `measured`. The condition that would change it
  is stated so it can be argued with. The domain share prices *processor* energy
  alone and would understate any accelerator workload.
- The claim is checkable from the file. `measurement.spread` now records what
  the **floor** and the **attributed share** did across the runs, beside the
  runtime and the total it already kept. Without those two the comparison the
  decision rests on could not be redone from a committed model — the same
  defect as the four before it: a figure the run produced and the file never
  got.
- `examples/render.yaml` re-measured to include them; the four pages quoting its
  figures went stale the moment it was. The contract from two iterations ago
  said so before anything was committed.

### The fit a model records can now be checked against the evidence beside it

- A scaling block keeps the sizes and seconds it was fitted over,
  *"so a reader
  can redo the arithmetic rather than take the exponent on trust"*.
  The reader could not. `y = a · x^b` needs both numbers but only `b` was a
  field: the coefficient appeared **only inside the method sentence**, the same
  shape as the projection divisor one iteration ago, one level down. Its own
  docstring calls it *"useful for redoing the arithmetic and not much else"*.
- `measurement.scaling.coefficient` is written now and two contracts use it.
  The fit must reproduce every observation recorded beside it. The two numbers
  the method sentence spells must be the two the fields hold. Both sabotages
  fire: move the coefficient, or move an observation.
- Backfilled into `walkthrough/5-run.yaml` by **refitting the file's own
  observations** with the package's estimator, not by transcribing the
  sentence. The refit lands on the recorded exponent to nine digits and the
  recorded R² exactly, which is what says it is the fit that produced the
  block. It predicts the three observations to within 1.2%, 2.5% and 1.2%.

### A rule measured and rejected: "every field must reach the file"

- Three iterations found the same defect, a figure the object holds and the file
  never gets (`measure --json`, `marginal_watts`, `fraction_completed`). The
  obvious move was therefore a contract over every serializable class. It was
  measured first, as the last two iterations taught.
- **Name matching: 47 of 111 fields (42%) never appear as a key.** Almost all
  are renames — `Spread.values` is written as `runs`, `SliceResult.baseline` as
  `idle_watts`, `MachineProfile` becomes the whole `deployment` block.
- **Value reachability: 24 of 105 (23%)**, under the threshold. Yet every one
  had to be triaged by hand and all but one turned out to be a false positive or
  a deliberate omission. `ServiceHit.pricing_source_url` and `RateTable`'s
  source fields do reach the file, by another path.
- The general rule is therefore not shipped: a contract needing a human verdict
  on each hit is not a contract. The release ships the fix for the one real
  defect it found and a check specific enough to be exact.

### The divisor every projected cost turns on is a figure now, not a sentence

- A model held the run size as `analysis.total_work.stated_as: '400000'` — a
  **string** — and the fraction the projections divide by nowhere at all. Every
  projected cost in this repository rested on a number that appeared only
  inside a method sentence.
- Two numbers the code already had now reach the file: `total_work.units`
  beside the literal token the source spells it with, plus
  `measurement.fraction_completed`, which `SliceResult` has always known and
  never wrote down. The same defect twice (a figure the object holds and the
  file never gets) and the same one as `measure --json` dropping its
  attribution and `marginal_watts` living only in prose.
- A contract requires the divisor a method states to be a figure the model
  holds and requires the two to agree. It fired on every model with a
  projection.
- **It also settled a discrepancy rather than papering over one.**
  `walkthrough/5-run.yaml` divides by `0.001` while its `total_work` says
  400 000, a factor of 400 apart. Both are right and they measure different
  things: 400 000 is the whole run, `0.001` is the share the slice covered —
  and the command in the same block ran `--num_samples 400`, which is exactly
  400 000 × 0.001. The missing field was the slice's share, not a wrong number.
- The report names the new field
  (*"share of the whole run this slice
  covered"*). Both figures are
  declared under the bare-number rule with the reason they are not costs.

### What a machine says it can measure, against what it measured

- `saggio power` reports which counters answer. The suite takes a real slice on
  every platform. **Nothing compared the two.** If IOReport stopped answering
  tomorrow, the report would say `absent`, the slice would come back unmeasured,
  every test would still pass and every figure would quietly become an estimate.
  Two tests now fail in that case. They are the only ones here whose verdict
  depends on the machine underneath them.
- They take opposite branches by design and both were run that way. On this Apple
  Silicon machine the counters answer and an unmeasured reading fails. In a Linux
  container with no powercap the reading must be *absent* **and** state a reason.
  A figure produced there anyway fails. Sabotaged by silencing `PowerMeter.stop`
  on a machine that can measure: report says yes, run says no, the sonde fails.
- **A correction to something this repository believed about itself.** The
  working notes have said since October that
  "the measurement path is exercised
  only on this laptop; CI measures nothing",
  which was wrong. CI runs the whole suite, including the three `slow` tests that
  spawn a real subprocess, on Linux and macOS on every push. It prints
  `saggio power` before them. What was missing was not the running but anything
  that *checked* the result against what the machine claimed.
- Confirmed separately by running the full measured path (`audit --run`,
  `validate`, `render`, `next`) inside a Linux container: the refusals read
  correctly, the model validates, the power is `estimated` from the nameplate
  with the ARM/container reason stated and consent is refused outright when
  there is no terminal to ask on.

### Following every link the repository asks a reader to follow

- The argument of this package is that a figure states where it came from. A
  source a reader cannot reach makes a figure that no longer does. **Nothing
  checked the links.** `docs/check_links.py` follows all 208 of them (the pages,
  plus the catalog rows beside the numbers they vouch for) and sorts the answers
  instead of reducing them to pass or fail.
- **It found a citation that had moved.** The service catalog's Gemini
  pricing row pointed at `ai.google.dev/pricing`, which Google now redirects to
  `ai.google.dev/gemini-api/docs/pricing`. Updated in the catalog and in the
  two example models that had copied it. A redirect is reported apart from a
  refusal for exactly this reason: the document is still there and the citation
  is no longer pointing at it.
- **Four pages also cited an invented source on a real vendor's domain.** The
  recipe for adding a catalog row used `nvidia.com/en-us/data-center/h300/` for a
  graphics card that does not exist. A made-up citation on a real domain is
  indistinguishable from a stale one, the worst a citation can be. Illustrative
  links now live on a domain reserved for documentation. The checker skips those
  **by rule** instead of by a list.
- The audit recipe's example repository is now one a reader can actually audit
  (`github.com/karpathy/nanoGPT`, which the gallery already measures) instead of
  a placeholder that 404s.
- A 403 from Legifrance, ResearchGate or Intel is a robot filter, not a dead
  document. Only a server stating it holds no such document fails the run.
  Nineteen links answer that way today, none of them broken.
- It is a maintenance script and not a test, for the reason `docs/sync_api.py`
  is: a suite that fails because somebody's server is slow teaches people to
  ignore the suite. A contract test checks only that its collector still sees
  both the pages and the catalog rows.

### An arithmetic written in prose must be an arithmetic that works

- Three places spell out a calculation and put the answer beside it, yet nothing
  checked that the words give the answer: a nameplate note
  (*"12 cores x 4.0 W +
  96 GB x 0.3725 W/GB"*), a projection's method
  (*"Whole run = measured slice /
  2.5e-06."*) and a comparison table on a page.
  The new contract parses each and requires it to come out.
- **It found four wrong figures in the committed walkthrough.** Both
  `3-measured.yaml` and `5-run.yaml` projected a whole run with its **money**
  out by 1.15x and its **carbon** out by 0.736x, while time and energy were
  right. The factors name the cause: an electricity tariff refreshed from 0.240
  to 0.276 USD/kWh plus a grid intensity refreshed to 41.2 gCO2e/kWh. The
  per-unit costs were recomputed against the new catalog while the projections
  were left behind, in the repository's own teaching example, through several
  releases.
- They are recomputed from each model's **own stated method** applied to its
  **own current slice cost**. Nothing was invented: the sentence was already
  there and the figure beside it had stopped following from it.
- The projection check is also what reads the one quantity every projected cost
  turns on. A model holds `analysis.total_work.stated_as` as the string
  `'400000'` and the fraction nowhere, so until the divisor becomes a field,
  this test is the only thing that reads it as a number.
- The first version of the check stopped at the first bad dimension and
  reported `money` on two models whose `carbon` was wrong too. It collects now:
  a sonde that hides half of what it found is half a sonde.
- Sabotages, all four firing: a projected value moved, a table's answer moved,
  a stored subtraction moved, a sentence moved.

### A sentence a model carries must be the sentence its own numbers produce

- The pages are checked against the models, the models against the schema — and
  a sentence *inside* a model was checked against nothing. That is where
  iteration #7's fault lived: a note calling a figure the median of five runs
  when it is not.
- `measurement.power_note` must now equal what `baseline_note()` writes from
  that model's own `idle_watts` and `marginal_watts`. Every warning the recorded
  spread obliges must be a warning the file holds. Both sentences moved into
  functions that read a stored block, so the writer and the check cannot drift
  apart. Three sabotages, three failures: changing the stored subtraction,
  changing the sentence and widening the spread without touching the warning.
- **`measurement.marginal_watts` is now stored.** The subtraction was stated in
  prose — *"Subtracting it gives 3.6 W"* — and kept nowhere, so the number the
  sentence turns on was not a field, in a package whose rule is that a figure
  is a field. A second contract test checks the stored power minus the stored
  floor **is** the stored marginal.
- Still prose-only and stated rather than quietly left: the divisor every
  projection turns on. `method` reads *"Whole run = measured slice / 2.5e-06"*
  and the notes say *"a slice covering 0.00025% of the run"*, while
  `analysis.total_work.stated_as` holds `'400000'` as a **string**. Three
  statements of one quantity, none of them a number the schema can see.

### The repository refuses a bare number; it has never refused a sentence

- Four Ralph iterations running, the fault that mattered was in prose and only
  the one about a *number* was caught by a machine: an invented Legifrance
  identifier, a false claim that this package attributes power
  "the way Kepler
  does", a note calling a figure the median of five runs when
  it is not and a `derived_from` that was not a derivation. The validator caught
  the last, a human reading caught the first three.
- Writing the sonde found that **four committed pages had been stale for two
  iterations**. `GALLERY.md` said the render model drew **21.3 W** three lines
  above a paragraph giving its floor as 13.8 W and the figure it holds as 17.4
  W, a self-contradiction in one paragraph. The Kepler comparison in
  `MEASURING.md` / `MESURER.md` still quoted a share, a total, a floor and a
  processor domain from a measurement that had been replaced. Its headline
  conclusion was wrong by a factor of 2.7.
- **The convention now enforced**: inside a section that names a committed
  model, a figure written in **bold** is a claim that the model carries it. A
  figure that is not the model's own — a nameplate rating, a threshold, a
  figure from a paper — is written without bold. The rule is declared in the
  page, by how it is written, rather than in a list of known-bad strings that
  would go stale in the direction that hides the fault.
- A second, stricter rule applies to the numbers a reader meets first: a table
  row linking one model is required to quote that model's value **at that unit
  and that status**. Sabotaging a digit makes the check fail, as does sabotaging
  `measured` to `estimated` on its own.
- The Kepler comparison was re-derived and gained something the stale version
  hid: **the factor is not a constant.** The current measurement gives 3.01 W
  against 0.72 W, a factor of four. The earlier one (a third as idle) gave 2.65 W
  against 1.68 W, a factor of 1.58. The busier the machine, the more the
  subtraction removes and the less the domain counter does. The two methods
  therefore diverge furthest when a reader most needs them to agree.
- **What this still cannot catch**, said plainly: a sentence making a claim
  about the world rather than about a number. "This is how Kepler splits a
  node" would pass today.

### The drift gate now reads the noise the models measured

- `saggio diff` gated a release at ten per cent against numbers whose own
  measurement block said they move by a hundred. **It had the evidence in both
  files it was comparing and read neither.** Two five-run measurements of
  unchanged code, one after the other on one laptop, used to fail six changes;
  they now fail **none**, with eight reported as inside the ranges the two
  models themselves recorded.
- It still fails when the evidence says something moved. The same new model
  against an older one measured *once* fails, because that single value sits
  outside the range the five runs spanned.
- A derived figure's band is the product of the bands it derives from, found by
  walking `derived_from` backwards — exact while each step is proportional to
  its inputs, which is how every cost in a model is built. A figure that
  reaches no measured range gets no band and is gated exactly as before, so
  nothing changes for a model that repeated nothing.
- **The bands only ever excuse the threshold.** A weakened status, a weakened
  provenance, a changed unit or currency, or a deleted quantity still fails
  whatever the noise says.
- Excused *visibly*: the line names both ranges and the summary counts them. A
  release waved through by a hundred-percent band is required to show the reader
  that band. The JSON surface lists `within_noise`, `noise_before`, `noise_after`
  and `excused_by_noise`.
- **What this cannot catch, said in both cookbooks.** A regression is caught
  through whichever dimension was measured tightly. A workload made twice as
  slow fails on `costs.time` and on the projected time, while its carbon,
  money and energy lines are excused — a 109% power band swallows a 100%
  move. The gate is blind exactly where the evidence is, which is intended
  and still a limitation: a regression that raises the power without
  touching the runtime would pass.
- **A projection's band is linked in code, not in the model.** Giving a
  projection a `derived_from` was tried first and the validator refused it
  with the right reason — *states 18000000.0 but does not follow from
  scenarios[0].costs.time* — because a projection divides by a fraction nobody
  named. `derived_from` claims a value **follows arithmetically** from its
  inputs; a band needs only **proportionality**, which is the weaker claim a
  division by a constant actually supports. The stronger claim would have been
  false in eleven committed models.

### One run bounds nothing and the two figures behave differently

- `saggio measure --repeat N` runs the command N times and reports the spread.
  On this package's own gallery model, five runs of the same command on one
  machine a minute apart: the **runtime moved 15%** (1.326 s to 1.538 s) and
  the **measured power moved 109%** (16.13 W to 37.36 W). The runtime is a
  property of the work; the wattage is a property of the room, because a
  counter meters the machine and one of the five caught something else waking
  up. Both carried the same word, `measured`.
- **No fifth status was invented.** Inventing one before measuring what it would
  describe is how the problem started. The addition is a number beside the
  number: `measurement.repeats`, `measurement.spread` and a sentence in the notes
  of every quantity the repeats bound.
- The model holds **one real run**, the run whose runtime was the median. It
  does not hold a median assembled per field, because a model's energy is its
  runtime times its power: medians from different runs would state a pair that
  never occurred together. The power a model records is therefore *not* the
  middle power of the series. The model's notes state this instead of calling
  it a median it is not.
- A quantity measured once now says so
  (*"Measured once, so nothing here bounds
  how far a second run would move it"*).
  Silence reads as stability. The power is precisely the figure that is not
  stable.
- A spread wider than 10% — the threshold `saggio diff` gates a release on — is
  warned about rather than left to a reader to notice.
- **No function-level profile is taken when `--repeat` is above one.** The
  profiler changes what is being timed, so a series with one profiled run among
  plain ones would report a spread the profiler put there. Found by running it:
  the first draft profiled run one and left the other four alone.
- The validator refused the new fields on first write
  (`measurement.repeats:
  is a bare number; wrap it in a quantity so it carries an honesty status`),
  which is the rule working. They are now declared exempt, with the reason: a
  status is a property of a number's provenance and a spread is a property of
  its stability. Collapsing the two would lose both.
- `examples/render.yaml` re-measured with `--repeat 5`; its five runs are in
  the file. Nothing was discarded to make the spread look smaller.
- One new contract test: a `measured` runtime or power must state how far a
  second run would move it. It fired on three models when written.

### A model that said idle capacity was excluded, while pricing the whole machine

- Every model this package writes included the line
  *"Idle capacity. This is the
  cost of one unit of work, not of being ready."*
  in its `exclusions`. For a model built from a nameplate rating that is true. For
  a model whose power was **read off this machine's own counters** it is false, as
  three committed models proved. `examples/walkthrough/5-run.yaml` priced its unit
  of work at **31.9 W** while its own measurement block, three fields above,
  recorded **2.9 W** as the attributable share. A factor of eleven, inside one
  file.
- The exclusions list is no longer a constant. `saggio audit --run` writes the
  line that is true of the figure it just obtained. `saggio measure --into`
  **rewrites** the line it has just falsified: it names the floor the machine was
  drawing and the share of processor work the run was, then admits that the costs
  below use neither.
- A measured `power_draw` now states **both** of its boundaries. The hardware
  one (which counters answered, what silicon they see) was always there. The
  workload one, *"This is the whole machine's draw, not this run's alone"*, was
  not; without it a reader takes the figure for the run's own.
- Three contract tests over every committed model: none may claim idle is
  excluded while its power is `measured`; the idle line must be the one the
  package would write today, regenerated from that model's own measurement
  block; and a measured wattage must name its workload boundary. The first
  fired on four models when it was written.
- `saggio measure --json` emitted a hand-listed payload that dropped the
  attribution the same command had just computed: the warning quoted a share of
  processor work that no field of the JSON held. The command now emits the
  mapping a model is given. The text output prints the attributable figure beside
  the baseline subtraction instead of only the half that flatters.
- `examples/render.yaml` was re-measured so a gallery model carries the block:
  **21.3 W** during the slice, **9.9 W** before it, **2.65 W** attributable from
  a 14.7% share. Runtime 0.0277 s, carbon 1.01e-05 gCO2e. `examples/request.yaml`
  keeps its figures, which [`BOUNDARIES.md`](BOUNDARIES.md) cites.
- [`MEASURING.md`](MEASURING.md) / [`MESURER.md`](MESURER.md) said this package
  attributes power *"the way Kepler does"*. It does not. Kepler v0.10 divides
  **active** power — the total minus the idle baseline — by the share
  ([formula](https://sustainable-computing.io/kepler/usage/power-attribution/));
  this package multiplies the share by the **processor domain's own counter**.
  On `examples/render.yaml` that is 1.68 W against 2.65 W, **a factor of 1.58
  from the same measurement**. The page now states both and picks neither.
- [`LANDSCAPE.md`](LANDSCAPE.md) / [`PAYSAGE.md`](PAYSAGE.md): the
  "nothing is
  attributed to a process" gap now says what *is* recorded and
  that the costs still use the whole figure.
- **Both reports rendered the measurement block by printing every scalar and
  skipping anything nested.** Three fields are nested. A reader needs all three:
  the share that is the entire justification for the attributed figure printed
  above it, which counters answered and the per-subsystem split (the only
  measured split in the report). The Markdown report, committed beside every
  model in the gallery, showed none of them. The scalars it did show arrived
  without units (`attributed watts | 2.65`). Both reports now take labeled rows
  from one function. When a field of the block never reaches the page, a contract
  test fails.

### The energy line of an EU AI Act filing

- Annex XI makes a provider of a general-purpose AI model document its **known or
  estimated energy consumption**. Where that consumption is not known, the annex
  permits an estimate **from the compute used**, which is this package's method
  written into law. The obligation has been enforceable since **2 August 2026**
  (up to 3% of worldwide turnover or €15 million). Models placed before 2 August
  2025 have until **2 August 2027**.
- [`ANNEX-XI.md`](ANNEX-XI.md) / [`ANNEXE-XI.md`](ANNEXE-XI.md) maps the
  requirement onto what a cost model already holds, line by line. It is equally
  explicit about what it does not do: it is not a filing, it covers one unit of
  work on one machine and it documents energy and leaves the rest of the annex
  aside.
- The methodology is still being written. The Commission consulted between April
  and June 2026 on measuring AI energy. The AI Office is to publish a summary.
  Delegated acts may set methods
  "with a view to allowing for
  comparable and verifiable documentation". Those
  two words are this package's design brief, so the page says what it already
  does about each.

### A page about boundaries, because two companies just proved the point

- Google published **0.03 gCO2e** for a median Gemini prompt and Mistral **1.14
  gCO2e** for a four-hundred-token response. Roughly thirty-eight times apart,
  yet neither is evasive: one counts a contract's electricity and the idle
  capacity reserved to serve you, the other counts the grid average and the
  factories.
- [`BOUNDARIES.md`](BOUNDARIES.md) / [`FRONTIERES.md`](FRONTIERES.md) takes one
  committed model — `examples/request.yaml`, measured — and shows what its
  figure becomes under four boundaries. Two are computed; **two are refused**,
  each naming what it would need.
- The arithmetic is the package's own, on the catalog's own figures. Amortize
  NVIDIA's ISO 14067 footprint for an HGX H100 over the same runtime and the
  manufacturing term is **three to six times the electricity**, with the
  hardware lifetime alone moving the answer by a factor of two. A figure that
  leaves manufacturing out is not a conservative figure; it is a different one.

### The verb for the person holding fifteen open fields

- An audit comes back with every cost open. Each field holds a sentence about
  what would resolve it, but nothing says which to answer first. The fields are
  not independent: on one of the gallery's own models, **one question closes
  five numbers** and forty-six close only themselves. A reader working top to
  bottom spends the afternoon on the ones that settle nothing else.
- `saggio next cost_of_running.yaml` ranks them. The ordering is arithmetic: a
  quantity names its inputs in `derived_from`, so reading those edges backwards
  shows which other quantities would become computable, indirect ones included.
- **It invents no questions and asks for nothing derived.** Every line is a
  field the model already holds open, quoted in the sentence the model already
  wrote for it. A field this package computes itself is never put to a human:
  that would be asking a person to do the arithmetic, unprovenanced.
- A field that closes nothing else is still listed. *Closes only itself* is the
  honest description of a water figure or a contracted emission factor, not a
  reason to hide either.
- `saggio.next_questions` and `saggio.questions_payload` in the library,
  `POST /next` on the HTTP surface and therefore a tool an agent can call.

## 1.5.0 — 2026-10-17

Three more ways to reach the same engine, in the first release where *whose
emission is this* is answered on every surface instead of on one. Nothing here
breaks: every public name resolves as it did, the schema is unchanged and the
two new surfaces arrive as an extra the default install leaves out.

### Two defects the release build found, which the suite could not

- Installing the wheel into an empty environment is the only test that resolves
  dependencies as a user's install does. This package had never run that test for
  the new surface. The install failed on the first attempt, at import, before
  serving a single request.
- **`fastapi-mcp` asks for `mcp>=1.12` with no upper bound** and calls
  `Server(name, description)` with two positional arguments. `mcp` 2.0 made
  everything after the name keyword-only. A fresh resolve therefore installs a
  protocol library the adapter cannot import: a `TypeError` at import time instead
  of a dependency conflict. Nothing in the resolver objects. Nothing in a
  development environment that already holds an older copy ever notices. Both
  extras now carry `mcp>=1.12,<2`, bounded here because the package that should
  bound it does not, while this one is what a user installs.
- **The protocol server was reporting a paragraph as its version.** That same
  constructor's second parameter is the version, so a client listing its servers
  showed the application's whole description where a version belongs. An agent
  asked which server version answered would have quoted prose. The version is now
  set again after construction and a test holds it there.

### The catalog was re-read for this release, not re-dated

- All four refreshable columns asked their sources on release day: Ember's
  published yearly dataset for the thirty-eight carbon figures, GlobalPetrolPrices
  for the tariffs, the IANA database for the sixty-four timezones, Boavizta for
  the four processor footprints. **Nothing moved by more than the catalog's own
  precision**. The dates now record that somebody looked.
- It matters because of what the alternative looks like. The rows were sixteen
  days from the end of their window. A window that closes shortly after a
  release invites bumping a date instead of reading a source, the one outcome
  the whole freshness mechanism exists to prevent.

### Two gaps in the cookbooks and the checks that now watch for them

- `scopes` shipped two releases ago and answers the question this release is built
  around, yet appeared in **neither cookbook**. `machine` had never been in them
  either. Both are in now, in both languages, with what each prints and why.
- The check that would have caught it: **every verb the parser knows must be
  shown in both cookbooks**. The pages promise every command a reader is
  expected to type, yet nothing compared that promise against the parser that
  defines them.
- A second check, from the same shape of defect: **a version printed in prose
  must be the installed one**. `python -m saggio --version` is documented with
  its answer beside it. That answer goes stale on the next release, in the one
  place a reader looks to find out which version they have.

### The release notes exist in the other language

- This file is published as an Atom feed on the site, so a French reader
  subscribing to release notes was handed English. [`JOURNAL.md`](JOURNAL.md) is
  the twin, all eight releases of it. The site builds **`fr/feed.atom`** from that
  twin with its own title and its own entry identities.
- The two halves share the same version headings on purpose: one builder reads
  either. A release that existed in one language and not the other would be a
  release only half announced.

### Three more ways in, over the same engine

- The library and the command line reach everybody who installs a Python package,
  a group that leaves out the person who has to file the figure. There is now an
  **HTTP surface**, `pip install "saggio[api]"` and `uvicorn saggio.api.app:app`,
  with routes for validating, placing, rendering, comparing, reading the catalogs
  and auditing a repository.
- An **agent surface** sits on the same application: `uvicorn saggio.api.mcp:app`
  serves Model Context Protocol tools at `/mcp`. They are generated from the
  application's own OpenAPI document, so a tool's name is the route's identifier
  and its description is the route's docstring. Nothing is written twice, which
  is why nothing can drift into an agent telling somebody the wrong scope.
- **Two refusals are in the shape of the HTTP surface rather than in its
  settings.** No route measures at all: measuring executes a repository's code
  with the server's permissions, with nobody over a network to ask for consent.
  `/audit` clones nothing unless the operator sets `SAGGIO_API_ALLOW_CLONE`.
  Otherwise it answers with what cloning would take.
- `placed_model` is new in the library. The whole-model placement used to be
  assembled inside the `scopes` command, where the other surfaces could only have
  reached it by copying. A copy that drifted would leave this package disagreeing
  with itself about which line of an inventory a figure goes on. A test now
  asserts that the route returns what the library returns, field for field.
- A `Dockerfile` and a `docker-compose.yml` ship both surfaces with the clone
  switch off, a read-only filesystem, no capabilities and a non-root user.
- [`USING.md`](USING.md) and [`UTILISER.md`](UTILISER.md) say what each of the
  five surfaces is for, what none of them is allowed to do and how to add a
  sixth.

### The skill stayed silent for half the people it was written for

- Its description fired for an engineer who says "cost per request" and not for
  the sustainability team asking the same question in its own words: which
  scope, which method, what the auditor needs to see. Both vocabularies are now
  in the description, in both languages, inside the published 1024-character
  ceiling.
- The workflow never mentioned `scopes`, the one verb that answers the second
  reader. It is now a step of its own, with the market-based refusal and the
  fact that water has no scope.
- A reference of its own, `references/inventory.md`, for what an agent may and
  may not say to the people who file the figure.
- The evals gained a **triggering** section. Every case in them tested a skill
  that had already loaded; whether it loads at all is the first thing that can
  fail and nothing was watching it.
- [`TRIGGERS.md`](TRIGGERS.md) refused *organizational carbon accounting*
  wholesale, which swallowed the adjacent question it does answer. A whole
  inventory is still somebody else's job; where the software's own figure
  belongs in one is not the same question and no longer shares its refusal.
- That page also had no French half, which for the audience it was just widened
  to reach was the wrong half to be missing. [`DECLENCHEURS.md`](DECLENCHEURS.md)
  is it, carrying both vocabularies on purpose: a French team reading it still
  sees the English phrasings its own engineers will type.


### macOS is back in the gate and found something on its first run

- Nearly all of this package's power-counter code is macOS-only. No CI job had
  read a line of it since the matrix was cut to one. A regression in `IOReport`
  would have shipped and been found by a user. The runner is Apple Silicon, the
  hardware that code is for.
- It was dropped because it was red. What made it red was fixed afterwards, in a
  different commit, without anybody going back to check — tests that encoded a
  developer's machine rather than the product. Bringing it back cost nothing but
  the look.
- `workflow_dispatch`, so a change to the gate can be tried on its own branch. A
  CI change that can only be tested by merging it is a CI change nobody tests;
  this one was wrong on its first run and right on its second, on a branch.
- Each run prints `saggio power` before the suite, so a counter that stops
  answering says so in its own words rather than through whichever test happens
  to notice.

### `TZ=Japan` was being silently ignored in favor of the laptop

- The first macOS run failed on an assertion that a timezone name contains a
  slash. A CI runner is set to **UTC**, which no developer's laptop is. The suite
  had never run anywhere that was.
- The assertion was the smaller half. `UTC`, `GMT`, `Japan`, `Singapore`,
  `Israel` and `EST5EDT` are all real entries in the timezone database and none
  of them has a slash, so the reader **discarded the `TZ` somebody had
  deliberately set** and used the machine's own zone instead. Setting
  `TZ=Japan` on a laptop in Paris did not get you Japan; it got you France,
  silently, with a French grid intensity in a file somebody would quote.
- The slash was never evidence in the other direction either: a POSIX `TZ`
  *rule* string sometimes contains one yet names no zone. `TZ=/etc/passwd`
  was returned as a timezone name because it has a slash in it.
- All three sources — the environment variable, the `/etc/localtime` symlink,
  the standard library — now ask the **timezone database** the same question,
  through `zoneinfo`. No network and no dependency: those are the files
  `/etc/localtime` already points into.
- A name the catalog does not list still gives **no country rather than
  another one**. `Japan` is a compatibility name the database keeps and the
  catalog lists `Asia/Tokyo`, so the country stays open. The open country is
  the right answer and the whole point: before the fix the name resolved to
  wherever the developer was sitting.

### A number now says which line of a GHG inventory it goes on

- This closes the gap between the two people who have to agree. An engineering
  team produces a carbon figure; a sustainability team cannot file it, because
  *whose emission is it* is a question the figure never answered. Filed as
  scope 2 when the machine was rented, the figure double-counts against the
  provider's own disclosure. Left out, it is simply missing.
- The GHG Protocol settles it with one fact, **who buys the electricity and owns
  the machine**. That fact was already in every model as `deployment.provider`.
  The providers catalog now records it as `operated_by`, so the rule is data
  instead of code. Own the machine and the electricity is your **scope 2** while
  the hardware is your **scope 3 category 2**. Rent it and both are **scope 3
  category 1**, because you bought a service.
- `saggio scopes model.yaml` prints the placement, the reason and the standard
  that settles it. `--json` for a pipeline. Every rendered report (Markdown,
  HTML, Word, PDF) includes the same in a section of its own, in both languages.
- A provider nobody classified gets **no scope at all** instead of the nearest
  guess. The two answers differ by which legal entity reports the emission. A
  wrong one looks as tidy as a right one.
- Energy is placed as what it is: the activity datum a scope figure is computed
  *from*, not an emission. Water has no scope, because it is not a greenhouse
  gas. Both say so in a sentence, because "not applicable" in a report reads as
  an omission.

### The scope 2 figure says which of the two methods it is

- A grid average **is** the location-based method, by definition. The GHG Protocol
  requires scope 2 to be reported both ways wherever contractual instruments
  exist. The amended European standard spells out the same pair. This package
  reported one of them and said nothing about which.
- It now says so and names the missing half: a market-based figure is computed
  from a supplier-specific factor, from the instruments you hold or from your
  market's residual mix. None of the three is derivable from a grid average. The
  package therefore reports neither a market-based number nor a zero. It gives a
  shopping list instead of a dead end.

### The other half of scope 2 is now a figure, not an apology

- The section above named the missing half and stopped there. A shopping list is
  better than a dead end, but a sustainability team reading it still has to leave
  the tool, compute the second number somewhere else and reconcile two documents.
  Scope 2 is required **both ways**. Reporting half of it was a feature gap
  wearing a good explanation.
- `carbon_market_based` is a canonical dimension now, computed from
  `assumptions.market_carbon_intensity`, **the one fact only the organization
  holds.** State the factor and the figure appears beside the location-based one,
  from the same energy, labeled with the method that produced it and drift-gated
  the same way. State nothing and the shopping list prints as before. The figure
  is never derived from a grid average, which is the other method by definition.
- **It is held to a stricter provenance rule than anything else in the model.** A
  missing `source_url` elsewhere is a warning; here it is an **error**. Every
  other number has a source a reader shares and a refresh command that re-reads
  it. This factor has neither: nobody but you holds the contract. Nothing here
  goes and looks, so without its document the factor is unverifiable by
  construction. A missing `retrieved_date` is a warning, because a contract factor
  is restated every year.
- **A market-based figure alone is warned about.** It is the half a contract
  improves. Published without its companion, it reads better than the disclosure
  is. Correspondingly, the location-based placement stops saying the pair is
  broken once the pair is whole. The sentence that replaces it says the one thing
  a whole pair invites getting wrong: the market-based number does not replace the
  other, because a contract does not change which electrons the grid delivered.
- **On rented hardware no row is written at all.** The pair lives inside
  scope 2; on a vendor's machine the electricity is the vendor's scope 2 and the
  pair is the vendor's to disclose. What reaches you is one purchased service in
  category 1, where the standard draws no such pair. An audit there leaves
  nobody holding a `TODO` that can never become true — and a model moved to a
  vendor after the fact is told why its row lost its scope, in words.
- **The projection onto other hardware keeps whichever methods the scenario
  carries**, for the same reason water is projected: a dimension that vanishes
  between two tables of the same report looks like an answer rather than an
  omission. The sentence saying what was held constant now names the contracted
  factor as the assumption least likely to survive the move — a supply contract
  is signed for a site.
- **The restatement in kilometers says which figure it restated**, but only where
  there are two. It has always restated the location-based number, which was
  unambiguous while it was the only carbon on the page. Beside a figure that can
  differ from it tenfold, it was not. That line is the one a non-specialist reads.
- Found while wiring it up: the `scopes` command decided which unplaced
  emissions to explain from its **own two-item copy** of the emissions list, so
  the most specific refusal this package writes printed nowhere.

### `INVENTORY.md` / `INVENTAIRE.md`

- The page for the person who files instead of the one who measures. It holds the
  scope mapping and why, plus what the status taxonomy and the provenance contract
  give an assurance provider. It also lists six things this tool does not cover:
  no IT estate, a market-based factor it computes from but will never invent, no
  end of life, no netting against removals, a cloud figure that is a model instead
  of an invoice and a small catalog.
- The rules it is written against were checked on 2026-10-14 rather than recalled.
  They are the three GHG Protocol documents and [Directive (EU)
  2026/470](https://eur-lex.europa.eu/eli/dir/2026/470/oj/eng), with what the
  Omnibus did to the CSRD population. They also cover the renumbering of the GHG
  disclosure from E1-6 to E1-8 in the amended ESRS. Last comes the French
  regulatory *bilan GES* under article L. 229-25, a separate obligation with its
  own filing.
- **A citation in that page was invented and caught before it shipped.** The
  Legifrance article identifier for L. 229-25 was written from memory rather
  than read. It pointed at a different article. Found by trying to follow it.
  The rule this package applies to its catalog applies to its prose.

### `LANDSCAPE.md` covers the other side of the room

- The tools a sustainability team already has, which the comparison table
  deliberately does not score: the carbon accounting platforms that are the
  system of record for a whole inventory and cannot read your code, Boavizta
  (whose API already computes four of this catalog's processor footprints and
  whose GPU half is refused by name), the Green Software Foundation's Impact
  Framework and Climatiq.

### Thirty-eight carbon rows cited a link that showed a reader an error

- Every grid row cited `api.ember-energy.org/v1/carbon-intensity/yearly`. Asked
  without a key, that endpoint answers **HTTP 403** and
  `{"detail":"No API key set"}`. Every carbon figure in the catalog, in the
  eleven committed example models and in the eleven reports rendered from them
  therefore had a citation that showed whoever followed it no number at all. The
  package's entire proposition is that a figure states where it came from and can
  be checked there.
- The rows now cite [Ember's published yearly
  dataset](https://ember-energy.org/data/yearly-electricity-data/): the same
  series, CC-BY-4.0, no key and a page that opens. The endpoint is still named in
  the catalog header and in the module, where naming it is provenance of method
  instead of an invitation to go and look.
- **The suite already had a test for exactly this fault**, written when four
  processor rows were found citing an endpoint that answers a reader with the
  wrong number. The test was handed one URL and told about that URL only, so
  Ember's stayed in thirty-eight rows for three iterations, passing it. The rule
  is now `ENDPOINTS_A_READER_CANNOT_FOLLOW`, declared by the modules that hold the
  endpoints. It is checked over the examples as well as the catalog: the examples
  are the surface the first version never looked at, where the defect had been
  copied twenty-two times.
- `STANDARDS.md` had *described* this defect and argued itself out of it: Ember's
  answer was "unhelpful but true". It is not true. A citation claims the figure is
  checkable there. Nothing is checkable at a 403.

### A refresh now reads Ember without a key and says which half answered

- `saggio catalog refresh grid --column carbon` reads the published dataset by
  default. A key is still used when one is offered. The run prints which of the
  two answered rather than leaving it to be inferred from whether it worked.
- This is not the substitution this module refuses. The refused one is a
  *different measure* wearing the same units — Our World in Data's **lifecycle**
  intensity where this column is **operating** emissions — and that refusal is
  intact. Ember's own dataset was checked against the API country by country
  before being adopted: 36 of the 38 agreed to better than half a percent,
  thirty of them to better than a tenth, several to three decimal places.
- Why it matters beyond convenience: a column only a credential-holder can re-read
  is a column that stops being re-read. What happens instead is that somebody
  bumps the date, the one outcome this whole mechanism exists to prevent.
- `--api-key` and `EXAMPLES.md` / `EXEMPLES.md` said a key was required. Both now
  say what is true. `--year` also says that the most recent year is not the same
  year for every country.

### Ukraine's 2022 figure had been shipping as a 2025 one

- The two countries that did *not* agree in that check are the interesting part.
  **Ukraine** matched Ember's **2022** value to three decimal places — 250.5
  against 250.525 — while its row said `carbon_data_year: 2025`.
- The cause was one line. The refresh took the newest data year across all
  thirty-eight countries and stamped it on every row. Ember publishes most
  countries to 2025 and Ukraine only to 2022, so the one row the source had not
  caught up on claimed a currency it did not have. Nothing about the number could
  show it: 250.5 is an unremarkable intensity. The stamp was the only place the
  three-year gap was ever going to appear.
- Each row now holds **its own** data year. A refresh names the countries the
  source has not caught up on rather than burying them in a maximum.
- **Belgium** was the other: 125.8 on file against 151.3 published, a 20% upward
  revision inside the one-month freshness window. Not a defect — a reminder that
  the window is an upper bound on staleness, not a guarantee of accuracy. Eight
  countries' figures moved on this re-read and all eight are now current.

### A TPU v4 has a footprint that four other TPUs deliberately lack

- Google published a cradle-to-gate LCA of five TPU generations
  ([arXiv:2502.01671](https://arxiv.org/abs/2502.01671), ISO 14040/14044). The
  paper gives the first manufacturing figure for an AI accelerator from the
  people who designed it, modeled from the node, die size and yield nobody
  outside has. Its Table 1 separates the accelerator's own emissions from the
  host processor's and the datacenter's, the boundary this catalog's other
  accelerator rows already use.
- `TPU-v4` holds **366.0 kgCO2e** per chip, HBM included, host and building
  excluded and named. That makes the eighth footprint in the catalog and the
  fourth accelerator.
- The same paper gives v4i, v5e, v6e and v5p. They are **not** added. The paper
  publishes no power figure of the kind every row here holds: `tdp_w` is a
  datasheet rating. What the paper has is a measured mean across a production
  fleet. That is a better number for estimating energy but a different quantity.
  Putting one under the other's name would make the column mean two things.
- A small confirmation worth recording: the paper's own specification for the
  v4 — 275 TFLOP/s BF16, 32 GiB — is what the row already said from Google's
  documentation. Two readings of the same part agreeing is the only reason to
  believe the footprint belongs to this row.

### Six pages quoted a count of the catalog and nothing checked it

- "Three accelerators out of 25 rows and four processors out of 12" appears in
  `README.md`, `LISEZMOI.md`, `STANDARDS.md`, `NORMES.md`, `LANDSCAPE.md` and
  `PAYSAGE.md`. Adding one row to `hardware.yaml` falsifies all six at once. No
  test looked: the same shape as the release preface that said
  "twenty-one entries" above twenty-three.
- A contract test now reads the counts out of the prose, in both languages and
  both phrasings, then compares them with the catalog. `CHANGELOG.md` is exempt
  on purpose: its old entries say *seven footprints* and should go on saying so,
  because they describe a release where that was true.

### Three tests were reaching the network and one of them passed because of it

- Found while changing which function the carbon refresh calls. A test that
  stubbed the API path left the keyless path free to download the real
  thirty-megabyte file — and then **agreed with it**, because the real figure
  for France happened to be the number the test had written down.
- Both paths are stubbed together now, through one helper, so neither branch can
  reach a socket whichever one the environment selects.

### A Word file and a PDF say what made them and when

- The title block of a `docx` and a `pdf` now names **saggio** as the author and
  carries the date the document was produced. Before this, both were blank:
  a reader holding the PDF had no way to tell whether it had been written by a
  person or generated, nor when.
- The date is deliberately **not** the one already in the body. *Last updated*
  is a fact about the model — when somebody last changed a number in it — and
  the title block is a fact about the file. A document produced today from a
  model untouched since June states both, which is the whole point: a stale
  figure must not acquire a fresh-looking date by being exported again. A test
  holds the two apart.
- `--author` puts a different name on a client deliverable. `--generated`
  states the date verbatim (`2026-Q2`, `submitted 14 March`). Passing no
  author at all drops the line without dropping the date with it.

### The conversion can be told to refuse the network

- Found while reading what the converter actually does: since its 2.5.0 it
  fetches a branded template over HTTP whenever no reference document is given.
  The default is pleasant and surprising. A render fails on a train. Two renders
  of one model come out different when a template has moved.
- Neither is a defect, nor was either declared. `--offline` now refuses every
  network-touching step. The behavior without it is written down instead of left
  to be discovered.

## 1.4.2 — 2026-10-04

The first release published to a package index and the one whose long
description works there.

### The header logo points at a host that serves images

- `README.md` is the long description, so an index renders it as the project
  page. Its header logo was an HTML `<img>` with a **relative** source, which
  on an index resolves against the index's own domain and shows nothing.
- The round of absolute links in 1.4.1 walked past it, because the check that
  found those read Markdown link syntax. An `<img>` tag is not Markdown link
  syntax. The contract now reads every form a reference takes: link, `src`,
  `href` and the reference-style spelling.
- Images carry a second trap: on the forge, `blob/` answers with an HTML page
  and only the raw host answers with the image bytes. Both were measured —
  225 KB of `text/html` against 3.2 MB of `image/png` — before choosing, because
  a rewrite to `blob/` would have been absolute and still broken.
- This is a separate release rather than a correction folded into 1.4.1
  because the long description is baked into the metadata: shipping it under
  that number would have put content on the index that the `1.4.1` tag does not
  contain. That is the defect 1.4.1 itself was cut to stop repeating.

### A malformed tag that no renderer complained about

- The repair above went out once with the tag mangled (a stray quote, the
  attributes before it gone). It was correct when written and correct when
  rendered. When it was staged it was not, with nothing in between to look
  again.
- Worth knowing for anyone relying on `twine check`: the renderer **accepted**
  the malformed tag without a word and silently dropped the attributes it could
  not parse. The page would have rendered a logo that simply looked wrong, with
  no tool anywhere reporting a fault.

## 1.4.1 — 2026-10-04

A release that contains what its notes describe, which 1.4.0 did not.

### 1.4.0 was tagged before the work its notes claimed

- The tag was cut at a commit whose continuous integration **failed**. The two
  sections that opened its notes described commits that landed after it. Anybody
  installing that tag got neither.
- Nothing has been moved or rewritten to hide that. The tag stays where it is. The
  two sections move down here beside the commits they describe. This entry records
  what happened. A project that asks every figure to declare how far it can be
  trusted does not get to quietly re-point a release.
- Its own preface had already noticed, without anybody reading it: it announced
  twenty-one entries and carried twenty-three. Moving the two that did not
  belong to it makes the sentence true rather than having to edit it.

### A measurement is not promised on a machine that cannot take one

- The end-to-end journey for `--run` asserted that a runtime comes back
  **measured**. That holds on a laptop, where the slice really does run. It
  failed on the continuous-integration runner, where nothing could consent to
  executing somebody's code and the runtime stayed open. The runner was right.
- Leaving a runtime open is the correct answer on a machine that cannot or may
  not measure. The journey now checks the promise that holds either way. A
  measured runtime has a positive number and a note naming what was timed. An
  open one has no number at all.
- The journey takes **both** branches on purpose rather than whichever the
  machine offers. One run has standard input closed and a home directory of its
  own: a scheduled job and a container invoke this that way, out of reach of any
  consent. The other run is a normal one.

### The README's links survive being republished

- Fourteen links in `README.md` were relative. That file is also the package's
  long description. An index renders it on its own domain, where
  `](EXAMPLES.md)` resolves to a page that was never there. Each of the links
  works in a checkout and on the forge. They would have broken only on the one
  surface nobody looks at.
- They are absolute now. A contract test refuses a relative link in the file
  the index renders. The other documents keep theirs: they are read where they
  live, where a relative link is the one that survives a fork.
- Found by building the wheel, installing it into an empty environment outside
  the repository and running the journeys against it. The same run confirmed
  that all twelve catalog and template files ship and that the console script
  reports the version declared in the metadata.

### Fewer tests, more of them functional, with a job half as long

- **2,174 cases become 1,701**, with nothing stopped being checked. Three
  catalog rules were parametrized over all 111 rows and one documentation rule
  over all 152 commands: 333 and 152 cases, each saying the same sentence about
  a different key. Collapsed, each is one test that walks everything and **names
  every offender in one failure**. Somebody fixing them needs that list, not
  whichever row pytest stopped at.
- **Eight functional journeys** added, through the command line as a shell runs
  it. They start a model, audit then render then read, fail a lying model, turn
  an open runtime into a measured one, fail a drift gate, produce an HTML report
  that reaches for nothing, tell a usage error from a verdict by exit code and
  report freshness for the weekly job. The whole file runs in **11 seconds**.
  Gutting the validator or collapsing an exit code fails the journey named for
  it.
- **`python -m saggio` now works.** The package had a console script and no
  `__main__`, so it answered *"'saggio' is a package and cannot be directly
  executed"* — which reads as a broken tool rather than a missing file. Found
  because the functional tests need to run *this* working tree rather than
  whatever is on the PATH.
- The job runs `pytest -n auto`. Every test still runs, spread across the runner's
  cores. It went from **144 seconds to 53** locally. It stays short as the suite
  grows, which is the only way a gate remains one somebody waits for.

### A test that only ran on the author's Python

- The contract added in this release to hold `pyproject.toml` against
  `__version__` reached for `tomllib`, which **arrived in 3.11**. This package
  supports 3.10. Continuous integration runs 3.10 because it is the version most
  likely to refuse something. It refused this, on the commit that added it:
  green on a 3.13 laptop, red on the floor of the range.
- It reads the version with a narrow expression now, scoped to the `[project]`
  table so a version pinned for a dependency further down cannot be mistaken
  for the package's own. Checked on both 3.10 and 3.13 before being pushed.


## 1.4.0 — 2026-10-04

Twenty-one entries accumulated under the previous heading before anybody
stopped to cut a release. Nothing here is breaking. Two of 1.3.0's own claims
were corrected along the way. Those corrections are described below instead of
quietly folded into the text above: *A derivation is checked* was closed only
for the shapes it had been tested against. The catalog's provenance was honest
per row before it was honest per column.


### The grid catalog is one vintage, from one source

- The 38 country intensities are refreshed from the Ember API, data year 2025.
  Each row now carries `carbon_source_url`, `carbon_retrieved_date` and
  `carbon_data_year` of its own, rather than inheriting the row's: the carbon
  figure and the tariff beside it do not come from the same place and do not
  move together.
- Checking the old figures first against every year of Ember's full series, to
  confirm the catalog was merely a year behind, showed it was not. The committed
  values best-matched Ember years scattered from 2000 to 2025 (**eight countries
  matched no Ember year within 8%**). Sweden stood at 13 gCO2e/kWh where the
  lowest figure Ember has ever published for it is 34.91. Every row cited Ember.
  A `source_url` that does not contain the number beside it is the exact failure
  this package exists to object to.
- `DeploymentContext.grid_intensity` reads the carbon provenance rather than the
  row's. Without that it reported an API figure read today under the URL and date
  of a web page read last month — a false provenance introduced by the very
  commit that fixed the numbers.
- `saggio catalog refresh grid` sent `is_aggregate_series`, which is not a
  parameter this API has; the published schema spells it `is_aggregate_entity`.
  Unknown query parameters are ignored rather than refused, so the filter the
  code believed it was setting was never set.
- The two walkthrough models had a carbon figure derived from the old intensity.
  The arithmetic check added in this same release caught both, by name and with
  the right answer beside them, which is what it was written for.

### A Sources section that is merely most of the sources

- `STANDARDS.md` and `NORMES.md` cited **three sources in their body that the
  Sources list did not name**: the parametric-model paper, its dataset and the
  processor-footprint method the four CPU rows point at. All three were added to
  the page over two days without anybody going back to the list.
- A reader who checks the list and finds nothing about the processor footprints
  concludes they rest on nothing, which is worse than no list at all. Fixed in
  both languages. A contract test holds the fix and fails naming the URL.
- Two addresses for the SCI specification both answer and neither redirects, so
  they are declared the same source rather than inferred to be — a rule that
  guessed would hide real omissions behind a heuristic.
- Found by looking at the rendered page rather than by reading the Markdown.

### A derivation that goes in a circle is reported

- Direct self-reference was caught; **a circle through an intermediate was not**.
  Two assumptions deriving from each other validated clean, with no error and no
  warning. The weakest-link rule assumes a chain walks back to a fact. A circle
  has no bottom: the package computed a status out of nothing and stated it as
  confidently as the rest of the page.
- Found by an adversarial probe against shapes not tried in earlier rounds, then
  confirmed by printing the entire report rather than filtering it. Circles of
  two, three and five steps are reported now, including one reached from outside
  and two separate circles in one model. The message names the circle **in the
  order a reader would follow it**.
- A diamond, a long honest chain and one input named twice stay silent — a walk
  that marked a node *visited* rather than *being visited* would call every
  diamond a circle.

### A citation a reader follows must not show them a different number

- `source_url` exists so a reader can check the figure beside it. Two of the
  sources are APIs. They answer a reader differently from a program. Ember
  returns `{"detail":"No API key set"}`, unhelpful but true. **Boavizta returns
  19.0 kgCO2e**, the default for an unnamed chip and the exact figure this
  package refuses on import. Four processor rows cited that endpoint, so anybody
  who clicked saw a number with nothing to do with that row's processor.
- Those rows now cite the page explaining the method. Their scope names the
  endpoint they were computed by. There it counts as provenance rather than an
  invitation. A contract test refuses that endpoint in any field a reader
  follows. Putting it back fails by row name.
- **Introduced by the commit that split provenance per column** — the fields
  were made honest and the links were never followed as a reader.

### The embodied figures are cross-checked against an independent dataset

- The dataset the last release was waiting on has been published:
  [Zenodo 10.5281/zenodo.20321644](https://doi.org/10.5281/zenodo.20321644),
  CC-BY-4.0, 174 NVIDIA cards from 2013 to 2024, from
  [arXiv:2607.01258](https://arxiv.org/abs/2607.01258). It was fetched and the
  comparison run.
- **A100: 127.6 here, 123.2 there, 3.4% apart.** Two methods sharing no inputs (a
  teardown with primary elemental analysis, plus a parametric model from die area
  and memory) landing that close is the best evidence available that the one
  non-vendor figure in the catalog is about right.
- **H100: 164.0 here, 196.5 there, 19.8% apart.** The paper explains the gap
  itself. It estimates memory higher than NVIDIA does, from a different life-cycle
  database, with the processor and board lower. The vendor figure is kept
  (third-party verified under ISO 14067, about the exact part). `STANDARDS.md` now
  says a credible independent estimate puts it a fifth higher, because a reader
  quoting 164 deserves to know that.
- The dataset is a **check, not a source**, for the same reason Eurostat checks
  the tariffs rather than supplying them. Nothing in the catalog comes from it.
- Matching was done on **exact product names**. The first attempt matched on
  substrings and paired `L4` with `L40`, `T4` with `T400` and `P100` with
  `Quadro GP100` — the same fuzzy-match failure this package refused from
  Boavizta two releases ago, nearly repeated by hand.

### Word and PDF output is tested without Word or a PDF engine

- `report/office.py` **56% → 100%**, the last module in the package whose coverage
  was low. Everything in it that is not a one-line guard happens around a
  subprocess. None of it runs unless `md2star` and Pandoc are installed. On most
  machines, the cloud runner included, the whole conversion never executed.
- A stand-in `md2star` is written instead: a real executable taking the real
  flags, writing a real file or failing the way the real one fails. The
  subprocess is real and the arithmetic is the shipped arithmetic.
- Held now: the house template reaches the converter as `--reference-doc` and is
  absent when none was given. The scratch Markdown is cleaned up. The output
  directory is created rather than demanded. A hung converter is given up on by
  name and by seconds. Last, **a failure that says nothing still produces a
  message**. That last case is real. The code holds a comment saying an empty tail
  once crashed the messenger instead of delivering it. Removing the guard
  reproduces the exact `IndexError`.

### The samplers are tested, threads and subprocesses and all

- `power/graphics.py` **65% → 100%** and `power/accelerator.py` **69% → 86%**.
  Both hold a sampler, the one thing in this package whose arithmetic nobody can
  check by looking: a thread, a file and a mean.
- Nothing is mocked. The graphics tests write a real sensor file and **change
  its contents while the thread is running**, which is what proves the figure is
  a mean rather than the last reading. The accelerator tests write a **stand-in
  `nvidia-smi`** — a real executable that prints what the real one prints, for
  the same flags — and let the real subprocess, the real log file and the
  shipped arithmetic do the rest.
- Four claims were asserted nowhere before. Tests named for them now hold each
  one. The figure is a **mean**, not the last or the highest reading. An
  unreadable sample is **skipped**, never counted as a zero. A two-board node
  draws **twice** one board's power. A mean of too few readings is **no figure at
  all** instead of a thin one. Each was verified by breaking it on purpose and
  watching the right test fail.
- **One test was wrong and the code was right**: it expected the accelerator
  sampler to skip `[N/A]` in a stream, but a board answering `[N/A]` voids the
  query *before* any sampler starts. The stand-in now answers a one-shot query
  and a stream separately, which is also what a real driver does when a board
  drops out of a stream it was answering a moment ago.
- Timing is polled, never slept: a test tuned to one machine's speed fails on
  another for no reason anybody can act on. Both files were run repeatedly to
  check for flakiness before being committed.

### The hardware detection is exercised on hardware this machine is not

- `machine.py` **72% → 98%** and `capability.py` **78% → 87%**. Almost every
  branch in the detection is one that does *not* match: a processor nobody has
  cataloged, two different accelerators in one box, a machine that cannot be
  inspected at all. None of those happen on a developer's laptop or a cloud
  runner, so the paths that matter most to somebody with unusual hardware were the
  least exercised.
- Nothing is mocked. Each test supplies the dictionary `hardware_info()` really
  returns, **taken from a live call** rather than imagined. The real code then
  reads it. The first draft passed GPU names as strings. The code reads mappings;
  the failing test showed it.
- A graphics hwmon tree is built as the kernel publishes one. The same tree also
  lifts the capability probe: a counter that reads, a sensor this user may not
  read and a node belonging to a fan rather than a card. **Absent and blocked
  are different answers**. Collapsing them would send somebody looking for
  hardware they already have.
- **A comment in the detection stated a mechanism that does not exist.** It said
  an overlay could remove the generic processor rows, a case the branch below it
  was written for. An overlay merges *over* the bundled catalog: it can add or
  override a row, never delete one. The comment now states what is true. The
  branch is reached the one way it is reachable. The fallback rows now stay in the
  catalog under a contract test. They are easy to delete while tidying, because
  nothing names them except the fallback that needs them.

### The refresh commands are tested on the half a user sees

- `commands.py` was at **73%**, below the 76% the assessment stated. The shadow
  was concentrated in the four handlers added that same afternoon:
  `_refresh_embodied` at 46% covered, `catalog_refresh` at 73%,
  `_check_timezones` at 79%. The fetching was stubbed and tested; **what a user
  actually reads was not**.
- Nine tests cover it now: what each command prints, every refusal it names, the
  cross-check URL the tariff refresh has to include, the `Read-only` line that
  stops a reader believing the catalog already moved and the deliberate second
  step that writes. 73% → **83%**.
- Among them is the one case where a refresh *fails* rather than reports: a
  timezone list that did not check out is not stamped. The test asserts the file
  is byte-identical afterwards.
- **`commands.py` was not split**, a decision taken on purpose. The four files
  split this week each mixed unrelated concerns. This file has a single concern
  (implement the verbs) and is long because the CLI has many. Splitting a flat
  list of twenty-two handlers would add import plumbing and a fifth round of
  patch-target churn for no behavioral gain. The coverage was the defect; the
  length is cosmetic.

### The refresh is four sources, so it is four modules

- `refresh.py` reached 1,213 lines, from 424 that morning. The three sources
  added over one afternoon each went in without anyone looking at what the file
  was becoming. The previous release named this rather than quietly fixing it.
  This release fixes it.
- Four modules, one per source: `carbon` (Ember), `tariffs` (the price and its
  Eurostat cross-check), `timezones` (IANA), `embodied` (processor footprints).
  They share **nothing**, no constant, no helper, no record type. Each holds the
  same three things (what the source published, how to ask it, how to write the
  answer into a catalog) and each states the reason it is that source instead of a
  more convenient one.
- **The witness was blind on its first try**. Sabotaging the chip-name comparison
  (dropping the underscore from the characters it ignores) changed nothing the
  baseline measured, because none of the probe cases used an underscore. The probe
  was widened to exercise each separator separately. Only then did it catch the
  sabotage. A baseline that cannot fail proves nothing. This baseline could not
  fail until it was asked to.
- Eleven patch targets routed again, the fourth time in three refactors: a test
  importing the package cannot patch a binding that lives in a submodule.
- Longest file in the package is now `html.py` at 1,168.

### The power meter is a package and the last long file is gone

- `power.py` was 1,227 lines: 28 constants and 20 symbols covering four
  different hardware interfaces. Now `saggio/analyze/power/`, nine modules,
  split by **where the energy comes from** rather than by what kind of thing
  each symbol is — which is the structure the problem actually has, since each
  interface has its own units, its own failure mode and its own scope:
  `tables`, `sysfs`, `rapl`, `accelerator`, `graphics`, `soc`, `reading`,
  `meter`.
- **Behavior identical**, against a baseline captured before the first cut and
  verified first by halving a figure on purpose and confirming it noticed.
- The monkeypatch lesson a third time, costlier here: **28 patch targets** across
  three test files, all naming `saggio.analyze.power.<x>` for names that now live
  in submodules. A patch on the package's re-export does not reach the module
  that imported the name. I wrote one of those patches myself last week.
- The three files the assessment named are done: `auditor.py` 1,319 → 9 modules,
  `static.py` 1,649 → 10, `power.py` 1,227 → 9. All three were checked the same
  way. Here **the method is worth more than the result**. Capture what the thing
  does before touching it, prove the capture can fail, then split on the syntax
  tree rather than by hand.
- **The commit message for this one overclaimed**. The correction belongs here
  rather than in a force-push. The message said no file in the package was over
  a thousand lines. In fact `refresh.py` has 1,213, `html.py` 1,168,
  `commands.py` 1,151, `run.py` 1,117 and `markdown.py` 1,001.
- Worse, **`refresh.py` grew from 424 lines to 1,213 today, by this hand** —
  the price refresh, the timezone check and the embodied-carbon reader, each
  added without looking at what the file was becoming. Three long files were
  split while a fourth was grown into the longest one in the package. It is on
  the list now, measured rather than remembered.

### Two more examples and the two defects they found

- The gallery gains **detectron2**, the first example read as **inference**. That
  archetype matters most to anyone pricing a request, yet the six examples before
  it never exercised it. The gallery also gains **xberg** (formerly Kreuzberg), a
  document-intelligence engine whose core is Rust: 2,278 Rust files, 435 Java,
  400 C#, 391 Kotlin and 143 Python. **Every other example here is Python**, so
  this repository tests the breadth claim where it could have embarrassed it.
- **The suite-detection rule was Python- and JavaScript-shaped**: `tests/`,
  `test_*.py`, `*.test.ts`. Rust puts its tests in a *file* called `tests.rs`, so
  ten model identifiers named `test-model` and `mock-model` arrived with no
  caveat at all. It now recognizes a suite in whatever language it is written. It
  also refuses `latest.rs`, `contest.py` and `protest.go`, which a looser first
  attempt swept up before a probe caught it.
- **An example is not the workload either.** The package already refused to take
  a training run's length from an evaluation config; the same reasoning had never
  been applied to what the code *calls*. A model named in `examples/` or
  `benchmarks/` now carries a caveat saying so. Auditing vLLM is what showed it:
  333 model identifiers across 150 files, 127 of them from those directories.
  The signal went from 152 uncaveated identifiers to 17.
- vLLM itself is **not shipped**: its model is 162 KB, 95% of it a list nobody
  will read. The finding is in the gallery but the file is not. The page states
  the omission rather than letting it pass.
- **One defect named rather than hidden**: Rust keeps unit tests inside the file
  they test, in a `#[cfg(test)] mod tests` block. File-level detection cannot see
  inside a file, so fixtures still appear beside the genuine `openai/gpt-4o` and
  `anthropic/claude-sonnet-4-20250514` that xberg really calls.

### The static reader is a package too

- `static.py` was 1,649 lines (the ledger recorded 1,584, another stale figure)
  across 27 symbols and **26 constants scattered through the file**, some above
  the first function and some between the last two. That scattering was most of
  the problem: a reader asking "why did it decide that" is nearly always asking
  about a table and had to go hunting.
- Now `saggio/analyze/static/`, ten modules, the largest 350: `tables`,
  `walking`, `findings`, `languages`, `archetype`, `worksize`, `calls`,
  `running`, `read`. Every import path resolves as before.
- The tables live together and apart from the code that reads with them.
  `FRAMEWORK_PATTERNS` is built rather than written, so the small function that
  builds it sits there too — it makes a table rather than reading one.
- **Verified against a behavior baseline**, itself verified: deliberately breaking
  a detector changed it, which is what proves a witness is not blind. After the
  split, the only difference across fifteen probes was this repository's own
  Python file count, 94 → 103 (the ten modules added less the one removed). The
  difference reflects a changed repository, correctly reported, with the reader
  itself unchanged.
- The first extraction pass cut the header at the first `def` and lost every
  constant below it. Redone over the **syntax tree**, which finds a top-level
  assignment wherever it sits, with an assertion that nothing was left unplaced.
- Four more doctests made self-contained, the same lesson as the auditor: an
  example that leans on its module's namespace breaks the moment the module
  moves.

### The freshness job gives notice before the deadline, not after

- The scheduled job ran `saggio catalog freshness` bare. That command prints
  "every
  catalog row is within its refresh window" every Monday until the week
  the rows expire, then fails: **notice after the deadline**, which is no notice
  at all for a figure somebody is about to quote. It now passes `--within 21`,
  for four Mondays of warning, each with the refresh command already printed
  beside it.
- It still does **not** fail on a merely-expiring row. That was left alone
  deliberately. A gate that turns red overnight gets the date bumped in a hurry
  instead of the source re-read. That hurried bump is the one outcome the whole
  mechanism exists to prevent. Expiring is a reminder and stale is a defect.
  Collapsing either into the other breaks the gate in a different direction.
- Two contract tests hold both halves. Removing the flag or shortening it below
  two weekly runs fails the test named for it.

### The auditor is a package, not a file with seven jobs

- `auditor.py` was 1,319 lines carrying seven unrelated concerns, which made the
  one question a reader arrives with — where does *this* number come from —
  answerable only by reading the whole thing. It is now
  `saggio/auditor/`, nine modules, the largest 331 lines: `paths`, `options`,
  `naming`, `blocks`, `assumptions`, `measuring`, `projections`, `build`.
- **The public surface did not move.** `from saggio.auditor import audit,
  AuditOptions, AuditResult, audit_git_url, repository_name` resolves exactly as
  before, because the file became a package of the same name.
- **The output did not move either**, a fact that was checked, not assumed: a
  baseline of three audits, the repository-naming helper and the command renderer
  was captured before the first line was cut and compared after every step. It
  stayed byte-for-byte identical throughout.
- The dotted-path constants lost their leading underscore. A name private to one
  module was the right spelling while there was one module; now that six of them
  share these paths, the underscore would describe the old shape.
- Two things a split breaks that a test suite catches and a reader would not:
  **private imports** (`_projections` moved to the module that owns it) and
  **monkeypatch targets** (25 of them, now naming the module that *looks the name
  up* rather than the one that defines it, which is where patching has to
  happen once a name is imported).
- A breakage `ruff` cannot catch either: `--fix` removed imports used only by
  **doctests**, because F401 reads code and an example in a docstring is not
  code until it runs. Six examples were made self-contained instead of left
  leaning on their module's namespace, the reliance that had made them
  fragile.
- `audit` itself is still long, deliberately so: it is a linear recipe.
  Breaking it into steps called once each makes a reader jump about to recover
  an order they were already being told. The package docstring says so.
- `examples/saggio.yaml` is regenerated. Its embodied-carbon note still said a
  processor's footprint "is not in the catalogue yet", which stopped being true
  with the previous release.

### The gallery compares, without pretending the numbers do

- The gallery showed one tool's output on six repositories and said nothing about
  the alternatives, which for a lot of jobs are the better answer. It now shows
  **the same work, through the other tools**: five families (episode trackers,
  power daemons, calculators, spend tools and saggio itself) on the artifact each
  produces, the unit its answer is per and **what each does when an input is
  missing**.
- That last column is the comparison. saggio writes `TODO`; episode trackers
  emit a number anyway; a daemon's series has a gap; a calculator's field is
  required; a spend tool simply has no line. **None of those is a flaw** — a
  daemon that stopped the world to ask a question would be a bad daemon — and
  the page says so, because the column is the reason the tools are not
  interchangeable rather than a scoreboard.
- What it refuses to do is rank them by output. A CodeCarbon figure for a
  training run and a saggio figure for one inference are not two measurements of
  one thing, any more than the gallery's own six models compare with each other.
- A hand-authored SVG carries the comparison; the table beside it carries the
  named tools and their links, so the two do different jobs rather than saying
  the same thing twice. Both language versions come out of one generator,
  `assets/make_gallery_figure.py`, because two hand-edited SVGs drift the first
  time a row changes and a figure that disagrees with its translation leaves
  nobody able to tell which is right.
- Four contract tests hold it. A tool named in the comparison has to be one
  `LANDSCAPE.md` actually researched. The caveat about incomparable numbers cannot
  be dropped. Each language shows its own figure. A figure edited by hand instead
  of regenerated fails by name.
- `LANDSCAPE.md` / `PAYSAGE.md` said **"No embodied carbon"**, which stopped
  being true some releases ago. A stale self-assessment is worse than none when
  it is the page a comparison is drawn from, so it now states what is
  implemented and how thinly it is cataloged.

### The embodied-carbon promise meets its catalog

- The README offered the four terms of ISO/IEC 21031. The arithmetic had them.
  The catalog had **three footprints across 25 accelerator rows and none at all
  across 12 processors**, so most real machines got a `TODO`. Both halves are
  addressed. The catalog is extended where it honestly can be. The promise now
  states its own coverage rather than implying more.
- `saggio catalog refresh hardware --column embodied` reads processor footprints
  from [Boavizta](https://doc.api.boavizta.org/Explanations/components/cpu/), an
  open keyless API over a crowd-sourced database of die sizes. **Four of twelve**
  processors are accepted; the other eight are refused by name, with the reason.
- Two guards, both earned by probing the source rather than trusting it:
  - It answers about a chip it was not asked about. Asked for an **Apple M4 Max
    it returns an Apple M1 Max** — four generations earlier — and says so
    nowhere in the reply. Three Apple rows would have carried an M1 Max figure.
  - It answers for a die size it does not have by filling in a family average.
    Asked about a chip called `banana chip 9000` it returns **19.0 kgCO2e**
    without a word. The footprint is a function of the die, so a default die is
    a default footprint wearing the chip's name. Two Xeon rows would have
    carried one.
- The accelerator half of that API is **refused outright and in words**: asked
  for any GPU by name it answers 575.1 kgCO2e — the same number for a GTX 1080
  Ti, an A100 and an H100, because it holds one archetype called "Large GPU".
  That is three and a half times NVIDIA's own verified figure for an H100.
- The auditor falls back from the accelerator to the processor. Its old note
  said a processor's footprint "is not in the catalogue yet", which stopped
  being true the day four of them were: a machine whose only chip is known would
  have gone on reporting `TODO` while the figure sat in the file beside it. A
  generic default chip still reports `TODO`, because a default's footprint is a
  default too.
- `STANDARDS.md` / `NORMES.md` put the seven figures in one table. They keep
  the two strengths of claim apart rather than averaging them into one word,
  then list the eight refusals with their reasons. The README says the catalog
  is incomplete and why, instead of leaving it to be discovered.

### Every column of a grid row says where it came from and runs on its own clock

- The same defect a third time. Carbon cited Ember, which was right. The tariff
  cited Ember, which publishes no tariff. The **timezone list cited Ember too**,
  which publishes no timezones either. The row-level `source_url` stood for
  whatever nobody had looked at. It is now gone: no row-level source is left,
  because covering nothing in particular is exactly how it lied.
- `saggio catalog refresh grid --column timezones` checks the names against the
  [IANA Time Zone Database](https://data.iana.org/time-zones/tzdb/zone1970.tab)
  and stamps the release each row matched (`timezones_tzdb_version: "2026e"`). It
  **verifies rather than replaces**. The database states which zones exist, not
  which one a country uses in the sense this catalog means. The catalog
  deliberately keeps compatibility names like `Europe/Kiev` and `Asia/Calcutta`,
  because those are what a real machine reports. All 64 zones on file check out. A
  zone published under no name fails the command instead of being corrected.
  `--column all` does the three in one pass.
- `COLUMN_STALE_AFTER_DAYS` gives a column its own window where it differs from
  its row's kind. This is the reason `STALE_AFTER_DAYS` was a table in the first
  place, applied one level down: a grid row now carries three columns from three
  sources at three speeds. Under one clock the row went stale monthly on account
  of a timezone list nobody needed to re-read, which teaches a maintainer to
  re-date rather than re-read.
- Three provenance contracts generalized from one `source_url` per row to one
  per column, which is a stronger claim than they made before: every number has
  a source, not every row.

### Continuous integration that can go green

- The workflow had not passed in **twenty-five consecutive runs**. A gate that is
  always red is not a gate. Nobody reads it or fixes it. The one time it catches
  something real, it looks like the twenty-four times it did not.
- Four jobs become one: Linux, Python 3.10 — the floor of `requires-python`, so
  the version most likely to reject something. The whole suite, `ruff check` and
  `ruff format --check` all pass there, verified before pushing rather than
  discovered in a log.
- What that costs is written in the workflow's own header instead of left to be
  noticed. macOS is no longer exercised in CI. Only the floor of the version range
  is run. The contract test that pinned the matrix to `SUPPORTED_PLATFORMS` now
  asserts the invariant that caught the real bug (no job runs where the package
  refuses to import). It no longer asserts a matrix shape that also quietly claimed
  CI covered every platform.
- The formatting drift that was failing it: `ruff format` was never in the local
  loop, only `ruff check`. Four files were unformatted.

### The tariff column gets a source that publishes tariffs

- Every row cited one URL for the whole row. The carbon intensity came from
  Ember. The tariff beside it did not and could not, since that page publishes
  generation, emissions, capacity and demand but **no price at all**.
  Thirty-eight rows had a `source_url` that did not contain the number next to
  it. The defect dates to the first commit. It stayed invisible until splitting
  the carbon provenance out left the tariff alone with a citation that was never
  about it.
- `saggio catalog refresh grid --column price` re-reads the tariffs from
  [GlobalPetrolPrices](https://www.globalpetrolprices.com/electricity_prices/),
  which publishes a residential price per kilowatt-hour — power, distribution,
  transmission and all taxes — for every country in one table and one currency.
  `--column both` does the two in one pass.
- Each column now has `*_source_url` and `*_retrieved_date`, plus the period the
  figure describes: `carbon_data_year: 2025`, `price_collected: "Q3 2026"`. The
  day a number was read is not the period it covers.
- [Eurostat](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_pc_204?format=JSON&lang=EN&nrg_cons=KWH2500-4999&tax=I_TAX&currency=EUR&unit=KWH&lastTimePeriod=1) is the more authoritative body for Europe and was read as a **check** rather than as the source. It publishes in euros and for Europe only, so taking it would have meant a second source for the exchange rate, a conversion going stale daily and eighteen rows that could not be compared with the other twenty. Converted at the [ECB reference rate](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml), the two agree to a median of 7% across the eighteen countries both cover. They diverge by more than 15% for six (Finland, Romania, Poland, Norway, Sweden, Italy), a difference of method rather than an error in either. All three URLs are in the source so the comparison can be run again.
- `DeploymentContext.electricity_price` reads the tariff's own provenance and
  names the collection period.
- Three contract tests now hold the line: every column cites a source of its own
  and says when it was read; the two columns may never share a URL, since that
  would mean one of them is vouched for by a page that does not publish it; and
  the URLs on file are the ones the refresh would write. Putting the original
  defect back makes the first of them fail by name.
- The two walkthrough models had a money figure derived from the old tariff.
  The arithmetic check caught both, with the right answer beside them.

### Tests stop restating what the package refreshes

- Seven tests failed on the refresh, every one because it had copied a catalog
  number into an assertion instead of reading it. A package whose argument is
  that it refreshes its own facts cannot have a suite that breaks when it does:
  the refresh read as a regression.
- Each now asserts what its own name claims. The audit and context tests compare
  against the catalog. The Norway test checks that Norway resolves at all, which
  guards against YAML reading `NO` as false. The JSON-report test stubs a value
  far from anything the catalog could hold, instead of a plausible one that passed
  only until the catalog caught up with it.
- Three doctests now show the unit, the status and that a `source_url` came with
  the figure, rather than the figure. An example restating a refreshable number
  is wrong the first time somebody runs the refresh command this package ships.

## 1.3.0 — 2026-10-02

### A derivation is checked, not just declared

- `derived_from` bought a status check and nothing else. A value could name its
  inputs correctly, state a number four orders of magnitude from what they
  multiply to and still validate. That was the worst shape the gap could take: a
  wrong number with a correct derivation reads as *better* founded than anything
  else on the page.
- `saggio.model.derivation` recomputes the value from its inputs, by **units**
  instead of by field name. Every unit is parsed into a scale and a set of base
  dimensions: joules, seconds, grams of CO₂ equivalent, liters, bytes, plus
  whatever currency a model names. `W` is `J/s`, `kWh` is 3 600 000 joules,
  `gCO2e/kWh` is grams over joules with the factor folded in. No unit is a special
  case. Seconds times watts come out as energy because a watt *is* a joule per
  second.
- The **product comes first**. Where it lands on the stated unit, that is the
  reading: a derivation multiplies unless it cannot. Where the product misses,
  each input is tried as a divisor too, because a derivation may divide.
  Amortizing an embodied footprint over a lifetime is a division. The model names
  the lifetime among its inputs just the same.
- Exactly one arrangement reaching the unit means the relationship is
  unambiguous. A value more than 1% away from it is an **error**. Several
  arrangements mean the units cannot say which was meant, so no single answer is
  claimed. A value matching **none** of them is still an error, because it is
  wrong under every reading. That rule closes the three-input case, where an
  embodied figure five orders of magnitude out passed with a perfectly correct
  list of inputs beside it.
- A unit no arrangement can produce is an **error** too (a duration times a plain
  number gives a duration, never a mass of carbon dioxide). It is cheaper to be
  sure of and decidable however many inputs there are.
- Where any unit involved is one the package does not know, the validator says
  **nothing**. Silence is the honest answer to "I cannot tell", here as
  everywhere else.
- It found a wrong number on its first run, inside a test fixture named
  `sound_model`: 0.05 kWh where 3600 s at 100 W is 0.1. All nine committed
  example models passed, before and after the rule was widened.

### `measured` has to say what measured it

- `estimated` must name a source; `measured`, the stronger status, asked for
  nothing. A value claiming it must now be derived, carry a note, or sit in a
  model with a `measurement` block.
- A `measurement` block vouches only for **what a run can actually observe**:
  durations, energy, power and bytes. It does not produce a grid's carbon
  intensity or a cloud bill. Letting it vouch for every `measured` value in the
  file was the same mistake in a quieter place. A carbon figure marked
  `measured`, with nothing in the world that could have measured it, inherited
  the standing of a stopwatch because the file happened to contain one. A value
  outside what a run observes now has to attribute itself. A cost read off an
  invoice is a real measurement; saying so in `notes` is all the rule asks.
- A unit the package does not recognize gets the benefit of the doubt. Asserting
  that somebody's instrument cannot exist would be inventing a rule about their
  field.
- A **warning** throughout, not an error: somebody may genuinely have measured it
  with their own wattmeter. Refusing their model would be refusing the truth.

### Breaking

- `import saggio` raises on a platform that is not Linux or macOS. Windows is
  out of scope deliberately; see `MEASURING.md`.
- `saggio catalog freshness --json` returns `{"stale": …, "expiring": …}` rather
  than the bare stale mapping.

### The gallery demonstrates a measurement

- Counted before this change: **0 measured, 24 estimated, 144 TODO** across the
  six committed examples. The package's whole proposition is that `measured`
  means a counter showed it. Yet the most visible artifact it ships demonstrated
  none of it.
- The walkthrough was re-run and now does. Its power comes off a counter rather
  than a datasheet, which the diff reports in the line worth reading twice:
  `assumptions.power_draw: 83.76 -> 31.1047 (-62.9%), estimated -> measured`.
  The nameplate was wrong by a factor of two and a half.
- With the power measured, `machine_energy` rises to `measured` on its own —
  both of its inputs are — while the **facility** energy stays `estimated`,
  because the datacenter overhead is still an assumption. The weakest-link rule
  computing itself, in four steps, in a committed file.
- A fifth stage, `5-run.yaml`: `saggio audit --run --scaling-steps 3` in one
  command, with a **measured scaling exponent of 0.687 at R² = 0.999**. It is
  also bad news about the measurement, which is the point. The exponent shows
  the slice is mostly Python starting up, so a projection from it would
  overstate the run. The tool reports that instead of projecting anyway.
- The walkthrough leads the website's gallery grid, where the honesty figure now
  shows a green `measured` segment instead of six bars of estimate and TODO.
- The toy workload's `num_samples` goes from 5,000 to 400,000, with the reason
  in the file. At a thousandth of five thousand, three slices a factor of four
  apart round to two. The workload was too small to demonstrate something the
  tool can do.

### One unambiguous script is an entry point

- `find_entrypoint` knew four names (`train.py`, `main.py`, `run.py`,
  `benchmark.py`) and returned nothing for a repository whose single script is
  called anything else. The walkthrough's own toy workload was one such
  repository: a stated work size, one runnable file and
  "there was nothing safe to run".
- It now falls back to the one Python file at the root that runs itself, when
  there is exactly one. Two is not unambiguous and still returns nothing: a slice
  of the wrong script measures the wrong thing, with no way for the reader to
  tell from the number.

### The CI ran two jobs that could only fail

- The workflow matrix still listed `windows-latest` after Windows was excluded.
  Its header comment still said
  "the three operating systems this package
  claims to support". Since
  `import saggio` now raises there, both Windows jobs failed at collection. The
  sweep that excluded Windows searched `*.md`, `*.py`, `*.toml` and `*.yaml`,
  which missed the workflow: it is `.yml`.
- Fixed and pinned. A contract test maps `SUPPORTED_PLATFORMS` to the runners in
  the matrix and fails when they drift. A second one refuses an excluded platform
  in any `os:` or `runs-on:` line. A list of supported platforms that lives in
  two files needs a test rather than a convention.

### A catalog can be re-read from the source it cites

- `saggio catalog refresh grid` asks Ember what each country's grid emitted and
  prints it against what the catalog holds. **Read-only**: a command that
  rewrites thirty-eight sourced figures on a bare invocation is one somebody runs
  by accident. The diff it leaves is indistinguishable from one a person checked.
  `--write PATH` is the deliberate second step.
- It needs a free Ember API key and **substitutes nothing**. Our World in Data
  publishes an Ember-derived series through a stable CSV with no key, but that
  series is the wrong one: its own metadata calls it *lifecycle* carbon intensity
  while this column is *operating* emissions. Taking it would have silently
  changed what every committed model means. The refusal names the shortcut and the
  reason, so the next person to look for it finds the reason first.
- It writes one column. The carbon intensity gets its own `carbon_source_url`,
  `carbon_retrieved_date` and `carbon_data_year`. The row's price and timezones
  came from elsewhere and keep the row's own provenance. The file is edited line
  by line instead of round-tripped through a YAML dumper. A dumper would have lost
  the header and the grouping, plus the comment explaining that an unquoted `NO`
  is the boolean false and takes Norway out of the catalog.
- A country the source does not answer for is left alone and named. Nothing is
  interpolated, carried over, or averaged.
- **A row is now as fresh as its stalest number.** Rows carry more than one date
  since this and the embodied footprints landed, so `is_stale` and
  `expiring_report` take the oldest of every `*_retrieved_date` rather than only
  the row's own. That change immediately failed a test pinning freshness to a
  hard-coded day the catalog had moved past; the test now measures from the
  day the newest row was read, which is true whenever it runs.
- Found by the test written to find it: five of the thirty-eight country keys
  had no ISO 3166-1 alpha-3 code on file and would have been silently
  un-refreshable.

### Windows is out of scope, definitively

- **The supported platforms are Linux and macOS**, stated in the packaging
  classifiers, in both READMEs and in one constant,
  `saggio.analyze.capability.SUPPORTED_PLATFORMS`. `import saggio` on anything
  else raises an `ImportError` that gives the reason, instead of half-working or
  failing three imports deeper on a missing stdlib module.
- The reason, said once instead of four different ways: Windows offers an
  unprivileged process no vendor-neutral processor energy counter, no
  machine-wide processor-time total this package can read and no POSIX resource
  accounting for a child. The Energy Meter Interface exists only where a
  manufacturer implemented it and only through a driver; `powercfg`'s
  per-application figures come from a battery model, not a counter. Each gap
  alone would be survivable. Together they mean every number this package exists
  to produce would be an estimate on Windows.
- The accommodations go with it. `capability.probe()` loses its Windows branch
  and `_windows_interface()` is gone; `power.unavailable_reason()` loses its
  Windows case; `run.py` imports `resource` like any other stdlib module instead
  of guarding an import that could only fail on a platform now excluded.
- The documentation stops treating it as a gap. Windows leaves the table of
  interfaces in `MEASURING.md` / `MESURER.md` to become a statement of scope
  beneath it. The "where this is weakest" list in `LANDSCAPE.md` / `PAYSAGE.md`
  now reads "two platforms, not three", narrower than its neighbors and narrow
  on purpose. The Energy Meter Interface stays in the sources, as the evidence
  for the exclusion instead of as a capability.

### The freshness gate gives notice before it fails

- `saggio catalog freshness --within DAYS` names the rows that are still inside
  their refresh window but near the end of it. The command does **not** fail on
  them: only a stale row still fails.
- The reason is the failure mode, not the feature. A gate that turns red overnight
  gets the date bumped in a hurry instead of the source re-read. A re-dated number
  nobody looked at is exactly what this mechanism was built to stop. A week's
  notice leaves time to go and read the source properly.
- Found by asking: the bundled grid rows were read on 2026-09-12 and country
  rows last a month, so all 38 of them expire on 2026-10-13. Nothing is stale
  today and nothing was going to say so until the day it broke.
- `--json` now returns `{"stale": …, "expiring": …}` rather than the bare stale
  mapping. A shape change for anything parsing it.

### A run is told apart from its machine two ways, not one

- Subtracting an idle baseline assumes the rest of the machine kept doing what
  it was doing. `saggio.analyze.cpu` asks the same question without that
  assumption: it reads the machine's own processor total before the slice and
  after — `/proc/stat` on Linux, the Mach call `host_processor_info` on macOS,
  both to an ordinary user — and the slice's share of that work attributes the
  measured draw instead of subtracting a floor from it. The method Kepler uses
  for pods and GreenAlgorithms4HPC reads from a scheduler.
- **A share of processor work may only price processor energy.** Where the
  machine publishes its subsystems apart, the processor's own figure is used and
  the model records what the attributed number covers. Where one figure covers
  an accelerator, there is nothing to apply the share to and none is offered: a
  run that keeps a GPU busy on almost no processor time would be attributed
  almost none of a draw that was mostly the GPU's.
- The two answers are reported together. A warning fires when they disagree by
  more than half again, with both numbers in it. The useful output of two methods
  that disagree is the pair, not a pick.
- Refusals instead of plausible ratios: a window too short for the counter's
  resolution, a counter that went backwards and (the one worth having) a run that
  reports more processor time than the whole machine did. That last run is
  refused instead of clamped to one, because clamping would turn a sign that a
  counter is wrong into a confident number.
- `PowerReading` now carries `by_domain`: watts per subsystem where the machine
  counts them apart. Apple Silicon has always counted the processor cores, the
  graphics cores, the neural engine and the memory separately. This package used
  to add them up and throw the split away.
- `power_by_domain()` draws that split in the HTML report, the only figure in
  one of these reports that is measured rather than modeled, each bar read off
  its own counter. The donut of estimated shares this replaces would have been easier to
  draw and would have been a picture of an assumption.

## 1.2.0 — 2026-10-01

### The hardware's own carbon and the standard it completes

- A new canonical dimension, `embodied_carbon`: what building the hardware
  emitted, amortized over the share of its life one unit of work reserved.
  Manufacturing one HGX H100 baseboard emits 1,312 kgCO2e before it computes
  anything. A model that reported only the electricity was claiming that
  figure was zero.
- `saggio.embodied_carbon` implements the Software Carbon Intensity
  specification's `M = TE × TS × RS`. `saggio.software_carbon_intensity`
  assembles `(E × I + M) per R` and refuses when either half is open, because
  reporting one of them under the name of a standard would understate it with
  the standard's authority.
- Three sourced footprints in the catalog, each read from its own primary
  document and carrying its boundary in words: A100 at 127.6 kgCO2e from a
  teardown LCA, H100 at 164.0 and B200 at 284.25 from NVIDIA's own ISO
  14067 product carbon footprints, both one eighth of a baseboard. A part with
  no row gives a `TODO` saying nobody has read a footprint for it, which is not
  the same as it having been free to build.
- **The lifespan ships open, on purpose.** Every one of those footprints is
  cradle-to-gate and excludes the use phase, so the vendor gave the numerator
  and withheld the denominator. `assumptions.hardware_lifetime` is a `TODO`
  until a human states it; published figures cluster between three and six
  years and that range alone moves the answer by a factor of two.
- The amortization is calendar time, as the specification defines it, so a card
  idle half its life charges that half to nobody. Every figure says so, because
  the common alternative gives a larger number and is not what the standard
  says.
- `STANDARDS.md` and `NORMES.md` are the new bilingual page. They give the four
  terms, where each comes from and (the half of a conformance claim worth
  reading) exactly where this is *not* conformant. They also give what the EU AI
  Act's Annex XI asks, which is less: energy instead of emissions, no embodied
  carbon at all and disclosure to the regulator instead of the public.

### The baseline stops costing what it cannot buy

- A machine that publishes no counter no longer waits a second to find that out.
  `PowerMeter.reads_anything()` answers from the opening readings the meter has
  already taken, so `measure_for` skips the sleep and returns the same "not
  measured" it would have returned a second later. Asked of the meter rather
  than of `saggio.analyze.capability.probe()`, which runs `nvidia-smi` and has
  no business in the path of every measured run.
- `saggio audit --baseline SECONDS`, matching `saggio measure`, with
  `AuditOptions.baseline_seconds` behind it. Neither an audit nor a scaling series
  could be told to skip a second it does not need. Both can now. A scaling series
  already took **one** baseline for the whole ladder instead of one per rung, as
  it still does.


### The landscape, read again against what shipped

- In `LANDSCAPE.md` and `PAYSAGE.md`, the self-criticism had gone out of date in
  the flattering direction, the worse one for a page whose premise is honesty.
  "Nothing on macOS or Windows" and "no GPU power measurement" were true when
  written but are not now. They are replaced by the gaps that remain. Nothing is
  attributed to a *process*, Windows still publishes no unprivileged counter and a
  counter is not the wall. The gap to a physical meter is a slope of about 1.17
  that varies per node, not a constant anyone could add back.
- One rating moves, solely because something checkable shipped: **Measures
  power** goes from three stars to four. Not five, because the fifth is
  per-process attribution, which Scaphandre, PowerAPI and Kepler have.
- Kepler's entry notes its 2026 move off eBPF to `/proc` and `/sys`, dropping
  `CAP_BPF` and `CAP_SYSADMIN`. CodeCarbon's notes the measured price of its
  sampling: 5.4% to 46.8% time overhead at 1 kHz in a 2026 study of RAPL-based
  tools, which argues for its default interval rather than against the tool.
- The positioning map is regenerated from the refreshed table. The axes come out
  as *Efficient ↔ Transparent* (55%) and *Accessible ↔ Robust* (25%), 80%
  together. The placement shows the same picture as before, which is the point of
  regenerating instead of redrawing.

### The diagrams carry color

- The Mermaid diagram in `ANALYSIS.md` and `ANALYSE.md` is colored with Okabe
  and Ito's color-vision-deficiency-safe set, the palette the reports and the
  website already use: blue for what is read, green for what is run, the kept
  answer filled, the refusal dashed in vermillion. Every color sits beside a
  written label, so it carries emphasis and never the meaning on its own.


### The whole-run projection stops assuming the work is uniform

- `saggio audit --scaling-steps N` runs the slice at N sizes a factor of four
  apart instead of once. It fits `seconds = a × size^b` by least squares on
  log-log axes. The projection to a whole run becomes
  `slice / fraction ** exponent`. When the exponent is one, that is the division
  it always was. When the work is quadratic and the slice was a thousandth, the
  result differs by a factor of a thousand.
- The exponent is `measured`, over the sizes that were run and nowhere else: it
  summarizes readings off a clock, the way watts from an energy counter over a
  duration do. The projection stays `estimated`, because a measurement of
  something smaller was never a measurement of this. R² and every run the fit
  used travel with it in `measurement.scaling`, so a reader can redo the
  arithmetic instead of taking the exponent on trust.
- The refusals are the point. Fewer than three sizes — two points fit a straight
  line exactly and rule nothing out — a size range under a factor of four, a
  size or duration that has no logarithm, or a fit explaining less than 95% of
  the variation: each returns a refusal naming what would resolve it.
- A fit whose exponent comes out *negative* is refused too, separately from the
  goodness of fit, because a downward line through three points fits beautifully
  and means nothing. Work does not shrink when there is more of it. Larger runs
  finishing sooner says something other than the work decided the durations
  (start-up dominating every rung, a cache warming, another process on the
  machine). The refusal names that and suggests `saggio power`. Zero is still an
  answer: constant cost is what it looks like. The case turned up when the audit
  test failed on a machine running another job. The exponent came out at -0.08
  and the validator rejected it as a negative cost, failing the whole audit
  instead of leaving one figure open.
- A fit that poor changes an answer instead of withholding one. It means the slice
  is not representative of the run it was cut from, so the whole-run block is not
  written at all and the reason reaches the reader. Having measured the scaling
  and failed is kept distinct from never having looked. Without the flag, the
  projection keeps the linear assumption and records it. It now also records that
  nothing checked it.
- The ladder is cheap on purpose. Its top rung is the slice that would have been
  run anyway. The rungs below it add a quarter and a sixteenth of it, so the
  series costs about 1.3 times the single slice. It runs without the profiler,
  because cProfile charges per call and would fit its own growth curve. The trade
  is no hot path. In exchange, every cost figure comes from an unprofiled run
  instead of an inflated one.
- New: `saggio.estimate.scaling` (`Observation`, `ScalingFit`, `fit_power_law`),
  `saggio.analyze.static.scaling_ladder`, `saggio.analyze.run.run_scaling_series`
  and a `scaling` keyword on `project_to_completion`. Each is exported at the top
  level. `EXAMPLES.md` and `EXEMPLES.md` show the command, the YAML and the
  refusals. `ANALYSIS.md` and `ANALYSE.md` record why this was the one change
  worth making.


### What reading code and running it can each be asked

- `ANALYSIS.md` and `ANALYSE.md`: the investigation behind the package's division
  of labor between the static pass and the measured one. They set out what static
  cost-bound analysis (COSTA, RaML, KoAT) and static energy analysis (worst-case
  energy consumption on an instruction set) require, why neither reaches a Python
  repository on a machine with an accelerator and what static analysis is genuinely
  good for here.
- The refusals are argued instead of asserted. The central one is now sourced:
  static source metrics predict measured energy with an R² near zero on their own,
  rising to 0.46 once execution time is added. A cyclomatic complexity figure is
  therefore barred from a cost model, in any status, because it would look exactly
  like a checked number.
- The empirical side is the useful half. trend-prof's method — run over sizes
  spanning orders of magnitude, fit `y = a·x^b`, report the goodness of fit —
  would turn `project_to_completion`'s standing assumption that work is uniform
  into a measured exponent, using a work size the static pass already reads.
  Recorded as the one change worth making.
- The measurement discipline the package already follows is now backed by its
  sources. The gap between a counter and the wall is not a constant offset
  (regression slopes of 1.17 and 1.18, varying per node). A sampler polling at 1
  kHz distorts the wall time every downstream figure multiplies.
- `skills/saggio/references/code-analysis.md` is the short form an agent applies:
  which analyses are allowed to produce a number, under which status, then which
  are never allowed to.


### macOS now measures power without asking for a password

- `saggio.analyze.apple` reads an Apple Silicon chip's own energy counters
  through `IOReport`, as an ordinary user. It reads processor cores, graphics
  cores, neural engine and memory as monotonic counters, in units the library
  labels itself, so a measurement is the difference between two reads instead of
  a mean of samples. Until this release, every Mac in this package's history
  reported `not measured` and fell back to a datasheet. The limitation came from
  the code: macOS offered the counters all along.
- The figures say what they are: the chip's own energy model instead of a meter
  on the power rail, with Apple's own warning that they do not compare across
  machines. The same holds for Intel's RAPL on every part except Haswell server
  chips.

### The Linux counters are read by name, with the memory beside them no longer lost

- Powercap zones are read by the name each zone gives itself rather than by the
  shape of its directory. That is what tells a package apart from the `psys`
  zone that already contains it — now preferred when present, never added to the
  packages — and from the `dram` zone beside it, whose energy is **not** inside
  the package figure and was therefore missing from every reading this package
  ever took on a machine that publishes it.
- `amd-rapl` zones are read like `intel-rapl` ones. `intel-rapl-mmio`, which is
  the same package through a second interface, is still left alone.
- A counter that passed its ceiling once during a run is unwrapped by its
  published `max_energy_range_uj` instead of voiding the measurement. The figure
  records the wattage above which that recovery would have been wrong. A counter
  that was *reset* instead of wrapped is still refused.
- Where the board present is not an NVIDIA one, Linux's own `amdgpu`, `i915` and
  `xe` drivers are read through sysfs: an accumulated microjoule counter where
  the driver keeps one, sampled instantaneous watts where it does not. The
  reading takes no vendor tool and no privileges.

### `saggio power` says what this machine lets you read but opens nothing for you

- A new verb reports each energy interface relevant to this platform in one of
  four states: `reads`, `blocked`, `root-only`, `absent`. The distinction is the
  point. A counter that is absent differs from a counter that is present but
  closed to you. The old message, "could not measure power", told a reader nothing
  they could act on.
- `blocked` is the only state with a remedy. The remedy is printed, not run, with
  the reason the counter is shut beside it: Linux has kept `energy_uj` root-only
  since 5.10 because sampling it fast enough recovers what other processes are
  computing (CVE-2020-8694, the PLATYPUS attack). Reopening a published side
  channel on a shared machine is a judgment that stays the reader's.
- Nothing in this package escalates: no `sudo`, no password prompt, no quiet
  fall-back to a tool that would ask for one. `powermetrics` and the baseboard
  controller are named as `root-only` and left alone.
- `saggio power --seconds N` measures the machine itself for N seconds, so the
  counters can be seen working before a run depends on them — and so a reader
  meets, early, the fact that a machine-wide counter measures the machine and
  not their program.
- `saggio power --json` prints the same thing as data, including the exact
  filesystem paths that would be read.

### A run can be projected onto another processor, using what was measured

- `project_to_processor` scales a measured runtime from one processor to another.
  A processor has two speeds that do not move together: one thread on one core
  versus every core busy at once. A part with many slow cores therefore wins the
  second and loses the first. The two speeds are the two ends of a bracket, not
  one number.
- Which end applies is measured, not assumed. `SliceResult.cores_busy()` is
  processor-seconds over wall-clock seconds: near one the run follows the
  single-threaded ratio and a many-core target makes it *slower*; near the
  machine's core count it follows the throughput ratio; between the two nothing
  is settled and the slower end is quoted.
- The catalog gains `cores` on the processor rows whose own notes already stated
  it, plus the two score columns the projection reads. The scores ship empty on
  purpose: a processor publishes no peak figure worth scaling by. The refusal
  therefore explains how to take one from a published result, divide it by the
  system's socket count and record which benchmark it was. A score of one
  benchmark is never divided by a score of another. That division is refused by
  name.

### A measurement now has a floor under it

- A counter measures the machine, not your program. `saggio measure` watches the
  machine for a second before the slice starts and reports three figures: what the
  machine drew during the run, what it drew at rest before it and the difference
  between them. Of the three, only the difference is about the slice.
  `--baseline 0` skips it on a machine known to be quiet.
- The subtraction assumes the rest of the machine kept doing what it was doing.
  That assumption is written into the model beside the number instead of being
  left for the reader to supply. The floor itself is recorded as
  `measurement.idle_watts`, a diagnostic like `cpu_seconds` that enters no cost.
- Two cases are said out loud instead of subtracted quietly. A machine already
  drawing more than half the total is called out as busy, with both numbers in
  the warning. A machine that grew *quieter* during the slice yields no marginal
  figure at all: whatever else was running stopped, so the baseline was never
  this slice's floor and nothing follows from it.

### A page about measuring, in both languages

- `MEASURING.md` / `MESURER.md`: which counters exist on each platform, which
  ones this machine will let *you* read, what each of them covers and leaves out,
  what happens to the number afterwards and how to check any of it by hand. Every
  claim links to the interface it describes (the kernel's powercap and hwmon
  ABIs, the `xe` sysfs documentation, NVML, Microsoft's Energy Meter Interface,
  Redfish). The reason the Linux counter is shut links to the attack that shut
  it.
- Two contract tests now walk every markdown page in the repository instead of
  the documentation map alone. A relative link that points nowhere fails the
  build, as does a link to a section heading that no longer exists. A table of
  contents rots when a heading is reworded underneath it. The tests now catch
  this rot before anyone has to notice it.

## 1.1.0 — 2026-09-18

### Carbon is restated in terms a reader can feel

- `saggio.estimate.equivalences` restates a carbon figure the three ways the Green
  Algorithms paper does, with the paper's own coefficients. These are months of
  sequestration by a mature tree (11 kg of CO2 a year), kilometers in an average
  passenger car (175 g/km in Europe, 251 in the United States) and a fraction of a
  reference flight (Paris to London, New York to San Francisco, New York to
  Melbourne). An equivalence is a restatement, not a new measurement: it inherits the
  carbon's status capped at `estimated`, so an open carbon figure gives an open
  equivalence. Nothing becomes more convincing by being turned into trees.
- Both reports now print the felt-size line under every scenario and projection
  whose carbon is known. A figure under a kilogram per unit is restated per
  million units, with a sentence saying so. The HTML version translates its
  labels, so the French report speaks of mois-arbre.

### The reports grew the calculator's flagship panel plus a team view

- The HTML report's what-if card ends with *how the location moves the carbon*:
  one bar of grid intensity per country, sampled across the catalog so the
  cleanest and dirtiest grids always anchor the scale, the model's own country
  in the accent color. Hand-authored inline SVG on the page's own tokens, with
  its polarity stated.
- `saggio dashboard model.yaml [model.yaml ...]` renders every committed model
  on one self-contained page. It leads with the only comparison that is honest
  across projects — the share of each model that is measured, estimated, or
  still open — and says plainly that the cost rows, each per its own unit of
  work, do not compare with each other.
- The HTML report gains the measurement section the Markdown already had: the
  command, the hot path and the warnings that qualify every number above.

### The power estimate accepts a usage factor

- `node_power(usage_factor=...)` scales the processor and accelerator terms by
  the Green Algorithms core usage factor, never the memory term, because memory
  draws by being populated rather than by being busy. The default stays the
  paper's own: full rated draw when nothing measured the utilization.

### One audit of the whole package and what it closed

Three passes of verified-by-execution review covered every module. Each
finding landed with a regression test. The ones a user could have met:

- A `TODO` or `placeholder` smuggling a value no longer enters a computation:
  `is_known()` now means a finite number under a status entitled to one, so
  estimators, projections and equivalences leave the result open instead of
  laundering it. The validator also sees numbers hidden inside a quantity's own
  fields. It rejects NaN and infinity, names string-typed values, warns on the
  template's literal `YYYY-MM-DD` and reports scenario faults at the document's
  own indices.
- A timed-out slice now ends the whole process tree it spawned, beyond the direct
  child. Its stdout no longer buffers unbounded in the auditor's memory. The
  child's processor time is recorded. The RAPL reader no longer double-counts
  package subzones. The sampled accelerator figure multiplies by the board count
  instead of reporting an eight-board node at the wattage of one.
- Work sizes written `6e5` are read whole, not as their mantissa; a commented-out
  size no longer outranks the real one; a repository cloned under a directory
  named `build` is still read; `openai_agents` no longer matches `openai`.
- A partial catalog overlay updates its columns instead of erasing the ones it
  did not restate; an unquoted `NO` key is refused out loud; a future
  `retrieved_date` reads as stale; the aggregator price table is fetched once
  per process instead of once per detected model.
- `diff` fails the gate on a unit or currency switch even at an equal number.
  `fold` refuses an invalid model up front and writes the energy row its money
  and carbon derivations stand on. `total_money` refuses a currency-less amount
  next to a currency. Negative runtimes, powers, tariffs and intensities are
  refused as the sign errors they are.
- `saggio catalog` with no action exits as the usage error it is; a hostile URL
  cannot break a Markdown table; a malformed catalog row cannot take the HTML
  page down; the dashboard, the projections table and the bar controls all
  translate.


### A measurement can be put into a model without retyping it

- `saggio measure --into MODEL` writes the measured runtime into a cost model and
  recomputes, with the same functions the audit uses, everything that derives from
  it: the machine's energy, the facility's energy, the money and the carbon. People
  got this step wrong by hand. Until now there was no other way to take it. Pasting
  a runtime into the YAML left the energy, money and carbon at their old values. A
  model whose energy no longer matches its runtime is worse than one that had
  neither, because it looks finished.
- `--units N` says how many units of work the command performed, so the recorded
  figure is per unit. When the model already states how much work a whole run
  performs, a whole-run projection follows, carrying the assumption it rests on:
  that one unit of work is one of the things the repository counts.
- A power figure the machine actually measured replaces the catalog's estimate. A
  reading that measured nothing leaves the estimate alone instead of replacing a
  sourced number with silence.
- A command that exited non-zero is refused, because a failed run measured a
  failure and a failure has no cost per unit of work. A model with no scenario to
  write into is refused too, as is any result that would no longer validate.
  Nothing is written by halves. Every figure that moved is printed.

### Three defects the gallery exposed, fixed

- **A type annotation is no longer read as a model being called.** Auditing Whisper
  reported a model named `Whisper`, from `model: "Whisper", mel: Tensor` in a
  function signature. Python has no unquoted mapping keys, so a colon after a bare
  name is an annotation. JavaScript, TypeScript and Go do have them. In those
  languages the same line really is a model being chosen. The detector now knows
  which language it is reading.
- **A string being built is no longer read as a model being named.** Auditing
  FastAPI reported a model named `Body_`, from `model_name = "Body_" + name` in its
  own internals. A literal with a concatenation, an interpolation or a format call
  against it is a fragment, not a name.
- **A training configuration now outranks an evaluation one.** Auditing DINOv2
  took the length of a training run from `configs/eval/`, because the rule was
  alphabetical within a rank and `eval` sorts before `train`. A repository that
  separates the two is saying which one a real run reads. Directory names now set
  the rank, never the file's own name. The disagreement is still reported either
  way.

### A gallery, with the files in it

- `GALLERY.md` and `GALERIE.md` introduce six cost models this package produced,
  committed under `examples/` with the report rendered beside each one: nanoGPT,
  Whisper, DINOv2, FastAPI, Airflow and this repository. Each one names the
  command that regenerates it. "Reviewable in a pull request" had been a claim
  with no exhibit.
- `examples/walkthrough/` takes one small repository through four stages in the
  order a maintainer works: the audit with nothing run, a real `saggio measure`
  over a slice, the measurement folded in with a whole run projected from it and
  what `diff` reports between the first and the third. A committed, re-runnable
  script that calls the package's exported functions writes the third stage, so its
  numbers come from saggio's arithmetic instead of from whoever typed the file.
  Whether the script still reproduces it is checked by a contract test.
- The gallery pages say what is wrong in their own files. Two false positives are
  named with the evidence line that produced them: a `model:` type annotation in
  Whisper's `decoding.py` and FastAPI's `model_name = "Body_" + name`. The pages
  also name the work-size precedence rule that made DINOv2 take its epoch count
  from an evaluation config instead of a training one.
- A model built from a clone now records `deployment.machine_provenance`, saying
  that the processor, the core count and the operating system are the auditing
  machine's and not where the code runs. Reading a model of a training framework
  and taking a laptop's figures for a cluster's would carry that mistake into
  every energy number under it.

### Projecting onto another accelerator gives a bracket that reaches a cost

- The catalog holds `memory_gb`. A projection onto a board smaller than the one the
  measurement came from warns before the number is used: 80 GB of measured work does
  not fit on a 24 GB card. An arithmetic answer for a run that would not start is
  worse than a warning. It is a warning instead of a refusal because nothing here
  knows how much of the board the run used. The Apple rows have no `memory_gb` on
  purpose. Their memory is unified with the host and chosen per machine, which makes
  it a property of a laptop instead of a part.

- A workload on an accelerator is limited by arithmetic throughput or by memory
  bandwidth. The projection used to know about the first only, which made it
  optimistic by construction. It now reads both. The catalog holds
  `memory_bandwidth_gbps` for each accelerator in it. Between an A100 and an H100 the
  two ratios are 3.2 and 2.2, so reporting the first alone understated the bill of a
  memory-bound run by a third.
- The result is a bracket. The point estimate is the compute ratio when the read
  established the work is compute-bound, the bandwidth ratio when it established the
  opposite and the slower of the two when nothing established either, because the
  slower ratio is the longer run and the larger bill. Both ends are on the record
  under `bounds`. A part whose bandwidth the catalog lacks still projects. It then
  states that the figure is an upper bound on the speed-up instead of a bracket
  around it.
- The projection reaches energy, money and carbon on the target board instead of
  stopping at a duration, with every figure naming the projected numbers it came
  from rather than the local ones it did not. It states in the model that the
  country, the tariff, the grid intensity and the datacenter overhead are the ones
  stated for this deployment, because moving work to another accelerator usually
  means moving it somewhere else.
- Precision is now a catalog question instead of a wall. Each precision names the
  column that quotes throughput for it. A refusal names which column is missing for
  which part and how to add it. FP16 and BF16 share a column, which the projection
  states instead of substituting one for the other in silence.
- Both reports show all of it. The HTML page had no projections section at all,
  although its translations already held a heading for one. The Markdown renderer
  knew only the shape a whole-run projection takes, so every projected cost was
  dropped without a word. Both now render the figures with the bracket.

### The whole tool is now run against repositories shaped like repositories

- A family of integration tests audits four repositories that look like real ones: a
  Python training project, a TypeScript service, a Go command-line tool and a
  handbook that only talks about frameworks. Each comes with a suite, a vendored
  tree and a README naming technologies it does not use. The assertions cover the
  whole answer, what was found as much as what was not.
- One of them audits this repository. It is the guard for the defect above, which
  a suite of five hundred passing unit tests did not catch, because none of them
  ran the tool against something shaped like code and read the reply.
- A Go repository's shape is asserted to come back `unknown` rather than guessed
  at, which is the answer the package exists to give.

### The suite is no longer mistaken for the workload

- A framework is now detected by a line that imports it, not by a file that contains
  its name. Auditing this repository used to report fourteen frameworks, from
  PyTorch to Spark, because its own detector table and its own fixtures spell those
  names out. The audit reports one now: a quoted program name in the detector table
  itself.
- The code that tests a repository is read apart from the code it runs. The
  workload's own files are read first and decide what the audit reports; frameworks
  only the suite imports are listed under `frameworks_in_suite_only`; a service or
  a model whose only evidence line is a test file carries a `caveat` saying so.
  The shape of the workload is no longer decided by a file that exists to test one.
- A work size stated in a test ranks below every size the workload states and no
  longer counts as a disagreement with it. A suite sets `max_iters = 100` so that a
  test finishes. That setting does not contradict the real configuration; reporting
  it as a contradiction buried the ones that matter.

### The accelerator is measured, not assumed

- Power now comes from two counters instead of one. Alongside the Intel package
  counter on Linux, the NVIDIA driver is asked what the board is drawing, without
  privileges, on Linux and Windows alike. The driver answers with the accumulated
  energy counter where the board keeps one, otherwise with the mean of readings
  taken every half second over the run. On the workloads this package exists for,
  the board draws most of the machine's power. A model reporting only the processor
  was wrong by a factor of several.
- A measurement now names which counters answered, in `power_sources`. The scope
  sentence says what the figure leaves out: the processor when only the board
  answered, the board when only the processor did, the rest of the machine in
  both cases. Two models measured on different boundaries are no longer mistaken
  for two models of the same one.
- A board that answers `[N/A]` voids the query instead of contributing half a
  machine's power. A driver counter that went backwards yields no reading. Fewer
  than two readings make no mean. In each case the figure stays `estimated` and
  says why.

### The documentation is checked as bilingual

- Each page written in both languages is now checked as a pair: both halves exist,
  each links to the other, both show the same commands with the same flags. A page
  written once is listed with the reason it is written once. A new page that is
  neither fails the build. The French half was quietly missing a `diff` invocation
  and gave a different retrieval date for the same catalog row. Both faults are
  fixed.

### Renamed to saggio

- The project, the package, the command and the import are all `saggio`, where
  they were `running-code-cost-helper` with the alias `rcch`. *Saggio* is Italian
  for the assay of a metal, for an essay and for judicious; the README says why
  all three fit. Nothing had been published under the old name, so no release
  carries it and no import ever has to be kept working.
- The short alias is gone. It existed because the old name was long to type. The
  new one is six letters.

### The report's pieces moved out of the package

- The HTML report's document shell is now a file, `reporting/report.html`, with
  named tokens the renderer fills, rather than an f-string inside `report/html.py`.
  The stylesheet, the script, the translations and the logo moved to `reporting/`
  beside it, so everything the report is made of is authored as the kind of file
  it is.
- `reporting/sync.py` copies them into `saggio/data/report/`, which is what the
  wheel ships. `--check` reports drift without writing. A contract test runs the
  check, so editing the packaged copy by mistake fails the build.
- A token the renderer does not fill now raises, because a report containing a
  literal `{{BODY}}` would be worse than a failure.
- Nothing changed in the rendered page: the same document comes out.
- A value the renderer substitutes is no longer scanned for tokens itself. The
  shell is filled in one pass, so a model whose notes contained `{{SCRIPT}}` can
  no longer have that text replaced by the report's own script.

### Prices, read rather than scraped

- `saggio audit --fetch-prices` looks up what the APIs a repository calls
  actually charge. Nothing parses a pricing page and nothing asks a language
  model what one says: a price read off a marketing page fails silently and
  wrongly, returning the struck-through old figure, the enterprise tier, or the
  cached-input rate instead of the input rate. Only sources published *as data*
  are read. Off by default, because it is the only part of an audit that reaches
  the network beyond a local model.
- A price is per model, not per vendor, so the static pass now finds the model
  identifiers the code names — `model="gpt-4o"` and its spellings — and quotes
  the line that names them. A model held in a variable is not guessed at, because
  knowing what it holds would mean running the program.
- A model is charged on several axes at once. `gpt-4o` publishes eight rates, all
  of them recorded, each as a quantity with its own unit, currency, status, source
  and date. A rate key this build has no readable name for keeps the source's own
  spelling instead of being silently renamed.
- The rate is what gets known; the usage does not. How many tokens one unit of
  work spends is not something reading a repository establishes, so it stays
  `TODO` and the model shows which half is missing.

### Provenance, beside the honesty status

- A quantity may carry `source_kind`: `stated`, `first-party`, or `aggregator`.
  The status could not express this — a vendor's own published price and a
  community transcription of it are both, correctly, `estimated` — and the
  difference is exactly the kind this package exists to make visible.
- `saggio diff` fails when a price's provenance weakens, the way it already fails
  when a status weakens. The same number from a worse citation is a regression.
- **Schema 2.1.** `source_kind` on a quantity and `models_called` at the top
  level, both optional and additive, so every 2.0 model validates unchanged.

### Fixed

- `saggio diff` crashed with a `TypeError` whenever a quantity gained or lost its
  number, which is the most ordinary change there is: audit a repository, get a
  `TODO`, measure it, compare. A side with no number now reads as `no number` in
  both directions. The gate still fails the run that goes from a measurement back
  to an open field.
- A machine with an accelerator the catalog cannot name no longer gets a power
  figure with the accelerator silently left out of it. Several hundred watts used
  to vanish from a sum that still called itself this machine's nameplate total;
  the figure is now a `TODO` naming the row to add.
- A slice run with the function-level profiler attached says so. `cProfile`
  charges per call, so a call-heavy workload runs up to nearly twice as long
  under it. That inflated wall time is what every energy, carbon and money
  figure downstream is multiplied by. The warning names `--no-profile`.
- A repository that states its size in several places, under several keys, no
  longer gets a conflict sentence claiming a figure "was used" when nothing read
  it. Only the key the read actually went with says so; the others say which
  figure was used instead.
- A test file inside `.venv`, `node_modules` or another vendored tree no longer
  counts as this repository having a test suite, which is what used to make the
  audit offer to run somebody else's tests.
- `total_money` no longer returns a `TODO` carrying a number, which the validator
  itself warned about. A sum missing a term is not the total, so the number is
  withdrawn and what the known terms came to is kept in the notes. **This changes
  a public contract:** callers reading `.value` off a partial total now read
  `None`.
- The validator reports a dimension declaration that collides with a built-in or
  with an earlier declaration. The registry has always dropped the colliding one;
  until now it did so without a word, leaving the model saying one thing and the
  tool reading another.

### Renamed

- The two environment variables kept the dead project's name. They are now
  `SAGGIO_COUNTRY` and `SAGGIO_MODEL`, where they were `RUNNING_CODE_COST_COUNTRY`
  and `RUNNING_CODE_COST_MODEL`. Nothing was published under the old name, so the
  old spellings are not kept working.
- The catalog module pointed at a `saggio.catalog.contribute` that does not
  exist. It names `add_row` and `saggio catalog add`, which do.

### Documentation

- `docs/` holds a map of every document in the repository, in English and in
  French, plus `docs/api.md`: the library reference, one row per name in
  `__all__`, written from the docstrings by `docs/sync_api.py`. A contract test
  runs `--check`, so the reference stays in step with the package.
- The two environment variables are documented, in both cookbooks, alongside
  `OLLAMA_HOST`. They were part of the public surface and appeared in no
  document.
- The cookbooks say what the function-level profile costs and name
  `--no-profile`.
- `saggio machine` is shown in both READMEs, which listed every other verb.
- The conda environment installed the package's dependencies but never the
  package, so `conda env create` left a reader with no `saggio` command. Two
  contract tests now check the environment for the package, as well as the
  `requirements*.txt` files against `pyproject.toml`.
- The English README showed the logo at its full 1254 pixels where the French one
  showed it at 120.

### Continuous integration

- The push trigger watched `main` while the repository's default branch is
  `master`, so no push ever ran the checks. It watches both.

## 1.0.0 — 2026-09-13

First release.

### The model

- **Schema 2.0.** A cost model is a YAML file where every number lives in a
  *quantity*: a value with its unit, its currency when it is money, its honesty
  status, its provenance and the paths of the numbers it was derived from.
- **The weakest-link rule is general.** Because a quantity names its inputs in
  `derived_from`, the validator resolves those paths and applies the rule to
  whatever it finds. A dimension a project invented is checked exactly as
  carefully as carbon, with no change to this package.
- **Every number lives in a quantity.** The validator walks the whole file and
  reports any number outside one, except at a short list of structural paths the
  schema names. A block this build has never heard of cannot carry a figure past
  the honesty rules.
- **Dimensions are load-bearing.** Costs are keyed by dimension in a `costs`
  mapping. A project declares its own dimensions at the top of the model. The
  validator, both reports and the drift gate all read the registry.
- **Money says which money.** A value on a money dimension carries an ISO 4217
  currency, so a report never adds dollars to euros.

### Finding out what things cost

- `audit` reads a repository: languages, workload shape, frameworks, how much work a
  full run performs and which paid APIs it calls, with the line that proves each.
- `audit --run` executes a capped slice of the real entry point after explicit,
  once-only consent. It times the slice, reads the machine's power counter where
  the operating system offers one and profiles where the time went.
- The slice's share of the whole run is read from the repository's own
  configuration, so the whole-run projection is arithmetic rather than a guess.
- When two files disagree about how big a run is, the audit reports the
  disagreement instead of settling it quietly.
- `--source-accelerator` states which machine a measurement stands for, which is
  what makes projecting from a laptop onto a datacenter accelerator possible at
  all.
- Machine-to-machine projection is precision-aware: it refuses a precision the
  catalog does not quote throughput at and names which one.
- A local model, through Ollama, is asked what shape the work is and nothing else.
  Anything numeric it returns is discarded before it reaches the model.

### The catalogs

- Hardware, grids, providers, instances and services, as provenance-carrying YAML
  shipped in the wheel and extensible per user through an overlay.
- A row cannot be added without a `source_url` and a `retrieved_date`.
- Staleness matches the fact: tariffs and grid mixes expire in a month, datasheet
  wattages in a year. A row that asserts no number never expires at all.
- `catalog freshness` exits non-zero when anything has gone out of date, so a
  scheduled job can ask the question.

### Reports

- Markdown for a pull request plus one self-contained HTML page for everyone else:
  offline, light and dark, English and French, with a panel that recomputes the
  model for a different country in the browser.
- The stylesheet, the script and the translations are files, packaged with the
  wheel and read through `importlib.resources`.
- The derivation figure is drawn from the model's own `derived_from` edges, so it
  shows the arithmetic a model actually does.
- Word and PDF through `md2star`, as an optional extra.

### Keeping it honest

- `diff` fails on a cost that worsened past a threshold, on a status that weakened
  even when the number did not move or on a quantity that disappeared.
- `validate` returns a verdict with a path and a sentence for every issue.
  Warnings never fail a model: a model that admits it is incomplete is being
  honest.

### Surfaces

- A library with a command line that is a thin adapter over it. Every verb routes
  through a public function, so the command line does nothing a library caller
  cannot.
- An agent skill under `skills/`.
