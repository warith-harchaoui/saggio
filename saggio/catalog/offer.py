"""
Offering a local catalog row to the public catalog.

Module summary
--------------
``saggio catalog add`` writes a row to the user's overlay, where it works at
once. Offering it upstream used to mean copying it by hand into the matching
file under ``saggio/data/``. :func:`offer_row` does that copy in a git checkout
of saggio: it inserts the row as text, so the file's comments survive, checks
that the file still parses to the same row, then commits it on a branch of its
own. The commit carries the user's own git identity; nothing here sets one.

Pushing is a separate, explicit act. Only ``submit=True`` pushes the branch and
opens the pull request through the ``gh`` command-line tool.

Usage example
-------------
>>> import os_helper as osh, pathlib
>>> with osh.temporary_folder() as folder:
...     try:
...         offer_row("gpu", "NOPE", pathlib.Path(folder), overlay=pathlib.Path(folder))
...     except ValueError as exc:
...         "NOPE" in str(exc)
True

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import os_helper as osh
import yaml

from ..i18n import say
from .registry import SECTION_OF_KIND, _read_yaml, overlay_directory, require_provenance

logger = logging.getLogger(__name__)

#: Seconds a git or gh call may take before it is abandoned. A push over a slow
#: link is the longest of them.
_GIT_TIMEOUT_SECONDS = 120.0


@dataclass(frozen=True)
class Offer:
    """What :func:`offer_row` did, for the caller to report.

    Attributes
    ----------
    branch : str
        The branch holding the commit.
    path : pathlib.Path
        The catalog file the row was inserted into.
    commit : str
        The commit's hash.
    pull_request : str or None
        The pull request's address when it was submitted, else ``None``.
    """

    branch: str
    path: Path
    commit: str
    pull_request: str | None = None


def _overlay_row(kind: str, key: str, overlay: Path) -> dict[str, Any]:
    """Return the overlay row ``key`` of ``kind``, refusing one that is not there."""
    catalog_name, section = SECTION_OF_KIND[kind]
    rows = _read_yaml(overlay / f"{catalog_name}.yaml").get(section)
    for row in rows if isinstance(rows, list) else []:
        if isinstance(row, dict) and str(row.get("key")) == key:
            return row
    raise ValueError(say("catalog.offer.not_in_overlay", kind=kind, key=key))


def branch_name(kind: str, key: str) -> str:
    """Return the branch an offered row is committed on.

    Examples
    --------
    >>> branch_name("gpu", "H200 NVL")
    'catalog/gpu-h200-nvl'
    """
    slug = re.sub(r"[^a-z0-9.]+", "-", key.lower()).strip("-.")
    return f"catalog/{kind}-{slug or 'row'}"


def insert_row(text: str, section: str, row: dict[str, Any]) -> str:
    r"""Return ``text`` with ``row`` appended to the list under ``section:``.

    The row goes in as text, at the end of the section's list, so every comment
    in the file stays where it was. A file rewritten by a YAML dumper would lose
    them all, and the bundled catalogs explain their numbers in comments.

    Parameters
    ----------
    text : str
        The catalog file's text.
    section : str
        The top-level key whose list receives the row.
    row : dict
        The row to append.

    Returns
    -------
    str
        The new text.

    Raises
    ------
    ValueError
        When the file has no such section.

    Examples
    --------
    >>> print(insert_row("gpus:\n  - key: A\n# end\n", "gpus", {"key": "B"}), end="")
    gpus:
      - key: A
      - key: B
    # end
    """
    lines = text.splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines) if line.rstrip() == f"{section}:"), None)
    if start is None:
        raise ValueError(say("catalog.offer.no_section", section=section))
    end = start + 1
    last_item = start
    while end < len(lines):
        line = lines[end]
        if line.strip() and not line.startswith((" ", "#")):
            break
        if line.startswith(" ") and line.strip():
            last_item = end
        end += 1
    dumped = yaml.safe_dump([row], sort_keys=False, allow_unicode=True, width=100)
    block = "".join(f"  {line}" if line.strip() else line for line in dumped.splitlines(True))
    if lines and not lines[last_item].endswith("\n"):
        lines[last_item] += "\n"
    return "".join(lines[: last_item + 1]) + block + "".join(lines[last_item + 1 :])


def _git(checkout: Path, *arguments: str) -> str:
    """Run one git command in ``checkout`` and return its output, or raise."""
    return _run(["git", *arguments], checkout)


def _run(argv: list[str], checkout: Path) -> str:
    """Run ``argv`` in ``checkout``; a failure raises with the tool's last line."""
    try:
        done = osh.system(argv, check_exitcode=False, cwd=checkout, timeout=_GIT_TIMEOUT_SECONDS)
    except FileNotFoundError as exc:
        raise RuntimeError(say("catalog.offer.no_tool", tool=argv[0])) from exc
    if done["code"] != 0:
        detail = (done["err"] or done["out"] or "").strip().splitlines()[-1:] or ["no output"]
        raise RuntimeError(
            say("catalog.offer.tool_failed", command=" ".join(argv[:2]), detail=detail[0])
        )
    return str(done["out"]).strip()


def offer_row(
    kind: str,
    key: str,
    checkout: Path,
    *,
    overlay: Path | None = None,
    submit: bool = False,
) -> Offer:
    """Commit an overlay row into a git checkout of saggio, on its own branch.

    Parameters
    ----------
    kind : str
        A row kind from :data:`~saggio.catalog.registry.SECTION_OF_KIND`.
    key : str
        The row's key in the overlay.
    checkout : pathlib.Path
        A git working tree of saggio, the user's fork or a clone of it.
    overlay : pathlib.Path or None, optional
        Where the row is read from; defaults to the user's overlay directory.
    submit : bool, optional
        Push the branch to ``origin`` and open a pull request with ``gh``.

    Returns
    -------
    Offer
        The branch, the file, the commit and the pull request when submitted.

    Raises
    ------
    ValueError
        When the kind is unknown, the row is absent or lacks provenance, the
        checkout holds no such catalog, the bundled catalog already has the key,
        or the catalog file has uncommitted changes.
    RuntimeError
        When git or gh is missing or refuses.
    """
    if kind not in SECTION_OF_KIND:
        known = ", ".join(sorted(SECTION_OF_KIND))
        raise ValueError(f"Unknown catalog kind {kind!r}. Known kinds: {known}.")
    row = _overlay_row(kind, key, overlay if overlay is not None else overlay_directory())
    require_provenance(row)
    catalog_name, section = SECTION_OF_KIND[kind]
    relative = Path("saggio") / "data" / f"{catalog_name}.yaml"
    target = checkout / relative
    if not osh.file_exists(str(target)):
        raise ValueError(say("catalog.offer.not_a_checkout", path=checkout, file=relative))
    text = target.read_text(encoding="utf-8")
    bundled = (yaml.safe_load(text) or {}).get(section) or []
    if any(isinstance(existing, dict) and str(existing.get("key")) == key for existing in bundled):
        raise ValueError(say("catalog.offer.already_bundled", key=key, file=relative))
    if _git(checkout, "status", "--porcelain", "--", str(relative)):
        raise ValueError(say("catalog.offer.dirty", file=relative))

    updated = insert_row(text, section, row)
    reread = (yaml.safe_load(updated) or {}).get(section) or []
    if row not in reread:
        raise RuntimeError(say("catalog.offer.did_not_parse", file=relative))

    branch = branch_name(kind, key)
    _git(checkout, "switch", "-c", branch)
    target.write_text(updated, encoding="utf-8")
    _git(checkout, "add", "--", str(relative))
    _git(
        checkout,
        "commit",
        "--quiet",
        "-m",
        f"catalog: {kind} {key}",
        "-m",
        f"Source: {row['source_url']}, read {row['retrieved_date']}.",
    )
    commit = _git(checkout, "rev-parse", "HEAD")
    pull_request = None
    if submit:
        _git(checkout, "push", "--quiet", "-u", "origin", branch)
        pull_request = _run(["gh", "pr", "create", "--fill", "--head", branch], checkout)
    return Offer(branch=branch, path=target, commit=commit, pull_request=pull_request)
