"""Pickett page on the demo well WELLGOOD-1 with Rw, m and n handles (pickett.jpg).

Writes PHIT (density porosity) and TEMP (a gradient) onto the well first, then plots, snaps Rw to the water zone and grabs the Calculation window.

  SHOTS=out QT_SCALE_FACTOR=2 xvfb-run -a -s "-screen 0 3840x2160x24" python shoot_pickett.py
"""
import os, sys, pathlib, time

REPO = "/home/kadek/Documents/software/LithoQuant"
DATA = pathlib.Path("/home/kadek/Documents/ITS/LithoQuant_Marketing_2026-10/source/manual/data")
OUT = pathlib.Path(os.environ["SHOTS"]); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, REPO); os.chdir(REPO)

from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QAbstractButton, QApplication, QDialog, QFileDialog, QMessageBox

app = QApplication(sys.argv[:1])
for k in ("information", "warning", "critical"):
    setattr(QMessageBox, k, staticmethod(lambda *a, _k=k, **kw: (print("MSG", _k, a[1:3]), QMessageBox.Ok)[1]))
QMessageBox.question = staticmethod(lambda *a, **kw: QMessageBox.Yes)
QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: ("", ""))
from Core.ui_theme import (PLOT_TOOLBAR_QSS, UI_FONT, UI_FONT_PT, apply_light_palette,
                           build_stylesheet, install_plot_toolbar_icon_theme, register_fonts)
apply_light_palette(app); install_plot_toolbar_icon_theme()
if register_fonts(): app.setFont(QFont(UI_FONT, UI_FONT_PT))
app.setStyleSheet(build_stylesheet() + PLOT_TOOLBAR_QSS)
import Core.project_units_ui as pui
pui.ASK_FOR_SYSTEM = False; pui.choose_system = lambda *a, **k: "SI"
from File.WellImportDialog import WellImportDialog
def _accept(self):
    self.depth_unit_combo.setCurrentText("M"); self.accept_dialog(); return self.result()
WellImportDialog.exec_ = _accept
QDialog.exec_ = lambda self: QDialog.Rejected
import main
from Licensing.license_manager import LicenseManager
LicenseManager.has_module = lambda self, m: True


def pump(n=30):
    for _ in range(n): app.processEvents(); time.sleep(0.004)


def click(page, *labels):
    for lab in labels:
        for b in page.findChildren(QAbstractButton):
            if b.isVisible() and b.isEnabled() and b.text().replace("&", "").strip().startswith(lab):
                b.click(); pump(80); return True
    print("no button", labels, flush=True); return False


def pick(combo, *names):
    for i in range(combo.count()):
        t = combo.itemText(i)
        if any(t.split(" ")[0].upper() == n for n in names):
            combo.setCurrentIndex(i); pump(20); return t
    print("no item", names, [combo.itemText(i) for i in range(combo.count())], flush=True)


mw = main.MainWindow(); mw.resize(1600, 950); mw.show(); pump()
mw.load_file(str(DATA / "WELLGOOD-1.LAS")); pump()
mw.wells["WELLGOOD-1"]["well_info"]["formation_tops"] = [
    {"name": "UPP-SS", "top_depth": 1525.0, "base_depth": 1580.0},
    {"name": "MID-SS", "top_depth": 1580.0, "base_depth": 1649.0},
    {"name": "LOW-SS", "top_depth": 1649.0, "base_depth": 1676.0}]
mw.open_well_tab("WELLGOOD-1"); pump()

mw.open_calculation_dialog("porosity"); pump(60)
dlg = mw._calculation_dialog; dlg.resize(1900, 1040); pump()
# PHIT from density (2.65 g/cc matrix, 1.0 g/cc fluid) and a 3 degC/100 m gradient
import numpy as np
df = mw.wells["WELLGOOD-1"]["well_df"]
df["PHIT (V/V)"] = np.clip((2.65 - df["RHOB (G/C3)"]) / 1.65, 0.0, 0.45)
df["TEMP (DEGC)"] = 25.0 + 0.03 * df["DEPTH (M)"]
print("curves", [c for c in mw.wells["WELLGOOD-1"]["well_df"].columns][:40], flush=True)

dlg.select_module("pickett"); pump(60)
page = dlg.current_page()[0]
page._refresh_sources(); pump(40)
pick(page.variable_X, "LLD")
pick(page.variable_Y, "PHIT")
pick(page.temp_combo, "TEMP", "FTEMP", "FORMATION_TEMP")
page.run_problem(); pump(120)
page.snap_to_water_zone(); pump(80)
print("status", page.status_label.text(), flush=True)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
for cv in dlg.findChildren(FigureCanvasQTAgg):
    if cv.isVisible(): cv.draw()
pump(20)
dlg.grab().save(str(OUT / "pickett.png")); print("saved pickett", flush=True)
