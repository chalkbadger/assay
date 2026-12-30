"""pytest plugin (uncited): lets the Linux live tests run on macOS without changing them. Three things differ here:

- The letter-case tests put their workspace on a FAT image at /fat, because Linux disks tell .ENV from .env. The
  Mac's own disk doesn't, so they use a folder on it ($WIRTH_FAT_DIR), as ../PLAN.md says.
- live.py finds that disk in /proc/mounts, which macOS doesn't have. Here the check is the one that matters: a file
  written as .wirth-case opens as .WIRTH-CASE.
- Claude Code reads its managed settings from /Library/Application Support/ClaudeCode.
"""
import os
from pathlib import Path

import live

live.MANAGED_SETTINGS = "/Library/Application Support/ClaudeCode/managed-settings.json"
if os.environ.get("WIRTH_FAT_DIR"):
    live.FAT = Path(os.environ["WIRTH_FAT_DIR"])


def ready() -> bool:
    if not os.environ.get("WIRTH_FAT_DIR"):
        return False
    check = live.FAT / f".wirth-case-{os.getpid()}"
    try:
        check.write_text("wirth\n", encoding="utf-8")
        return (live.FAT / check.name.upper()).read_text(encoding="utf-8") == "wirth\n"
    except OSError:
        return False
    finally:
        check.unlink(missing_ok=True)


live.fat_workspace_ready = ready
