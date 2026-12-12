"""Run a marketing capture script without the project unit-system prompt."""
import os, sys, pathlib, runpy
REPO = "/home/kadek/Documents/software/LithoQuant"
sys.path.insert(0, REPO); os.chdir(REPO)
pathlib.Path.home = classmethod(lambda cls: pathlib.Path("/home/kadek"))
import Core.project_units_ui as pui
pui.ASK_FOR_SYSTEM = False
pui.choose_system = lambda *a, **k: "SI"
script = sys.argv[1]; sys.argv = [script] + sys.argv[2:]; sys.path.insert(0, os.path.dirname(script))
runpy.run_path(script, run_name="__main__")
