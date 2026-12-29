# The honesty taxonomy

Every number in a cost model carries exactly one status.

| Status | Means | Write it when |
|---|---|---|
| `measured` | A counter on the machine said so. | A wattmeter, an energy counter, a clock, or a log produced this figure on the target system. |
| `estimated` | A sourced formula or a published figure said so. | It came from a datasheet, a regulator's table, a provider's report, or arithmetic over other quantities. |
| `placeholder` | The field is held open. It is not a number. | You want the shape of the model to show that this dimension exists, before anyone has filled it in. |
| `TODO` | A human has to supply it. | It cannot be established from anything available. A person has to go and find out. |

## The weakest-link rule

A derived value may never claim to be better founded than the worst of the numbers
it came from.

A runtime you measured, multiplied by a power draw you read off a datasheet, gives
an energy figure that is `estimated`. Not `measured`, because half of it was not.
Multiply that by a grid intensity from a national table and the carbon figure is
`estimated` too. Measure the power as well and both rise to `measured` on their
own, because the rule is computed rather than declared.

This is enforced, not suggested. A quantity names its inputs:

```yaml
carbon:
  value: 0.0014
  unit: "gCO2e"
  status: "estimated"
  derived_from: ["scenarios[0].costs.energy", "assumptions.grid_carbon_intensity"]
```

and the validator follows those paths and compares. A value claiming more than its
inputs allow is an error, not a warning, because the central proposition of this
package is that a number says how far it can be trusted.

## The derivation is checked, not just declared

`derived_from` used to buy a status check and nothing else. A value could name
its inputs correctly, state a number four orders of magnitude away from what
they multiply to and still pass. That was the worst shape the gap could take,
since a wrong number with a correct derivation looks *better* founded than
anything else on the page.

The validator now recomputes the value from its inputs, by **units** instead of
by field name. Each unit is parsed into a scale and a set of base dimensions:
joules, seconds, grams of CO₂ equivalent, liters, bytes and whatever currency a
model names. `W` is `J/s` and `kWh` is 3 600 000 joules, while `gCO2e/kWh` is
grams over joules with the factor folded in. No unit is a special case. Seconds
times watts come out as energy because a watt *is* a joule per second.

Then the inputs are combined. The **product comes first**. Where it lands on the
stated unit, it is the reading: a derivation multiplies unless it cannot. Where
the product misses, each input is tried as a divisor too, because a derivation
may divide. Amortizing an embodied footprint over a lifetime is a division. The
model names that lifetime among its inputs like any other factor.

| Inputs | Give | How |
|---|---|---|
| seconds × watts | kilowatt-hours | product; `s · J/s = J` |
| energy × a dimensionless overhead | energy | product |
| kilowatt-hours × *something*/kWh | that something | product, denominator cancels |
| one input restated | itself, converted | `3600 s` → `1 h` |
| kgCO₂e, a lifetime, a runtime | an amortized mass | the runtime over the lifetime |

What happens next depends on how many arrangements reach the stated unit:

- **Exactly one** — the relationship is unambiguous. A stated value more than
  1% away is an **error**.
- **Several** — the units cannot say which was meant (nothing in `years` says it
  divides rather than multiplies), so no single answer is claimed. A value
  matching **none** of them is still an **error**, because it is wrong under
  every reading. This is what closes the three-input case, where a footprint
  five orders of magnitude out used to pass with a perfectly correct list of
  inputs beside it.
- **None, with every unit one the package knows** — no arrangement of these
  inputs can produce that unit, which is an **error** about the unit itself and
  needs no arithmetic at all. A duration times a plain number can give a
  duration, never a mass of carbon dioxide. This stays decidable however many
  inputs there are.
- **None, with some unit the package does not know** — the validator says
  **nothing**. A dimension a project registered this morning must not become an
  error because the package has not heard of it. Silence is the honest answer to
  "I cannot tell", here as everywhere else.

## `measured` has to say what measured it

`estimated` must name a source. `measured` — the stronger status — asked for
nothing, which was the wrong way round. A value claiming `measured` now has to be
derived, or carry a note, or sit in a model with a `measurement` block.

A `measurement` block, in turn, vouches only for **what a run can actually
observe**. A timed run with power counters produces durations, energy, power
and bytes; it does not produce a grid's carbon intensity or a cloud bill.
Letting the block vouch for every `measured` value in the file was the same
mistake in a quieter place. A carbon figure marked `measured` inherited the
standing of a stopwatch because the file happened to contain one, with nothing
in the world that could have measured it. The block therefore vouches by
dimension. Any value outside what a run observes has to attribute itself: a cost
read off an invoice is a real measurement. Saying so in `notes` is all the rule
asks.

A unit the package does not recognize gets the benefit of the doubt: asserting
that somebody's instrument cannot exist would be inventing a rule about their
field.

A *warning*, not an error, throughout: somebody may genuinely have measured it
with their own wattmeter. Refusing their model would then mean refusing the
truth.

## The mistakes that matter

**Writing a plausible default.** The most common failure and the most damaging,
because the result looks exactly like a checked number. "We have to put
something there" is the reasoning this whole taxonomy exists to refuse. Put a
`TODO` there, with a sentence saying what would close it.

**Writing zero for unknown.** "We do not know what this emits" and "this emits
nothing" are different statements. The second one is a claim. An unresolved
country gives a `TODO` carbon figure, never a zero.

**Calling a projection a measurement.** A measured slice projected to a whole run
is `estimated`. A runtime scaled onto another accelerator is `estimated` at best.
Both are inferences about something that has not happened.

**Calling a datasheet a measurement.** A nameplate wattage is what the vendor
says the part can draw, not what your machine drew. Mark it `estimated` and say
in the note that it is a nameplate figure.

**Letting a language model supply a number.** A figure produced by a model is one
nobody can check. A local model may say what shape of work a repository does; it
may not say how long it takes or what it costs.

**Quoting a figure without its status.** When you report a number to a user, report
its status with it. "An estimated 0.0014 gCO2e per request" is honest. "0.0014
gCO2e per request" is a claim the model never made.

## The overall status of a model

A model is worth its weakest number, wherever that number is hiding. A report
leads with that sentence. Lead with it too when summarizing a model to somebody:
not the impressive figures, the weakest one.

## Provenance, beside the status

A status says how well founded a number is. It cannot say *whose* number it is.
For a sourced figure that gap matters. A price read from a vendor's own price
application programming interface (API) and the same price copied out of a
community table are both, correctly, `estimated`. A quantity therefore takes an
optional `source_kind`:

| `source_kind` | Meaning |
|---|---|
| `stated` | A human asserted it. |
| `first-party` | Read from the vendor's own machine-readable source. |
| `aggregator` | Read from somebody else's transcription of that. |

The scale is ordered. `saggio diff` fails when a number's source kind weakens,
exactly as it fails when its status weakens. A number that came from the vendor
last month and from a community table this month is the same number and a worse
citation.
