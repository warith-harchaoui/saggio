"""What the grid loses between the power plant and the meter.

Module summary
--------------
A kilowatt-hour read on the building's meter was a little more than a
kilowatt-hour at the power plant: the lines heat up, the transformers hum, some
of it is stolen. The GHG Protocol files the emissions of that lost share apart
from the electricity itself, under scope 3 category 3, so the catalog carries
the loss rate as a column of its own.

The source is the World Bank's indicator ``EG.ELC.LOSS.ZS``, transmission and
distribution losses as a share of output, which republishes the International
Energy Agency's energy statistics under an open license for every country at
once. RTE's Documentation Technique de Référence, the rules the French
transmission operator sets for whoever connects to its network, calls these
losses the largest environmental impact of the transmission network, but it
prints no rate: the rate is a statistic, and the World Bank is where one
series covers all thirty-eight rows.

What the figure includes matters for what it may be used for. It counts the
transmission network and the distribution network together, theft included,
which is why Brazil, India and Egypt sit far above France. It is a national
average over a year, like the carbon intensity it multiplies.

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Final

import os_helper as osh

from ...i18n import say
from .carbon import ISO3_OF_ISO2

#: The indicator's page, which is what a row cites: a reader opening it sees the
#: series, its definition and the International Energy Agency behind it.
LOSSES_CITATION: Final[str] = "https://data.worldbank.org/indicator/EG.ELC.LOSS.ZS"

#: The World Bank's API for the same indicator, asked once for every country.
#: ``mrnev=1`` returns each country's most recent non-empty year, which is not
#: the same year everywhere, so each row records its own.
LOSSES_API: Final[str] = (
    "https://api.worldbank.org/v2/country/{countries}/indicator/EG.ELC.LOSS.ZS"
    "?format=json&mrnev=1&per_page=500"
)


@dataclass(frozen=True)
class LossRefresh:
    """What the World Bank said, and what it had nothing to say about.

    Parameters
    ----------
    rows : dict
        ISO 3166-1 alpha-2 key to losses in percent of output.
    years : dict
        Key to the data year of that figure.
    skipped : dict
        Key to the reason this refresh has nothing to say about it.
    source : str
        The URL that answered.
    retrieved : str
        The day this was read.

    Examples
    --------
    >>> LossRefresh(rows={"FR": 6.42}, years={"FR": 2025}, skipped={}, source="x").rows["FR"]
    6.42
    """

    rows: dict[str, float]
    years: dict[str, int]
    skipped: dict[str, str]
    source: str
    retrieved: str = field(default_factory=lambda: date.today().isoformat())

    def changed(self, current: dict[str, Any], *, tolerance: float = 0.05) -> dict[str, tuple]:
        """Return the rows whose loss rate moved by more than the tolerance.

        Parameters
        ----------
        current : dict
            The catalog as it stands, keyed the same way.
        tolerance : float, optional
            Percentage points below which a movement is the catalog's own
            rounding, not news.

        Returns
        -------
        dict
            Key to ``(was, now)``.

        Examples
        --------
        >>> refresh = LossRefresh(rows={"FR": 6.42}, years={}, skipped={}, source="x")
        >>> refresh.changed({"FR": {"losses_percent_of_output": 6.0}})
        {'FR': (6.0, 6.42)}
        >>> refresh.changed({"FR": {"losses_percent_of_output": 6.4}})
        {}
        """
        moved: dict[str, tuple] = {}
        for key, now in self.rows.items():
            row = current.get(key)
            was = row.get("losses_percent_of_output") if isinstance(row, dict) else None
            if was is None or abs(float(was) - now) > tolerance:
                moved[key] = (was, now)
        return moved


def fetch_losses(keys: list[str] | tuple[str, ...], *, timeout: float = 60.0) -> LossRefresh:
    """Return each country's most recent transmission and distribution losses.

    One request for every country, because the API answers them together and a
    request per country would be thirty-eight calls to one server for no gain.

    Parameters
    ----------
    keys : list or tuple of str
        ISO 3166-1 alpha-2 country codes, as the catalog keys them.
    timeout : float, optional
        Seconds to wait on the network.

    Returns
    -------
    LossRefresh
        What was found, each country with its own data year, and why anything
        missing was missed.

    Raises
    ------
    RuntimeError
        When the API did not answer or answered in a shape this does not read.

    Examples
    --------
    >>> fetch_losses([]).rows
    {}
    """
    wanted: dict[str, str] = {}
    skipped: dict[str, str] = {}
    for requested in keys:
        iso3 = ISO3_OF_ISO2.get(requested.upper())
        if iso3 is None:
            skipped[requested] = say("refresh.grid.no_iso3")
        else:
            wanted[iso3] = requested.upper()
    if not wanted:
        return LossRefresh(rows={}, years={}, skipped=skipped, source=LOSSES_CITATION)

    url = LOSSES_API.format(countries=";".join(sorted(wanted)))
    request = urllib.request.Request(  # noqa: S310 - a fixed https URL.
        url, headers={"Accept": "application/json", "User-Agent": "saggio"}
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
            payload = json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError(say("refresh.losses.no_answer", error=exc)) from exc
    if not (isinstance(payload, list) and len(payload) == 2 and isinstance(payload[1], list)):
        # An error comes back as a one-element list carrying a message, and an
        # empty refresh would print as "nothing moved".
        raise RuntimeError(say("refresh.losses.unreadable_shape"))

    rows: dict[str, float] = {}
    years: dict[str, int] = {}
    for record in payload[1]:
        code = wanted.get(str(record.get("countryiso3code") or "").upper())
        value = record.get("value")
        stamp = str(record.get("date") or "")
        if code is None or value is None or not stamp.isdigit():
            continue
        rows[code] = round(float(value), 2)
        years[code] = int(stamp)
    for code in wanted.values():
        if code not in rows:
            skipped[code] = say("refresh.losses.no_figure")
    return LossRefresh(rows=rows, years=years, skipped=skipped, source=LOSSES_CITATION)


def apply_losses(path: Path, refresh: LossRefresh) -> int:
    r"""Write a loss refresh into a catalog file, line by line.

    Edited rather than re-serialized, like the other columns, so the comments
    that hold the reasons survive. A row with no loss figure yet gets one,
    written just before its price, so the first refresh fills the column and
    every later one replaces it.

    Parameters
    ----------
    path : pathlib.Path
        The catalog to edit. It must already exist.
    refresh : LossRefresh
        What to write.

    Returns
    -------
    int
        How many rows were written.

    Raises
    ------
    FileNotFoundError
        When the path is not there.

    Examples
    --------
    >>> import os_helper as osh, pathlib
    >>> text = 'countries:\n  - key: "FR"\n    price_usd_per_kwh: 0.24\n'
    >>> refresh = LossRefresh({"FR": 6.42}, {"FR": 2025}, {}, "wb", "2026-12-26")
    >>> with osh.temporary_folder() as folder:
    ...     target = pathlib.Path(folder) / "grid.yaml"
    ...     _ = target.write_text(text, encoding="utf-8")
    ...     first = apply_losses(target, refresh)
    ...     again = apply_losses(target, refresh)
    ...     body = target.read_text(encoding="utf-8")
    >>> first, again
    (1, 1)
    >>> body.count("losses_percent_of_output: 6.42")
    1
    >>> "losses_data_year: 2025" in body
    True
    """
    if not osh.file_exists(str(path)):
        raise FileNotFoundError(say("refresh.not_a_file", path=path))
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    written: set[str] = set()
    current: str | None = None
    out: list[str] = []

    def block(indent: str, key: str) -> list[str]:
        return [
            f"{indent}losses_percent_of_output: {refresh.rows[key]}\n",
            f'{indent}losses_source_url: "{refresh.source}"\n',
            f'{indent}losses_retrieved_date: "{refresh.retrieved}"\n',
            f"{indent}losses_data_year: {refresh.years[key]}\n",
        ]

    for line in lines:
        stripped = line.strip()
        indent = line[: len(line) - len(line.lstrip())]
        if stripped.startswith("- key:"):
            current = stripped.split(":", 1)[1].strip().strip('"').strip("'")
        if current in refresh.rows and stripped.startswith("losses_percent_of_output:"):
            out.extend(block(indent, current))
            written.add(current)
            continue
        # A previous refresh's own fields are replaced, not stacked.
        if current in refresh.rows and stripped.startswith(
            ("losses_source_url:", "losses_retrieved_date:", "losses_data_year:")
        ):
            continue
        if (
            current in refresh.rows
            and current not in written
            and stripped.startswith("price_usd_per_kwh:")
        ):
            out.extend(block(indent, current))
            written.add(current)
        out.append(line)
    path.write_text("".join(out), encoding="utf-8")
    return len(written)
