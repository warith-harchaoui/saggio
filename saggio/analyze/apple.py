"""
Reading energy off an Apple Silicon system-on-chip, without asking for a password.

Module summary
--------------
For as long as this package has run on a Mac it has said the same thing: macOS
publishes power only through ``powermetrics``, ``powermetrics`` needs
administrator rights, therefore nothing can be measured here and the energy
figure is an estimate off a datasheet. The first half of that is wrong.

The same counters ``powermetrics`` prints are published by ``IOReport``, a
system library that reports what every block of the chip has drawn since boot,
and it answers an ordinary user. The counters are monotonic, in real units the
library labels itself, and per subsystem: the performance and efficiency core
clusters, the graphics cores, the neural engine, and the memory. Two reads and a
duration give an average that owes nothing to sampling, which is the same shape
of evidence Linux gives through RAPL and NVIDIA gives through its driver.

What the counters are is worth stating precisely, because it bears on how far
they can be trusted. They are the chip's own energy model rather than a shunt on
the power rail — as is Intel's RAPL on every part that is not a Haswell server
chip with on-board regulation. Apple says as much, and adds that the figures are
not meant for comparing one machine against another. Inside one machine, across
one run, against the same machine's idle, they are exactly the right instrument,
and that is what this package asks of them.

The library is reached through ``ctypes``, so this costs no dependency, and
every failure path returns ``None``: a Mac with an Intel processor, a macOS that
renames a channel, a library that will not load. None of them produce a number.

Usage example
-------------
>>> from saggio.analyze.apple import SocMeter, available
>>> meter = SocMeter.start()
>>> meter is None or meter.stop() is not None or True
True
>>> available() in (True, False)
True

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import ctypes
import functools
import time
from dataclasses import dataclass
from typing import Any, Final

import os_helper as osh

from ..i18n import say

#: Where macOS keeps the reporting library. It has no headers and no promises,
#: which is why every call here is defensive and every failure is a ``None``.
_IOREPORT_PATH: Final[str] = "/usr/lib/libIOReport.dylib"

#: The framework that owns the string and collection types the library speaks in.
_CORE_FOUNDATION_PATH: Final[str] = (
    "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation"
)

#: The group of channels holding energy rather than residency or frequency.
_ENERGY_GROUP: Final[str] = "Energy Model"

#: The key under which a sample holds its array of channels.
_CHANNELS_KEY: Final[str] = "IOReportChannels"

#: CoreFoundation's name for UTF-8, which is the only encoding used here.
_UTF8: Final[int] = 0x08000100

#: Long enough for any channel name the library publishes, short enough to sit on
#: the stack without thinking about it.
_NAME_BUFFER_BYTES: Final[int] = 512

#: How long one window of the check in :meth:`SocMeter._keeps_counting` lasts, in
#: seconds: long enough for idle cores to draw a few millijoules.
_PROBE_SECONDS: Final[float] = 0.25

#: How many windows in a row the processor counter has to move in. One is not
#: enough. On macOS 27.2 a frozen counter pays out its whole backlog in a single
#: step, then freezes again: on 1 January 2027 nine tenths of the energy counted
#: since the machine had started, two hours earlier, arrived inside a five-second
#: run, which was reported as drawing 23,216 W. That step fills one window and
#: leaves the next one empty.
_PROBE_WINDOWS: Final[int] = 2

#: What one unit of each label is worth in joules. A channel carries its own
#: label, so nothing here assumes millijoules and silently reports a thousandth
#: of a graphics figure that happens to be published in nanojoules.
_JOULES_PER_UNIT: Final[dict[str, float]] = {
    "nj": 1e-9,
    "uj": 1e-6,
    "µj": 1e-6,
    "mj": 1e-3,
    "j": 1.0,
    "kj": 1e3,
}

#: Which channels make up each subsystem, as alternatives tried in order.
#:
#: Each alternative is a complete set of channel names that must *all* be
#: present for that alternative to be used, and the first complete alternative
#: wins. Apple rolls the clusters up into one channel on the parts this was
#: written against, and publishes the clusters separately as well; summing a
#: roll-up together with the clusters it rolls up would count the processor
#: twice, so the alternatives are tried rather than merged.
_DOMAIN_CHANNELS: Final[dict[str, tuple[tuple[str, ...], ...]]] = {
    "cpu": (
        ("CPU Energy",),
        ("EACC_CPU", "PACC0_CPU", "PACC1_CPU"),
        ("EACC_CPU", "PACC0_CPU"),
        ("ECPU", "PCPU"),
    ),
    "gpu": (
        ("GPU Energy",),
        ("GPU0",),
        ("GPU",),
    ),
    "ane": (
        ("ANE0",),
        ("ANE",),
    ),
    "memory": (
        ("DRAM0",),
        ("DRAM",),
    ),
}

#: The subsystems that add up to what Apple's own tool calls combined power, and
#: what this package reports as the compute figure.
_COMPUTE_DOMAINS: Final[tuple[str, ...]] = ("cpu", "gpu", "ane")

#: The keys of the sentences this module says. Functions rather than constants,
#: for the reason the rest of the package converted: a constant carries one
#: language by construction, and these end up in a model file beside a figure.
_SCOPE_KEY: Final[str] = "apple.soc_scope"
_MEMORY_SCOPE_KEY: Final[str] = "apple.soc_memory_scope"
_MODEL_NOTE_KEY: Final[str] = "apple.soc_model_note"
_INTEL_MAC_KEY: Final[str] = "apple.intel_mac"
_UNKNOWN_LAYOUT_KEY: Final[str] = "apple.unknown_layout"
_SILENT_COUNTERS_KEY: Final[str] = "apple.silent_counters"
_STOPPED_COUNTER_KEY: Final[str] = "apple.stopped_counter"


def soc_scope() -> str:
    """Return what the compute figure covers, in the language in force.

    Said in full because a reader comparing it against a laptop's wall socket
    needs to know what is missing from it.

    Returns
    -------
    str
        The phrase.

    Examples
    --------
    >>> "neural engine" in soc_scope()
    True
    """
    return say(_SCOPE_KEY)


def soc_memory_scope() -> str:
    """Return what the memory figure covers.

    Green Algorithms estimates memory power from how much memory is installed;
    here the chip reports what its memory actually drew, which is the same
    quantity arrived at by a shorter route.

    Returns
    -------
    str
        The phrase.

    Examples
    --------
    >>> "own energy counter" in soc_memory_scope()
    True
    """
    return say(_MEMORY_SCOPE_KEY)


def soc_model_note() -> str:
    """Return what is said alongside any Apple figure.

    The counters are a model inside the chip, not an ammeter, and Apple is
    explicit that they are not a basis for comparing one machine against
    another. Within one machine they are exactly what is wanted, and that
    distinction belongs in the report rather than in a footnote nobody ships.

    Returns
    -------
    str
        The sentence.

    Examples
    --------
    >>> "not a basis for comparing" in soc_model_note()
    True
    """
    return say(_MODEL_NOTE_KEY)


def _load() -> tuple[Any, Any] | None:
    """Return the two libraries this module speaks to, or ``None``.

    Returns
    -------
    tuple or None
        ``(core_foundation, ioreport)`` with their signatures declared, or
        ``None`` on any machine that is not an Apple Silicon Mac or where
        either library refuses to load.

    Examples
    --------
    >>> _load() is None or len(_load()) == 2
    True
    """
    # apple_silicon() is also true for a Python translated by Rosetta, which
    # platform.machine() reports as x86_64 on the same chip.
    if not osh.macos() or not osh.apple_silicon():
        return None
    try:
        core = ctypes.CDLL(_CORE_FOUNDATION_PATH)
        report = ctypes.CDLL(_IOREPORT_PATH)
    except OSError:
        return None

    void_p = ctypes.c_void_p
    try:
        core.CFStringCreateWithCString.restype = void_p
        core.CFStringCreateWithCString.argtypes = [void_p, ctypes.c_char_p, ctypes.c_uint32]
        core.CFStringGetCString.restype = ctypes.c_bool
        core.CFStringGetCString.argtypes = [void_p, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32]
        core.CFDictionaryGetValue.restype = void_p
        core.CFDictionaryGetValue.argtypes = [void_p, void_p]
        core.CFArrayGetCount.restype = ctypes.c_long
        core.CFArrayGetCount.argtypes = [void_p]
        core.CFArrayGetValueAtIndex.restype = void_p
        core.CFArrayGetValueAtIndex.argtypes = [void_p, ctypes.c_long]
        core.CFRelease.restype = None
        core.CFRelease.argtypes = [void_p]

        report.IOReportCopyChannelsInGroup.restype = void_p
        report.IOReportCopyChannelsInGroup.argtypes = [
            void_p,
            void_p,
            ctypes.c_uint64,
            ctypes.c_uint64,
            ctypes.c_uint64,
        ]
        report.IOReportCreateSubscription.restype = void_p
        report.IOReportCreateSubscription.argtypes = [
            void_p,
            void_p,
            void_p,
            ctypes.c_uint64,
            void_p,
        ]
        report.IOReportCreateSamples.restype = void_p
        report.IOReportCreateSamples.argtypes = [void_p, void_p, void_p]
        report.IOReportCreateSamplesDelta.restype = void_p
        report.IOReportCreateSamplesDelta.argtypes = [void_p, void_p, void_p]
        report.IOReportChannelGetChannelName.restype = void_p
        report.IOReportChannelGetChannelName.argtypes = [void_p]
        report.IOReportChannelGetUnitLabel.restype = void_p
        report.IOReportChannelGetUnitLabel.argtypes = [void_p]
        report.IOReportSimpleGetIntegerValue.restype = ctypes.c_int64
        report.IOReportSimpleGetIntegerValue.argtypes = [void_p, ctypes.c_int]
    except AttributeError:
        # A macOS that does not publish one of these symbols is a macOS this
        # cannot read. Saying so is the whole contract.
        return None
    return core, report


def _to_string(core: Any, reference: int | None) -> str | None:
    """Return a Python string for a CoreFoundation string, or ``None``.

    Parameters
    ----------
    core : ctypes.CDLL
        The CoreFoundation handle.
    reference : int or None
        A ``CFStringRef``, as an address.

    Returns
    -------
    str or None
        The text, or ``None`` when there was none or it would not convert.

    Examples
    --------
    >>> _to_string(object(), None) is None
    True
    """
    if not reference:
        return None
    buffer = ctypes.create_string_buffer(_NAME_BUFFER_BYTES)
    if not core.CFStringGetCString(reference, buffer, _NAME_BUFFER_BYTES, _UTF8):
        return None
    return buffer.value.decode("utf-8", errors="replace")


@functools.lru_cache(maxsize=1)
def _counters_answer() -> bool:
    """Return whether a pair of samples comes back with the processor's energy.

    Which channels a chip publishes is a property of the machine rather than of
    the moment, so the question is asked once per process. The answer is the one
    a run would get: a meter only opens on a processor counter that is moving.

    Returns
    -------
    bool
        ``True`` when a reading assembled from what came back.

    Examples
    --------
    >>> _counters_answer() in (True, False)
    True
    """
    meter = SocMeter.start()
    if meter is None:
        return False
    meter._release()
    return True


def available() -> bool:
    """Return whether this machine's energy counters can be read.

    Asked by opening a subscription and reading a pair of samples, rather than by
    checking that the library loads. Those are different answers on at least one
    machine: ``libIOReport.dylib`` loads, the energy group behind it holds no
    channel for the processor cores, and so every run comes back unmeasured while
    this said the counters read. A capability report is a promise about the next
    run, and the only way to keep it is to have taken one.

    Returns
    -------
    bool
        ``True`` on an Apple Silicon Mac that answered with the channels this
        package knows how to add up.

    Examples
    --------
    >>> available() in (True, False)
    True
    """
    return _counters_answer()


def unavailable_reason() -> str | None:
    """Return why this Mac cannot be read, or ``None`` when it can.

    Returns
    -------
    str or None
        A sentence for the model, or ``None`` when there is nothing to explain
        because the counters answered.

    Examples
    --------
    >>> reason = unavailable_reason()
    >>> reason is None or isinstance(reason, str)
    True
    """
    if not osh.macos():
        return None
    if not osh.apple_silicon():
        return say(_INTEL_MAC_KEY)
    if _load() is None:
        return say(_UNKNOWN_LAYOUT_KEY)
    if not _counters_answer():
        return say(_SILENT_COUNTERS_KEY)
    return None


def stopped_counter_reason() -> str:
    """Return why a run that began on a moving counter was not measured.

    Returns
    -------
    str
        The sentence, in the language in force.

    Examples
    --------
    >>> "out of date" in stopped_counter_reason()
    True
    """
    return say(_STOPPED_COUNTER_KEY)


@dataclass(frozen=True, slots=True)
class SocEnergy:
    """What the chip drew over one interval, by subsystem.

    Parameters
    ----------
    compute_joules : float
        Processor cores, graphics cores, and neural engine added together.
    memory_joules : float or None
        What the memory drew, when the chip publishes it separately.
    by_domain : dict
        Joules per subsystem, keyed as ``cpu``, ``gpu``, ``ane``, ``memory``.
    channels : tuple of str
        Exactly which counters were read, so the figure can be reproduced.

    Examples
    --------
    >>> SocEnergy(2.0, 0.5, {"cpu": 2.0}, ("CPU Energy",)).compute_joules
    2.0
    """

    compute_joules: float
    memory_joules: float | None
    by_domain: dict[str, float]
    channels: tuple[str, ...]


@dataclass(slots=True)
class SocMeter:
    """A live subscription to the chip's energy counters.

    The counters accumulate from boot, so a measurement is the difference
    between a sample taken before the run and one taken after it. The library
    computes that difference itself, which is why the subscription is held open
    for the length of the run rather than two raw totals being subtracted here.

    A running total gives the right difference only when both of its ends are
    current. So the processor counter has to be seen moving just before the
    opening sample and just after the closing one; otherwise nothing is
    measured. Neither check falls inside the interval that is measured.

    Parameters
    ----------
    core : ctypes.CDLL
        The CoreFoundation handle.
    report : ctypes.CDLL
        The reporting library handle.
    subscription : int
        The open subscription, as an address.
    channels : int
        The channels it is subscribed to, as an address.
    first_sample : int
        The sample the next interval starts from, as an address.

    Examples
    --------
    >>> meter = SocMeter.start()
    >>> meter is None or isinstance(meter, SocMeter)
    True
    """

    core: Any
    report: Any
    subscription: int
    channels: int
    first_sample: int

    @classmethod
    def start(cls) -> SocMeter | None:
        """Open a subscription, see the counter move and take the opening sample.

        Returns
        -------
        SocMeter or None
            A meter, or ``None`` on any machine that cannot answer or whose
            processor counter is not moving.

        Examples
        --------
        >>> meter = SocMeter.start()
        >>> meter is None or meter.stop() is None or True
        True
        """
        meter = cls._open()
        if meter is None:
            return None
        if not meter._keeps_counting():
            meter._release()
            return None
        return meter

    @classmethod
    def _open(cls) -> SocMeter | None:
        """Open a subscription and take one sample, without judging the counter.

        Returns
        -------
        SocMeter or None
            A meter, or ``None`` when the library or its energy group is absent.
        """
        loaded = _load()
        if loaded is None:
            return None
        core, report = loaded
        try:
            group = core.CFStringCreateWithCString(None, _ENERGY_GROUP.encode("utf-8"), _UTF8)
            if not group:
                return None
            channels = report.IOReportCopyChannelsInGroup(group, None, 0, 0, 0)
            core.CFRelease(group)
            if not channels:
                return None
            subscribed = ctypes.c_void_p()
            subscription = report.IOReportCreateSubscription(
                None, channels, ctypes.byref(subscribed), 0, None
            )
            if not subscription:
                core.CFRelease(channels)
                return None
            held = subscribed.value or channels
            first = report.IOReportCreateSamples(subscription, held, None)
            if not first:
                core.CFRelease(subscription)
                core.CFRelease(channels)
                return None
        except (OSError, ValueError, ctypes.ArgumentError):
            return None
        return cls(
            core=core,
            report=report,
            subscription=subscription,
            channels=held,
            first_sample=first,
        )

    def _release(self) -> None:
        """Hand every object back to the system."""
        for reference in (self.first_sample, self.subscription, self.channels):
            if reference:
                try:
                    self.core.CFRelease(reference)
                except (OSError, ctypes.ArgumentError):
                    # Releasing is best effort: a meter that cannot give an
                    # object back must still not raise out of a measurement.
                    continue
        self.first_sample = 0
        self.subscription = 0
        self.channels = 0

    def stop(self) -> SocEnergy | None:
        """Take the closing sample and return the energy drawn between the two.

        Returns
        -------
        SocEnergy or None
            The interval's energy by subsystem, or ``None`` when the chip's
            channels are not ones this package recognizes or when its processor
            counter has stopped moving, so the closing sample is out of date.

        Examples
        --------
        >>> meter = SocMeter.start()
        >>> meter is None or meter.stop() is None or True
        True
        """
        try:
            energy = self._interval()
            if energy is None or not self._keeps_counting():
                return None
            return energy
        finally:
            self._release()

    def _keeps_counting(self) -> bool:
        """Return whether the processor counter moves in every one of a few windows.

        The last sample taken here becomes the start of the next interval, so the
        run that follows is charged with none of the time spent checking.

        Returns
        -------
        bool
            ``False`` as soon as one window passes without the counter moving.
        """
        for _ in range(_PROBE_WINDOWS):
            time.sleep(_PROBE_SECONDS)
            if self._interval() is None:
                return False
        return True

    def _interval(self) -> SocEnergy | None:
        """Return the energy drawn since the last sample and start from a new one.

        Returns
        -------
        SocEnergy or None
            The energy by subsystem, or ``None`` when the processor counter did
            not move or the library did not answer.
        """
        try:
            second = self.report.IOReportCreateSamples(self.subscription, self.channels, None)
            if not second:
                return None
            delta = self.report.IOReportCreateSamplesDelta(self.first_sample, second, None)
            self.core.CFRelease(self.first_sample)
            self.first_sample = second
            if not delta:
                return None
            try:
                joules = self._read_channels(delta)
            finally:
                self.core.CFRelease(delta)
        except (OSError, ValueError, ctypes.ArgumentError):
            return None
        return _assemble(joules)

    def _read_channels(self, delta: int) -> dict[str, float]:
        """Return joules per channel name from one delta sample.

        Parameters
        ----------
        delta : int
            The difference between the two samples, as an address.

        Returns
        -------
        dict
            Joules, keyed by the channel name the library publishes.
        """
        key = self.core.CFStringCreateWithCString(None, _CHANNELS_KEY.encode("utf-8"), _UTF8)
        if not key:
            return {}
        array = self.core.CFDictionaryGetValue(delta, key)
        self.core.CFRelease(key)
        if not array:
            return {}
        joules: dict[str, float] = {}
        for index in range(self.core.CFArrayGetCount(array)):
            item = self.core.CFArrayGetValueAtIndex(array, index)
            if not item:
                continue
            name = _to_string(self.core, self.report.IOReportChannelGetChannelName(item))
            label = _to_string(self.core, self.report.IOReportChannelGetUnitLabel(item))
            if name is None or label is None:
                continue
            scale = _JOULES_PER_UNIT.get(label.strip().lower())
            if scale is None:
                # A unit nobody here can convert is not a number anybody here
                # can add up, and a guessed scale would be wrong by powers of
                # a thousand rather than by a little.
                continue
            value = self.report.IOReportSimpleGetIntegerValue(item, 0)
            if value < 0:
                continue
            joules[name] = value * scale
        return joules


def _assemble(joules: dict[str, float]) -> SocEnergy | None:
    """Turn per-channel joules into per-subsystem joules.

    Parameters
    ----------
    joules : dict
        Joules by channel name, as the library published them.

    Returns
    -------
    SocEnergy or None
        The subsystems that answered, or ``None`` when the processor did not,
        because a graphics figure alone is not the chip's draw.

    Examples
    --------
    >>> _assemble({"CPU Energy": 2.0, "GPU Energy": 1.0, "DRAM0": 0.5}).compute_joules
    3.0
    >>> _assemble({"GPU Energy": 1.0}) is None
    True
    >>> _assemble({}) is None
    True
    >>> _assemble({"CPU Energy": 0.0, "GPU Energy": 1.0}) is None
    True
    """
    by_domain: dict[str, float] = {}
    used: list[str] = []
    for domain, alternatives in _DOMAIN_CHANNELS.items():
        for names in alternatives:
            if all(name in joules for name in names):
                by_domain[domain] = sum(joules[name] for name in names)
                used.extend(names)
                break
    if not by_domain.get("cpu"):
        # Every Apple chip reports its cores. A sample without them is a sample
        # this package has misread, and half a chip is not a measurement of it.
        # Cores that drew exactly nothing are frozen counters, not idle ones:
        # on macOS 27.2 the power manager's totals stopped moving while the
        # graphics counter beside them kept counting, and 0 W was printed for a
        # processor running flat out.
        return None
    return SocEnergy(
        compute_joules=sum(by_domain.get(domain, 0.0) for domain in _COMPUTE_DOMAINS),
        memory_joules=by_domain.get("memory"),
        by_domain=by_domain,
        channels=tuple(used),
    )
