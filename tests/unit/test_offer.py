"""Offering a local catalog row to the public catalog, in a git checkout."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from saggio.catalog.offer import branch_name, insert_row, offer_row
from saggio.catalog.registry import add_row

HARDWARE = """\
# What a GPU draws, read off its datasheet.
schema_version: "2.1"

gpus:
  - key: A100
    tdp_w: 400
    source_url: "https://example.invalid/a100"
    retrieved_date: "2026-07-27"
  # The next card is the one people ask about.

cpus:
  - key: EPYC
    tdp_w: 280
    source_url: "https://example.invalid/epyc"
    retrieved_date: "2026-07-27"
"""

ROW = {
    "key": "H300",
    "tdp_w": 800,
    "source_url": "https://example.invalid/h300",
    "retrieved_date": "2026-12-31",
}


def git(folder: Path, *arguments: str) -> str:
    return subprocess.run(  # noqa: S603 - a fixed argument list, never a shell.
        ["git", *arguments],  # noqa: S607 - git from PATH, as the code under test.
        cwd=folder,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    folder = tmp_path / "saggio"
    (folder / "saggio" / "data").mkdir(parents=True)
    (folder / "saggio" / "data" / "hardware.yaml").write_text(HARDWARE, encoding="utf-8")
    git(folder, "init", "--quiet", "--initial-branch", "master")
    git(folder, "config", "user.name", "A Contributor")
    git(folder, "config", "user.email", "contributor@example.invalid")
    git(folder, "add", ".")
    git(folder, "commit", "--quiet", "-m", "start")
    return folder


@pytest.fixture
def overlay(tmp_path: Path) -> Path:
    folder = tmp_path / "overlay"
    add_row("gpu", dict(ROW), overlay=folder)
    return folder


def test_the_row_lands_in_the_bundled_file_on_its_own_branch(checkout: Path, overlay: Path) -> None:
    offer = offer_row("gpu", "H300", checkout, overlay=overlay)
    assert offer.branch == "catalog/gpu-h300"
    assert git(checkout, "branch", "--show-current") == offer.branch
    assert git(checkout, "rev-parse", "HEAD") == offer.commit
    parsed = yaml.safe_load(offer.path.read_text(encoding="utf-8"))
    assert ROW in parsed["gpus"]
    assert [row["key"] for row in parsed["cpus"]] == ["EPYC"]


def test_the_comments_of_the_catalog_survive(checkout: Path, overlay: Path) -> None:
    # The bundled catalogs explain their numbers in comments. A dumper would
    # drop every one of them.
    offer = offer_row("gpu", "H300", checkout, overlay=overlay)
    text = offer.path.read_text(encoding="utf-8")
    assert "# What a GPU draws, read off its datasheet." in text
    assert "# The next card is the one people ask about." in text


def test_the_commit_is_the_contributors_and_names_its_source(checkout: Path, overlay: Path) -> None:
    offer_row("gpu", "H300", checkout, overlay=overlay)
    assert git(checkout, "log", "-1", "--format=%an <%ae>") == (
        "A Contributor <contributor@example.invalid>"
    )
    message = git(checkout, "log", "-1", "--format=%B")
    assert message.startswith("catalog: gpu H300")
    assert "https://example.invalid/h300" in message
    assert "Co-Authored-By" not in message


def test_nothing_is_pushed_without_submit(checkout: Path, overlay: Path) -> None:
    offer = offer_row("gpu", "H300", checkout, overlay=overlay)
    assert offer.pull_request is None
    assert git(checkout, "remote") == ""


def test_a_row_missing_from_the_overlay_is_refused(checkout: Path, overlay: Path) -> None:
    with pytest.raises(ValueError, match="H999"):
        offer_row("gpu", "H999", checkout, overlay=overlay)


def test_a_key_already_bundled_is_refused(checkout: Path, tmp_path: Path) -> None:
    folder = tmp_path / "other"
    add_row("gpu", dict(ROW, key="A100"), overlay=folder)
    with pytest.raises(ValueError, match="A100"):
        offer_row("gpu", "A100", checkout, overlay=folder)
    assert git(checkout, "branch", "--show-current") == "master"


def test_uncommitted_changes_to_the_catalog_are_refused(checkout: Path, overlay: Path) -> None:
    target = checkout / "saggio" / "data" / "hardware.yaml"
    target.write_text(HARDWARE + "# an edit in progress\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"hardware\.yaml"):
        offer_row("gpu", "H300", checkout, overlay=overlay)
    assert target.read_text(encoding="utf-8").endswith("# an edit in progress\n")


def test_a_folder_that_is_not_a_checkout_is_refused(tmp_path: Path, overlay: Path) -> None:
    with pytest.raises(ValueError, match=r"hardware\.yaml"):
        offer_row("gpu", "H300", tmp_path, overlay=overlay)


def test_the_last_section_of_a_file_takes_a_row_too() -> None:
    text = insert_row(HARDWARE, "cpus", {"key": "XEON", "tdp_w": 350})
    assert [row["key"] for row in yaml.safe_load(text)["cpus"]] == ["EPYC", "XEON"]


def test_a_key_with_spaces_makes_a_branch_git_accepts() -> None:
    assert branch_name("machine", "HGX H100 (8x)") == "catalog/machine-hgx-h100-8x"


PYTEST = (sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "no:xdist")


def test_a_git_dir_handed_down_by_a_hook_is_never_touched(checkout: Path) -> None:
    """The offer tests, run with an inherited ``GIT_DIR``, leave that repository alone.

    ``checkout`` serves here as the decoy: a push from a linked worktree hands
    its gate an absolute ``GIT_DIR``, and the conftest fixture must keep every
    git call of the tests below inside their own throwaway checkouts.
    """
    before = git(checkout, "rev-parse", "HEAD")
    repository = Path(__file__).resolve().parents[2]
    environment = dict(os.environ, GIT_DIR=str(checkout / ".git"))
    run = subprocess.run(  # noqa: S603 - a fixed argument list, never a shell.
        [*PYTEST, __file__, "-k", "not handed_down"],
        cwd=repository,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )
    assert git(checkout, "config", "--bool", "core.bare") == "false"
    assert git(checkout, "rev-parse", "HEAD") == before
    assert git(checkout, "branch", "--format=%(refname:short)") == "master"
    assert run.returncode == 0, run.stdout[-2000:]
