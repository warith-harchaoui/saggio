#!/usr/bin/env bash
# The CI of this repository, run on this machine rather than on GitHub.
#
# The steps are the `run:` steps of .github/workflows/ci.yml (`checks`) and
# .github/workflows/release.yml (`release`), in the same order. Those files stay
# as the definition; GitHub no longer runs them. Everything runs from a clean
# detached checkout of the commit, never from a working tree another session may
# be editing, under the Python the workflows name (3.10).
#
#   ci/local.sh                 checks on HEAD
#   ci/local.sh checks <commit> checks on a given commit
#   ci/local.sh release <tag>   checks, then the release check, on a tag
#
# Exit status is the first failing step's, so the pre-push hook can refuse.
set -euo pipefail

MODE="${1:-checks}"
COMMIT="$(git rev-parse --verify "${2:-HEAD}^{commit}")"
PYTHON_VERSION="3.10"
REPO="$(git rev-parse --show-toplevel)"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/saggio-ci.XXXXXX")"

cleanup() {
    git -C "$REPO" worktree remove --force "$WORK/tree" >/dev/null 2>&1 || true
    rm -rf "$WORK"
}
trap cleanup EXIT

step() { printf '\n== %s\n' "$*"; }

step "checkout $COMMIT"
git -C "$REPO" worktree add --quiet --detach "$WORK/tree" "$COMMIT"
cd "$WORK/tree"

step "install (Python $PYTHON_VERSION)"
uv venv --quiet --python "$PYTHON_VERSION" .venv
uv pip install --quiet --python .venv/bin/python -e ".[dev,api]"
export PATH="$PWD/.venv/bin:$PATH" PYTHONPATH="$PWD"

step "lint";      ruff check .
step "format";    ruff format --check .
step "types";     mypy
step "power";     saggio power
step "test";      python -m pytest -n auto -p no:cacheprovider
step "freshness"; saggio catalog freshness --within 21

if [ "$MODE" = "release" ]; then
    step "build"
    rm -rf dist
    uv pip install --quiet --python .venv/bin/python build twine
    python -m build --outdir dist >/dev/null
    python -m twine check dist/*

    step "the wheel, installed into an empty environment"
    uv venv --quiet --python "$PYTHON_VERSION" "$WORK/fresh"
    uv pip install --quiet --python "$WORK/fresh/bin/python" "$(ls "$PWD"/dist/*.whl)[api]"
    (
        cd "$WORK"
        fresh/bin/saggio --version
        fresh/bin/python -m saggio --version
        fresh/bin/saggio catalog freshness
        fresh/bin/python -c "import saggio.api.mcp as m; print('surfaces import:', m.app.title)"
    )
    mkdir -p "$REPO/dist"
    cp dist/* "$REPO/dist/"
    printf '\nArtifacts in %s/dist. Publish with:\n    python -m twine upload --config-file .private/.pypirc dist/*\n' "$REPO"
fi

printf '\nlocal CI green on %s (%s)\n' "$COMMIT" "$MODE"
