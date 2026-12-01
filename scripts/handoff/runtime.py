"""Project Codex hook adapter for the installed context-handoff skill."""

from pathlib import Path
import runpy
import sys

if __name__ == "__main__":
    if sys.argv[1:] != ["hook"]:
        raise SystemExit("Use .agents/skills/context-handoff/scripts/runtime.py for interactive commands")
    root = Path(__file__).resolve().parents[2]
    script = root / ".agents/skills/context-handoff/scripts/runtime.py"
    sys.argv = [str(script), "--project", str(root), "hook"]
    runpy.run_path(str(script), run_name="__main__")
