"""Shared fixtures.

Every fixture that touches state outside the test process points it at a
temporary directory. A test that wrote to the real catalog overlay, or changed
what the person running it had consented to, would be a test that broke their
machine to check a package.
"""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest

from saggio.model import CostModel


@pytest.fixture(autouse=True)
def _no_personal_config(tmp_path_factory: pytest.TempPathFactory, monkeypatch) -> None:
    """Point the per-user config directory at an empty one, for every test.

    The docstring above promised it and only the tests that asked for
    ``overlay`` got it: ten calls to ``Catalog.load`` without an overlay read
    the developer's own ``saggio catalog add`` rows, and a run's consent was
    looked up in the developer's real file. A test that patches the directory
    itself still wins, being applied after this.
    """
    import platformdirs

    home = tmp_path_factory.mktemp("config")
    monkeypatch.setattr(
        platformdirs, "user_config_dir", lambda name=None, *args, **kwargs: str(home / (name or ""))
    )


#: The variables through which git names the repository it acts on.
GIT_LOCATION_VARIABLES = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_PREFIX",
)


@pytest.fixture(autouse=True)
def _no_inherited_repository(monkeypatch) -> None:
    """Drop the git variables a hook hands down, for every test.

    A push from a linked worktree runs the pre-push gate with an absolute
    ``GIT_DIR``. The offer tests build a throwaway checkout with ``git init``
    and ``git commit``; with that variable inherited, every one of those calls
    acted on the real repository instead (2026-12-31): it was marked bare, its
    config got the fixture's ``user.name``, a ``catalog/gpu-h300`` branch was
    created and the worktree's HEAD moved by three commits.
    """
    for name in GIT_LOCATION_VARIABLES:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def overlay(tmp_path: Path) -> Path:
    """An empty catalog overlay, so a developer's own rows never change a result."""
    folder = tmp_path / "overlay"
    folder.mkdir()
    return folder


@pytest.fixture
def consent_file(tmp_path: Path) -> Path:
    """A consent record the test owns, never the user's.

    The directory exists and the file does not, which is the ordinary situation.
    A test that writes the record writes it; `consent_path` no longer makes the
    directory, because answering where a decision is kept must not be a write.
    The case where the directory is absent too is held by
    `test_asking_about_consent_does_not_need_a_writable_filesystem`.
    """
    folder = tmp_path / "consent"
    folder.mkdir()
    return folder / "decision.json"


@pytest.fixture
def sound_model() -> dict[str, Any]:
    """A small model that passes every rule, for tests that break one thing at a time.

    Its dates are a week before today, never a fixed day: a pinned date ages past
    the validator's 90-day mark and turns a passing model into one with a warning.
    """
    week_ago = (date.today() - timedelta(days=7)).isoformat()
    return {
        "schema_version": "2.0",
        "date_updated": week_ago,
        "unit_of_work": {"name": "one request", "status": "estimated"},
        "deployment": {"provider": "on-prem", "country": "FR"},
        "assumptions": {
            "power_draw": {
                "value": 100.0,
                "unit": "W",
                "status": "estimated",
                "source_url": "https://example.invalid/datasheet",
                "retrieved_date": week_ago,
            },
            "electricity_price": {
                "value": 0.24,
                "unit": "USD/kWh",
                "currency": "USD",
                "status": "estimated",
                "source_url": "https://example.invalid/tariff",
                "retrieved_date": week_ago,
            },
        },
        "scenarios": [
            {
                "name": "default",
                "runtime": {"value": 3600.0, "unit": "s", "status": "measured", "notes": "timed"},
                "costs": {
                    "time": {
                        "value": 3600.0,
                        "unit": "s",
                        "status": "measured",
                        "derived_from": ["scenarios[0].runtime"],
                    },
                    "energy": {
                        "value": 0.1,
                        "unit": "kWh",
                        "status": "estimated",
                        "derived_from": ["scenarios[0].runtime", "assumptions.power_draw"],
                    },
                    "money": {
                        "value": 0.024,
                        "unit": "USD",
                        "currency": "USD",
                        "status": "estimated",
                        "derived_from": [
                            "scenarios[0].costs.energy",
                            "assumptions.electricity_price",
                        ],
                    },
                },
            }
        ],
    }


@pytest.fixture
def sound_cost_model(sound_model: dict[str, Any]) -> CostModel:
    """The same model, wrapped."""
    return CostModel.from_mapping(sound_model)


@pytest.fixture
def training_repository(tmp_path: Path) -> Path:
    """A small repository that looks like a training project and really runs."""
    root = tmp_path / "trainer"
    root.mkdir()
    (root / "config.py").write_text("max_iters = 100000\nbatch_size = 8\n", encoding="utf-8")
    (root / "train.py").write_text(
        "import argparse, math\n"
        "parser = argparse.ArgumentParser()\n"
        'parser.add_argument("--max_iters", type=int, default=100000)\n'
        "args = parser.parse_args()\n"
        "total = sum(math.sqrt(step + 1) for step in range(args.max_iters))\n"
        'print("done", total)\n',
        encoding="utf-8",
    )
    (root / "serve.py").write_text("import openai\nclient = openai.OpenAI()\n", encoding="utf-8")
    return root


@pytest.fixture
def python_command() -> list[str]:
    """A command that runs this interpreter and exits cleanly."""
    return [sys.executable, "-c", "pass"]
