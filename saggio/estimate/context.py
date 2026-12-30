"""
Where the code runs: country, provider, machine shape, and what they imply.

Module summary
--------------
A kilowatt-hour is not a cost until you say where it was drawn. The same run
emits four times more carbon in Poland than in France and costs three times more
in Germany than in Egypt, so the deployment context is not decoration around a
cost model, it is half of it.

The part of this that used to go wrong is the country. Guessing it from a
developer's locale, or from a timezone, and then writing the guess into a file as
though it were a fact, is exactly the dishonesty this package exists to prevent.
So the country is resolved through an explicit ladder, and each rung produces a
different honesty status:

1. the caller passed one, which is a human assertion, so ``measured``;
2. the environment names one, same thing, so ``measured``;
3. the machine's timezone sits in exactly one country in the catalog, which is
   an inference, so ``estimated``, with a note saying it was inferred;
4. nothing resolved, so ``TODO``, and the report asks for it by name.

Everything else the context provides comes from the catalogs, so every number
it hands back carries the URL it was read from and the date it was read.

Usage example
-------------
>>> from saggio.estimate.context import DeploymentContext
>>> context = DeploymentContext.build(country="FR", provider="on-prem")
>>> intensity = context.grid_intensity()
>>> intensity.unit, intensity.status, bool(intensity.source_url)
('gCO2e/kWh', 'estimated', True)

What the figure *is* belongs to the catalog and moves when the catalog is
refreshed. What this module promises is that it arrives with its unit, its
status and the page it was read from, which is what the example shows.

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import logging
import os
import zoneinfo
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import os_helper as osh

from ..catalog.registry import Catalog
from ..catalog.registry import country_name as named_country
from ..i18n import say
from ..model.quantity import Quantity
from ..model.taxonomy import ESTIMATED, MEASURED, TODO

logger = logging.getLogger(__name__)

#: Environment variable a user or a container sets to state the country outright.
COUNTRY_ENVIRONMENT_VARIABLE: Final[str] = "SAGGIO_COUNTRY"

#: Where a Unix machine's timezone name can be read without a third-party
#: dependency: the symlink the system points at a zoneinfo file.
_LOCALTIME_LINK: Final[Path] = Path("/etc/localtime")

#: The path component that precedes the IANA zone name inside that symlink.
_ZONEINFO_MARKER: Final[str] = "zoneinfo/"


def _names_a_zone(candidate: str) -> bool:
    """Return whether the system's timezone database knows this name.

    The three sources below used to be filtered by asking whether the name
    contained a slash, which is a guess at what a zone name looks like rather
    than a question about what one is. It is wrong in both directions. `UTC`,
    `GMT`, `Japan`, `Singapore`, `Israel` and `EST5EDT` are all real entries in
    the database and have no slash, so a machine set to any of them had its `TZ`
    silently discarded and its own zone used instead -- a stated input replaced
    by a different one, with no warning and a perfectly plausible answer. In the
    other direction a POSIX `TZ` *rule* string can contain a slash and names no
    zone at all.

    Asking the database settles both. There is no network here and no
    dependency: the same files `/etc/localtime` points into are what
    :mod:`zoneinfo` reads.

    Parameters
    ----------
    candidate : str
        A name that might be an IANA zone.

    Returns
    -------
    bool
        True when the database has it.

    Examples
    --------
    >>> _names_a_zone("Europe/Paris")
    True
    >>> _names_a_zone("UTC")
    True
    >>> _names_a_zone("EST5EDT,M3.2.0,M11.1.0")
    False
    >>> _names_a_zone("")
    False
    """
    if not candidate:
        return False
    try:
        zoneinfo.ZoneInfo(candidate)
    except (zoneinfo.ZoneInfoNotFoundError, ValueError, OSError):
        # ValueError covers the names that cannot be a path at all -- an
        # absolute one, or one climbing out with "..". OSError covers a database
        # that is not installed, which leaves the zone unknowable rather than
        # wrong, and the country falls to the next rung of the ladder.
        return False
    return True


#: Provider assumed when a model names none: the machine in front of you.
DEFAULT_PROVIDER: Final[str] = "on-prem"

#: The currency the bundled tariffs are quoted in. A model may hold any currency;
#: this is only the one the catalog's own prices carry.
CATALOG_CURRENCY: Final[str] = "USD"


def local_timezone_name() -> str | None:
    """Return the machine's IANA timezone name, or ``None`` when unknowable.

    Three sources are tried, cheapest first: the ``TZ`` environment variable, the
    ``/etc/localtime`` symlink on Unix, and the standard library's own idea of
    the local zone. Windows names its zones differently and is not mapped here,
    so it simply returns ``None`` and the country falls to the next rung of the
    ladder rather than being guessed.

    Each of the three is checked against the timezone database by
    :func:`_names_a_zone`, and all three are checked the same way. They used to
    be checked three different ways, which is how ``TZ=Japan`` came to be
    ignored in favor of the laptop it was set on.

    **A ``TZ`` that is set ends the search**, whether or not the database can
    resolve it. Fixing the detection left the fall-through: on a system whose
    database omits the backward-compatibility links -- a minimal Linux image,
    where ``Japan``, ``Singapore``, ``Israel`` and ``US/Eastern`` are all
    absent -- ``TZ=Japan`` failed the check and the next source answered with
    the machine's own zone. The stated input was replaced by a different one,
    with no warning and a perfectly plausible answer, which is the whole defect
    the paragraph above describes fixing. A stated zone the database cannot
    resolve now yields ``None``: unknowable, and the country falls to the next
    rung of the ladder rather than to whichever country this machine sits in.

    Returns
    -------
    str or None
        An IANA zone name such as ``Europe/Paris`` or ``UTC``, or ``None`` when
        no source offered one the database recognizes.

    Examples
    --------
    >>> name = local_timezone_name()
    >>> name is None or _names_a_zone(name)
    True
    """
    # POSIX allows a leading colon (":Europe/Paris") meaning "read this zone
    # file"; the colon is not part of the IANA name and would make the country
    # lookup fail on a perfectly resolvable timezone.
    from_env = os.environ.get("TZ", "").strip().lstrip(":")
    if from_env:
        # Set, so it is the answer or there is none -- never this machine's.
        return from_env if _names_a_zone(from_env) else None

    if osh.unix():
        try:
            if _LOCALTIME_LINK.is_symlink():
                target = str(_LOCALTIME_LINK.readlink())
                if _ZONEINFO_MARKER in target:
                    from_link = target.split(_ZONEINFO_MARKER, 1)[1]
                    if _names_a_zone(from_link):
                        return from_link
        except OSError:
            # An unreadable symlink is not worth an exception: fall through and
            # let the country stay unresolved, which the ladder handles.
            pass

    try:
        from datetime import datetime

        key = getattr(datetime.now().astimezone().tzinfo, "key", None)
        if isinstance(key, str) and _names_a_zone(key):
            return key
    except (OSError, ValueError):
        pass
    return None


def country_from_timezone(timezone: str, *, overlay: Path | None = None) -> str | None:
    """Return the one country a timezone sits in, or ``None`` when ambiguous.

    A timezone listed under two countries resolves to neither. Half a guess is
    worse than none: it would put a number in a file that nobody chose.

    Parameters
    ----------
    timezone : str
        An IANA zone name such as ``Europe/Paris``.
    overlay : pathlib.Path or None, optional
        Catalog overlay directory.

    Returns
    -------
    str or None
        An ISO 3166-1 alpha-2 code, or ``None``.

    Examples
    --------
    >>> country_from_timezone("Europe/Paris")
    'FR'
    >>> country_from_timezone("Antarctica/Troll") is None
    True
    """
    matches = [
        key
        for key, row in Catalog.load("grid", overlay=overlay).rows("countries").items()
        if timezone in (row.get("timezones") or [])
    ]
    return matches[0] if len(matches) == 1 else None


@dataclass(slots=True)
class DeploymentContext:
    """The resolved answer to "where does this run, and what does that cost".

    Parameters
    ----------
    country : str or None
        ISO 3166-1 alpha-2 code, or ``None`` when it could not be resolved.
    country_status : str
        The honesty status of :attr:`country`, per the resolution ladder.
    country_note : str or None
        How the country was arrived at, written into every quantity derived from
        it so a reader can see the inference rather than having to guess at it.
    provider : str
        Catalog key of the provider, such as ``on-prem`` or ``gcp``.
    instance : str or None
        Catalog key of the machine shape, when one is named.
    overlay : pathlib.Path or None
        Catalog overlay directory.

    Examples
    --------
    >>> intensity = DeploymentContext.build(country="SE").grid_intensity()
    >>> intensity.status, bool(intensity.retrieved_date)
    ('estimated', True)
    """

    country: str | None = None
    country_status: str = TODO
    country_note: str | None = None
    provider: str = DEFAULT_PROVIDER
    instance: str | None = None
    overlay: Path | None = None

    @classmethod
    def build(
        cls,
        *,
        country: str | None = None,
        provider: str | None = None,
        instance: str | None = None,
        overlay: Path | None = None,
        allow_timezone_inference: bool = True,
    ) -> DeploymentContext:
        """Resolve the deployment context, country ladder and all.

        Parameters
        ----------
        country : str or None, optional
            An ISO 3166-1 alpha-2 code the caller is asserting.
        provider : str or None, optional
            A provider key; defaults to :data:`DEFAULT_PROVIDER`.
        instance : str or None, optional
            A machine-shape key from the instances catalog.
        overlay : pathlib.Path or None, optional
            Catalog overlay directory.
        allow_timezone_inference : bool, optional
            Whether to try the timezone rung of the ladder. Turn it off in tests,
            and whenever an inferred country would be worse than none at all.

        Returns
        -------
        DeploymentContext
            The resolved context.

        Examples
        --------
        >>> DeploymentContext.build(country="fr").country
        'FR'
        >>> DeploymentContext.build(allow_timezone_inference=False).country_status
        'TODO'
        """
        resolved, status, note = cls._resolve_country(
            country, overlay=overlay, allow_timezone_inference=allow_timezone_inference
        )
        return cls(
            country=resolved,
            country_status=status,
            country_note=note,
            provider=(provider or DEFAULT_PROVIDER),
            instance=instance,
            overlay=overlay,
        )

    @staticmethod
    def _resolve_country(
        explicit: str | None,
        *,
        overlay: Path | None,
        allow_timezone_inference: bool,
    ) -> tuple[str | None, str, str | None]:
        """Walk the country ladder and return what it found and how.

        Parameters
        ----------
        explicit : str or None
            A country the caller asserted.
        overlay : pathlib.Path or None
            Catalog overlay directory.
        allow_timezone_inference : bool
            Whether the timezone rung may be used.

        Returns
        -------
        tuple
            The country code or ``None``, its honesty status, and a note saying
            how it was arrived at.

        Examples
        --------
        >>> DeploymentContext._resolve_country("DE", overlay=None,
        ...                                    allow_timezone_inference=False)[:2]
        ('DE', 'measured')
        """
        known = Catalog.load("grid", overlay=overlay).rows("countries")

        if explicit:
            code = explicit.strip().upper()
            if code in known:
                return code, MEASURED, say("context.country.stated")
            logger.warning(say("context.country.not_catalogued", code=repr(code)))
            return code, MEASURED, say("context.country.stated_uncatalogued")

        from_env = os.environ.get(COUNTRY_ENVIRONMENT_VARIABLE, "").strip().upper()
        if from_env and from_env in known:
            return (
                from_env,
                MEASURED,
                say("context.country.from_environment", variable=COUNTRY_ENVIRONMENT_VARIABLE),
            )

        if allow_timezone_inference:
            timezone = local_timezone_name()
            if timezone:
                inferred = country_from_timezone(timezone, overlay=overlay)
                if inferred:
                    return (
                        inferred,
                        ESTIMATED,
                        say("context.country.inferred", timezone=timezone),
                    )
        return None, TODO, say("context.country.unresolved")

    def _country_row(self) -> dict[str, Any] | None:
        """Return the grid catalog row for the resolved country.

        Returns
        -------
        dict or None
            The row, or ``None`` when no country resolved or it is unknown.

        Examples
        --------
        >>> DeploymentContext.build(country="NO")._country_row()["name"]
        'Norway'
        """
        if not self.country:
            return None
        return Catalog.load("grid", overlay=self.overlay).row("countries", self.country)

    def _provider_row(self) -> dict[str, Any] | None:
        """Return the providers catalog row for the resolved provider.

        Returns
        -------
        dict or None
            The row, or ``None`` when the provider is not in the catalog.

        Examples
        --------
        >>> DeploymentContext.build(provider="gcp")._provider_row()["name"]
        'Google Cloud'
        """
        return Catalog.load("providers", overlay=self.overlay).row("providers", self.provider)

    def country_name(self) -> str | None:
        """Return the resolved country's human name, in the language in force.

        Returns
        -------
        str or None
            The name, or ``None`` when no country resolved.

        Examples
        --------
        >>> DeploymentContext.build(country="JP").country_name()
        'Japan'
        >>> from saggio.i18n import language
        >>> with language("fr"):
        ...     DeploymentContext.build(country="JP").country_name()
        'Japon'
        """
        row = self._country_row()
        return named_country(self.country, row) if row and self.country else None

    def grid_intensity(self) -> Quantity:
        """Return the grid carbon intensity where the code runs.

        Returns
        -------
        Quantity
            Grams of CO2 equivalent per kilowatt-hour, sourced from the grid
            catalog, or a ``TODO`` naming what is missing. The result is never
            stronger than the country it depends on: an inferred country yields
            an estimated intensity at best.

        Examples
        --------
        >>> DeploymentContext.build(country="PL").grid_intensity().unit
        'gCO2e/kWh'
        >>> DeploymentContext.build(allow_timezone_inference=False).grid_intensity().status
        'TODO'
        """
        row = self._country_row()
        if row is None or row.get("carbon_gco2e_per_kwh") is None:
            return Quantity(
                unit="gCO2e/kWh",
                status=TODO,
                notes=(
                    self.country_note
                    if self.country is None
                    else say("context.grid.missing", country=self.country)
                ),
            )
        # A refreshed row carries its own carbon provenance, because the carbon
        # figure and the tariff beside it do not come from the same place and do
        # not move together. Falling back to the row's means reporting a figure
        # read from one source under the URL of another, which is precisely the
        # mistake this package exists to object to.
        data_year = row.get("carbon_data_year")
        note = f"Annual average for {row.get('name')}."
        if data_year is not None:
            note = f"Annual average for {row.get('name')}, data year {data_year}."
        return Quantity(
            value=row["carbon_gco2e_per_kwh"],
            unit="gCO2e/kWh",
            status=ESTIMATED,
            source_url=row.get("carbon_source_url") or row.get("source_url"),
            retrieved_date=row.get("carbon_retrieved_date") or row.get("retrieved_date"),
            notes=self._country_derived_note(note),
        )

    def generation_water(self) -> Quantity:
        """Return the water the grid's power plants consume per kilowatt-hour.

        This is the second water, spent at the power stations rather than in
        the data center, so it multiplies the facility's energy -- everything
        the building draws was generated somewhere -- where the on-site water
        usage effectiveness multiplies the machine's.

        Returns
        -------
        Quantity
            Liters consumed per kilowatt-hour of the national mix, from the
            grid catalog, or a ``TODO`` when the country is unknown or the
            source does not cover it. Never stronger than the country.

        Examples
        --------
        >>> DeploymentContext.build(country="FR").generation_water().unit
        'L/kWh'
        >>> DeploymentContext.build(country="SG").generation_water().status
        'TODO'
        """
        row = self._country_row()
        if row is None or row.get("water_l_per_kwh") is None:
            return Quantity(
                unit="L/kWh",
                status=TODO,
                notes=(
                    self.country_note
                    if self.country is None
                    else say("context.generation_water.missing", country=self.country)
                ),
            )
        return Quantity(
            value=row["water_l_per_kwh"],
            unit="L/kWh",
            status=ESTIMATED,
            source_url=row.get("water_source_url"),
            retrieved_date=row.get("water_retrieved_date"),
            notes=self._country_derived_note(
                say(
                    "context.generation_water.published",
                    country=row.get("name"),
                    printed=row.get("water_source_row"),
                )
            ),
        )

    def grid_losses(self) -> Quantity:
        """Return the energy the grid loses per kilowatt-hour it delivers.

        The catalog carries the published rate, losses as a share of output.
        The ratio returned divides it by what reached the meter, so that
        multiplying the facility's energy by it gives the energy lost on the way:
        6.42 % of output is 0.0686 kWh lost per kilowatt-hour delivered.

        Returns
        -------
        Quantity
            A dimensionless ratio, or a ``TODO`` when the country is unknown or
            the source does not cover it. Never stronger than the country.

        Examples
        --------
        >>> round(DeploymentContext.build(country="FR").grid_losses().value, 4)
        0.0686
        >>> DeploymentContext.build(allow_timezone_inference=False).grid_losses().status
        'TODO'
        """
        row = self._country_row()
        rate = None if row is None else row.get("losses_percent_of_output")
        if row is None or rate is None or not 0 <= float(rate) < 100:
            return Quantity(
                unit="ratio",
                status=TODO,
                notes=(
                    self.country_note
                    if self.country is None
                    else say("context.grid_losses.missing", country=self.country)
                ),
            )
        share = float(rate) / 100
        return Quantity(
            value=share / (1 - share),
            unit="ratio",
            status=ESTIMATED,
            source_url=row.get("losses_source_url"),
            retrieved_date=row.get("losses_retrieved_date"),
            notes=self._country_derived_note(
                say(
                    "context.grid_losses.published",
                    country=row.get("name"),
                    rate=rate,
                    year=row.get("losses_data_year"),
                )
            ),
        )

    def electricity_price(self) -> Quantity:
        """Return the price of a kilowatt-hour where the code runs.

        A cloud provider that sells machine-hours rather than electricity has no
        per-kilowatt-hour price of its own, so the country tariff is used and the
        note says so. That is an approximation, and saying which approximation is
        the point.

        Returns
        -------
        Quantity
            Price per kilowatt-hour with its currency, or a ``TODO``.

        Examples
        --------
        >>> DeploymentContext.build(country="DE").electricity_price().currency
        'USD'
        """
        provider_row = self._provider_row()
        if provider_row and provider_row.get("price_usd_per_kwh") is not None:
            return Quantity(
                value=provider_row["price_usd_per_kwh"],
                unit=f"{CATALOG_CURRENCY}/kWh",
                currency=CATALOG_CURRENCY,
                status=ESTIMATED,
                source_url=provider_row.get("source_url"),
                retrieved_date=provider_row.get("retrieved_date"),
                notes=f"Published by {provider_row.get('name')}.",
            )
        row = self._country_row()
        if self.country is None or row is None or row.get("price_usd_per_kwh") is None:
            return Quantity(
                unit=f"{CATALOG_CURRENCY}/kWh",
                currency=CATALOG_CURRENCY,
                status=TODO,
                notes=(
                    self.country_note
                    if self.country is None
                    else say("context.tariff.missing", country=self.country)
                ),
            )
        note = say("context.tariff.indicative", country=named_country(self.country, row))
        if provider_row and self.provider != DEFAULT_PROVIDER:
            note += " " + say("context.tariff.machine_hours", provider=provider_row.get("name"))
        elif not provider_row and self.provider and self.provider != DEFAULT_PROVIDER:
            # The caller named a provider the catalog does not know. The
            # tariff is still the country's, but saying so without naming the
            # unrecognized provider would make the fallback look deliberate.
            note += " " + say("context.tariff.unknown_provider", provider=repr(self.provider))
        # The period the tariff describes, which is not the day it was read. A
        # figure read today out of a Q3 release is a Q3 figure, and a reader
        # comparing two countries deserves to know they are the same vintage.
        collected = row.get("price_collected")
        if collected:
            note += f" Collected {collected}."
        return Quantity(
            value=row["price_usd_per_kwh"],
            unit=f"{CATALOG_CURRENCY}/kWh",
            currency=CATALOG_CURRENCY,
            status=ESTIMATED,
            source_url=row.get("price_source_url") or row.get("source_url"),
            retrieved_date=row.get("price_retrieved_date") or row.get("retrieved_date"),
            notes=self._country_derived_note(note),
        )

    def pue(self) -> Quantity:
        """Return the datacenter overhead multiplier for the provider.

        Returns
        -------
        Quantity
            Power usage effectiveness, dimensionless, or a ``TODO`` when the
            provider is not cataloged.

        Examples
        --------
        >>> DeploymentContext.build(provider="gcp").pue().value
        1.09
        """
        row = self._provider_row()
        if row is None or row.get("pue") is None:
            return Quantity(
                unit="ratio",
                status=TODO,
                notes=say("context.provider.missing", provider=repr(self.provider)),
            )
        return Quantity(
            value=row["pue"],
            unit="ratio",
            status=ESTIMATED,
            source_url=row.get("source_url"),
            retrieved_date=row.get("retrieved_date"),
            notes=say("context.pue.published", provider=row.get("name")),
        )

    def _european_union_room(self) -> bool:
        """Whether a Member State's own self-run room is what is being described.

        Returns
        -------
        bool
            True only for the default self-run provider in a country the grid
            catalog flags as a Member State. Both halves matter: the Union's
            reported average describes rooms the directive covers, so it says
            nothing about a vendor's datacenter, and nothing about a room in a
            European country outside the Union.

        Examples
        --------
        >>> DeploymentContext.build(country="FR")._european_union_room()
        True
        >>> DeploymentContext.build(country="GB")._european_union_room()
        False
        >>> DeploymentContext.build(country="FR", provider="gcp")._european_union_room()
        False
        """
        if self.provider != DEFAULT_PROVIDER:
            return False
        row = self._country_row()
        return bool(row and row.get("in_european_union"))

    def water_effectiveness(self) -> Quantity:
        """Return liters of cooling water per kilowatt-hour of IT load.

        Returns
        -------
        Quantity
            Water usage effectiveness, or a ``TODO`` when the provider publishes
            none. Most do not, and a water figure invented in its absence would
            be the worst kind of number in a sustainability report.

        Notes
        -----
        The ``TODO`` names a way out when one exists rather than only stating
        the absence. A self-run room in a Member State is covered by the
        reporting duty behind the ``on-prem-eu`` row, so for that room the
        sentence *"On-premises publishes no water usage effectiveness"* stopped
        being true when the Commission published its first assessment. The row
        is named and not taken: it is a Union-wide average over the rooms that
        reported, the caller's room may be nothing like it, and swapping it in
        unasked would be the package choosing an assumption on the caller's
        behalf -- which is the one thing it refuses to do everywhere else.

        Examples
        --------
        >>> DeploymentContext.build(provider="gcp").water_effectiveness().value
        0.99
        >>> DeploymentContext.build(provider="lambda").water_effectiveness().status
        'TODO'

        A room in a Member State is still a ``TODO``, and is told where to look:

        >>> water = DeploymentContext.build(country="FR").water_effectiveness()
        >>> water.status
        'TODO'
        >>> "on-prem-eu" in water.notes
        True
        >>> "on-prem-eu" in DeploymentContext.build(country="GB").water_effectiveness().notes
        False
        """
        row = self._provider_row()
        if row is None or row.get("wue_l_per_kwh") is None:
            name = row.get("name") if row else self.provider
            note = say("context.wue.missing", provider=name)
            if self._european_union_room():
                note += " " + say("context.wue.eu_available")
            return Quantity(
                unit="L/kWh",
                status=TODO,
                notes=note,
            )
        return Quantity(
            value=row["wue_l_per_kwh"],
            unit="L/kWh",
            status=ESTIMATED,
            source_url=row.get("source_url"),
            retrieved_date=row.get("retrieved_date"),
            notes=say("context.wue.published", provider=row.get("name")),
        )

    def instance_power(self) -> Quantity:
        """Return the sustained power draw of the named machine shape.

        Returns
        -------
        Quantity
            Watts for the whole node, or a ``TODO`` when no instance is named or
            it is not cataloged.

        Examples
        --------
        >>> DeploymentContext.build(instance="node-1x-a100").instance_power().value
        550
        >>> DeploymentContext.build().instance_power().status
        'TODO'
        """
        if not self.instance:
            return Quantity(
                unit="W",
                status=TODO,
                notes=say("context.instance.unnamed"),
            )
        row = Catalog.load("instances", overlay=self.overlay).row("instances", self.instance)
        if row is None or row.get("sustained_power_w") is None:
            return Quantity(
                unit="W",
                status=TODO,
                notes=say("context.instance.missing", instance=repr(self.instance)),
            )
        return Quantity(
            value=row["sustained_power_w"],
            unit="W",
            status=ESTIMATED,
            source_url=row.get("source_url"),
            retrieved_date=row.get("retrieved_date"),
            notes=say("context.instance.nameplate", instance=row.get("name")),
        )

    def _country_derived_note(self, note: str) -> str:
        """Append the country's provenance to a note when it was inferred.

        Parameters
        ----------
        note : str
            The note so far.

        Returns
        -------
        str
            The note, with the country's own provenance appended when the country
            was not asserted by a human.

        Examples
        --------
        >>> context = DeploymentContext(country="FR", country_status="estimated",
        ...                             country_note="Inferred from the timezone.")
        >>> context._country_derived_note("Tariff.")
        'Tariff. Inferred from the timezone.'
        """
        if self.country_status == MEASURED or not self.country_note:
            return note
        return f"{note} {self.country_note}"

    def to_mapping(self) -> dict[str, Any]:
        """Serialize the context for the model's deployment block.

        Returns
        -------
        dict
            Plain strings only. The numbers the context implies go into the
            assumptions block as quantities, not here.

        Examples
        --------
        >>> sorted(DeploymentContext.build(country="FR", provider="aws").to_mapping())
        ['country', 'country_provenance', 'provider']
        """
        mapping: dict[str, Any] = {"provider": self.provider}
        if self.country:
            mapping["country"] = self.country
        if self.country_note:
            mapping["country_provenance"] = self.country_note
        if self.instance:
            mapping["instance_type"] = self.instance
        return mapping
