"""
The quantity: a number that remembers where it came from.

Module summary
--------------
A bare float has forgotten whether it was measured or guessed, which currency it
is in, and who to ask if it looks wrong. :class:`Quantity` is the bundle that
remembers: the value, its unit, its currency when it is money, its honesty
status, its provenance, and the names of the quantities it was derived from.

That last field is what makes the weakest-link rule general. In earlier designs
the rule was hard-coded for three fields (energy from runtime and power, money
from energy and price, carbon from energy and grid intensity), so a project that
tracked a fourth dimension got no enforcement at all. Here the derivation is data:
a quantity names its inputs, and the validator walks whatever it finds.

A quantity maps one-to-one onto its YAML mapping, so parsing and serialising are
lossless and a hand-edited model round-trips unchanged.

Usage example
-------------
>>> from saggio.model.quantity import Quantity
>>> price = Quantity.from_mapping(
...     {"value": 0.28, "unit": "USD/kWh", "currency": "USD", "status": "estimated"}
... )
>>> price.value, price.status
(0.28, 'estimated')
>>> price.is_known()
True

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Final, TypeGuard

from .taxonomy import PLACEHOLDER, TODO, is_valid_status

#: The keys a quantity mapping may carry. Anything else in a mapping that also
#: has a ``value`` key is a typo or an invention, and the validator says so.
QUANTITY_KEYS: Final[frozenset[str]] = frozenset(
    {
        "value",
        "unit",
        "currency",
        "status",
        "source_kind",
        "source_url",
        "retrieved_date",
        "derived_from",
        "notes",
        "low",
        "high",
        "quality",
    }
)

#: How a sourced number was come by. The honesty status says how well founded a
#: number is; this says who founded it, which the status cannot express because
#: a figure read from a vendor's own price API and a figure copied out of a
#: community JSON are both, correctly, ``estimated``.
STATED: Final[str] = "stated"
FIRST_PARTY: Final[str] = "first-party"
AGGREGATOR: Final[str] = "aggregator"

#: The source kinds a quantity may declare, strongest first. Anything else is a
#: typo, and the validator says so rather than letting an invented kind through.
SOURCE_KINDS: Final[tuple[str, ...]] = (STATED, FIRST_PARTY, AGGREGATOR)

#: Comparable strength of each kind, so a drift gate can see a provenance that
#: weakened. Only the ordering is meaningful; the gaps are not.
_SOURCE_STRENGTH: Final[dict[str, int]] = {STATED: 3, FIRST_PARTY: 2, AGGREGATOR: 1}

#: Strength of an unrecognised kind: below every real one, so a typo can never
#: make a provenance look stronger than it is.
_UNKNOWN_SOURCE_STRENGTH: Final[int] = -1


def source_strength(kind: object) -> int:
    """Return the comparable strength of a source kind.

    Parameters
    ----------
    kind : object
        A source kind, or ``None`` when the quantity declares none.

    Returns
    -------
    int
        Higher means closer to whoever actually sets the number. ``0`` when no
        kind is declared, which is neither a promotion nor a demotion; anything
        unrecognised scores below that.

    Examples
    --------
    >>> source_strength("first-party") > source_strength("aggregator")
    True
    >>> source_strength(None)
    0
    >>> source_strength("vibes") < source_strength("aggregator")
    True
    """
    if kind is None:
        return 0
    if not isinstance(kind, str):
        return _UNKNOWN_SOURCE_STRENGTH
    return _SOURCE_STRENGTH.get(kind, _UNKNOWN_SOURCE_STRENGTH)


def is_valid_source_kind(kind: object) -> bool:
    """Return whether a value is one of the declared source kinds.

    Parameters
    ----------
    kind : object
        Any value, typically a string parsed from a cost model.

    Returns
    -------
    bool
        ``True`` when it is exactly one of :data:`SOURCE_KINDS`.

    Examples
    --------
    >>> is_valid_source_kind("aggregator")
    True
    >>> is_valid_source_kind("scraped")
    False
    """
    return isinstance(kind, str) and kind in SOURCE_KINDS


#: Statuses for which a missing (``None``) value is expected rather than a fault.
_VALUELESS_STATUSES: Final[frozenset[str]] = frozenset({PLACEHOLDER, TODO})


@dataclass(frozen=True, slots=True)
class Quantity:
    """One number with its unit, honesty status, provenance, and derivation.

    Parameters
    ----------
    value : float or int or None
        The number itself. ``None`` is the correct value for a ``placeholder`` or
        a ``TODO``: the field exists, the number does not yet.
    unit : str or None
        The unit the value is expressed in, for example ``kWh`` or ``USD/kWh``.
    currency : str or None
        ISO 4217 code when the quantity is money or a price. Kept separate from
        ``unit`` so a report can convert or group by currency without parsing
        strings, and so field names need no ``_usd`` suffix.
    status : str
        One of the four honesty labels. Not validated on construction;
        :meth:`has_valid_status` reports it, so the caller decides whether a bad
        label is a warning or an error.
    source_kind : str or None
        Who the number ultimately came from: ``stated`` when a human wrote it,
        ``first-party`` when it was read from the vendor's own machine-readable
        source, ``aggregator`` when it was read from somebody else's transcription
        of that. ``None`` when the question does not arise. The status cannot
        express this, because a vendor's published price and a community JSON's
        copy of it are both, correctly, ``estimated``.
    source_url : str or None
        A live reference establishing the value. Expected on every sourced
        ``estimated`` assumption.
    retrieved_date : str or None
        The ``YYYY-MM-DD`` date the source was read, so staleness is checkable.
    derived_from : tuple of str
        Dotted paths of the quantities this one was computed from, for example
        ``("scenario.runtime", "assumptions.power_draw")``. Empty for an input.
    notes : str or None
        A short human note, typically the formula or the reasoning.

    Examples
    --------
    >>> energy = Quantity(
    ...     value=1.28e-05,
    ...     unit="kWh",
    ...     status="estimated",
    ...     derived_from=("scenario.runtime", "assumptions.power_draw"),
    ... )
    >>> energy.is_derived()
    True
    >>> energy.to_mapping()["derived_from"]
    ['scenario.runtime', 'assumptions.power_draw']
    """

    value: float | int | None = None
    unit: str | None = None
    currency: str | None = None
    status: str = TODO
    source_kind: str | None = None
    source_url: str | None = None
    retrieved_date: str | None = None
    derived_from: tuple[str, ...] = field(default_factory=tuple)
    notes: str | None = None
    low: float | int | None = None
    high: float | int | None = None
    quality: dict[str, Any] | None = None

    @classmethod
    def from_mapping(cls, mapping: dict[str, Any]) -> Quantity:
        """Build a quantity from its YAML mapping.

        Parsing is deliberately forgiving: a partial or malformed mapping still
        produces a :class:`Quantity` so the validator, not the parser, gets to
        report the fault with a path and a readable message.

        Parameters
        ----------
        mapping : dict
            A mapping carrying at least ``value``; every other key is optional.

        Returns
        -------
        Quantity
            The parsed quantity, with missing optional keys set to ``None``.

        Examples
        --------
        >>> Quantity.from_mapping({"value": 2, "status": "measured"}).unit is None
        True
        >>> Quantity.from_mapping({"value": 1, "derived_from": "a"}).derived_from
        ('a',)
        """
        raw_derived = mapping.get("derived_from") or ()
        # A single dotted path is a common hand-edit; accept it as a one-element
        # tuple rather than iterating its characters.
        derived: tuple[str, ...]
        if isinstance(raw_derived, str):
            derived = (raw_derived,)
        else:
            derived = tuple(str(item) for item in raw_derived)
        # An explicit `status: null` means the author wrote no status, exactly
        # like a missing key; stringifying it would mint the label "None" and
        # produce the baffling error "has status 'None'".
        raw_status = mapping.get("status")
        return cls(
            value=mapping.get("value"),
            unit=mapping.get("unit"),
            currency=mapping.get("currency"),
            status=TODO if raw_status is None else str(raw_status),
            source_kind=mapping.get("source_kind"),
            source_url=mapping.get("source_url"),
            retrieved_date=mapping.get("retrieved_date"),
            derived_from=derived,
            notes=mapping.get("notes"),
            low=mapping.get("low"),
            high=mapping.get("high"),
            quality=mapping.get("quality") if isinstance(mapping.get("quality"), dict) else None,
        )

    def to_mapping(self) -> dict[str, Any]:
        """Serialise back to a YAML mapping, dropping the fields that are unset.

        Returns
        -------
        dict
            A mapping carrying ``value`` and ``status`` always, and every other
            field only when it is set, so a minimal quantity does not sprout
            empty keys on a round trip.

        Examples
        --------
        >>> sorted(Quantity(value=1.0, status="measured").to_mapping())
        ['status', 'value']
        """
        mapping: dict[str, Any] = {"value": self.value, "status": self.status}
        if self.unit is not None:
            mapping["unit"] = self.unit
        if self.currency is not None:
            mapping["currency"] = self.currency
        if self.source_kind is not None:
            mapping["source_kind"] = self.source_kind
        if self.source_url is not None:
            mapping["source_url"] = self.source_url
        if self.retrieved_date is not None:
            mapping["retrieved_date"] = self.retrieved_date
        if self.derived_from:
            mapping["derived_from"] = list(self.derived_from)
        if self.notes is not None:
            mapping["notes"] = self.notes
        if self.low is not None:
            mapping["low"] = self.low
        if self.high is not None:
            mapping["high"] = self.high
        if self.quality is not None:
            mapping["quality"] = dict(self.quality)
        return mapping

    def has_valid_status(self) -> bool:
        """Return whether this quantity's status is one of the four labels.

        Returns
        -------
        bool
            ``True`` when :attr:`status` is a recognised honesty label.

        Examples
        --------
        >>> Quantity(value=1, status="measured").has_valid_status()
        True
        >>> Quantity(value=1, status="probably").has_valid_status()
        False
        """
        return is_valid_status(self.status)

    def carries_number(self) -> bool:
        """Return whether this quantity's value is literally a number.

        This is the raw fact, with no judgement about whether the number is
        legitimate: the validator needs it to tell "a TODO smuggling a value"
        apart from "a TODO with none", which :meth:`is_known` cannot do because
        it already refuses the smuggled one.

        Returns
        -------
        bool
            ``True`` when :attr:`value` is a real number. A boolean is rejected
            even though Python calls it an ``int``: ``True`` is not a measurement.

        Examples
        --------
        >>> Quantity(value=1.0, status="TODO").carries_number()
        True
        >>> Quantity(value="3.14", status="measured").carries_number()
        False
        """
        return isinstance(self.value, (int, float)) and not isinstance(self.value, bool)

    def is_known(self) -> bool:
        """Return whether this quantity carries a number it is entitled to.

        Three things must hold at once: the value is literally a number, the
        number is finite, and the status is one that promises a number. A
        ``TODO`` carrying ``4.0`` fails the last test on purpose: the model is
        invalid, and an estimator or a report that computed with the smuggled
        number would launder it into results the validator can no longer see.

        Returns
        -------
        bool
            ``True`` when :attr:`value` is a finite real number under a status
            that expects one. A boolean is rejected even though Python calls it
            an ``int``: ``True`` is not a measurement.

        Examples
        --------
        >>> Quantity(value=0.0, status="measured").is_known()
        True
        >>> Quantity(status="TODO").is_known()
        False
        >>> Quantity(value=True, status="measured").is_known()
        False
        >>> Quantity(value=4.0, status="TODO").is_known()
        False
        >>> Quantity(value=float("nan"), status="measured").is_known()
        False
        """
        value = self.value
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            and self.expects_a_value()
        )

    def number(self) -> float:
        """Return the value as a float, for a quantity that :meth:`is_known`.

        The value field also holds the open cases (no number, a smuggled one, a
        NaN), so code that has already asked :meth:`is_known` reads the number
        through this rather than converting the field by hand.

        Returns
        -------
        float
            :attr:`value`, as a float.

        Raises
        ------
        ValueError
            When the quantity is not known: asking for its number is a bug in
            the caller, which should have checked first.

        Examples
        --------
        >>> Quantity(value=3, status="measured").number()
        3.0
        >>> Quantity(status="TODO").number()
        Traceback (most recent call last):
            ...
        ValueError: unknown quantity (TODO): None
        """
        value = self.value
        if isinstance(value, (int, float)) and self.is_known():
            return float(value)
        raise ValueError(f"unknown quantity ({self.status}): {value!r}")

    def is_derived(self) -> bool:
        """Return whether this quantity declares inputs it was computed from.

        Returns
        -------
        bool
            ``True`` when :attr:`derived_from` is non-empty.

        Examples
        --------
        >>> Quantity(value=1, derived_from=("a",)).is_derived()
        True
        """
        return bool(self.derived_from)

    def expects_a_value(self) -> bool:
        """Return whether this quantity's status promises a number.

        ``placeholder`` and ``TODO`` exist precisely to hold a field open with no
        number in it; ``measured`` and ``estimated`` do not.

        Returns
        -------
        bool
            ``True`` for any status outside ``placeholder`` and ``TODO`` —
            including a label the validator will separately reject, because an
            invalid status makes no promise either way and gets its own error.

        Examples
        --------
        >>> Quantity(status="TODO").expects_a_value()
        False
        >>> Quantity(value=1, status="guessed").expects_a_value()
        True
        >>> Quantity(value=1, status="measured").expects_a_value()
        True
        """
        return self.status not in _VALUELESS_STATUSES

    def is_bracketed(self) -> bool:
        """Return whether this quantity carries both ends of an interval.

        A bracket is how a quantity says *how precisely* it is known, which the
        status cannot say: the status ranks how well founded the number is, and
        two numbers equally well founded can be a factor of three apart in how
        tightly they pin the answer down.

        Returns
        -------
        bool
            ``True`` when ``low`` and ``high`` are both finite numbers. One end
            without the other is not a bracket, and the validator says so rather
            than inventing the missing side.

        Examples
        --------
        >>> Quantity(value=1.0, low=0.8, high=1.3, status="estimated").is_bracketed()
        True
        >>> Quantity(value=1.0, low=0.8, status="estimated").is_bracketed()
        False
        """
        return all(
            isinstance(end, (int, float)) and not isinstance(end, bool) and math.isfinite(end)
            for end in (self.low, self.high)
        )

    def bracket(self) -> tuple[float, float] | None:
        """Return the interval this quantity states, if it states one.

        Returns
        -------
        tuple of float or None
            The low and high ends, or ``None`` when the quantity is a point.

        Examples
        --------
        >>> Quantity(value=1.0, low=0.8, high=1.3).bracket()
        (0.8, 1.3)
        >>> Quantity(value=1.0).bracket() is None
        True
        """
        low, high = self.low, self.high
        if low is None or high is None or not self.is_bracketed():
            return None
        return float(low), float(high)

    def spans(self) -> float | None:
        """Return the width of the bracket as a ratio, high over low.

        A ratio rather than a difference because that is what a reader compares
        across dimensions: a carbon figure and a money figure cannot be
        subtracted, and a bracket twice as wide is twice as wide in both.

        Returns
        -------
        float or None
            ``high / low``, or ``None`` when there is no bracket or the low end
            is zero, which no ratio describes.

        Examples
        --------
        >>> Quantity(value=1.0, low=0.5, high=2.0).spans()
        4.0
        >>> Quantity(value=1.0, low=0.0, high=2.0).spans() is None
        True
        """
        interval = self.bracket()
        if interval is None or interval[0] == 0:
            return None
        return interval[1] / interval[0]

    def states_quality(self) -> bool:
        """Return whether this quantity scores where it came from.

        Returns
        -------
        bool
            ``True`` when a ``quality`` block is present, whatever it contains;
            whether it contains a usable reading is the validator's business.

        Examples
        --------
        >>> Quantity(value=1.0, quality={"reliability": 2}).states_quality()
        True
        >>> Quantity(value=1.0).states_quality()
        False
        """
        return isinstance(self.quality, dict)

    def with_derivation(self, *paths: str) -> Quantity:
        """Return a copy of this quantity that names the inputs it came from.

        Estimators compute physics and know nothing about where the numbers sit
        in a particular model. The caller that assembles the model knows the
        dotted paths, and attaches them here, which is what lets the validator
        re-check the weakest-link rule against the file as written.

        Parameters
        ----------
        *paths : str
            Dotted paths of the input quantities.

        Returns
        -------
        Quantity
            A copy carrying those paths in :attr:`derived_from`.

        Examples
        --------
        >>> Quantity(value=1.0, status="estimated").with_derivation("a", "b").derived_from
        ('a', 'b')
        """
        return Quantity(
            value=self.value,
            unit=self.unit,
            currency=self.currency,
            status=self.status,
            source_kind=self.source_kind,
            source_url=self.source_url,
            retrieved_date=self.retrieved_date,
            derived_from=tuple(paths),
            notes=self.notes,
            low=self.low,
            high=self.high,
            quality=self.quality,
        )

    def unknown(self, *, reason: str | None = None) -> Quantity:
        """Return a copy of this quantity with its number withdrawn.

        Used when an estimator cannot produce a number after all: the field keeps
        its unit and shape, but stops claiming a value.

        Parameters
        ----------
        reason : str or None
            A note explaining what is missing, written into :attr:`notes`.

        Returns
        -------
        Quantity
            A ``TODO`` quantity with the same unit and currency.

        Examples
        --------
        >>> Quantity(value=3.0, unit="kWh", status="estimated").unknown().status
        'TODO'
        """
        return Quantity(
            value=None,
            unit=self.unit,
            currency=self.currency,
            status=TODO,
            notes=reason if reason is not None else self.notes,
        )


def looks_like_quantity(node: object) -> TypeGuard[dict[str, Any]]:
    """Return whether a parsed YAML node is a quantity mapping.

    The test is deliberately structural rather than positional: anywhere in a
    cost model, a mapping that carries a ``value`` key is a quantity and is held
    to the quantity rules. This is what lets the validator insist that *every*
    number in a model lives inside one.

    Parameters
    ----------
    node : object
        Any node from a parsed cost model.

    Returns
    -------
    bool
        ``True`` when ``node`` is a mapping with a ``value`` key.

    Examples
    --------
    >>> looks_like_quantity({"value": 1, "status": "measured"})
    True
    >>> looks_like_quantity({"name": "default"})
    False
    >>> looks_like_quantity(3.14)
    False
    """
    return isinstance(node, dict) and "value" in node
