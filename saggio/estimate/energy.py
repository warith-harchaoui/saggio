"""
The Green Algorithms chain: from watts and seconds to carbon, water, and money.

Module summary
--------------
This is the arithmetic at the centre of the package, and it is deliberately
small. Power multiplied by time is energy; energy multiplied by a grid intensity
is carbon; energy multiplied by a tariff is money; energy multiplied by a water
usage effectiveness is the data centre's water; energy multiplied by the grid's
water factor is the power plants' water; energy multiplied by the grid's loss
ratio and its intensity is the carbon of what the lines lost. The method and
the coefficients follow Lannelongue, Grealey, and Inouye, *Green Algorithms:
Quantifying the Carbon Footprint of Computation* (Advanced Science, 2021).

Two distinctions are kept that are easy to lose, and expensive to lose.

*IT energy against facility energy.* The machine draws one amount; the building
draws that amount multiplied by its power usage effectiveness. Carbon and money
follow the facility figure, because that is what the grid supplies and the meter
counts. Water follows the IT figure, because water usage effectiveness is defined
per kilowatt-hour of IT load, and multiplying it by facility energy would count
the cooling overhead twice.

*Arithmetic against confidence.* Every function here returns a quantity whose
status is the weakest of its inputs, and a missing input produces a ``TODO``
rather than a zero. A zero is a claim. Silence is not.

Usage example
-------------
>>> from saggio.estimate.energy import it_energy_from_runtime
>>> from saggio.model import Quantity
>>> runtime = Quantity(value=3600.0, unit="s", status="measured")
>>> power = Quantity(value=1000.0, unit="W", status="estimated")
>>> energy = it_energy_from_runtime(runtime, power)
>>> energy.value, energy.status
(1.0, 'estimated')

Author
------
Warith Harchaoui
"""

from __future__ import annotations

from typing import Final

from ..catalog.registry import Catalog
from ..i18n import number as localised
from ..i18n import say
from ..model.quantity import Quantity
from ..model.taxonomy import ESTIMATED, TODO, weakest
from .ghg import GHG_PROTOCOL_SCOPE2

#: Power drawn per gigabyte of installed memory, in watts. From the Green
#: Algorithms paper, which derives it from manufacturer figures for DDR4.
MEMORY_POWER_W_PER_GB: Final[float] = 0.3725

#: Seconds in an hour, spelled out so the unit conversions read as physics rather
#: than as magic numbers.
_SECONDS_PER_HOUR: Final[float] = 3600.0

#: Watts in a kilowatt.
_WATTS_PER_KILOWATT: Final[float] = 1000.0

#: The published source for the method, carried on every quantity this module
#: derives so a reader can check the formula rather than take it on trust.
GREEN_ALGORITHMS_SOURCE: Final[str] = "https://doi.org/10.1002/advs.202100707"


def _combine(*inputs: Quantity) -> str | None:
    """Return the strongest status a value derived from these inputs may claim.

    Parameters
    ----------
    *inputs : Quantity
        The quantities a result is computed from.

    Returns
    -------
    str or None
        The weakest input status, or ``None`` when there were no inputs.

    Examples
    --------
    >>> _combine(Quantity(value=1, status="measured"), Quantity(value=2, status="estimated"))
    'estimated'
    """
    return weakest(*(item.status for item in inputs))


def _negative(*inputs: Quantity) -> bool:
    """Return whether any known input carries a negative number.

    A negative runtime, power, tariff, or intensity is not a smaller cost; it
    is a sign error in the model, and arithmetic done on it would produce a
    negative carbon figure that the validator downstream rejects anyway. The
    estimators refuse at the source instead, naming the problem.

    Parameters
    ----------
    *inputs : Quantity
        Quantities already known to carry numbers.

    Returns
    -------
    bool
        ``True`` when at least one value is below zero.

    Examples
    --------
    >>> _negative(Quantity(value=-1.0, status="measured"))
    True
    >>> _negative(Quantity(value=0.0, status="measured"))
    False
    """
    return any(float(item.value) < 0 for item in inputs)


def _unresolved(unit: str, missing: str, *, currency: str | None = None) -> Quantity:
    """Return a ``TODO`` quantity naming the input that was not available.

    Parameters
    ----------
    unit : str
        The unit the result would have had.
    missing : str
        What is missing, phrased so a reader knows what to go and find.
    currency : str or None, optional
        Currency to carry when the result would have been money.

    Returns
    -------
    Quantity
        A ``TODO`` with the unit intact, so the shape of the model does not
        change when a number is unavailable.

    Examples
    --------
    >>> _unresolved("kWh", "no runtime").status
    'TODO'
    """
    return Quantity(unit=unit, currency=currency, status=TODO, notes=missing)


def node_power(
    *,
    cpu_key: str | None,
    physical_cores: int,
    memory_gb: float,
    gpu_key: str | None = None,
    accelerator_count: int = 0,
    usage_factor: float | None = None,
    overlay_catalog: Catalog | None = None,
) -> Quantity:
    """Estimate what a machine draws under load, from its parts.

    The sum is the Green Algorithms one: cores multiplied by per-core power and
    by the core usage factor, plus memory multiplied by per-gigabyte power, plus
    each accelerator's board power scaled the same way. It is an upper-ish bound
    on sustained draw and is always ``estimated``: a datasheet is not a wattmeter.

    Parameters
    ----------
    cpu_key : str or None
        Catalogue key of the CPU. ``None`` yields a ``TODO``, because a machine
        whose processor is unknown has no power figure worth stating.
    physical_cores : int
        Physical cores to count.
    memory_gb : float
        Installed memory in gigabytes.
    gpu_key : str or None, optional
        Catalogue key of the accelerator, when there is one. Leaving it ``None``
        while ``accelerator_count`` is positive yields a ``TODO``: an accelerator
        the catalogue cannot name is an accelerator whose draw cannot be counted,
        and omitting it silently would understate the machine by most of its power.
    accelerator_count : int, optional
        How many of that accelerator are installed.
    usage_factor : float or None, optional
        Fraction of the compute units' rated power actually drawn while the
        code runs, in ``(0, 1]``: the Green Algorithms core usage factor. It
        scales the processor and accelerator terms but not the memory term,
        because memory draws by being populated, not by being busy. ``None``
        keeps the paper's default of 1.0, full rated draw, which is the honest
        assumption when nothing measured the utilisation.
    overlay_catalog : Catalog or None, optional
        A pre-loaded hardware catalogue; loaded from the default location when
        not given.

    Returns
    -------
    Quantity
        Watts, ``estimated``, with the formula in its notes, or a ``TODO``
        naming the catalogue row that is missing.

    Examples
    --------
    >>> power = node_power(cpu_key="epyc-7742", physical_cores=64, memory_gb=512,
    ...                    gpu_key="A100", accelerator_count=1)
    >>> round(power.value, 1)
    814.7
    >>> node_power(cpu_key=None, physical_cores=8, memory_gb=16).status
    'TODO'
    >>> node_power(cpu_key="epyc-7742", physical_cores=64, memory_gb=512,
    ...            gpu_key=None, accelerator_count=8).status
    'TODO'
    >>> full = node_power(cpu_key="epyc-7742", physical_cores=64, memory_gb=0)
    >>> half = node_power(cpu_key="epyc-7742", physical_cores=64, memory_gb=0,
    ...                   usage_factor=0.5)
    >>> round(half.value / full.value, 2)
    0.5
    """
    if usage_factor is not None and not 0.0 < usage_factor <= 1.0:
        # A usage factor outside (0, 1] is a caller error, not missing data: 0
        # would claim the processor draws nothing, and above 1 would claim more
        # than its rated power without a measurement to back it.
        raise ValueError(f"usage_factor must be in (0, 1], got {usage_factor!r}.")
    usage = 1.0 if usage_factor is None else usage_factor

    if not cpu_key:
        return _unresolved("W", say("energy.power.no_cpu"))

    catalog = overlay_catalog if overlay_catalog is not None else Catalog.load("hardware")
    cpu_row = catalog.row("cpus", cpu_key)
    if cpu_row is None or cpu_row.get("w_per_core") is None:
        return _unresolved("W", say("energy.power.unknown_part", part=f"CPU {cpu_key!r}"))

    # The clamped figures go into the note as well as the sum: a note stating
    # "0 cores" above a non-zero wattage would be a formula that does not
    # reproduce its own number, on a page whose whole point is that it does.
    cores = max(physical_cores, 1)
    memory = max(memory_gb, 0.0)
    cpu_power = float(cpu_row["w_per_core"]) * cores * usage
    memory_power = memory * MEMORY_POWER_W_PER_GB
    scaled = "" if usage_factor is None else f" x {usage:g} usage"
    parts = [
        f"{cores} cores x {cpu_row['w_per_core']} W{scaled}",
        f"{memory:g} GB x {MEMORY_POWER_W_PER_GB} W/GB",
    ]

    if accelerator_count > 0 and not gpu_key:
        # An accelerator that is present but unidentified cannot simply be left
        # out of the sum: a board drawing several hundred watts would vanish from
        # a figure that still called itself a nameplate total for this machine.
        return _unresolved("W", say("energy.power.unknown_accelerators", count=accelerator_count))

    gpu_power = 0.0
    if gpu_key and accelerator_count > 0:
        gpu_row = catalog.row("gpus", gpu_key)
        if gpu_row is None or gpu_row.get("tdp_w") is None:
            return _unresolved("W", say("energy.power.unknown_part", part=f"GPU {gpu_key!r}"))
        gpu_power = float(gpu_row["tdp_w"]) * accelerator_count * usage
        parts.append(f"{accelerator_count} x {gpu_row['tdp_w']} W{scaled}")

    return Quantity(
        value=cpu_power + memory_power + gpu_power,
        unit="W",
        status=ESTIMATED,
        source_url=GREEN_ALGORITHMS_SOURCE,
        retrieved_date=cpu_row.get("retrieved_date"),
        notes=say("energy.power.nameplate", parts=" + ".join(parts)),
    )


def it_energy_from_runtime(runtime: Quantity, power: Quantity) -> Quantity:
    """Return the energy the machine itself draws over a runtime.

    Parameters
    ----------
    runtime : Quantity
        Wall-clock seconds for one unit of work.
    power : Quantity
        Average watts drawn while it runs.

    Returns
    -------
    Quantity
        Kilowatt-hours, at the weaker of the two input statuses, or a ``TODO``
        when either input has no number.

    Examples
    --------
    >>> it_energy_from_runtime(Quantity(value=7200.0, status="measured"),
    ...                        Quantity(value=500.0, status="measured")).value
    1.0
    >>> it_energy_from_runtime(Quantity(status="TODO"),
    ...                        Quantity(value=1.0, status="measured")).status
    'TODO'
    """
    if not (runtime.is_known() and power.is_known()):
        return _unresolved("kWh", say("energy.needs.it"))
    if _negative(runtime, power):
        return _unresolved("kWh", say("energy.negative.it"))
    hours = float(runtime.value) / _SECONDS_PER_HOUR
    return Quantity(
        value=hours * float(power.value) / _WATTS_PER_KILOWATT,
        unit="kWh",
        status=_combine(runtime, power) or ESTIMATED,
        source_url=GREEN_ALGORITHMS_SOURCE,
        notes=say("energy.method.it"),
    )


def facility_energy(it_energy: Quantity, pue: Quantity) -> Quantity:
    """Return the energy the whole facility draws to run the machine.

    Parameters
    ----------
    it_energy : Quantity
        Kilowatt-hours drawn by the machine, from :func:`it_energy_from_runtime`.
    pue : Quantity
        The site's power usage effectiveness.

    Returns
    -------
    Quantity
        Kilowatt-hours including cooling, lighting, and conversion loss, or a
        ``TODO`` when either input has no number.

    Examples
    --------
    >>> facility_energy(Quantity(value=1.0, status="measured"),
    ...                 Quantity(value=1.2, status="estimated")).value
    1.2
    """
    if not (it_energy.is_known() and pue.is_known()):
        return _unresolved("kWh", say("energy.needs.facility"))
    if _negative(it_energy, pue):
        return _unresolved("kWh", say("energy.negative.facility"))
    return Quantity(
        value=float(it_energy.value) * float(pue.value),
        unit="kWh",
        status=_combine(it_energy, pue) or ESTIMATED,
        source_url=GREEN_ALGORITHMS_SOURCE,
        notes=say("energy.method.facility"),
    )


def energy_from_runtime(runtime: Quantity, power: Quantity, pue: Quantity) -> Quantity:
    """Return facility energy directly from runtime, power, and overhead.

    A convenience over :func:`it_energy_from_runtime` followed by
    :func:`facility_energy`, for the common case where a caller wants the number
    the meter would show and not the intermediate.

    Parameters
    ----------
    runtime : Quantity
        Wall-clock seconds for one unit of work.
    power : Quantity
        Average watts drawn while it runs.
    pue : Quantity
        The site's power usage effectiveness.

    Returns
    -------
    Quantity
        Kilowatt-hours for the whole facility.

    Examples
    --------
    >>> round(energy_from_runtime(Quantity(value=3600.0, status="measured"),
    ...                           Quantity(value=1000.0, status="estimated"),
    ...                           Quantity(value=1.5, status="estimated")).value, 2)
    1.5
    """
    return facility_energy(it_energy_from_runtime(runtime, power), pue)


def carbon_from_energy(energy: Quantity, intensity: Quantity) -> Quantity:
    """Return the grid emissions for an amount of facility energy.

    Parameters
    ----------
    energy : Quantity
        Facility kilowatt-hours.
    intensity : Quantity
        Grams of CO2 equivalent per kilowatt-hour where the code runs.

    Returns
    -------
    Quantity
        Grams of CO2 equivalent, or a ``TODO``. An unresolved country makes this
        a ``TODO`` rather than a zero, because "we do not know where this runs"
        and "this emits nothing" are different statements.

    Examples
    --------
    >>> carbon_from_energy(Quantity(value=2.0, status="measured"),
    ...                    Quantity(value=56, status="estimated")).value
    112.0
    >>> carbon_from_energy(Quantity(value=2.0, status="measured"),
    ...                    Quantity(status="TODO")).status
    'TODO'
    """
    if not (energy.is_known() and intensity.is_known()):
        return _unresolved("gCO2e", say("energy.needs.carbon"))
    if _negative(energy, intensity):
        return _unresolved("gCO2e", say("energy.negative.carbon"))
    return Quantity(
        value=float(energy.value) * float(intensity.value),
        unit="gCO2e",
        status=_combine(energy, intensity) or ESTIMATED,
        source_url=GREEN_ALGORITHMS_SOURCE,
        notes=say("energy.method.carbon"),
    )


def market_carbon_from_energy(energy: Quantity, factor: Quantity) -> Quantity:
    """Return the market-based emissions for an amount of facility energy.

    The same multiplication as :func:`carbon_from_energy` over a different
    factor, and that difference is the whole of it: a grid average describes the
    electricity a country generated, a market-based factor describes the
    electricity one organisation contracted for. Keeping them in two functions
    keeps them in two sentences — the note under each figure says which method
    produced it, which is exactly what a scope 2 disclosure has to say.

    Parameters
    ----------
    energy : Quantity
        Facility kilowatt-hours.
    factor : Quantity
        Grams of CO2 equivalent per kilowatt-hour under the market-based method:
        a supplier's own factor, the contractual instruments held, or a residual
        mix. Never a grid average, which is the other method by definition.

    Returns
    -------
    Quantity
        Grams of CO2 equivalent, or a ``TODO`` that says a factor is what is
        missing rather than a country.

    Examples
    --------
    >>> market_carbon_from_energy(Quantity(value=2.0, status="measured"),
    ...                           Quantity(value=0.0, status="estimated")).value
    0.0
    >>> market_carbon_from_energy(Quantity(value=2.0, status="measured"),
    ...                           Quantity(status="TODO")).status
    'TODO'
    """
    if not (energy.is_known() and factor.is_known()):
        return _unresolved("gCO2e", say("energy.needs.market"))
    if _negative(energy, factor):
        return _unresolved("gCO2e", say("energy.negative.market"))
    return Quantity(
        value=float(energy.value) * float(factor.value),
        unit="gCO2e",
        status=_combine(energy, factor) or ESTIMATED,
        source_url=GHG_PROTOCOL_SCOPE2,
        notes=say("energy.method.market"),
    )


def water_from_energy(it_energy: Quantity, effectiveness: Quantity) -> Quantity:
    """Return the cooling water for an amount of machine energy.

    Water usage effectiveness is defined per kilowatt-hour of IT load, so this
    takes the machine's own energy rather than the facility figure. Passing
    facility energy here would count the cooling overhead in both terms.

    Parameters
    ----------
    it_energy : Quantity
        Kilowatt-hours drawn by the machine itself.
    effectiveness : Quantity
        Litres of on-site water per kilowatt-hour of IT load.

    Returns
    -------
    Quantity
        Litres, or a ``TODO`` when the provider publishes no figure.

    Examples
    --------
    >>> water_from_energy(Quantity(value=10.0, status="measured"),
    ...                   Quantity(value=0.3, status="estimated")).value
    3.0
    """
    if not (it_energy.is_known() and effectiveness.is_known()):
        return _unresolved("L", say("energy.needs.water"))
    if _negative(it_energy, effectiveness):
        return _unresolved("L", say("energy.negative.water"))
    return Quantity(
        value=float(it_energy.value) * float(effectiveness.value),
        unit="L",
        status=_combine(it_energy, effectiveness) or ESTIMATED,
        notes=say("energy.method.water"),
    )


def generation_water_from_energy(energy: Quantity, factor: Quantity) -> Quantity:
    """Return the water the power plants consumed to generate an amount of energy.

    The second water. :func:`water_from_energy` counts what the data centre
    evaporates to cool its machines; this counts what the power stations
    evaporate to produce the electricity, often the larger of the two. It takes
    facility energy, like carbon, because the grid generated every kilowatt-hour
    the building drew, cooling included.

    Parameters
    ----------
    energy : Quantity
        Facility kilowatt-hours.
    factor : Quantity
        Litres consumed per kilowatt-hour of the grid mix.

    Returns
    -------
    Quantity
        Litres, or a ``TODO`` when the grid has no published factor.

    Examples
    --------
    >>> generation_water_from_energy(Quantity(value=2.0, status="measured"),
    ...                              Quantity(value=3.5, status="estimated")).value
    7.0
    >>> generation_water_from_energy(Quantity(value=2.0, status="measured"),
    ...                              Quantity(status="TODO")).status
    'TODO'
    """
    if not (energy.is_known() and factor.is_known()):
        return _unresolved("L", say("energy.needs.generation_water"))
    if _negative(energy, factor):
        return _unresolved("L", say("energy.negative.generation_water"))
    return Quantity(
        value=float(energy.value) * float(factor.value),
        unit="L",
        status=_combine(energy, factor) or ESTIMATED,
        source_url=factor.source_url,
        notes=say("energy.method.generation_water"),
    )


def loss_carbon_from_energy(energy: Quantity, losses: Quantity, intensity: Quantity) -> Quantity:
    """Return the carbon of the electricity the grid lost delivering an amount of energy.

    The meter counts what arrived; the power plants generated a little more,
    and the share lost in the lines and transformers emitted like the rest. The
    GHG Protocol files it apart from the electricity bought, under scope 3
    category 3, which is why this is a figure of its own rather than a few
    percent added to :func:`carbon_from_energy`.

    Parameters
    ----------
    energy : Quantity
        Facility kilowatt-hours.
    losses : Quantity
        Kilowatt-hours lost per kilowatt-hour delivered.
    intensity : Quantity
        Grams of CO2e per kilowatt-hour of the grid mix.

    Returns
    -------
    Quantity
        Grams of CO2e, or a ``TODO`` when any of the three is missing.

    Examples
    --------
    >>> loss_carbon_from_energy(Quantity(value=10.0, status="measured"),
    ...                         Quantity(value=0.05, status="estimated"),
    ...                         Quantity(value=40.0, status="estimated")).value
    20.0
    >>> loss_carbon_from_energy(Quantity(value=10.0, status="measured"),
    ...                         Quantity(status="TODO"),
    ...                         Quantity(value=40.0, status="estimated")).status
    'TODO'
    """
    if not (energy.is_known() and losses.is_known() and intensity.is_known()):
        return _unresolved("gCO2e", say("energy.needs.grid_losses"))
    if _negative(energy, losses, intensity):
        return _unresolved("gCO2e", say("energy.negative.grid_losses"))
    return Quantity(
        value=float(energy.value) * float(losses.value) * float(intensity.value),
        unit="gCO2e",
        status=_combine(energy, losses, intensity) or ESTIMATED,
        source_url=losses.source_url,
        notes=say("energy.method.grid_losses"),
    )


def money_from_energy(energy: Quantity, price: Quantity) -> Quantity:
    """Return what an amount of facility energy costs.

    Parameters
    ----------
    energy : Quantity
        Facility kilowatt-hours.
    price : Quantity
        Price per kilowatt-hour, carrying its ISO 4217 currency.

    Returns
    -------
    Quantity
        An amount of money in the price's currency, or a ``TODO``.

    Examples
    --------
    >>> cost = money_from_energy(Quantity(value=10.0, status="measured"),
    ...                          Quantity(value=0.24, currency="EUR", status="estimated"))
    >>> round(cost.value, 2), cost.currency
    (2.4, 'EUR')
    """
    if not (energy.is_known() and price.is_known()):
        return _unresolved("currency", say("energy.needs.money"), currency=price.currency)
    if _negative(energy, price):
        return _unresolved("currency", say("energy.negative.money"), currency=price.currency)
    return Quantity(
        value=float(energy.value) * float(price.value),
        unit=price.currency or "currency",
        currency=price.currency,
        status=_combine(energy, price) or ESTIMATED,
        notes=say("energy.method.money"),
    )


def total_money(*amounts: Quantity) -> Quantity:
    """Add several money quantities, refusing to mix currencies.

    A term with no number is not zero, so it cannot simply be left out of the
    sum. It is not a reason to throw the arithmetic away either, so what comes
    back is a ``TODO`` carrying no number, whose notes say what the terms that
    *did* have numbers came to and how many did not. That keeps two rules that
    would otherwise contradict each other: a total missing a term is not the
    total, and a ``TODO`` never carries a number for the validator to object to.

    Parameters
    ----------
    *amounts : Quantity
        Money quantities to add.

    Returns
    -------
    Quantity
        The sum in the shared currency, or a ``TODO`` when the amounts are in
        different currencies, when none of them carries a number, or when any one
        of them does not.

    Examples
    --------
    >>> total = total_money(Quantity(value=1.0, currency="USD", status="measured"),
    ...                     Quantity(value=2.0, currency="USD", status="estimated"))
    >>> total.value, total.status
    (3.0, 'estimated')
    >>> total_money(Quantity(value=1.0, currency="USD", status="measured"),
    ...             Quantity(value=1.0, currency="EUR", status="measured")).status
    'TODO'
    >>> partial = total_money(Quantity(value=5.0, currency="USD", status="measured"),
    ...                       Quantity(currency="USD", status="TODO"))
    >>> partial.value is None, partial.status
    (True, 'TODO')
    >>> "5 USD so far" in partial.notes
    True
    """
    known = [amount for amount in amounts if amount.is_known()]
    if not known:
        return _unresolved("currency", say("energy.total.none"))
    # None counts as its own currency here: an amount that does not say which
    # money it is cannot be added to one that does, and dropping it from the
    # check would sum it into the other's currency silently.
    currencies = {amount.currency for amount in known}
    if len(currencies) > 1:
        listed = ", ".join(sorted(code or "no currency" for code in currencies))
        return _unresolved("currency", say("energy.total.currencies", currencies=listed))
    currency = next(iter(currencies), None)
    running = sum(float(amount.value) for amount in known)

    missing = len(amounts) - len(known)
    if missing:
        return _unresolved(
            "currency",
            say(
                "energy.total.partial",
                open_count=missing,
                total_count=len(amounts),
                amount=localised(f"{running:g} {currency or 'in the shared currency'}"),
            ),
            currency=currency,
        )

    return Quantity(
        value=running,
        unit=currency or "currency",
        currency=currency,
        status=weakest(*(amount.status for amount in amounts)) or ESTIMATED,
        notes=say("energy.method.total"),
    )
