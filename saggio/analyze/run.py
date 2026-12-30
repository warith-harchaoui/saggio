"""
Running someone else's code, once they have said you may.

Module summary
--------------
The most useful number a cost model can carry is a measured one, and getting it
means executing the repository under study. There is no sandbox here and none is
pretended: the code runs as the user, with the user's permissions, on the user's
machine. That is a real decision with real consequences, so it is the user's to
make, explicitly, once, and it is recorded where they can see and revoke it.

What gets run is chosen to be as safe and as representative as the repository
allows. First choice is a capped slice of the real entry point, because the size
it covers is read from the repository's own configuration and so the fraction is a
fact. Second choice is the repository's own test suite, which was written to be
run and to terminate, but which covers an unknown share of a real workload, so no
completion projection follows from it.

Three failures used to happen quietly and now do not. A capped run that exits
non-zero, usually because the entry point does not take the flag, produces a
warning that says so, and no projection. A run that hits the time limit is
recorded as truncated, with the share of the limit it used, rather than being
presented as a completed slice. And a run taken with the profiler attached says
so, because cProfile charges per call and the inflated wall time it produces is
what every downstream energy, carbon, and money figure gets multiplied by.

Usage example
-------------
>>> from saggio.analyze.run import has_consent
>>> isinstance(has_consent(), bool)
True

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import cProfile  # noqa: F401 - imported for the -m form used in the child command.
import json
import logging
import os
import pstats
import resource
import signal
import subprocess
import sys
import tempfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Final

import os_helper as osh
import platformdirs

from ..i18n import DEFAULT_LANGUAGE, phrase, resolve
from .cpu import CpuShare, CpuShareMeter
from .power import PowerMeter, PowerReading, measure_for

logger = logging.getLogger(__name__)

#: Application name used to locate the consent record.
_APP_NAME: Final[str] = "saggio"

#: File the consent decision is written to, so the user can find and delete it.
CONSENT_FILENAME: Final[str] = "run-consent.json"

#: Keys of the consent wording in ``saggio/data/prompts.yaml``. The text lives
#: there, with its translations, because a person asked to let a third party's
#: program run on their machine has to be able to read what they are agreeing
#: to. It is shown verbatim, because a consent prompt that paraphrases what it
#: is asking for is not consent.
_TERMS_KEY: Final[str] = "prompt.consent.terms"
_WORD_KEY: Final[str] = "prompt.consent.word"

#: What the user is agreeing to, in English. English is the **authored** wording
#: here: a decision is recorded against a digest of it, so rewording a
#: translation revokes nobody's consent and rewording this revokes everybody's.
#: Kept under the name it has had since the first commit.
CONSENT_PROMPT: Final[str] = phrase(_TERMS_KEY, language=DEFAULT_LANGUAGE)

#: The word that grants consent in English, which is accepted whatever language
#: the terms were shown in. Anything else is a refusal, so a stray keypress
#: cannot become a yes — and the deliberateness comes from typing a whole word,
#: not from which language it happens to be in, so somebody who reads the French
#: terms and types the English yes has not pressed a key by accident.
CONSENT_WORD: Final[str] = phrase(_WORD_KEY, language=DEFAULT_LANGUAGE)

#: Default ceiling on a slice, in seconds. Long enough to get past import and
#: warm-up, short enough that nobody's afternoon is spent on it.
DEFAULT_TIMEOUT_SECONDS: Final[float] = 300.0

#: How many functions of the profile to keep. Enough to see where the time goes,
#: few enough to read.
PROFILE_TOP_N: Final[int] = 8


def consent_terms(language: str = DEFAULT_LANGUAGE) -> str:
    """Return what the user is being asked to agree to, in their language.

    Parameters
    ----------
    language : str, optional
        A language tag. One nothing is written in falls back to English, which
        is the one place in this package where falling back matters most: terms
        in a language the reader does not have are better than no terms.

    Returns
    -------
    str
        The wording, verbatim from the translation file.

    Examples
    --------
    >>> consent_terms("fr").startswith("Pour mesurer")
    True
    >>> consent_terms() == CONSENT_PROMPT
    True
    """
    return phrase(_TERMS_KEY, language=language)


def consent_word(language: str = DEFAULT_LANGUAGE) -> str:
    """Return the word that grants consent in a language.

    Parameters
    ----------
    language : str, optional
        A language tag.

    Returns
    -------
    str
        The word, lowercase. :data:`CONSENT_WORD` is accepted as well whatever
        this returns, so a reader of the French terms who types the English yes
        is understood rather than refused.

    Examples
    --------
    >>> consent_word("fr"), consent_word("en")
    ('oui', 'yes')
    """
    return phrase(_WORD_KEY, language=language).strip().lower()


def terms_version() -> str:
    """Return a short digest of the terms a decision is recorded against.

    The digest is taken over the **English** wording whatever language was
    shown, and that is the whole point: a translation reworded for fluency says
    the same thing, so it must not revoke anybody's consent, while an edit to
    the authored terms says something else and must.

    Returns
    -------
    str
        Twelve hexadecimal characters.

    Examples
    --------
    >>> len(terms_version())
    12
    >>> terms_version() == terms_version()
    True
    """
    # SHA-256 by name, never os-helper's default BLAKE2b: the digest is stored
    # in every consent record on disk, which must stay valid.
    return osh.hash_string(CONSENT_PROMPT, size=12, algorithm="sha256")


def consent_path(path: str | Path | None = None) -> Path:
    """Return the file a consent decision is recorded in.

    Parameters
    ----------
    path : str or pathlib.Path or None, optional
        An explicit file to use instead of the per-user one. Every function that
        touches the decision takes this, so a test can point the whole mechanism
        at a temporary directory. Without it, a test that exercised consent would
        silently change what the person running the test had agreed to.

    Returns
    -------
    pathlib.Path
        The file, which may not exist yet, in a directory which may not either.
        :func:`record_consent` makes the directory when it writes; nothing else
        needs it to exist, because a missing file is the same answer as a file
        saying no.

    Notes
    -----
    **This only names the file; it does not create its directory.** It used to,
    which made :func:`has_consent` -- a question, asked on every run of
    downloaded code -- write to disk in order to be answered, and raise
    :class:`PermissionError` where it could not. On a read-only filesystem the
    consent gate therefore failed closed by crashing rather than by reporting
    that nothing had been agreed to. Asking where a decision is recorded is not
    the same act as recording one.

    Examples
    --------
    >>> consent_path().name
    'run-consent.json'
    >>> import os_helper as osh
    >>> with osh.temporary_folder() as folder:
    ...     consent_path(Path(folder) / "decision.json").name
    'decision.json'
    """
    if path is not None:
        return Path(path)
    return Path(platformdirs.user_config_dir(_APP_NAME)) / CONSENT_FILENAME


def has_consent(path: str | Path | None = None) -> bool:
    """Return whether running downloaded code has already been agreed to.

    Parameters
    ----------
    path : str or pathlib.Path or None, optional
        Where the decision is recorded.

    Returns
    -------
    bool
        ``True`` only when a record exists, says yes, **and** says yes to the
        terms as they are worded now. An unreadable or malformed record counts
        as no: consent has to be positively established, never inferred from a
        file nobody could parse. A record from before this field existed counts
        as no for the same reason — it does not say what was agreed to, and
        agreement to an unknown text is not agreement to this one. The cost is
        one extra question, once, on a terminal where there is somebody to ask.

    Examples
    --------
    >>> import os_helper as osh
    >>> with osh.temporary_folder() as folder:
    ...     has_consent(Path(folder) / "decision.json")
    False
    >>> with osh.temporary_folder() as folder:
    ...     written = record_consent(True, Path(folder) / "d.json")
    ...     stale = written.write_text('{"granted": true}', encoding="utf-8")
    ...     has_consent(Path(folder) / "d.json")
    False
    """
    record = consent_record(path)
    return bool(record.get("granted")) and record.get("terms_version") == terms_version()


def consent_record(path: str | Path | None = None) -> dict[str, object]:
    """Return the recorded decision, or an empty mapping.

    Parameters
    ----------
    path : str or pathlib.Path or None, optional
        Where the decision is recorded.

    Returns
    -------
    dict
        What was written, or ``{}`` when there is nothing readable there. Read
        by :func:`has_consent` for the answer and by :func:`require_consent`,
        which also needs to know whether a stale record exists in order to say
        why it is asking again.

    Examples
    --------
    >>> import os_helper as osh
    >>> with osh.temporary_folder() as folder:
    ...     consent_record(Path(folder) / "nothing.json")
    {}
    """
    target = consent_path(path)
    if not osh.file_exists(str(target), check_empty=True):
        return {}
    try:
        record = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return record if isinstance(record, dict) else {}


def record_consent(
    granted: bool, path: str | Path | None = None, *, language: str = DEFAULT_LANGUAGE
) -> Path:
    """Write a consent decision so the question is not asked again.

    Parameters
    ----------
    granted : bool
        What was decided.
    path : str or pathlib.Path or None, optional
        Where to record it.
    language : str, optional
        The language the terms were read in. Recorded so the file says what the
        person actually saw, beside the digest saying which terms those were.

    Returns
    -------
    pathlib.Path
        The file written.

    Examples
    --------
    >>> import json, os_helper as osh
    >>> with osh.temporary_folder() as folder:
    ...     written = record_consent(True, Path(folder) / "decision.json", language="fr")
    ...     granted = has_consent(written)
    ...     record = json.loads(written.read_text(encoding="utf-8"))
    >>> granted, record["language"], record["terms_version"] == terms_version()
    (True, 'fr', True)
    """
    target = consent_path(path)
    osh.make_directory(str(target.parent))
    target.write_text(
        json.dumps(
            {
                "granted": granted,
                "decided_on": date.today().isoformat(),
                "tool": _APP_NAME,
                # What was agreed to, and in what language it was read. Without
                # these, `granted: true` outlives the wording it answered.
                "language": resolve(language),
                "terms_version": terms_version(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return target


def require_consent(
    prompt: Callable[[str], str] = input,
    *,
    path: str | Path | None = None,
    interactive: bool | None = None,
    language: str = DEFAULT_LANGUAGE,
) -> bool:
    """Ask for consent once, record the answer, and return it.

    Parameters
    ----------
    prompt : callable, optional
        Reads the answer; injectable so a test never blocks on a terminal.
    path : str or pathlib.Path or None, optional
        Where the decision is recorded.
    interactive : bool or None, optional
        Whether there is a terminal to ask on. Detected when not given.
    language : str, optional
        The language to show the terms in. Somebody who cannot read the terms
        has not been asked, so this is the one translation in the package that
        is not a convenience.

    Returns
    -------
    bool
        Whether running downloaded code is permitted. A session with no terminal
        is refused rather than defaulted: consent cannot be inferred from silence,
        and a build server must never be able to agree on a person's behalf.

    Examples
    --------
    >>> import contextlib, io, os_helper as osh
    >>> with osh.temporary_folder() as folder, contextlib.redirect_stdout(io.StringIO()):
    ...     decision = Path(folder) / "decision.json"
    ...     refused = require_consent(lambda _: "no", path=decision, interactive=True)
    ...     granted = require_consent(lambda _: "yes", path=decision, interactive=True)
    >>> refused, granted
    (False, True)
    >>> with osh.temporary_folder() as folder, contextlib.redirect_stdout(io.StringIO()):
    ...     french = require_consent(
    ...         lambda _: "oui", path=Path(folder) / "d.json", interactive=True, language="fr"
    ...     )
    >>> french
    True
    >>> with osh.temporary_folder() as folder:
    ...     silent = require_consent(path=Path(folder) / "d.json", interactive=False)
    >>> silent
    False
    """
    if has_consent(path):
        return True
    at_a_terminal = (
        interactive if interactive is not None else bool(sys.stdin and sys.stdin.isatty())
    )
    if not at_a_terminal:
        logger.error(phrase("prompt.consent.no_terminal", language=language))
        return False
    recorded = consent_record(path)
    if recorded.get("granted"):
        # Granted, but not to these words — either because the terms were edited
        # since, or because the record predates saying which terms it answered.
        # Saying which of the two it is matters: announcing a change that did not
        # happen is a sentence nobody established, and saying nothing at all
        # reads as a tool that forgot the answer.
        changed = "changed" if recorded.get("terms_version") else "unversioned"
        print(
            phrase(f"prompt.consent.{changed}", language=language).format(path=consent_path(path))
        )
    print(consent_terms(language))
    word = consent_word(language)
    answer = prompt(phrase("prompt.consent.ask", language=language).format(word=repr(word)))
    granted = answer.strip().lower() in {word, CONSENT_WORD}
    record_consent(granted, path, language=language)
    if not granted:
        logger.info(phrase("prompt.consent.declined", language=language))
    return granted


@dataclass(frozen=True, slots=True)
class ProfileEntry:
    """One function the profiler found time in.

    Parameters
    ----------
    function : str
        ``file:line(name)`` as the profiler spells it.
    cumulative_seconds : float
        Time spent in the function and everything it called.
    calls : int
        How many times it was called.

    Examples
    --------
    >>> ProfileEntry("m.py:1(f)", 0.5, 3).calls
    3
    """

    function: str
    cumulative_seconds: float
    calls: int

    def to_mapping(self) -> dict[str, Any]:
        """Serialize the entry for the model's measurement block.

        Returns
        -------
        dict
            A mapping with the function, its cumulative seconds, and its calls.

        Examples
        --------
        >>> sorted(ProfileEntry("f", 1.0, 1).to_mapping())
        ['calls', 'cumulative_seconds', 'function']
        """
        return {
            "function": self.function,
            "cumulative_seconds": round(self.cumulative_seconds, 4),
            "calls": self.calls,
        }


@dataclass(slots=True)
class SliceResult:
    """What happened when a slice of the repository was run.

    Parameters
    ----------
    command : tuple of str
        Exactly what was executed.
    exit_code : int
        What it returned. Non-zero means the numbers describe a failed run, and
        nothing may be projected from them.
    wall_seconds : float
        How long it took.
    cpu_seconds : float or None
        Processor time this side of the fence, where the platform reports it.
    power : PowerReading
        What the machine drew, measured or not.
    truncated : bool
        Whether the time limit stopped it.
    fraction_completed : float or None
        The share of a whole run it covered, when that is known from the
        repository's own configuration. ``None`` for a test-suite slice, which
        covers an unknown share and therefore licenses no projection.
    hot_path : tuple of ProfileEntry
        Where the time went.
    warnings : tuple of str
        Everything a reader needs to know to interpret the numbers above.
    baseline : PowerReading or None
        What the machine drew in the moments before the slice started, when
        anything here measures power at all. A counter measures the machine, not
        the program, so without this the browser, the indexer, and the other
        tenant are all charged to the slice.
    cpu_share : CpuShare or None
        The slice's share of all the processor work the machine did while it
        ran. The second answer to the same question the baseline answers, and
        the one that does not assume the rest of the machine kept still.

    Examples
    --------
    >>> SliceResult(command=("true",), exit_code=0, wall_seconds=0.1,
    ...             power=PowerReading(None, None, "n/a")).succeeded()
    True
    """

    command: tuple[str, ...]
    exit_code: int
    wall_seconds: float
    power: PowerReading
    cpu_seconds: float | None = None
    truncated: bool = False
    fraction_completed: float | None = None
    hot_path: tuple[ProfileEntry, ...] = field(default_factory=tuple)
    warnings: tuple[str, ...] = field(default_factory=tuple)
    baseline: PowerReading | None = None
    cpu_share: CpuShare | None = None

    def marginal_watts(self) -> float | None:
        """Return what the slice added to the machine's draw, or ``None``.

        Returns
        -------
        float or None
            The measured total minus the measured baseline, or ``None`` when
            either was not measured, or when the subtraction came out negative
            — which means the machine grew *quieter* while the slice ran, so the
            baseline was never the slice's floor and the difference is not the
            slice's cost.

        Examples
        --------
        >>> quiet = PowerReading(10.0, 10.0, "idle")
        >>> busy = PowerReading(60.0, 60.0, "run")
        >>> SliceResult(("x",), 0, 1.0, busy, baseline=quiet).marginal_watts()
        50.0
        >>> SliceResult(("x",), 0, 1.0, quiet, baseline=busy).marginal_watts() is None
        True
        >>> SliceResult(("x",), 0, 1.0, busy).marginal_watts() is None
        True
        """
        if self.power.watts is None or self.baseline is None or self.baseline.watts is None:
            return None
        difference = self.power.watts - self.baseline.watts
        return difference if difference > 0.0 else None

    def cores_busy(self) -> float | None:
        """Return how many cores the slice kept busy on average, or ``None``.

        Processor-seconds over wall-clock seconds. Near one, the run did one
        thing at a time; near the machine's core count, it used the whole chip.
        It is the measured answer to the question a cross-machine projection
        otherwise has to assume, which is why
        :func:`~saggio.estimate.extrapolate.project_to_processor` takes it.

        Returns
        -------
        float or None
            Cores busy on average, or ``None`` when the platform did not report
            processor time or the run was too short to divide by.

        Examples
        --------
        >>> SliceResult(("x",), 0, 10.0, PowerReading(None, None, ""),
        ...             cpu_seconds=40.0).cores_busy()
        4.0
        >>> SliceResult(("x",), 0, 10.0, PowerReading(None, None, "")).cores_busy() is None
        True
        """
        if self.cpu_seconds is None or self.wall_seconds <= 0.0:
            return None
        return self.cpu_seconds / self.wall_seconds

    def succeeded(self) -> bool:
        """Return whether the slice ran to a clean finish.

        Returns
        -------
        bool
            ``True`` when it exited zero and was not cut short.

        Examples
        --------
        >>> SliceResult(("x",), 1, 1.0, PowerReading(None, None, "")).succeeded()
        False
        """
        return self.exit_code == 0 and not self.truncated

    def may_project(self) -> bool:
        """Return whether a whole-run projection may be made from this slice.

        Returns
        -------
        bool
            ``True`` only when the run finished cleanly and covered a share of the
            work that was read from a file rather than guessed.

        Examples
        --------
        >>> SliceResult(("x",), 0, 1.0, PowerReading(None, None, ""),
        ...             fraction_completed=0.01).may_project()
        True
        """
        return self.succeeded() and self.fraction_completed is not None

    def attributed_watts(self) -> float | None:
        """Return the processor's measured draw times this slice's share of it.

        The other way of separating a run from the machine it ran on. Where
        :meth:`marginal_watts` subtracts a floor and assumes the rest of the
        machine held still, this multiplies by the share of the processor work
        the slice actually did, and assumes instead that the draw divides the
        way the work does.

        Neither assumption is free, which is why both numbers are reported:
        where they agree, the answer is robust to either being wrong, and where
        they disagree the disagreement is the finding.

        A share of *processor* work may only price *processor* energy. Where the
        machine publishes its subsystems apart — every Apple Silicon chip does,
        and Linux does when the graphics driver answers — the processor's own
        figure is used. Where it publishes one number covering an accelerator,
        there is nothing to apply the share to: a run that keeps a GPU busy on
        almost no processor time would be attributed almost none of a draw that
        was mostly the GPU's.

        Returns
        -------
        float or None
            Watts attributed to the slice, or ``None`` when nothing measured the
            power, no share was established, or the only figure available covers
            hardware this share says nothing about.

        Examples
        --------
        A reading that names its subsystems is attributed on the processor's:

        >>> split = PowerReading(60.0, 60.0, "soc", by_domain={"cpu": 40.0, "gpu": 20.0})
        >>> half = CpuShare(share=0.5, run_seconds=1.0, machine_seconds=2.0)
        >>> SliceResult(("x",), 0, 1.0, split, cpu_share=half).attributed_watts()
        20.0

        A processor-only reading is attributed whole:

        >>> package = PowerReading(60.0, 60.0, "processor package")
        >>> SliceResult(("x",), 0, 1.0, package, cpu_share=half).attributed_watts()
        30.0

        And one number covering an accelerator is refused:

        >>> both = PowerReading(60.0, 60.0, "processor package and accelerator board")
        >>> SliceResult(("x",), 0, 1.0, both, cpu_share=half).attributed_watts() is None
        True
        """
        if self.cpu_share is None or self.cpu_share.share is None:
            return None
        share = float(self.cpu_share.share)
        processor = self.power.by_domain.get("cpu")
        if processor is not None:
            return processor * share
        if self.power.watts is None:
            return None
        scope = (self.power.scope or "").lower()
        if any(word in scope for word in ("accelerator", "graphics", "gpu")):
            return None
        return self.power.watts * share

    def attributed_scope(self) -> str | None:
        """Return what the attributed figure covers, or ``None`` when there is none.

        Returns
        -------
        str or None
            One phrase naming the hardware the attributed watts are about, so a
            reader never has to assume it is the same hardware the total covers.

        Examples
        --------
        >>> split = PowerReading(60.0, 60.0, "soc", by_domain={"cpu": 40.0})
        >>> half = CpuShare(share=0.5, run_seconds=1.0, machine_seconds=2.0)
        >>> SliceResult(("x",), 0, 1.0, split, cpu_share=half).attributed_scope()
        'the processor cores alone, which is the only part a share of processor work can price'
        """
        if self.attributed_watts() is None:
            return None
        if "cpu" in self.power.by_domain:
            return (
                "the processor cores alone, which is the only part a share of "
                "processor work can price"
            )
        return "the measured scope, which covers no accelerator"

    def to_mapping(self) -> dict[str, Any]:
        """Serialize the result for the model's measurement block.

        Returns
        -------
        dict
            Plain values and prose. The costs themselves become quantities
            elsewhere; this block records how they were obtained.

        Examples
        --------
        >>> "command" in SliceResult(("x",), 0, 1.0, PowerReading(None, None, "")).to_mapping()
        True
        """
        mapping: dict[str, Any] = {
            # A cost model is committed and shared, so the recorded command names
            # the user's home as ~ rather than spelling it out.
            "command": [osh.path_without_home(part) for part in self.command],
            "exit_code": self.exit_code,
            "measured_on": date.today().isoformat(),
            "power_scope": self.power.scope,
        }
        if self.power.sources:
            # Which counters answered, so a reader comparing two models can see
            # whether they are comparing the same hardware boundary.
            mapping["power_sources"] = list(self.power.sources)
        if self.cpu_seconds is not None:
            mapping["cpu_seconds"] = round(self.cpu_seconds, 4)
        if self.fraction_completed is not None:
            # What every projection built from this slice divides by. The slice
            # knew it, the projections used it, and the file kept only the
            # sentence saying so.
            mapping["fraction_completed"] = self.fraction_completed
        if self.baseline is not None and self.baseline.watts is not None:
            # Diagnostic context, like cpu_seconds: the power that prices the run
            # is the scenario's quantity, and this is the floor it was measured
            # above, so a reader can see how much of it was the machine itself.
            mapping["idle_watts"] = round(self.baseline.watts, 2)
            marginal = self.marginal_watts()
            if marginal is not None:
                mapping["marginal_watts"] = round(marginal, 2)
                mapping["power_note"] = baseline_note(self.baseline.watts, marginal)
        if self.power.by_domain:
            # Watts per subsystem, each read from its own counter. Diagnostic
            # context like the rest of this block, and the only split in a report
            # that is measured rather than modeled.
            mapping["power_by_domain"] = {
                domain: round(value, 3) for domain, value in self.power.by_domain.items()
            }
        if self.cpu_share is not None:
            share = self.cpu_share.to_mapping()
            if share:
                mapping["cpu_share"] = share
            attributed = self.attributed_watts()
            if attributed is not None:
                mapping["attributed_watts"] = round(attributed, 2)
                mapping["attributed_scope"] = self.attributed_scope()
        if self.truncated:
            mapping["truncated"] = True
        if self.hot_path:
            mapping["hot_path"] = [entry.to_mapping() for entry in self.hot_path]
        if self.warnings:
            mapping["warnings"] = list(self.warnings)
        return mapping


def _children_cpu_seconds() -> float | None:
    """Return the processor time all reaped children have used so far.

    Returns
    -------
    float or None
        User plus system seconds from ``RUSAGE_CHILDREN``, or ``None`` where
        the platform does not report it. Two readings bracket one child's run
        because the counter only advances when a child is reaped.

    Examples
    --------
    >>> value = _children_cpu_seconds()
    >>> value is None or value >= 0.0
    True
    """
    if resource is None:
        return None
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return float(usage.ru_utime + usage.ru_stime)


def _end_process_tree(child: subprocess.Popen[Any], grouped: bool) -> None:
    """Stop a timed-out slice and everything it spawned.

    ``subprocess``'s own timeout kills one PID. A training script that forked
    dataloader workers, or a server the entry point started, would survive the
    "slice was stopped" warning and keep running as the user indefinitely.

    Parameters
    ----------
    child : subprocess.Popen
        The direct child.
    grouped : bool
        Whether the child was started as its own session, in which case the
        whole process group is signaled; otherwise only the child can be.
    """
    if grouped:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):  # pragma: no cover - races with exit.
            child.kill()
    else:  # pragma: no cover - non-POSIX fallback.
        child.kill()
    try:
        child.wait(timeout=5)
    except subprocess.TimeoutExpired:  # pragma: no cover - kernel refused the kill.
        pass


def _stderr_tail(sink: Any, lines: int = 3) -> list[str]:
    """Return the last few lines of a spooled stderr file.

    Parameters
    ----------
    sink : file object
        The temporary file the child's stderr was written to.
    lines : int, optional
        How many lines to keep.

    Returns
    -------
    list of str
        The tail, decoded leniently. Only the last few kilobytes are read, so a
        workload that logged gigabytes costs nothing here.
    """
    sink.flush()
    size = sink.seek(0, os.SEEK_END)
    sink.seek(max(0, size - 8192))
    text = sink.read().decode("utf-8", errors="replace")
    return text.strip().splitlines()[-lines:]


def _is_python_command(command: Sequence[str]) -> bool:
    """Return whether a command runs a Python interpreter.

    Parameters
    ----------
    command : sequence of str
        The command to inspect.

    Returns
    -------
    bool
        ``True`` when the first word is a Python interpreter.

    Examples
    --------
    >>> _is_python_command([sys.executable, "-m", "pytest"])
    True
    >>> _is_python_command(["make", "test"])
    False
    """
    return bool(command) and Path(command[0]).name.lower().startswith("python")


def _can_profile(command: Sequence[str]) -> bool:
    """Return whether the profiler can wrap this command.

    ``cProfile`` run as a module takes a script path or ``-m module``, and nothing
    else. It has no ``-c``, so wrapping ``python -c "..."`` turns a working
    command into a usage error from a tool the user never asked for, and the
    measurement describes a failure that this package caused.

    Parameters
    ----------
    command : sequence of str
        The command to inspect.

    Returns
    -------
    bool
        ``True`` when the command is a Python script or module invocation.

    Examples
    --------
    >>> _can_profile([sys.executable, "-m", "pytest", "-q"])
    True
    >>> _can_profile([sys.executable, "train.py"])
    True
    >>> _can_profile([sys.executable, "-c", "print(1)"])
    False
    >>> _can_profile([sys.executable])
    False
    >>> _can_profile(["make", "test"])
    False
    """
    if not _is_python_command(command) or len(command) < 2:
        return False
    first = command[1]
    if first == "-m":
        return len(command) > 2
    # An interpreter flag other than -m leaves nothing for cProfile to open:
    # -c takes source on the command line, - reads standard input, and the rest
    # (-i, -O, -u) change how the interpreter runs rather than what it runs.
    return not first.startswith("-")


def _profiled_command(command: Sequence[str], profile_path: Path) -> list[str]:
    """Rewrite a Python command so the profiler wraps it.

    Parameters
    ----------
    command : sequence of str
        The original command, known to start with this interpreter.
    profile_path : pathlib.Path
        Where the profiler should write its statistics.

    Returns
    -------
    list of str
        The rewritten command.

    Examples
    --------
    >>> _profiled_command([sys.executable, "-m", "pytest"], Path("/tmp/p.prof"))[1:4]
    ['-m', 'cProfile', '-o']
    """
    return [command[0], "-m", "cProfile", "-o", str(profile_path), *command[1:]]


def _read_profile(profile_path: Path, *, top: int = PROFILE_TOP_N) -> tuple[ProfileEntry, ...]:
    """Read the profiler's output and return where the time went.

    Parameters
    ----------
    profile_path : pathlib.Path
        The statistics file the child wrote.
    top : int, optional
        How many functions to keep.

    Returns
    -------
    tuple of ProfileEntry
        The heaviest functions by cumulative time, or an empty tuple when the
        file is missing, empty, or unreadable. An empty file is the normal outcome
        when the child crashed before the profiler could flush, so it is not
        treated as an error: the run's own numbers are still good.

    Examples
    --------
    >>> _read_profile(Path("/nonexistent.prof"))
    ()
    """
    if not osh.file_exists(str(profile_path), check_empty=True):
        return ()
    try:
        stats = pstats.Stats(str(profile_path))
    except (OSError, ValueError, EOFError, TypeError):
        return ()
    entries: list[ProfileEntry] = []
    for function, record in stats.stats.items():  # type: ignore[attr-defined]
        calls, _, _, cumulative = record[0], record[1], record[2], record[3]
        filename, line, name = function
        entries.append(
            ProfileEntry(
                function=f"{Path(str(filename)).name}:{line}({name})",
                cumulative_seconds=float(cumulative),
                calls=int(calls),
            )
        )
    entries.sort(key=lambda entry: entry.cumulative_seconds, reverse=True)
    return tuple(entries[:top])


#: How long to watch the machine before the slice starts, so that what the slice
#: added can be told apart from what the machine was already drawing. One second
#: is long enough for a counter difference to mean something and short enough to
#: disappear next to any run worth measuring. Zero skips it.
DEFAULT_BASELINE_SECONDS: Final[float] = 1.0

#: Said when the machine was already drawing a large share of what it drew during
#: the run. Not an error — a laptop with a browser open is a normal place to
#: measure — but the total stops being a figure about the slice at that point.
_BUSY_MACHINE_WARNING: Final[str] = (
    "The machine was already drawing {idle:.1f} W before the slice started, "
    "against {total:.1f} W while it ran, so most of the measured power was not "
    "this slice's. The difference, {marginal:.1f} W, is what the slice added if "
    "nothing else changed in between; measure on a quiet machine if the total is "
    "what you need."
)

#: Said when the two ways of separating a run from its machine disagree by more
#: than this. Below it they corroborate each other; above it, one of their two
#: assumptions is wrong and the reader has to know which figures are in play.
_ATTRIBUTION_DISAGREEMENT: Final[float] = 1.5

#: Said when they do disagree. Both numbers appear, because the useful output of
#: two methods that disagree is the pair, not a pick.
_DISAGREEMENT_NOTE: Final[str] = (
    "Two ways of separating this slice from the machine it ran on disagree: "
    "subtracting the idle baseline gives {marginal:.1f} W, and attributing the "
    "measured draw by the slice's {share:.0%} share of the machine's processor work "
    "gives {attributed:.1f} W. The first assumes the rest of the machine held still, "
    "the second that the draw divides the way the work does; on a busy machine the "
    "second is usually the better of the two. Treat them as the ends of a bracket."
)


def baseline_note(idle: float, marginal: float) -> str:
    """Return the sentence a baseline and a slice put beside each other.

    It is a function rather than a format call at one site because a committed
    model carries the sentence and a contract test has to be able to ask what
    the sentence *would* say about that model's own numbers. A sentence stored
    beside the figures it describes, with nothing comparing the two, is the
    shape every prose fault in this repository has had.

    Parameters
    ----------
    idle : float
        What the machine drew before the slice started.
    marginal : float
        What the slice added, which is the subtraction this sentence is about.

    Returns
    -------
    str
        One sentence, with the assumption the subtraction rests on.

    Examples
    --------
    >>> baseline_note(13.83, 3.61).startswith("Machine at rest before the slice: 13.8 W")
    True
    """
    return _BASELINE_NOTE.format(idle=idle, marginal=marginal)


#: Said whenever a baseline was taken, because subtracting it assumes something
#: that nobody checked: that the rest of the machine kept doing what it was doing.
_BASELINE_NOTE: Final[str] = (
    "Machine at rest before the slice: {idle:.1f} W. Subtracting it gives "
    "{marginal:.1f} W as the slice's own draw, which holds only if the rest of "
    "the machine did the same thing during the run as it did just before it."
)


def run_slice(
    command: Sequence[str],
    *,
    working_directory: str | Path | None = None,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    fraction_completed: float | None = None,
    profile: bool = True,
    baseline_seconds: float = DEFAULT_BASELINE_SECONDS,
) -> SliceResult:
    """Run a command, time it, measure what it drew, and see where the time went.

    Parameters
    ----------
    command : sequence of str
        What to run. Passed as a list, never through a shell.
    working_directory : str or pathlib.Path or None, optional
        Where to run it; defaults to the current directory.
    timeout_seconds : float, optional
        How long to allow before stopping it.
    fraction_completed : float or None, optional
        The share of a whole run this covers, when it is known from the
        repository's own configuration.
    profile : bool, optional
        Whether to wrap a Python command in the profiler.
    baseline_seconds : float, optional
        How long to watch the machine before starting, so that what the slice
        added can be told apart from what the machine was already drawing. A
        counter measures the machine rather than the program, and on a laptop
        with a browser open most of what it reports was never the slice's. Zero
        skips the baseline and the run is reported without a floor.

    Returns
    -------
    SliceResult
        Everything the run established, including why any of it should be
        distrusted.

    Raises
    ------
    FileNotFoundError
        If the command's program does not exist, which is a caller error rather
        than a property of the run.

    Examples
    --------
    >>> result = run_slice([sys.executable, "-c", "pass"], profile=False)
    >>> result.exit_code, result.succeeded()
    (0, True)
    """
    warnings: list[str] = []
    command = tuple(str(part) for part in command)
    workdir = str(working_directory) if working_directory is not None else None

    with osh.temporary_filename(suffix=".prof", delete=True) as profile_file:
        profile_path = Path(profile_file)
        wrap = profile and _can_profile(command)
        to_run = _profiled_command(command, profile_path) if wrap else list(command)
        if profile and not wrap:
            warnings.append(
                "No function-level profile was taken: the profiler can only wrap a "
                "Python script or a `-m module` invocation. The totals below are "
                "unaffected."
            )

        if wrap:
            # The wall-clock time below is of the *profiled* process. cProfile
            # charges per function call, which roughly doubles a call-heavy
            # workload, and that runtime is what every energy, carbon, and money
            # figure downstream is multiplied by. Saying so is the difference
            # between a measurement and an overstatement nobody can see.
            warnings.append(
                "The runtime below was measured with the function-level profiler "
                "attached. cProfile charges per call, so a call-heavy workload can "
                "take close to twice as long under it, and every cost derived from "
                "this runtime inherits that. Treat it as an upper bound, and measure "
                "again with --no-profile for the figure a cost model should carry."
            )

        # Taken before the meter, and before the child exists, so that nothing
        # of the slice is inside it. Anything else on the machine still is,
        # which is the point: that is the floor the run has to be read against.
        baseline = measure_for(baseline_seconds) if baseline_seconds > 0.0 else None

        meter = PowerMeter.start()
        # Started beside the power meter and before the child, so the window the
        # two of them cover is the same window.
        cpu_meter = CpuShareMeter.start()
        truncated = False
        # The child runs as its own session on POSIX so a timeout can end the
        # whole tree it may have forked, not just the direct child. Its stdout
        # is discarded (nothing reads it, and buffering a chatty training loop
        # in this process's memory could OOM the auditor); stderr spools to
        # disk, of which only the tail is kept.
        grouped = os.name == "posix"
        cpu_before = _children_cpu_seconds()
        with tempfile.TemporaryFile() as err_sink, osh.wall_timer() as wall:
            child = subprocess.Popen(  # noqa: S603 - the command is a list, never a shell.
                to_run,
                cwd=workdir,
                stdout=subprocess.DEVNULL,
                stderr=err_sink,
                start_new_session=grouped,
            )
            try:
                child.wait(timeout=timeout_seconds)
                exit_code = child.returncode
                stderr_tail = _stderr_tail(err_sink)
            except subprocess.TimeoutExpired:
                truncated = True
                exit_code = -1
                stderr_tail = []
                _end_process_tree(child, grouped)
        seconds = float(wall["seconds"])
        cpu_after = _children_cpu_seconds()
        cpu_seconds = (
            cpu_after - cpu_before if cpu_before is not None and cpu_after is not None else None
        )
        reading = meter.stop(seconds=seconds)
        hot_path = _read_profile(profile_path) if wrap else ()

    if truncated:
        warnings.append(
            f"The slice hit the {timeout_seconds:g}-second limit and was stopped. "
            "The numbers describe the part that ran, not a completed slice, so no "
            "whole-run projection follows from them."
        )
    elif exit_code != 0:
        detail = f" Last output: {' / '.join(stderr_tail)}" if stderr_tail else ""
        warnings.append(
            f"The slice exited {exit_code}. The numbers describe a failed run and "
            f"must not be projected.{detail}"
        )
        if fraction_completed is not None:
            warnings.append(
                "A completed fraction was known for this command, but the run failed, "
                "so no whole-run projection was made. The usual cause is an entry "
                "point that does not accept the flag the slice was capped with; run "
                "the command by hand to see."
            )

    cpu_share = cpu_meter.stop(run_cpu_seconds=cpu_seconds)

    if not reading.measured():
        warnings.append(reading.scope)

    if baseline is not None and baseline.measured() and reading.measured():
        idle, total = float(baseline.watts or 0.0), float(reading.watts or 0.0)
        if idle >= total:
            # The machine grew quieter while the slice ran, so whatever else was
            # busy stopped. Subtracting that would credit the slice for somebody
            # else's work ending, so nothing is subtracted and the reader is told.
            warnings.append(
                f"The machine drew {idle:.1f} W before the slice and {total:.1f} W "
                "during it, so it grew quieter while the slice ran. Whatever else "
                "was busy stopped, the baseline was never this slice's floor, and "
                "no marginal figure follows from it."
            )
        elif idle > total / 2.0:
            # Half is the line where the total stops being a figure about the
            # slice and starts being a figure about the machine it was taken on.
            warnings.append(
                _BUSY_MACHINE_WARNING.format(idle=idle, total=total, marginal=total - idle)
            )
    # Where both answers exist, say so when they disagree. Two methods that
    # agree make the figure robust to either assumption being wrong; two that
    # disagree are a finding, and hiding one of them would waste it.
    so_far = SliceResult(
        command=tuple(command),
        exit_code=exit_code,
        wall_seconds=seconds,
        power=reading,
        baseline=baseline,
        cpu_share=cpu_share,
    )
    both = (so_far.marginal_watts(), so_far.attributed_watts())
    if all(value is not None and value > 0.0 for value in both):
        low, high = sorted(float(value) for value in both)  # type: ignore[arg-type]
        if high / low > _ATTRIBUTION_DISAGREEMENT:
            warnings.append(
                _DISAGREEMENT_NOTE.format(
                    marginal=so_far.marginal_watts(),
                    share=float(cpu_share.share or 0.0),
                    attributed=so_far.attributed_watts(),
                )
            )

    return SliceResult(
        command=command,
        exit_code=exit_code,
        wall_seconds=seconds,
        power=reading,
        cpu_seconds=cpu_seconds,
        cpu_share=cpu_share,
        truncated=truncated,
        fraction_completed=fraction_completed if exit_code == 0 and not truncated else None,
        hot_path=hot_path,
        warnings=tuple(warnings),
        baseline=baseline,
    )


def run_scaling_series(
    ladder: Sequence[tuple[Sequence[str], float, float]],
    *,
    working_directory: str | Path | None = None,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    baseline_seconds: float = DEFAULT_BASELINE_SECONDS,
) -> tuple[tuple[float, SliceResult], ...]:
    """Run each rung of a ladder and return what each size cost in time.

    A scaling series exists to answer one question — does the work grow in
    proportion to the job — and everything about how it runs follows from that.

    The profiler is off, and not as an option. ``cProfile`` charges per call, so
    a profiled run's wall time is inflated by an amount that grows with the
    calls; the inflation partly cancels in an exponent and does not cancel at
    all in the coefficient, and a series where some rungs were profiled and
    others were not would produce a curve that is about the profiler. Off for
    every rung is the only setting with a defensible meaning, and the hot path
    is read from the primary slice anyway.

    The baseline is taken once, before the first rung, rather than before each.
    The rungs run back to back on the same machine within seconds of each other,
    so a fresh baseline per rung measures the same idle three times and charges
    three seconds for it.

    Rungs are run smallest first, so a repository that cannot finish the largest
    one inside the time limit still returns the rungs that did finish, and a
    ladder that is going to be hopeless is hopeless quickly.

    Parameters
    ----------
    ladder : sequence of tuple
        ``(command, fraction, size)`` triples, as built by
        :func:`saggio.analyze.static.scaling_ladder`. Only the command and the
        size are used here; the fraction travels with the result for the caller.
    working_directory : str or pathlib.Path or None, optional
        Where to run them.
    timeout_seconds : float, optional
        How long to allow *each* rung. A rung that hits the limit is truncated,
        and a truncated rung is dropped from the series rather than reported as
        a run of its intended size, because its duration is the limit rather
        than the work.
    baseline_seconds : float, optional
        How long to watch the machine before the first rung.

    Returns
    -------
    tuple of tuple
        One ``(size, SliceResult)`` pair per rung that ran to completion,
        smallest first. A rung that failed or was truncated is left out, so the
        caller may receive fewer pairs than there were rungs — or none — and the
        fit refuses on its own when too few survive.

    Examples
    --------
    >>> run_scaling_series([])
    ()
    """
    collected: list[tuple[float, SliceResult]] = []
    for index, (command, fraction, size) in enumerate(ladder):
        result = run_slice(
            command,
            working_directory=working_directory,
            timeout_seconds=timeout_seconds,
            fraction_completed=fraction,
            profile=False,
            baseline_seconds=baseline_seconds if index == 0 else 0.0,
        )
        if result.succeeded() and not result.truncated:
            collected.append((float(size), result))
        else:
            logger.info(
                f"Scaling rung of size {size:g} did not complete "
                f"(exit {result.exit_code}, truncated={result.truncated}); "
                "it is left out of the fit."
            )
    return tuple(collected)
