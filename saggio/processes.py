"""
Ending a child process together with everything it started.

Module summary
--------------
``subprocess`` stops one process. A program that starts others leaves them
running when it is stopped, sometimes when it ends by itself. The two places
where saggio starts a program it does not control end it through this module:
the slice of the user's repository, then the headless browser that renders the
tariff page.

Usage example
-------------
>>> import subprocess, sys
>>> child = subprocess.Popen([sys.executable, "-c", "pass"], start_new_session=True)
>>> end_process_tree(child, grouped=True)
>>> child.returncode is not None
True

Author
------
Warith Harchaoui
"""

from __future__ import annotations

import os
import signal
import subprocess
from typing import Any


def end_process_tree(child: subprocess.Popen[Any], grouped: bool) -> None:
    """Stop a child process and everything it spawned.

    ``subprocess``'s own timeout kills one PID. A training script that forked
    dataloader workers, or a server the entry point started, would survive the
    "slice was stopped" warning and keep running as the user indefinitely.

    Parameters
    ----------
    child : subprocess.Popen
        The direct child. It may have ended already: what it left behind in its
        process group is stopped all the same.
    grouped : bool
        Whether the child was started as its own session, in which case the
        whole process group is signaled; otherwise only the child can be.
    """
    if grouped:
        # Signaled even when the child has already ended: a helper it left keeps
        # the group's number reserved, so the number cannot name another group.
        # With no helper left the group is empty and the call finds nothing.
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
