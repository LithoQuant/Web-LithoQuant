"""Run a marketing capture script without the project unit-system prompt.

The guard matters: LithoQuant 2.3 runs Monte Carlo, risk and other long jobs in
worker processes, and a spawned worker imports this file again as __mp_main__.
"""
import os, sys, pathlib, runpy

if __name__ == "__main__":
    REPO = "/home/kadek/Documents/software/LithoQuant"
    sys.path.insert(0, REPO); os.chdir(REPO)
    pathlib.Path.home = classmethod(lambda cls: pathlib.Path("/home/kadek"))
    import Core.project_units_ui as pui
    pui.ASK_FOR_SYSTEM = False
    pui.choose_system = lambda *a, **k: "SI"
    script = sys.argv[1]; sys.argv = [script] + sys.argv[2:]; sys.path.insert(0, os.path.dirname(script))
    runpy.run_path(script, run_name="__main__")
