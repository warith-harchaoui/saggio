"""The catalogues: provenance, overlays, and staleness that matches the fact."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
import yaml

from saggio.catalog.registry import (
    BUNDLED_CATALOGS,
    SECTION_OF_KIND,
    Catalog,
    add_row,
    carries_numbers,
    days_since,
    is_stale,
    overlay_directory,
    require_provenance,
    stale_after_days,
    stale_report,
)


@pytest.mark.parametrize("name", BUNDLED_CATALOGS)
def test_every_bundled_catalogue_loads_and_has_rows(name: str, overlay: Path) -> None:
    catalog = Catalog.load(name, overlay=overlay)
    assert catalog.sections()
    assert any(catalog.rows(section) for section in catalog.sections())


def test_an_unknown_catalogue_is_refused_by_name() -> None:
    with pytest.raises(ValueError, match="Unknown catalogue"):
        Catalog.load("vibes")


def test_a_missing_row_is_a_normal_answer(overlay: Path) -> None:
    assert Catalog.load("grid", overlay=overlay).row("countries", "ZZ") is None


def test_a_missing_section_iterates_empty(overlay: Path) -> None:
    assert Catalog.load("hardware", overlay=overlay).rows("nonexistent") == {}


# --- Overlays ----------------------------------------------------------------


def test_an_overlay_row_replaces_a_bundled_one(overlay: Path) -> None:
    add_row(
        "gpu",
        {
            "key": "A100",
            "tdp_w": 1,
            "source_url": "https://example.invalid",
            "retrieved_date": "2026-09-12",
        },
        overlay=overlay,
    )
    assert Catalog.load("hardware", overlay=overlay).row("gpus", "A100")["tdp_w"] == 1


def test_an_overlay_row_can_be_new(overlay: Path) -> None:
    add_row(
        "gpu",
        {
            "key": "FUTURE-1",
            "tdp_w": 900,
            "source_url": "https://example.invalid",
            "retrieved_date": "2026-09-12",
        },
        overlay=overlay,
    )
    assert "FUTURE-1" in Catalog.load("hardware", overlay=overlay).keys("gpus")


def test_adding_the_same_key_twice_updates_rather_than_duplicates(overlay: Path) -> None:
    for wattage in (100, 200):
        add_row(
            "gpu",
            {
                "key": "X",
                "tdp_w": wattage,
                "source_url": "https://example.invalid",
                "retrieved_date": "2026-09-12",
            },
            overlay=overlay,
        )
    written = yaml.safe_load((overlay / "hardware.yaml").read_text(encoding="utf-8"))
    assert [row["key"] for row in written["gpus"]] == ["X"]
    assert written["gpus"][0]["tdp_w"] == 200


def test_bundled_order_survives_an_overlay(overlay: Path) -> None:
    before = Catalog.load("hardware", overlay=overlay).keys("gpus")
    add_row(
        "gpu",
        {"key": "ZZZ", "tdp_w": 1, "source_url": "u", "retrieved_date": "2026-09-12"},
        overlay=overlay,
    )
    after = Catalog.load("hardware", overlay=overlay).keys("gpus")
    assert after[: len(before)] == before


def test_an_unreadable_overlay_does_not_stop_the_bundled_data(overlay: Path) -> None:
    (overlay / "hardware.yaml").write_text("gpus: [unterminated\n", encoding="utf-8")
    assert "A100" in Catalog.load("hardware", overlay=overlay).keys("gpus")


def test_naming_the_overlay_directory_does_not_create_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Asking where the overlay lives must not be a write.

    It used to create the directory, which made every catalogue read a write
    and crashed the read-only case below.
    """
    folder = tmp_path / "unwritten"
    monkeypatch.setattr(
        "saggio.catalog.registry.platformdirs.user_config_dir",
        lambda *_a, **_k: str(folder),
    )
    assert overlay_directory() == folder
    assert not folder.exists()


def test_a_catalogue_loads_where_the_overlay_cannot_be_created(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A read must not need a writable filesystem.

    The bundled catalogue is complete on its own and a missing overlay reads as
    empty, so a container with a read-only root must still be able to ask what
    a graphics processing unit draws. This failed with a permission error
    raised from inside a path lookup.
    """
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0o555)
    try:
        (locked / "probe").touch()
    except OSError:
        pass
    else:  # pragma: no cover - a process that writes anyway cannot be tested
        pytest.skip("this process can write into a read-only directory")
    monkeypatch.setattr(
        "saggio.catalog.registry.platformdirs.user_config_dir",
        lambda *_a, **_k: str(locked / "saggio"),
    )
    assert "A100" in Catalog.load("hardware").keys("gpus")


# --- Provenance --------------------------------------------------------------


@pytest.mark.parametrize(
    ("row", "complaint"),
    [
        ({}, "needs a key"),
        # Provenance is demanded of rows that assert numbers; a pointer row
        # with no figure of its own (like the bundled service rows) needs none.
        ({"key": "X", "tdp_w": 400}, "source_url"),
        ({"key": "X", "tdp_w": 400, "source_url": "u"}, "retrieved_date"),
        (
            {"key": "X", "tdp_w": 400, "source_url": "u", "retrieved_date": "yesterday"},
            "retrieved_date",
        ),
    ],
)
def test_a_row_without_provenance_is_refused(row: dict, complaint: str) -> None:
    with pytest.raises(ValueError, match=complaint):
        require_provenance(row)


def test_a_row_with_provenance_is_accepted() -> None:
    require_provenance({"key": "X", "source_url": "u", "retrieved_date": "2026-09-12"})


def test_adding_an_unknown_kind_lists_the_known_ones(overlay: Path) -> None:
    with pytest.raises(ValueError, match="Known kinds"):
        add_row("vibes", {"key": "X"}, overlay=overlay)


@pytest.mark.parametrize("kind", sorted(SECTION_OF_KIND))
def test_every_kind_can_be_added_and_read_back(kind: str, overlay: Path) -> None:
    add_row(
        kind,
        {
            "key": "TEST-KEY",
            "source_url": "https://example.invalid",
            "retrieved_date": "2026-09-12",
        },
        overlay=overlay,
    )
    name, section = SECTION_OF_KIND[kind]
    assert Catalog.load(name, overlay=overlay).row(section, "TEST-KEY") is not None


# --- Freshness ---------------------------------------------------------------


def test_a_tariff_goes_stale_long_before_a_datasheet() -> None:
    assert stale_after_days("country") < stale_after_days("gpu")


def test_staleness_is_measured_against_the_right_threshold() -> None:
    row = {"tdp_w": 1, "retrieved_date": "2026-01-01"}
    assert is_stale(row, "country", today=date(2026, 6, 1))
    assert not is_stale(row, "gpu", today=date(2026, 6, 1))


def test_a_row_asserting_a_number_with_no_date_is_stale() -> None:
    assert is_stale({"tdp_w": 1}, "gpu")


def test_a_row_asserting_nothing_numeric_never_goes_stale() -> None:
    # A service row says where a price lives, not what it is. A pointer cannot be
    # out of date; the price somebody copied out of it can, and that lives in
    # their model where the validator watches it.
    assert not is_stale({"pricing_source_url": "https://example.invalid"}, "service")
    assert not carries_numbers({"key": "openai", "detect": ["import openai"]})


def test_booleans_do_not_count_as_numbers() -> None:
    assert not carries_numbers({"key": "X", "enabled": True})


@pytest.mark.parametrize(
    ("value", "expected"), [("2026-01-01", 60), ("not a date", None), (None, None), (7, None)]
)
def test_the_age_of_a_provenance_date(value: object, expected: int | None) -> None:
    assert days_since(value, today=date(2026, 3, 2)) == expected


def newest_provenance_date() -> date:
    """Return the most recent date any bundled row was read on.

    The invariant below has to be checked from *some* day, and both obvious
    choices are wrong. A hard-coded date goes out of date the moment a row is
    refreshed — which is how this test first failed, against rows read a
    fortnight after the day it pinned. `date.today()` turns a unit test into a
    calendar bomb that fires the morning the grid expires, which is the
    scheduled job's business, not this one's.

    So: the day the freshest row was read. On that day nothing in the catalogue
    should already have been stale, whenever that day happens to be.
    """
    from saggio.catalog.registry import BUNDLED_CATALOGS, Catalog

    dates = [
        date.fromisoformat(value)
        for name in BUNDLED_CATALOGS
        for rows in Catalog.bundled(name).data.values()
        if isinstance(rows, list)
        for row in rows
        if isinstance(row, dict)
        for key, value in row.items()
        if (key == "retrieved_date" or key.endswith("_retrieved_date")) and isinstance(value, str)
    ]
    assert dates, "no bundled row states when it was read"
    return max(dates)


def test_nothing_was_already_stale_on_the_day_the_newest_row_was_read(
    overlay: Path,
) -> None:
    # This is the gate that stops the package shipping numbers nobody has looked
    # at. When it fails, the fix is to re-read the sources, not to raise the
    # threshold.
    assert stale_report(overlay=overlay, today=newest_provenance_date()) == {}


def test_the_report_names_what_went_stale(overlay: Path) -> None:
    stale = stale_report(overlay=overlay, today=date(2030, 1, 1))
    assert "country" in stale
    assert "FR" in stale["country"]


# --- Holes the second audit found, kept closed ----------------------------------


def test_a_partial_overlay_row_keeps_the_columns_it_does_not_restate(tmp_path) -> None:
    # Refreshing France's electricity price must not silently erase its carbon
    # intensity and timezones.
    (tmp_path / "grid.yaml").write_text(
        'countries:\n  - key: "FR"\n    price_usd_per_kwh: 0.30\n'
        '    source_url: "https://x.invalid"\n    retrieved_date: "2026-09-01"\n',
        encoding="utf-8",
    )
    row = Catalog.load("grid", overlay=tmp_path).row("countries", "FR")
    assert row["price_usd_per_kwh"] == 0.30
    assert row["carbon_gco2e_per_kwh"] is not None
    assert row["timezones"]


def test_an_unquoted_norway_key_is_dropped_with_a_warning_not_silently(tmp_path, capsys) -> None:
    (tmp_path / "grid.yaml").write_text(
        "countries:\n  - key: NO\n    price_usd_per_kwh: 0.11\n", encoding="utf-8"
    )
    row = Catalog.load("grid", overlay=tmp_path).row("countries", "NO")
    # The bundled Norway row survives untouched; the boolean-keyed override is
    # refused out loud rather than absorbed.
    assert row is not None
    assert row.get("price_usd_per_kwh") != 0.11


def test_an_unquoted_date_in_an_overlay_still_counts_as_fresh() -> None:
    from datetime import date

    assert days_since(date(2026, 9, 17), today=date(2026, 9, 18)) == 1
    assert not is_stale(
        {"tdp_w": 1, "retrieved_date": date(2026, 9, 17)}, "gpu", today=date(2026, 9, 18)
    )


def test_a_future_retrieved_date_reads_as_stale_not_extra_fresh() -> None:
    from datetime import date

    assert is_stale({"tdp_w": 1, "retrieved_date": "2030-01-01"}, "gpu", today=date(2026, 1, 1))


def test_the_price_table_is_fetched_once_per_reader() -> None:
    from saggio.catalog.pricing import rate_table

    calls = {"n": 0}

    def reader(_url: str, _timeout: float) -> dict:
        calls["n"] += 1
        return {"m": {"input_cost_per_token": 1e-06}}

    rate_table("m", fetch=reader)
    rate_table("m", fetch=reader)
    rate_table("other", fetch=reader)
    assert calls["n"] == 1


# --- Saying what is about to expire, before it does --------------------------


def _grid_expiry() -> date:
    """Return the day the first grid column runs out, read from the catalogue.

    Every test below dates itself from this rather than from a typed day. The
    typed days went quietly vacuous the first time the grid was re-read: a day
    before every reading gives an empty report, which passed tests that were
    asserting about an empty report for a different reason.
    """
    from datetime import timedelta

    from saggio.catalog import Catalog
    from saggio.catalog.registry import days_left

    rows = Catalog.bundled("grid").rows("countries").values()
    newest = newest_provenance_date()
    return min(newest + timedelta(days=days_left(row, "country", today=newest)) for row in rows)


def test_nothing_expiring_is_an_empty_report() -> None:
    from datetime import timedelta

    from saggio.catalog.registry import expiring_report

    # Ten days before the first column runs out, a one-day horizon sees
    # nothing, while a fortnight's horizon does: the emptiness is the horizon's.
    early = _grid_expiry() - timedelta(days=10)
    assert expiring_report(today=early, within=1) == {}
    assert "country" in expiring_report(today=early, within=14)


def test_a_row_near_the_end_of_its_window_is_named_with_the_days_left() -> None:
    from datetime import date, timedelta

    from saggio.catalog import Catalog
    from saggio.catalog.registry import COLUMN_STALE_AFTER_DAYS, expiring_report, stale_after_days

    # Worked out from the catalogue rather than from a date typed into the test.
    # Naming a day here meant the test failed the first time the catalogue was
    # refreshed, which is the one thing this package is built to do.
    rows = Catalog.bundled("grid").rows("countries")
    default = stale_after_days("country")
    expiries = [
        date.fromisoformat(value) + timedelta(days=COLUMN_STALE_AFTER_DAYS.get(column, default))
        for row in rows.values()
        for column, value in (
            (name[: -len("_retrieved_date")], value)
            for name, value in row.items()
            if name.endswith("_retrieved_date")
        )
    ]
    assert expiries, "no grid row says when it was read"
    soonest = min(expiries)

    # Two days before the first column runs out, the soonest rows have two
    # days left. Rows re-read on another day have more, never fewer.
    report = expiring_report(today=soonest - timedelta(days=2), within=7)
    assert "country" in report
    lefts = [left for _, left in report["country"]]
    assert min(lefts) == 2
    assert all(2 <= left <= 7 for left in lefts)


def test_a_column_good_for_a_year_does_not_shorten_its_row_to_a_month() -> None:
    from datetime import date

    from saggio.catalog.registry import days_left

    # The grid's water comes from a 2020 paper re-read yearly, its carbon from
    # Ember monthly. Two months after the water was read, the row has as long
    # as its carbon has left, not a month less than nothing.
    row = {
        "carbon_intensity_g_per_kwh": 50.0,
        "carbon_retrieved_date": "2027-02-20",
        "water_retrieved_date": "2026-12-20",
    }
    assert days_left(row, "country", today=date(2027, 2, 25)) == 26


def test_an_already_stale_row_is_not_also_reported_as_expiring() -> None:
    from datetime import timedelta

    from saggio.catalog.registry import expiring_report, stale_report

    # Reporting it twice would make the warning compete with the failure.
    late = _grid_expiry() + timedelta(days=1)
    assert "country" in stale_report(today=late)
    assert "country" not in expiring_report(today=late, within=30)


def test_the_soonest_rows_come_first() -> None:
    from datetime import timedelta

    from saggio.catalog.registry import expiring_report

    report = expiring_report(today=_grid_expiry() - timedelta(days=2), within=400)
    assert sum(len(rows) for rows in report.values()) > 1, "nothing to order"
    for rows in report.values():
        assert rows == sorted(rows, key=lambda row: (row[1], row[0]))


def test_a_horizon_of_zero_turns_the_warning_off() -> None:
    from datetime import timedelta

    from saggio.catalog.registry import expiring_report

    # One day left: a horizon of zero says nothing, a horizon of one says it.
    near = _grid_expiry() - timedelta(days=1)
    assert expiring_report(today=near, within=0) == {}
    assert expiring_report(today=near, within=1) != {}


@pytest.fixture
def frozen_freshness(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run the freshness command on the day the newest row was read.

    Left on the real clock, the command's tests turned red the first day a grid
    row passed its window, which is the scheduled job's question and not a
    pull request's.
    """
    import functools

    import saggio.cli.commands as commands

    today = newest_provenance_date()
    monkeypatch.setattr(
        commands, "stale_report", functools.partial(commands.stale_report, today=today)
    )
    monkeypatch.setattr(
        commands, "expiring_report", functools.partial(commands.expiring_report, today=today)
    )


def test_the_command_warns_without_failing(capsys, frozen_freshness) -> None:
    import argparse

    from saggio.cli.commands import catalog_freshness

    verdict = catalog_freshness(argparse.Namespace(json=False, within=3650))
    printed = capsys.readouterr().out
    assert verdict == 0, "an expiring row must not fail the build; only a stale one does"
    assert "expiring" in printed
    assert "Re-read the source now" in printed


def test_the_json_shape_separates_the_two(capsys, frozen_freshness) -> None:
    import argparse
    import json

    from saggio.cli.commands import catalog_freshness

    catalog_freshness(argparse.Namespace(json=True, within=3650))
    payload = json.loads(capsys.readouterr().out)
    assert set(payload) == {"stale", "expiring"}
    assert all("days_left" in row for rows in payload["expiring"].values() for row in rows)


def test_the_fast_parser_reads_every_catalogue_as_the_safe_one_does() -> None:
    from saggio.catalog.registry import BUNDLED_CATALOGS, _bundled_text, _parsed

    for name in BUNDLED_CATALOGS:
        text = _bundled_text(name)
        assert _parsed(text) == yaml.safe_load(text), name


def test_a_caller_changing_its_catalogue_does_not_change_the_next_one() -> None:
    from saggio.catalog import Catalog

    first = Catalog.bundled("grid")
    first.rows("countries")["FR"]["carbon_gco2e_per_kwh"] = -1.0
    first.data["countries"].clear()
    assert Catalog.bundled("grid").rows("countries")["FR"]["carbon_gco2e_per_kwh"] > 0


def test_a_test_never_reads_the_developers_own_overlay() -> None:
    import platformdirs

    # The autouse fixture in conftest.py: the real per-user directory would
    # hold whatever the developer once added with `saggio catalog add`.
    real = Path.home()
    assert real not in overlay_directory().parents
    assert not Path(platformdirs.user_config_dir("saggio")).exists()
