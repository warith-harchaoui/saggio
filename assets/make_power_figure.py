"""Draw the orders-of-magnitude figure of ``MEASURING.md``, in both languages.

Module summary
--------------
One watt means little until it stands next to something the reader already
knows. This figure puts the two graphics processors of the hardware catalogue
on one logarithmic axis with a horse, a human body, a nuclear reactor and every
data centre on Earth. Each bar carries its source, listed under the figure in
both pages. A bar without one does not get drawn.

The two processors are read from ``saggio/data/hardware.yaml``, never copied,
so the figure cannot drift from the catalogue it illustrates. The other bars are
fixed facts or one-line derivations from a cited figure, each written out next
to its row.

It replaces a slide whose galloping horse drew 40 kW: the one measurement of a
horse's peak output found, Stevenson and Wassersug in *Nature* (1993), read
14.9 horsepower, about 11 kW.

Usage example
-------------
>>> svg = draw("fr")
>>> svg.startswith("<svg")
True
>>> "11,1 kW" in svg
True
>>> [row[0] for row in rows()][:2]
['datacentres', 'reactor']

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import math
import pathlib
from typing import Final

import yaml

#: Repository root, from this file rather than from the working directory.
ROOT: Final[pathlib.Path] = pathlib.Path(__file__).resolve().parents[1]
HARDWARE: Final[pathlib.Path] = ROOT / "saggio" / "data" / "hardware.yaml"

WIDTH: Final[int] = 1180
MARGIN: Final[int] = 44
#: Where the bars start, after the longest label.
AXIS_X: Final[int] = 430
#: Where the axis ends, leaving room for the value written past the longest bar.
AXIS_END: Final[int] = WIDTH - MARGIN - 90
FIRST_ROW: Final[int] = 150
ROW_HEIGHT: Final[int] = 46
#: The axis runs from 10 W to 100 GW, ten decades.
LOG_MIN: Final[int] = 1
LOG_MAX: Final[int] = 11

#: One colour per family, from the house palette.
COLOURS: Final[dict[str, str]] = {
    "grid": "#FF9500",
    "compute": "#007AFF",
    "living": "#28CD41",
    "unit": "#8E8E93",
}

#: Hours in 2024, a leap year: the IEA's annual figure becomes an average power.
HOURS_2024: Final[int] = 366 * 24
#: The thermochemical kilocalorie, in joules.
KCAL_J: Final[float] = 4184.0


def _gpu_watts(key: str) -> float:
    """Return a processor's rated power from the hardware catalogue.

    Examples
    --------
    >>> _gpu_watts("T4")
    70.0
    """
    rows = yaml.safe_load(HARDWARE.read_text(encoding="utf-8"))["gpus"]
    return float(next(row["tdp_w"] for row in rows if row["key"] == key))


def rows() -> list[tuple[str, float, str]]:
    """Return every bar as ``(key, watts, family)``, largest first.

    Examples
    --------
    >>> dict((k, round(w)) for k, w, _ in rows())["body"]
    97
    """
    return [
        # IEA, Energy and AI (2025): about 415 TWh in 2024, spread over the year's hours.
        ("datacentres", 415e12 / HOURS_2024, "grid"),
        # IAEA PRIS: EDF's 900 MW series, the commonest reactor in the French fleet.
        ("reactor", 900e6, "grid"),
        # NVIDIA DGX H100 user guide: system power usage about 10.2 kW at most.
        ("dgx", 10.2e3, "compute"),
        # Stevenson and Wassersug, Nature 364:195 (1993): 14.9 hp peak, 1 hp = 745.7 W.
        ("horse", 14.9 * 745.7, "living"),
        # NIST SP 811, appendix B: metric horsepower = 735.4988 W.
        ("horsepower", 735.4988, "unit"),
        ("h100", _gpu_watts("H100-SXM"), "compute"),
        # FAO/WHO/UNU (2004) human energy requirements: a 2 000 kcal day, averaged.
        ("body", 2000 * KCAL_J / 86400, "living"),
        ("t4", _gpu_watts("T4"), "compute"),
        # Raichle and Gusnard, PNAS 99:10237 (2002): the brain takes 20 % of the body's energy.
        ("brain", 0.2 * 2000 * KCAL_J / 86400, "living"),
    ]


TEXT: Final[dict[str, dict[str, str]]] = {
    "en": {
        "title": "From a brain to every data centre, where a GPU stands",
        "subtitle": "Power drawn, logarithmic axis. Each gridline is ten times the one before.",
        "datacentres": "Every data centre on Earth, 2024",
        "reactor": "Nuclear reactor, EDF 900 MW series",
        "dgx": "Server of 8 H100 (NVIDIA DGX H100), maximum",
        "horse": "Horse, peak effort",
        "horsepower": "One metric horsepower",
        "h100": "NVIDIA H100 SXM, rated power",
        "body": "Human body, 2,000 kcal day",
        "t4": "NVIDIA T4, rated power",
        "brain": "Human brain",
        "grid": "Electricity",
        "compute": "Computing",
        "living": "Living things",
        "unit": "Unit",
        "foot": (
            "Sources under the figure in MEASURING.md. The two GPUs come "
            "from saggio's hardware catalogue."
        ),
        "alt": (
            "Horizontal bars on a logarithmic axis from 10 W to 100 GW. Every data centre on "
            "Earth drew about 47 GW on average in 2024; a nuclear reactor of EDF's 900 MW "
            "series, 900 MW; "
            "a server of eight H100, 10.2 kW at most; a horse at peak effort, 11.1 kW; one metric "
            "horsepower, 735 W; an H100 SXM, 700 W; a human body on a 2,000 kcal day, 97 W; a T4, "
            "70 W; the human brain, 19 W. An H100 draws about one horsepower."
        ),
    },
    "fr": {
        "title": "Du cerveau aux centres de données, la place d'un GPU",
        "subtitle": (
            "Puissance appelée, axe logarithmique. Chaque graduation vaut dix fois la précédente."
        ),
        "datacentres": "Tous les centres de données du monde, 2024",
        "reactor": "Réacteur nucléaire, palier 900 MW d'EDF",
        "dgx": "Serveur de 8 H100 (NVIDIA DGX H100), au maximum",
        "horse": "Cheval, effort de pointe",
        "horsepower": "Un cheval-vapeur métrique",
        "h100": "NVIDIA H100 SXM, puissance nominale",
        "body": "Corps humain, journée à 2 000 kcal",
        "t4": "NVIDIA T4, puissance nominale",
        "brain": "Cerveau humain",
        "grid": "Électricité",
        "compute": "Calcul",
        "living": "Vivant",
        "unit": "Unité",
        "foot": (
            "Sources sous la figure dans MESURER.md. Les deux GPU "
            "viennent du catalogue matériel de saggio."
        ),
        "alt": (
            "Barres horizontales sur un axe logarithmique de 10 W à 100 GW. Les centres de données "
            "du monde ont appelé en moyenne 47 GW en 2024 ; un réacteur du palier 900 MW d'EDF, "
            "900 MW ; un serveur de huit H100, 10,2 kW au plus ; un cheval à l'effort de pointe, "
            "11,1 kW ; un cheval-vapeur métrique, 735 W ; un H100 SXM, 700 W ; un corps humain à "
            "2 000 kcal par jour, 97 W ; un T4, 70 W ; le cerveau humain, 19 W. Un H100 appelle "
            "à peu près un cheval-vapeur."
        ),
    },
}


def _escape(text: str) -> str:
    """Return text safe to drop between SVG tags.

    Examples
    --------
    >>> _escape("a & b")
    'a &amp; b'
    """
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def power(watts: float, lang: str) -> str:
    """Write a power with its SI prefix, three significant figures at most.

    Examples
    --------
    >>> power(47_244_000_000, "fr")
    '47,2 GW'
    >>> power(10_200, "en")
    '10.2 kW'
    >>> power(735.4988, "en")
    '735 W'
    """
    factor, prefix = next(
        (f, p) for f, p in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1.0, "")) if watts >= f or not p
    )
    value = watts / factor
    digits = 0 if value >= 100 or (value >= 10 and not prefix) else 1
    text = f"{value:.{digits}f}"
    if text.endswith(".0"):
        text = text[:-2]
    if lang == "fr":
        text = text.replace(".", ",")
    return f"{text} {prefix}W"


def _x(watts: float) -> float:
    """Return the horizontal position of a power on the axis."""
    share = (math.log10(watts) - LOG_MIN) / (LOG_MAX - LOG_MIN)
    return AXIS_X + share * (AXIS_END - AXIS_X)


def draw(lang: str) -> str:
    """Return the figure as standalone SVG, light and dark aware, in one language.

    Examples
    --------
    >>> "prefers-color-scheme" in draw("en")
    True
    """
    words = TEXT[lang]
    bars = rows()
    axis_y = FIRST_ROW + len(bars) * ROW_HEIGHT - 10
    height = axis_y + 120
    out: list[str] = []
    add = out.append
    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="pt pd" '
        f'font-family="Roboto, -apple-system, Helvetica, Arial, sans-serif">'
    )
    add(f'<title id="pt">{_escape(words["title"])}</title>')
    add(f'<desc id="pd">{_escape(words["alt"])}</desc>')
    add(
        "<style>"
        ".paper{fill:#FFFFFF}.ink{fill:#1A1A1A}.muted{fill:#6B6B6B}.rule{stroke:#E4E4E4}"
        ".t{font-size:26px;font-weight:700;letter-spacing:-.01em}.s{font-size:14.5px}"
        ".b{font-size:15px}.v{font-size:14px;font-weight:600}.n{font-size:12.5px}"
        "@media (prefers-color-scheme: dark){"
        ".paper{fill:#141414}.ink{fill:#F2F2F2}.muted{fill:#9A9A9A}.rule{stroke:#2E2E2E}}"
        "</style>"
    )
    add(f'<rect class="paper" width="{WIDTH}" height="{height}"/>')
    add(f'<text class="t ink" x="{MARGIN}" y="56">{_escape(words["title"])}</text>')
    add(f'<text class="s muted" x="{MARGIN}" y="84">{_escape(words["subtitle"])}</text>')

    for decade in range(LOG_MIN, LOG_MAX + 1):
        x = _x(10.0**decade)
        add(
            f'<line class="rule" x1="{x:.1f}" y1="{FIRST_ROW - 30}" x2="{x:.1f}" '
            f'y2="{axis_y}" stroke-width="1"/>'
        )
        if decade % 3 == 1:
            add(
                f'<text class="n muted" x="{x:.1f}" y="{axis_y + 22}" text-anchor="middle">'
                f"{power(10.0**decade, lang)}</text>"
            )

    for index, (key, watts, family) in enumerate(bars):
        y = FIRST_ROW + index * ROW_HEIGHT
        end = _x(watts)
        add(
            f'<text class="b ink" x="{AXIS_X - 14}" y="{y + 5}" text-anchor="end">'
            f"{_escape(words[key])}</text>"
        )
        add(
            f'<rect x="{AXIS_X}" y="{y - 13}" width="{end - AXIS_X:.1f}" height="26" rx="4" '
            f'fill="{COLOURS[family]}" fill-opacity="0.85"/>'
        )
        add(f'<text class="v ink" x="{end + 10:.1f}" y="{y + 5}">{power(watts, lang)}</text>')

    legend_y = axis_y + 58
    x = MARGIN
    for family, colour in COLOURS.items():
        add(f'<rect x="{x}" y="{legend_y - 12}" width="14" height="14" rx="3" fill="{colour}"/>')
        add(f'<text class="s ink" x="{x + 22}" y="{legend_y}">{_escape(words[family])}</text>')
        x += 40 + 9 * len(words[family])
    add(f'<text class="n muted" x="{MARGIN}" y="{legend_y + 34}">{_escape(words["foot"])}</text>')
    add("</svg>")
    return "\n".join(out) + "\n"


def main() -> None:
    """Write both figures next to this file."""
    here = pathlib.Path(__file__).resolve().parent
    for lang, name in (("en", "measuring-power.svg"), ("fr", "measuring-power.fr.svg")):
        (here / name).write_text(draw(lang), encoding="utf-8")
        print(f"assets/{name}")


if __name__ == "__main__":
    main()
