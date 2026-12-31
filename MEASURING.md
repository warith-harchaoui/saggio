# Measuring

[🇫🇷 MESURER.md](MESURER.md) · 🇬🇧 English

A wattage taken from a datasheet is a guess about a chip. A wattage taken from a
counter is a fact about a run. This page is about the counters: which ones
exist, which ones this machine will let *you* read, what each of them actually
covers, what happens to the number afterwards.

It exists because "could not measure power" is not an answer. A laptop with no
counter, a server whose counter is closed to everyone but root, a container that
cannot see `/sys`, a chip nobody has taught this package to read: four different
situations with four different remedies. Only one of them is a question for the
reader.

## Contents

- [Ask the machine first](#ask-the-machine-first)
- [What answers, by platform](#what-answers-by-platform)
- [The four states](#the-four-states)
- [The rule about privileges](#the-rule-about-privileges)
- [What each figure leaves out](#what-each-figure-leaves-out)
- [The baseline a measurement is read against](#the-baseline-a-measurement-is-read-against)
- [The size of a watt](#the-size-of-a-watt)
- [From a counter to a cost](#from-a-counter-to-a-cost)
- [From this machine to another](#from-this-machine-to-another)
- [Checking it yourself](#checking-it-yourself)
- [Sources](#sources)

## Ask the machine first

```bash
saggio power
```

One block per interface, each in one of four states, each saying what it covers
and why it is in that state. Where something can be done about it, the command
that would do it is printed — and not run. See
[EXAMPLES.md](EXAMPLES.md#what-this-machine-will-let-you-read) for the output and
what to make of it.

To watch the counters work before a run depends on them:

```bash
saggio power --seconds 2
```

That measures the *machine*, not your program. On a busy laptop the figure is
mostly other people's work, which is the first thing worth knowing about a
machine-wide counter.

## What answers, by platform

| Platform | Interface | Covers | Privilege | How it is read |
|---|---|---|---|---|
| Linux | [powercap / Running Average Power Limit (RAPL)](https://docs.kernel.org/power/powercap/powercap.html) | processor packages, the `psys` zone where present and the memory zone beside them | **root by default since 5.10** | accumulating `energy_uj`, one difference per run |
| Linux | [`amdgpu` hwmon](https://docs.kernel.org/gpu/amdgpu/thermal.html) | the graphics board | none | `power1_average` in µW, sampled across the run |
| Linux | [`i915`](https://www.kernel.org/doc/html/latest/gpu/i915.html) / [`xe` hwmon](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-driver-intel-xe-hwmon) | the graphics board | none | accumulating `energy1_input` in µJ |
| Linux | [NVIDIA driver](https://developer.nvidia.com/management-library-nvml), through [`nvidia-smi`](https://docs.nvidia.com/deploy/nvidia-smi/index.html) | the whole accelerator board | none | accumulated energy where the board keeps it, otherwise sampled board power |
| macOS, Apple Silicon | `IOReport`, the library behind `powermetrics` | processor cores, graphics cores, neural engine, memory | **none** | monotonic per-subsystem counters, one difference per run |
| macOS | `powermetrics` | the same subsystems | root | not used by this package |
| Any server | Intelligent Platform Management Interface (IPMI) / Data Center Manageability Interface (DCMI) / [Redfish](https://www.dmtf.org/standards/redfish) | the whole node, fans and power supply losses included | controller credentials | not used by this package |

**Windows is not in that table, nor will it be.** It is out of scope,
deliberately and for good. Windows offers an unprivileged process no
vendor-neutral processor energy counter. The
[Energy Meter Interface](https://learn.microsoft.com/en-us/windows-hardware/drivers/powermeter/energy-meter-interface)
exists only where a manufacturer implemented it and only through a driver. The
per-application figures of `powercfg` are a battery model rather than a counter.
There is no machine-wide processor-time total this package can read, so the
attribution below has nothing to divide by. It also has no POSIX (Portable
Operating System Interface) resource accounting, so a child process's own
processor time is unavailable too.

Each of those alone would be survivable. Together they mean every number this
package exists to produce would be an estimate on that platform, which is the
one thing it is built not to pretend. So `import saggio` raises there, with that
sentence, rather than half-working.

Two entries in that table deserve a sentence each.

**Apple Silicon.** For most of this package's history a Mac measured nothing.
The stated reason was that macOS publishes power only through `powermetrics`,
which needs a password. The first half of that reason was wrong. The counters
`powermetrics` prints come from `IOReport`, which answers an ordinary user. That
library is what [`saggio/analyze/apple.py`](saggio/analyze/apple.py) reads.
Apple documents neither the library nor the channel names. The mapping used here
was established by reading the channels on real machines, as
[macmon](https://github.com/vladkens/macmon) and its relatives do. A chip whose
channels are not recognized measures nothing instead of something invented.

**The memory zone.** On Linux, `dram` is a *subzone* of a package in the sysfs
tree, but its energy is **not** inside that package's figure. Reading zones by
the name each gives itself, rather than by the shape of its directory, is what
makes that difference visible — and it means a machine that publishes the zone
now reports memory it had been leaving out. On Apple Silicon the same figure
comes from the `DRAM0` channel. Where either answers, the measured memory
replaces the term [Green Algorithms](https://doi.org/10.1002/advs.202100707)
estimates from installed capacity.

## The four states

| State | What it means | Is it your decision? |
|---|---|---|
| `reads` | The counter answers you, now, with nothing asked for. | No, it already works. |
| `blocked` | The counter is on this machine and closed to *you*. | **Yes.** This is the only one with a remedy. |
| `root-only` | It exists only behind administrator rights. This package will not reach for it. | No, by design. |
| `absent` | There is nothing here to read. | No, it is a property of the machine. |

`absent` is not a failure. A virtual machine whose host does not pass the
counters through, an ARM board with no powercap tree, a container without
`/sys/class/powercap` mounted: all of them are honest `absent`. The cost
model then falls back to an estimate labeled as one, a weaker number but not
a wrong one.

## The rule about privileges

**Nothing in this package escalates.** No `sudo`, no password prompt, no quiet
fall-back to a tool that would ask for one. A measurement tool that acquires
privileges on its own behalf is a worse problem than an estimated wattage.

That rule has teeth on Linux, where the processor's counter is `blocked` for
ordinary users on any kernel from 5.10 onwards. The kernel closed it on purpose,
because `energy_uj` sampled fast enough recovers what *other* processes are
computing. This is the [PLATYPUS attack](https://platypusattack.com/), Common
Vulnerabilities and Exposures entry
[CVE-2020-8694](https://nvd.nist.gov/vuln/detail/CVE-2020-8694). `saggio
power`
therefore prints the remedy with that reason beside it and stops:

```
to open it: Until the next reboot:  sudo chmod a+r /sys/class/powercap/*/energy_uj
    Across reboots, a udev rule that touches the energy files and nothing else:
      SUBSYSTEM=="powercap", ACTION=="add", RUN+="/bin/chmod a+r /sys%p/energy_uj"
    in /etc/udev/rules.d/99-saggio-rapl.rules.
```

That remedy is read-only and touches only the energy files. The power limits
beside them stay shut, so nothing here lets a reader throttle or overheat the
machine. Whether to reopen a published side channel on a machine shared with
other people is a judgment about who those people are. That judgment stays
yours.

On a shared cluster the better answer is usually not to open anything. Your
operator already meters whole nodes through the baseboard controller, whose
figure covers the fans and the power supply's losses, which no counter inside
the chip ever will. A cost model can carry that figure as a `measured` quantity
with its own source; see
[EXAMPLES.md](EXAMPLES.md#putting-the-measurement-into-the-model).

## What each figure leaves out

Every reading this package produces says what it covers, in the model and in the
report. The boundaries are worth stating once, plainly:

- **RAPL (Running Average Power Limit) package** covers cores and uncore. Not the memory unless the `dram`
  zone answered too, not a discrete accelerator, not storage, not the fans, not
  the power supply's own losses.
- **`psys`**, where a machine publishes it, covers the whole system-on-chip and
  already contains the packages — so it is used *instead of* them, never added
  to them.
- **Apple's counters** cover the processor cores, graphics cores, neural engine
  and memory. Not the display, which on a laptop is a large omission.
- **An accelerator counter** covers the board, which is the right boundary for
  the board and no boundary at all for the machine it sits in.
-  **None of them** are a meter on the power rail. RAPL is a model inside the
  chip on every part that is not a Haswell server chip with on-board regulation.
  Apple says the same of its own counters, adding that they are not a basis for
  comparing one machine against another. Within one machine, across one run,
  against that machine's own idle, they are exactly the right instrument. This
  package asks nothing more of them.
- **A counter that passed its ceiling** once during a long run is unwrapped from
  its published range. The figure then states the wattage above which that
  recovery would have been wrong. A counter that was *reset* rather than wrapped
  is refused outright.

## The baseline a measurement is read against

Every counter on this page measures the **machine**. None of them measures your
program. On a shared server that distinction is the whole ballgame; on a laptop
with a browser and an indexer running it is still most of it.

So `saggio measure` watches the machine for a second before the slice starts,
then reports three figures rather than one:

```
Average power: 96.3 W (measured)
  machine at rest before it: 18.7 W
  added by this slice: 77.6 W
```

The third is the one worth quoting. It is also a subtraction, which means it
assumes something nobody checked: that the rest of the machine kept doing what
it was doing. That assumption is written into the model beside the number rather
than left for the reader to supply.

Two cases are said out loud instead of being quietly subtracted:

- **The machine was already busy.** Above half the total, the figure has stopped
  being about the slice and started being about the machine it was taken on, so
  a warning says so with both numbers in it.
- **The machine grew quieter.** If it drew more before the slice than during it,
  whatever else was running stopped. The baseline was never this slice's floor,
  so no marginal figure follows from it and none is offered.

`--baseline 0` skips the whole thing on a machine you know is quiet, on
`saggio measure` and on `saggio audit` alike. A machine that publishes no
counter skips it without being asked: a second spent watching an instrument
that does not exist buys a reading that says `not measured`, which the meter
can say at once.

## The second answer and why there are two

Subtracting a baseline rests on something nobody checked: that the rest of the
machine kept doing what it was doing. There is another way to ask the same
question that does not need that assumption, which this package now asks too.

The operating systems this package reads keep a running total of processor time,
machine-wide, split into work and idle. Read it before the slice and after it.
The difference is how many processor-seconds the *whole machine* spent working
while the slice ran. The slice already knows its own, from `RUSAGE_CHILDREN`.
The ratio is the slice's share of the work. Multiplying the measured draw by
that share **attributes** the draw instead of subtracting a baseline from it.
[Kepler](https://sustainable-computing.io/) uses the same family of method to
split a node between pods, as `GreenAlgorithms4HPC` does with a scheduler's
accounting. The arithmetic differs, as explained below.

Linux publishes the totals in `/proc/stat`. macOS publishes them through the
Mach call `host_processor_info`, per logical processor, to an ordinary user.
Both are readable without privileges, which is a large part of why they are the
two platforms this package supports.

```
cpu_share:
  share: 0.165
  run_cpu_seconds: 0.137
  machine_cpu_seconds: 0.83
attributed_watts: 3.4
attributed_scope: the processor cores alone, which is the only part a share of
  processor work can price
```

**A share of processor work may only price processor energy.** A run that keeps
an accelerator busy on almost no processor time would be attributed almost none
of a draw that was mostly the accelerator's. Where the machine publishes its
subsystems apart, as every Apple Silicon chip does, the processor's own figure
is used and the report says so. Where it publishes one number covering a GPU
(graphics processing unit), the share has nothing to apply to and no attributed
figure is offered.

The two answers are reported together on purpose. Where they agree, the figure
is robust to either assumption being wrong. Where they disagree by more than
half again, a warning says so with both numbers in it, because the useful output
of two methods that disagree is the pair, not a pick:

> Two ways of separating this slice from the machine it ran on disagree: >
subtracting the idle baseline gives 1.7 W, while attributing the measured draw >
by the slice's 17% share of the machine's processor work gives 3.4 W.

On a busy machine the second is usually the better of the two; on a quiet one
they converge.

### One run bounds nothing

Everything above separates a slice from the machine it ran on. None of it says
whether the same slice, run again, would give the same answer — and the two
figures a slice produces do not behave the same way at all.

`examples/render.yaml` was measured five times with `--repeat 5`, same command,
same machine, one minute apart:

| | Range over five runs | Spread |
|---|---|---|
| Runtime | 1.31 s to 1.371 s | **4.5%** |
| Measured power | 15.25 W to 23.16 W | **49%** |

The runtime is a property of the work. The wattage is a property of the room:
a counter meters the machine, so whatever else woke up during those five runs
is in the figure and nothing could tell it apart from the work. Both figures nonetheless
carried the same word, `measured`, in a four-state vocabulary whose entire
proposition is saying how far a number can be trusted.

No fifth state was invented for this: inventing one before measuring the thing
it would describe is how the problem started. What was added is a number beside
the number. `--repeat N` runs the command N times. The model keeps **one real
run** (the one whose runtime was the median) and records the range the others
fell in. One run rather than a median per field, because a model's energy is
its runtime times its power and medians taken from different runs would state a
pair that never occurred together. It also follows that the power figure a
model holds is *not* the middle power of the series. The model's notes say so.

A figure measured once says *that*, in the same place: silence reads as
stability. Power is the figure that is not stable.

A spread wider than 10% — the threshold `saggio diff` gates a release on — is
reported as a warning rather than left to a reader to notice.

### What a range of five runs is worth

A range is not a bound. The package now says by how much. For **any**
continuous distribution, the probability that the next run falls outside the
range of the `n` before it is exactly

    2 / (n + 1)

which is a fact rather than a fit. Among `n + 1` exchangeable draws each is
equally likely to be the largest, so the new one is a fresh maximum with
probability `1 / (n + 1)`; the same holds for the minimum; and it cannot be
both. No shape is assumed and none is estimated.

| Runs | The next one lands outside |
|---|---|
| 3 | one time in 2 |
| **5** | **one time in 3** |
| 11 | one time in 6 |
| 21 | one time in 11 |

A five-run range is exceeded by work that **did not change** one time in
three. The lever is in the table: to halve the surprise, roughly double the
runs. The one assumption is that nothing changed between the runs. A drift gate
tests exactly that proposition, so this is the rate at which such a gate cries
wolf.

`saggio diff` therefore says it where it matters. A movement excused for
landing inside a band is reported as *"a 5-run range, exceeded by unchanged
work one time in 3"*, because a gate that excuses something should say how
often the excuse is wrong.

**That is also why this page quotes orders rather than factors.** The three
attributions above kept their ranking across three independent series. The
factor between them did not, moving from about four to about fifteen. A
ranking survives a range being wide. A ratio of two ranges does not.

### What this is not: Kepler's formula and how far it differs

Kepler v0.10 removed its eBPF engine and now reads `/proc` and `/sys` without
privileges — the same two files this page reads, for the same reason. But its
attribution splits the node's power **by activity** before dividing it:

> Workload Power = (Workload CPU (central processing unit) Time Δ / Node CPU Time Δ) × Active Power

where active power is the measured total with the idle baseline subtracted out.
This package splits **by hardware domain** instead: the share multiplies the
processor cores' own counter, a figure a meter produced rather than a
subtraction, which is why the attributed value may only price processor
energy.

The two are not interchangeable and `examples/render.yaml` says by how much.
Its measurement block holds a **21.9%** share, a **17.87 W** total, a **13.56
W** baseline and a **15.718 W** processor domain:

| | | |
|---|---|---|
| This package | 0.219 × 15.718 W | **3.44 W** |
| Kepler's formula | 0.219 × (17.87 − 13.56) W | 0.94 W |

**A factor of nearly four on the same run, from the same numbers.** The gap is
the idle share of the processor's own draw, which a domain counter cannot
separate and a subtraction can. Neither figure is wrong; they answer different
questions. The factor is not a constant either: an earlier measurement of this
same model (a third as idle) gave 2.65 W against 1.68 W, a factor of 1.58.

### Which one this package uses and why

**This package attributes by hardware domain and refuses the subtraction.**
The choice is not a preference: the three answers were measured side by side
over five runs of one command, three times. The refusal follows from what they
showed.

| | Range over five runs | Spread |
|---|---|---|
| The metered total | 15.25 W to 23.16 W | 49% |
| Attributed by processor work | 3.209 W to 3.646 W | **13%** |
| Active power, total minus baseline | 1.64 W to 9.83 W | **190%** |

The subtraction is a small difference between two readings that each move, so
it inherits both and keeps almost none of the signal. Across three independent
series it came out **five to fifteen times less reproducible** than either
input, while the domain attribution was the *steadiest figure of the three* —
steadier than the metered total it is derived from, because a domain counter
does not move when something else on the machine wakes up.

Every number above is in the model: `measurement.spread` records what the
runtime, the total, the baseline and the attributed share each did across the
runs, so this comparison can be redone from the file rather than taken here.

**What the costs still use is the metered total.** Its stability is no reason,
since it is the second-least stable of the three. It is chosen because it is the
only one a meter produced. Substituting a modeled figure would put an estimate
under a field that reads `measured`. The model would then stop saying what it
knows.

**What would change that**, stated so it can be argued with: the domain
attribution prices *processor* energy alone. On a workload that keeps an
accelerator busy it would understate the cost badly, which is the single reason
it is recorded beside the total rather than in place of it.

## Where the power actually went

A chip that counts its subsystems apart is not asked to add them up. Apple
Silicon publishes the processor cores, the graphics cores, the neural engine and
the memory as four separate counters. The report draws them as four separate
bars, the only split in a saggio report that is **measured rather than
modeled**. A donut of estimated shares would have been easier to draw and would
have been a picture of an assumption.

## The size of a watt

A number in watts means little until it stands beside something the reader
already knows, hence the figure that follows, on a logarithmic axis. At its
rated power, a GPU (graphics processing unit) of the H100 class draws about
one metric horsepower. Eight of them in one server draw what a horse produces
at its peak effort. Every data center on Earth averaged 47 GW in 2024, about
fifty reactors of the French 900 MW series running without a pause.

<p align="center">
  <img src="assets/measuring-power.svg" alt="Horizontal bars on a logarithmic axis from 10 W to 100 GW. Every data center on Earth drew about 47 GW on average in 2024; a nuclear reactor of EDF's 900 MW series, 900 MW; a server of eight H100, 10.2 kW at most; a horse at peak effort, 11.1 kW; one metric horsepower, 735 W; an H100 SXM, 700 W; a human body on a 2,000 kcal day, 97 W; a T4, 70 W; the human brain, 19 W. An H100 draws about one horsepower." width="900">
</p>

Each bar has a source, listed under [Sources](#sources). The two GPUs come from
`saggio/data/hardware.yaml`, read by `assets/make_power_figure.py`, which draws
both languages. To get the global figure, divide the 415 TWh that the IEA
(International Energy Agency) counts for 2024 by the 8,784 hours of that year.
On a 2,000 kcal day, the human body hands a fifth of its energy to the brain.

## From a counter to a cost

A measured average power is the first link in a chain. The rest of the chain is [Green
Algorithms](https://doi.org/10.1002/advs.202100707), written out in
[`skills/saggio/references/green-algorithms.md`](skills/saggio/references/green-algorithms.md):
runtime × power × datacenter overhead gives energy, then energy × grid intensity yields carbon.
Every step names the numbers it was computed from.

The measurement changes the *status* of what follows, not only its value. Measure
the runtime and the energy becomes `measured` on its own; leave the country
unstated and the carbon stays open, because nobody knows it yet. The
[weakest-link rule](skills/saggio/references/honesty-taxonomy.md) does the rest:
a derived value may never claim to be better founded than the worst of its
inputs.

This is also the shape the [Software Carbon Intensity
specification](https://sci.greensoftware.foundation/) asks for: emissions per
functional unit of work rather than a total, with the boundary disclosed. The
specification is the International Organization for Standardization and
International Electrotechnical Commission's ISO/IEC 21031:2024, with [SCI for
AI](https://greensoftware.foundation/standards/sci-ai/) above it for artificial
intelligence. A saggio model is per unit of work by construction. What it does
*not* yet hold is the embodied term, the manufacturing of the hardware, which
[Boavizta](https://boavizta.org/en) models bottom-up and
[EcoLogits](https://ecologits.ai/) uses for inference. That absence is an open
figure in this package, not a zero.

## From this machine to another

A measurement is about the machine it was taken on. Two projections turn it into
something else, both saying what they assumed:

- **To a whole run**, from a slice: division by the fraction the slice covered,
  which is read from your own configuration rather than guessed. Defensible
  while the work is uniform, with the assumption written into the model.
- **To another accelerator**: not a swap of wattages. A faster chip finishes
  sooner, so it draws more power for less time. The projection scales runtime by
  the ratio of peak throughputs *at the precision the work runs in*. It reports a
  **bracket** instead of a number, because arithmetic throughput and memory
  bandwidth give different ratios (3.2 and 2.2 between an A100 and an H100). A real
  run lands between them. The projection refuses outright when the catalog has no
  throughput figure for that precision.
-  **To another processor**: a processor has *two* speeds, which do not move
  together. One thread on one core is the first; every core busy at once is the
  second. A part with many slow cores wins the second and loses the first, so
  "the faster chip" is not a question with one answer. The two speeds are the
  two ends of the bracket.

Which end applies is the one thing here that does not have to be assumed. The
low-level measurement already answers it: processor-seconds over wall-clock
seconds is how many cores the run kept busy on average. Near one, the run follows
the single-threaded ratio and a many-core target makes it *slower*. Near the
machine's core count, it follows the throughput ratio. Between the two, nothing
is settled. In that case the slower end is quoted, meaning the longer run, the
larger bill, the number a reader is not harmed by having believed.

A processor also publishes no peak figure worth scaling by. Clock speed and core
count do not give one, because the work done per cycle differs between parts.
The catalog wants a *published benchmark* instead, in `single_thread_score` and
`throughput_score`, with the `benchmark` they came from. Those columns ship
empty. Filling one in means taking a result from
[spec.org](https://www.spec.org/cpu2017/results/) and dividing it by that
system's socket count, so two parts are compared one socket against one socket.
The URL (Uniform Resource Locator) and the date are recorded as in every other
row. A score of one benchmark is never divided by a score of another. That
division is refused by name.

Peak throughput is a datasheet figure, not a benchmark. A real run reaches a
fraction of it and the fraction differs by chip. A workload bound by storage, by
the data loader or by the host processor will gain from neither ratio. The
bracket states it, as does the report. See
[EXAMPLES.md](EXAMPLES.md#projecting-onto-other-hardware).

## Checking it yourself

The point of a measurement nobody can check is hard to state. So:

```bash
saggio power --json
```

prints every interface, every state, the exact filesystem paths that would be
read, so a figure can be reproduced by hand: `cat` the counter, wait, `cat` it
again, divide. On macOS, `sudo powermetrics --samplers cpu_power -n 1` is the
comparison Apple ships. This package will not run it for you. When you run it
yourself, the numbers should agree.

**The package also checks this about itself, on every machine it runs on.**
Two tests take a real slice and compare the capability report with what the run
came back with. On a machine whose counters answer, an unmeasured reading fails
the suite. On a machine with none, a reading that produced a figure anyway
fails it too, as does one that offers no reason. These are the only tests here
whose verdict depends on the machine underneath them. They run on Linux and on
macOS on every push. Without them, a counter that stopped
answering would be reported as `absent` and estimated around, quietly, for as
long as nobody looked.



If a machine's counters are not recognized (a new Apple chip renaming a channel,
a driver publishing an unfamiliar unit), the package measures nothing and says
so. To add the part, send the channel names, as
[CONTRIBUTING.md](CONTRIBUTING.md) describes.

## Sources

**Kernel and driver interfaces**

- [Power Capping Framework](https://docs.kernel.org/power/powercap/powercap.html) — the Linux powercap ABI (application binary interface), zones and `energy_uj`.
- [Reading RAPL energy measurements from Linux](https://web.eece.maine.edu/~vweaver/projects/rapl/) — Vince Weaver's reference on domains, ranges, and what RAPL actually measures.
- [GPU Power/Thermal Controls and Monitoring](https://docs.kernel.org/gpu/amdgpu/thermal.html) — `amdgpu` hwmon attributes.
- [`sysfs-driver-intel-xe-hwmon`](https://github.com/torvalds/linux/blob/master/Documentation/ABI/testing/sysfs-driver-intel-xe-hwmon) — Intel's `energy1_input`, in microjoules.
- [hwmon sysfs interface](https://www.kernel.org/doc/html/latest/hwmon/sysfs-interface.html) — units and naming for both of the above.
- [NVIDIA Management Library](https://developer.nvidia.com/management-library-nvml) and [`nvidia-smi`](https://docs.nvidia.com/deploy/nvidia-smi/index.html).
- [Energy Meter Interface](https://learn.microsoft.com/en-us/windows-hardware/drivers/powermeter/energy-meter-interface) — what Windows offers, to whom, and through what. The evidence behind leaving it out of scope.
- [Redfish](https://www.dmtf.org/standards/redfish) — the standard way a server reports its own whole-node draw.

**Why the Linux counter is shut**

- [PLATYPUS](https://platypusattack.com/) — the attack that closed it.
- [CVE-2020-8694](https://nvd.nist.gov/vuln/detail/CVE-2020-8694) — the entry, and the kernel's response.

**Turning energy into cost**

- Lannelongue, Grealey & Inouye, *Green Algorithms: Quantifying the Carbon Footprint of Computation*, [doi:10.1002/advs.202100707](https://doi.org/10.1002/advs.202100707) — the arithmetic this package uses, extracted in [`green-algorithms.md`](skills/saggio/references/green-algorithms.md).
- [Software Carbon Intensity](https://sci.greensoftware.foundation/) (ISO/IEC 21031:2024) and [SCI for AI](https://greensoftware.foundation/standards/sci-ai/) — emissions per functional unit, and what a disclosure has to say.
- [Boavizta](https://boavizta.org/en) and [EcoLogits](https://ecologits.ai/) — the embodied side, which this package leaves open rather than zero.
- [Kepler](https://sustainable-computing.io/) — attributing a node's energy to what ran on it, which is the problem beyond this page. Its [power attribution page](https://sustainable-computing.io/kepler/usage/power-attribution/) states the formula compared above; the [re-architecture announcement](https://www.cncf.io/blog/2026/06/30/kepler-re-architected-improved-power-accuracy-and-a-community-call-to-action/) (2026-06-30) is where v0.10 drops eBPF for `/proc` and `/sys`.

---

[🇫🇷 MESURER.md](MESURER.md) · [README.md](README.md) · [EXAMPLES.md](EXAMPLES.md) · [LANDSCAPE.md](LANDSCAPE.md)

**Orders of magnitude, for the figure of [The size of a watt](#the-size-of-a-watt)**

- IEA, [Energy and AI, energy demand from AI](https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai) (2025) — about 415 TWh drawn by data centers in 2024.
- IAEA (International Atomic Energy Agency), [PRIS, France](https://pris.iaea.org/PRIS/CountryStatistics/CountryDetails.aspx?current=FR) — the Power Reactor Information System, which lists the reactors of the 900 MW series.
- NVIDIA, [DGX H100 user guide](https://docs.nvidia.com/dgx/dgxh100-user-guide/introduction-to-dgxh100.html) — system power usage, 10.2 kW at most.
- Stevenson & Wassersug, *Horsepower from a horse*, Nature 364:195 (1993), [doi:10.1038/364195a0](https://doi.org/10.1038/364195a0) — 14.9 horsepower at peak effort.
- NIST (National Institute of Standards and Technology), [SP 811, appendix B](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors) — one metric horsepower is 735.4988 W.
- FAO (Food and Agriculture Organization), WHO (World Health Organization) & UNU (United Nations University), [*Human energy requirements*](https://www.fao.org/4/y5686e/y5686e00.htm) (2004) — the daily energy of an adult, in kilocalories.
- Raichle & Gusnard, *Appraising the brain's energy budget*, PNAS 99:10237 (2002), [doi:10.1073/pnas.172399499](https://doi.org/10.1073/pnas.172399499) — the brain takes about a fifth of the body's energy.
