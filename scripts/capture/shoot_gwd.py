"""GWD / mud gas chromatography window on the gas well (renamed WELL-A)."""
import os, sys, pathlib, time, json
REPO = "/home/kadek/Documents/software/LithoQuant"
OUT = pathlib.Path(os.environ["SHOTS"]); OUT.mkdir(parents=True, exist_ok=True)
SRC = os.environ["GASFILE"]
sys.path.insert(0, REPO); os.chdir(REPO)
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox
app = QApplication(sys.argv[:1])
for k in ("information", "warning", "critical"):
    setattr(QMessageBox, k, staticmethod(lambda *a, **kw: QMessageBox.Ok))
QMessageBox.question = staticmethod(lambda *a, **kw: QMessageBox.Yes)
from Core.ui_theme import (PLOT_TOOLBAR_QSS, UI_FONT, UI_FONT_PT, apply_light_palette,
                           build_stylesheet, install_plot_toolbar_icon_theme, register_fonts)
apply_light_palette(app); install_plot_toolbar_icon_theme()
if register_fonts(): app.setFont(QFont(UI_FONT, UI_FONT_PT))
app.setStyleSheet(build_stylesheet() + PLOT_TOOLBAR_QSS)
import Core.project_units_ui as pui
pui.ASK_FOR_SYSTEM = False; pui.choose_system = lambda *a, **k: "SI"
from File.WellImportDialog import WellImportDialog
def _accept(self):
    try: self.depth_unit_combo.setCurrentText("FT")
    except Exception: pass
    self.accept_dialog(); return self.result()
WellImportDialog.exec_ = _accept
QDialog.exec_ = lambda self: QDialog.Rejected
import main
from Licensing.license_manager import LicenseManager
LicenseManager.has_module = lambda self, m: True
def pump(n=30):
    for _ in range(n): app.processEvents(); time.sleep(0.004)
mw = main.MainWindow(); mw.resize(1600, 950); mw.show(); pump()
mw.load_file(SRC); pump(60)
print("wells", list(mw.wells), flush=True)
name = list(mw.wells)[0]
w = mw.wells[name]
print("cols", list(w["well_df"].columns)[:60], w.get("depth_column"), flush=True)
mw.open_well_tab(name) if hasattr(mw, "open_well_tab") else None; pump(40)
mw.open_gwd_analysis(); pump(60)
dlg = mw._gwd_dialog
dlg.resize(1720, 1000); dlg.show(); pump(40)
cols = {c.split(" ")[0].upper(): c for c in dlg.engine._source_df.columns} if dlg.engine._source_df is not None else {}
print("src", dlg._src_combo.currentText(), list(cols)[:10], flush=True)
m = {"iC4": None, "iC5": None}
for logical, key in (("C1", "C1"), ("C2", "C2"), ("C3", "C3"), ("nC4", "C4"), ("nC5", "C5"),
                     ("C6", "C6"), ("C7", "C7"), ("C8", "C8"), ("N2", "N2"), ("Benzene", "BENZENE"),
                     ("GR", "GR"), ("Deep_Res", "ILD"), ("Shallow_Res", "MSFL"), ("NPHI", "NPHI"), ("RHOB", "RHOB")):
    if key in cols: m[logical] = cols[key]
dlg.engine.set_column_map(m); pump(60)
print("status", dlg._status.text(), flush=True)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
def shoot(slug):
    pump(40)
    for cv in dlg.findChildren(FigureCanvasQTAgg):
        if cv.isVisible(): cv.draw()
    pump(20); dlg.grab().save(str(OUT / f"{slug}.png")); print("saved", slug, flush=True)
for i in range(dlg._tabs.count()):
    dlg._tabs.setCurrentIndex(i); pump(60)
    try:
        shoot(f"{i + 1:02d}_" + dlg._tabs.tabText(i).lower().replace(" / ", "_").replace(" ", "_"))
    except Exception as e:
        print("failed", i, e, flush=True)
mw.grab().save(str(OUT / "main.png"))
print("done", flush=True)
