"""The Apple chip's own energy counters, and the arithmetic over them.

The library call itself cannot be tested off an Apple Silicon Mac, and is not
worth faking. What *is* worth testing, and what would silently produce a figure
wrong by a factor of two or a thousand, is the assembly: which channels are
summed, which are refused as a double count, and how a unit label becomes joules.
"""

from __future__ import annotations

from collections.abc import Callable

import pytest

from saggio.analyze import apple
from saggio.analyze.apple import (
    _JOULES_PER_UNIT,
    SocEnergy,
    SocMeter,
    _assemble,
    available,
    soc_model_note,
    unavailable_reason,
)
from saggio.analyze.power import PowerMeter, _soc_reading
from saggio.i18n import say


def test_the_rollup_is_preferred_over_the_clusters_it_rolls_up() -> None:
    # "CPU Energy" is the sum of the cluster channels beside it. Adding both
    # would report the processor at twice what it drew, and the number would
    # look entirely plausible.
    energy = _assemble(
        {
            "CPU Energy": 14.0,
            "EACC_CPU": 0.6,
            "PACC0_CPU": 6.7,
            "PACC1_CPU": 6.7,
            "GPU Energy": 1.0,
        }
    )
    assert energy is not None
    assert energy.by_domain["cpu"] == 14.0
    assert energy.compute_joules == 15.0


def test_the_clusters_are_summed_when_there_is_no_rollup() -> None:
    energy = _assemble({"EACC_CPU": 1.0, "PACC0_CPU": 2.0, "PACC1_CPU": 3.0})
    assert energy is not None
    assert energy.by_domain["cpu"] == 6.0


def test_a_sample_without_the_processor_is_not_a_measurement() -> None:
    # Every Apple chip reports its cores. A sample that does not is a sample
    # this package has misread, and half a chip is not a measurement of it.
    assert _assemble({"GPU Energy": 1.0, "DRAM0": 0.5}) is None


def test_frozen_processor_counters_are_not_a_zero_watt_reading() -> None:
    # On macOS 27.2 the power manager's totals stopped moving while the graphics
    # counter kept counting. Read as a difference, that is 0 J for cores running
    # flat out, and it was printed as 0 W rather than refused.
    assert _assemble({"CPU Energy": 0.0, "GPU Energy": 3.1, "DRAM0": 0.0}) is None


class _NoLibrary:
    """Stands in for the two system libraries where nothing real is called."""

    def CFRelease(self, reference: int) -> None:
        """Accept an object back, as CoreFoundation does."""


@pytest.fixture
def counter_script(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Return a way to script what the processor counter adds, interval by interval.

    Each call to the meter's ``_interval`` consumes one value: the joules the
    counter moved by since the sample before it. Waiting is skipped.
    """

    def script(*cpu_joules: float) -> None:
        pending = list(cpu_joules)
        monkeypatch.setattr(apple.time, "sleep", lambda seconds: None)
        monkeypatch.setattr(
            SocMeter,
            "_open",
            classmethod(lambda cls: cls(_NoLibrary(), _NoLibrary(), 1, 1, 1)),
        )
        monkeypatch.setattr(
            SocMeter, "_interval", lambda self: _assemble({"CPU Energy": pending.pop(0)})
        )

    return script


#: What the counter added in one step on 1 January 2027: nine tenths of its total
#: since the machine had started, charged to a five-second slice.
BACKLOG_JOULES = 104_900.0


@pytest.mark.parametrize(
    ("before_the_run", "what_happened"),
    [
        ((0.0,), "the counter is frozen"),
        ((BACKLOG_JOULES, 0.0), "the counter paid out its backlog, then froze again"),
        ((2.0, 0.0), "the counter froze between the two windows"),
    ],
)
def test_a_counter_that_is_not_moving_before_the_run_measures_nothing(
    counter_script: Callable[..., None], before_the_run: tuple[float, ...], what_happened: str
) -> None:
    counter_script(*before_the_run)
    assert SocMeter.start() is None, what_happened


def test_a_counter_that_moves_at_both_ends_measures_the_run_and_only_the_run(
    counter_script: Callable[..., None],
) -> None:
    counter_script(2.0, 2.0, 50.0, 3.0, 3.0)
    meter = SocMeter.start()
    assert meter is not None
    energy = meter.stop()
    assert energy is not None
    assert energy.compute_joules == 50.0


@pytest.mark.parametrize("after_the_run", [(0.0,), (BACKLOG_JOULES, 0.0)])
def test_a_counter_that_froze_during_the_run_measures_nothing(
    counter_script: Callable[..., None], after_the_run: tuple[float, ...]
) -> None:
    # The closing total is older than the end of the run, so the difference
    # misses whatever was drawn since, and nothing in the number would show it.
    counter_script(2.0, 2.0, 50.0, *after_the_run)
    meter = SocMeter.start()
    assert meter is not None
    assert meter.stop() is None


def test_a_counter_that_stopped_during_the_run_gets_its_own_reason(
    counter_script: Callable[..., None],
) -> None:
    # The counter was there when the run began, so "this machine publishes no
    # counter" would send the reader after the wrong cause.
    counter_script(2.0, 2.0, 50.0, 0.0)
    reading = PowerMeter(started_at=None, soc=SocMeter.start()).stop(seconds=5.0)
    assert reading.watts is None
    assert reading.scope == say("apple.stopped_counter")


def test_the_probe_does_not_take_a_backlog_for_a_working_counter(
    counter_script: Callable[..., None],
) -> None:
    counter_script(BACKLOG_JOULES, 0.0)
    assert not apple._counters_answer.__wrapped__()
    counter_script(2.0, 2.0)
    assert apple._counters_answer.__wrapped__()


def test_memory_is_kept_out_of_the_compute_figure() -> None:
    energy = _assemble({"CPU Energy": 10.0, "DRAM0": 4.0})
    assert energy is not None
    assert energy.compute_joules == 10.0
    assert energy.memory_joules == 4.0


def test_a_missing_subsystem_is_simply_absent_rather_than_zero() -> None:
    energy = _assemble({"CPU Energy": 10.0})
    assert energy is not None
    assert energy.memory_joules is None
    assert "gpu" not in energy.by_domain


def test_every_unit_label_the_counters_use_is_known() -> None:
    # The graphics roll-up is published in nanojoules while the processor is in
    # millijoules on the same machine. A label assumed rather than read would be
    # wrong by a million.
    assert _JOULES_PER_UNIT["nj"] == 1e-9
    assert _JOULES_PER_UNIT["mj"] == 1e-3
    assert _JOULES_PER_UNIT["j"] == 1.0


def test_the_channels_that_produced_a_figure_are_named() -> None:
    energy = _assemble({"CPU Energy": 1.0, "GPU Energy": 1.0, "ANE0": 0.0, "DRAM0": 1.0})
    assert energy is not None
    assert set(energy.channels) == {"CPU Energy", "GPU Energy", "ANE0", "DRAM0"}


def test_a_reading_divides_energy_by_time_and_says_what_it_is() -> None:
    reading = _soc_reading(
        SocEnergy(20.0, 4.0, {"cpu": 18.0, "gpu": 2.0, "memory": 4.0}, ("CPU Energy", "DRAM0")),
        seconds=2.0,
    )
    assert reading.watts == 12.0
    assert reading.sources == ("system-on-chip", "memory")
    assert "CPU Energy" in reading.scope


def test_the_reading_always_says_the_counters_are_a_model() -> None:
    # Apple's figures are the chip's own model, not a meter on the rail, and the
    # vendor is explicit that they do not compare across machines. That caveat
    # ships with every figure rather than living in documentation nobody reads.
    reading = _soc_reading(SocEnergy(2.0, None, {"cpu": 2.0}, ("CPU Energy",)), seconds=1.0)
    assert soc_model_note() in reading.scope


def test_availability_and_its_reason_agree() -> None:
    # Either the counters answer, or there is a sentence saying why not. Never
    # both, and never neither.
    assert available() == (unavailable_reason() is None) or not available()


def test_a_library_that_loads_is_not_a_counter_that_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Availability is a reading that came back, not a successful library load.

    These were the same answer for as long as availability meant "the library
    loaded", and they are not the same answer on every Mac. One machine loads
    ``libIOReport.dylib``, publishes an energy group with no channel for the
    processor cores behind it, and so comes back unmeasured from every run --
    while the capability report said the counters read. Nothing compared the two
    claims until a test did, and then the report was the half that was wrong: a
    capability report is a promise about the next run, so the only honest way to
    make it is to have taken one.
    """
    monkeypatch.setattr(apple, "_counters_answer", lambda: False)
    assert not apple.available()


def test_a_mac_whose_counters_stay_silent_is_not_told_it_is_an_unknown_chip(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Three refusals on a Mac, and each one names a different machine.

    An Intel Mac, a chip whose channel names this package has never seen, and a
    chip that publishes no energy channel at all are three situations with three
    remedies. Collapsing the third into "Not an Apple Silicon Mac." -- which is
    what it said while availability was a library load -- tells the reader of an
    Apple Silicon runner something they can see is false, and the one thing they
    could have done about it (report the channel names) goes unsaid.
    """
    monkeypatch.setattr(apple.osh, "macos", lambda: True)
    monkeypatch.setattr(apple.osh, "apple_silicon", lambda: True)
    monkeypatch.setattr(apple, "_load", lambda: (object(), object()))
    monkeypatch.setattr(apple, "_counters_answer", lambda: False)
    assert unavailable_reason() == say("apple.silent_counters")

    # And the chip nobody has taught this to read still gets its own sentence.
    monkeypatch.setattr(apple, "_load", lambda: None)
    assert unavailable_reason() == say("apple.unknown_layout")


def test_an_intel_mac_is_told_so_and_a_translated_python_is_not(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Under Rosetta, platform.machine() says x86_64 on an Apple Silicon chip.

    Reading the architecture alone told such a run it sat on an Intel Mac. The
    chip is what decides, so an Intel Mac keeps its sentence and a translated
    Python on Apple Silicon goes on to the counters.
    """
    monkeypatch.setattr(apple.osh, "macos", lambda: True)
    monkeypatch.setattr("platform.machine", lambda: "x86_64")
    monkeypatch.setattr(apple.osh, "apple_silicon", lambda: False)
    assert unavailable_reason() == say("apple.intel_mac")

    monkeypatch.setattr(apple.osh, "apple_silicon", lambda: True)
    monkeypatch.setattr(apple, "_load", lambda: None)
    assert unavailable_reason() == say("apple.unknown_layout")
