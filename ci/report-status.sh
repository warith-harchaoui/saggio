#!/usr/bin/env bash
# Show a green local CI on GitHub: a commit status, not a workflow run.
#
#   ci/report-status.sh <commit> <checks|release> <description>
#
# The pre-push hook starts this in the background once ci/local.sh is green.
# The commit reaches GitHub only after the hook returns, so this waits until
# GitHub knows it, then posts one status under the context "local CI / <mode>".
# Pacing: a jittered first wait, then exponential backoff with full jitter,
# five attempts at most. A failure here never touches the push.
set -uo pipefail

COMMIT="$1"
MODE="$2"
DESCRIPTION="${3:-ci/local.sh is green on the author machine}"
REPO_SLUG="warith-harchaoui/saggio"
TARGET="https://github.com/$REPO_SLUG/blob/master/CONTRIBUTING.md"
BASE_SECONDS=5
CAP_SECONDS=300
ATTEMPTS=5

sleep $((BASE_SECONDS + RANDOM % 6))
for attempt in $(seq 0 $((ATTEMPTS - 1))); do
    if gh api --silent "repos/$REPO_SLUG/commits/$COMMIT" 2>/dev/null; then
        gh api --silent "repos/$REPO_SLUG/statuses/$COMMIT" \
            -f state=success \
            -f context="local CI / $MODE" \
            -f description="${DESCRIPTION:0:140}" \
            -f target_url="$TARGET" && exit 0
    fi
    ceiling=$((BASE_SECONDS * 2 ** (attempt + 1)))
    [ "$ceiling" -gt "$CAP_SECONDS" ] && ceiling=$CAP_SECONDS
    sleep $((RANDOM % (ceiling + 1)))
done
printf 'local CI status not posted for %s after %d attempts\n' "$COMMIT" "$ATTEMPTS" >&2
exit 1
