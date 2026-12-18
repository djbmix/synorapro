"""Interfaz Synora Pro (PySide6): tema oscuro, acento cian."""
import math, os, sys, tempfile, traceback, webbrowser
from datetime import datetime
from PySide6.QtCore import Qt, QThread, Signal, QEvent, QSize, QTimer, QPointF, QRectF
from PySide6.QtGui import QColor, QFont, QFontMetrics, QIcon, QLinearGradient, QBrush, QPainter, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import (QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFileDialog, QTreeWidget, QTreeWidgetItem, QPlainTextEdit, QFrame, QMessageBox,
    QStackedWidget, QGraphicsDropShadowEffect, QSizePolicy, QScrollArea, QApplication, QAbstractButton,
    QAbstractItemView, QScrollBar, QDialog, QListWidget, QListWidgetItem, QProgressBar, QCheckBox, QComboBox, QHeaderView)
import html
from . import APP_NAME, __version__, backup, ops, scanner, settings, state, sysutil, updater
from .backup import app_running
from .adapters import ADAPTERS
from .adapters.rekordbox import user_xml as rb_user_xml, OUT as RB_OUT, current_xml as rb_current_xml, is_configured as rb_is_configured
from .i18n import T

CYAN = "#4fd3ec"
GREEN, RED, AMBER = "#2bf0a0", "#ff4d7d", "#ffb02e"
TEXT, MUTED = "#eef3fa", "#8b97a9"
VIOLET = "#9b6bff"

def asset(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, "assets", name)

QSS = """
* { font-family: 'Helvetica Neue', Arial; color: #eef3fa; font-size: 14px; }
QMainWindow, #root { background: #0b0f16; }
#brand { font-size: 46px; font-weight: 800; }
#h { font-size: 16px; font-weight: 700; }
#h2 { font-size: 20px; font-weight: 700; }
#muted { color: #8b97a9; font-size: 14px; }
#note { color: #8b97a9; font-style: italic; font-size: 12px; }
#page { font-size: 15px; }
#body { background: transparent; }
#accent { background: #4fd3ec; border-radius: 1px; }

#tabs { border-bottom: 1px solid #1c2431; }
QPushButton#tab { background: transparent; border: 1px solid transparent; border-radius: 10px; padding: 9px 18px; font-size: 16px; font-weight: 600; color: #eef3fa; }
QPushButton#tab:hover { background: #121a26; }
QPushButton#tab:checked { color: #4fd3ec; border: 1px solid #4fd3ec; background: rgba(79,211,236,0.10); }

#card { background: #111823; border: 1px solid #1f2836; border-radius: 14px; }
#stats { background: transparent; border: none; }

QLineEdit { background: #0b0f16; border: 1px solid #2a3547; border-radius: 10px; padding: 8px 12px; font-size: 14px; }
QLineEdit:focus { border: 1px solid #4fd3ec; }

QPushButton#chip { background: #1b2331; border: none; border-radius: 18px; padding: 10px 22px; font-size: 15px; font-weight: 700; color: #e6edf7; }
QPushButton#chip:hover { background: #26324a; }
QPushButton#chip:disabled { background: #151c28; color: #566175; }

QPushButton#ghost { background: #1b2331; border: 1px solid #2a3547; border-radius: 10px; padding: 8px 20px; min-height: 18px; font-weight: 600; }
QPushButton#ghost:hover { border-color: #4fd3ec; background: #222d41; }
QPushButton#ghost:disabled { color: #566175; border-color: #202a3a; background: #131a26; }

QPushButton#prog { background: #151c28; border: 1px solid #263145; border-radius: 16px; font-size: 14px; font-weight: 700; padding: 7px 18px; color: #9aa7ba; }
QPushButton#prog:hover { border-color: #4fd3ec; color: #ffffff; }
QPushButton#prog:checked { border: 1px solid #4fd3ec; color: #4fd3ec; background: rgba(79,211,236,0.10); }

QPushButton#create { background: transparent; border: 1px solid #4fd3ec; border-radius: 12px; padding: 8px 16px; min-height: 22px; font-size: 14px; font-weight: 700; color: #4fd3ec; }
QPushButton#create:hover { background: rgba(79,211,236,0.16); }
QPushButton#create:disabled { border-color: #254650; color: #3f6572; }

QPushButton#go { background: #4fd3ec; border: none; border-radius: 12px; padding: 8px 18px; min-height: 22px; font-size: 14px; font-weight: 800; color: #06151b; }
QPushButton#go:hover { background: #7ce0f2; }
QPushButton#go:pressed { background: #38b9d2; }
QPushButton#go:disabled { background: #16303a; color: #4d7480; }

QPushButton#big { background: #4fd3ec; border: none; border-radius: 28px; padding: 0px 30px; min-height: 56px; font-size: 22px; font-weight: 800; color: #06151b; }
QPushButton#big:hover { background: #7ce0f2; }
QPushButton#big:pressed { background: #38b9d2; }
QPushButton#big:disabled { background: #16303a; color: #4d7480; }
QPushButton#bigo { background: transparent; border: 2px solid #4fd3ec; border-radius: 28px; padding: 0px 30px; min-height: 52px; font-size: 20px; font-weight: 800; color: #4fd3ec; }
QPushButton#bigo:hover { background: rgba(79,211,236,0.14); }
QPushButton#bigo:disabled { border-color: #254650; color: #3f6572; }

QPushButton#sumhead { background: transparent; border: none; text-align: left; padding: 10px 4px; font-size: 18px; font-weight: 600; color: #8b97a9; }
QPushButton#sumhead:hover { color: #eef3fa; }

QTreeWidget, QPlainTextEdit { background: #0b0f16; border: 1px solid #1f2836; border-radius: 10px; padding: 4px; }
QTreeWidget::item { padding: 5px 2px; }
QTreeWidget::item:selected { background: rgba(79,211,236,0.18); }
QPlainTextEdit { font-family: Menlo, Consolas, monospace; font-size: 12px; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #2a3547; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollArea { background: transparent; border: none; }
QProgressBar { background: #182030; border: none; border-radius: 4px; }
QProgressBar::chunk { background: #4fd3ec; border-radius: 4px; }
QCheckBox { spacing: 10px; font-size: 14px; }
QCheckBox::indicator { width: 18px; height: 18px; border: 2px solid #2a3547; border-radius: 5px; background: #0b0f16; }
QCheckBox::indicator:checked { background: #4fd3ec; border-color: #4fd3ec; }
QComboBox { background: #1b2331; border: 1px solid #2a3547; border-radius: 8px; padding: 6px 12px; min-width: 110px; }
QComboBox QAbstractItemView { background: #111823; selection-background-color: #1f6f82; border: 1px solid #2a3547; }
QListWidget { background: #0b0f16; border: 1px solid #1f2836; border-radius: 10px; padding: 4px; }
QListWidget::item { padding: 8px 6px; border-radius: 8px; }
QListWidget::item:selected { background: rgba(79,211,236,0.16); }
QDialog, QMessageBox { background: #0e131c; }
"""

class Worker(QThread):
    done = Signal(object); fail = Signal(str); msg = Signal(str); prog = Signal(int, int, str)
    def __init__(self, fn): super().__init__(); self.fn = fn
    def run(self):
        try: self.done.emit(self.fn(self.msg.emit, self.prog.emit))
        except Exception as e: self.fail.emit(str(e))

def stat_row(color, sym):
    badge = QLabel(sym); badge.setAlignment(Qt.AlignCenter)
    badge.setStyleSheet(f"background:{color};color:#04112b;border-radius:11px;font-size:14px;font-weight:900;"
                        "min-width:22px;max-width:22px;min-height:22px;max-height:22px;")
    n = QLabel("0"); n.setStyleSheet(f"font-size:20px;font-weight:800;color:{color};min-width:30px;")
    t = QLabel(); t.setStyleSheet("font-size:13px;color:#aab6c8;")
    l = QHBoxLayout(); l.setSpacing(8); l.addWidget(badge); l.addWidget(n); l.addWidget(t)
    return l, n, t

def _log_exc():
    try:
        os.makedirs(os.path.dirname(sysutil.log_file()), exist_ok=True)
        with open(sysutil.log_file(), "a") as f: traceback.print_exc(file=f)
    except OSError:
        pass

# ---------- iconos dibujados (no dependen de fuentes) ----------
_PM = {}

def _poly(p, pts): p.drawPolyline(QPolygonF([QPointF(x, y) for x, y in pts]))

def _arc_arrow(p, rect, start, span):
    p.drawArc(rect, int(start * 16), int(span * 16))
    a = math.radians(start + span); r = rect.width() / 2; c = rect.center()
    tip = QPointF(c.x() + r * math.cos(a), c.y() - r * math.sin(a))
    tx, ty = -math.sin(a), -math.cos(a)                       # sentido del giro en el extremo
    for sgn in (1, -1):
        ang = math.radians(150) * sgn
        bx = tx * math.cos(ang) - ty * math.sin(ang)
        by = tx * math.sin(ang) + ty * math.cos(ang)
        p.drawLine(tip, QPointF(tip.x() + 4.0 * bx, tip.y() + 4.0 * by))

def ui_pm(kind, color=TEXT, size=22):
    key = (kind, color, size)
    if key in _PM: return _PM[key]
    pm = QPixmap(size * 2, size * 2); pm.setDevicePixelRatio(2.0); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.scale(size / 24.0, size / 24.0)
    pen = QPen(QColor(color)); pen.setWidthF(1.8); pen.setCapStyle(Qt.RoundCap); pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen); p.setBrush(Qt.NoBrush)
    c = QPointF(12, 12)
    if kind == "home":
        _poly(p, [(3, 11.5), (12, 3.5), (21, 11.5)]); _poly(p, [(5.5, 10), (5.5, 20.5), (18.5, 20.5), (18.5, 10)])
        _poly(p, [(10, 20.5), (10, 14.5), (14, 14.5), (14, 20.5)])
    elif kind == "gear":
        p.drawEllipse(c, 3.2, 3.2); p.drawEllipse(c, 7, 7)
        for i in range(8):
            a = math.radians(i * 45); co, si = math.cos(a), math.sin(a)
            p.drawLine(QPointF(12 + 7 * co, 12 + 7 * si), QPointF(12 + 9.8 * co, 12 + 9.8 * si))
    elif kind == "help":
        p.drawEllipse(c, 9.5, 9.5); f = QFont("Helvetica Neue"); f.setPixelSize(13); f.setBold(True); p.setFont(f)
        p.drawText(QRectF(0, 0, 24, 24), Qt.AlignCenter, "?")
    elif kind == "info":
        p.drawEllipse(c, 9.5, 9.5); p.drawLine(QPointF(12, 11), QPointF(12, 17)); p.drawPoint(QPointF(12, 7.6))
    elif kind == "drive":
        p.drawRoundedRect(QRectF(3, 12, 18, 8), 2.5, 2.5); _poly(p, [(4.5, 12), (7, 5), (17, 5), (19.5, 12)])
        p.drawPoint(QPointF(17, 16)); p.drawLine(QPointF(6.5, 16), QPointF(11, 16))
    elif kind == "refresh":
        r = QRectF(4.5, 4.5, 15, 15); _arc_arrow(p, r, 25, 145); _arc_arrow(p, r, 205, 145)
    elif kind == "clipboard":
        p.drawRoundedRect(QRectF(5.5, 4.5, 13, 16.5), 2, 2); p.drawRoundedRect(QRectF(9, 2.8, 6, 3.6), 1.2, 1.2)
        p.drawLine(QPointF(9, 11), QPointF(15, 11)); p.drawLine(QPointF(9, 14.5), QPointF(15, 14.5)); p.drawLine(QPointF(9, 18), QPointF(12.5, 18))
    elif kind == "chevdown": _poly(p, [(6, 9.5), (12, 15.5), (18, 9.5)])
    elif kind == "chevup": _poly(p, [(6, 15), (12, 9), (18, 15)])
    elif kind == "plus": p.drawLine(QPointF(12, 5), QPointF(12, 19)); p.drawLine(QPointF(5, 12), QPointF(19, 12))
    elif kind == "eye": p.drawEllipse(c, 9, 5.5); p.drawEllipse(c, 2.4, 2.4)
    elif kind == "box": p.drawRoundedRect(QRectF(4, 6, 16, 13), 2, 2); p.drawLine(QPointF(4, 10.5), QPointF(20, 10.5)); p.drawLine(QPointF(10, 14.5), QPointF(14, 14.5))
    p.end(); _PM[key] = pm
    return pm

def ui_icon(kind, color=TEXT, size=22): return QIcon(ui_pm(kind, color, size))

def icon_label(kind, color=TEXT, size=22):
    l = QLabel(); l.setPixmap(ui_pm(kind, color, size)); l.setFixedSize(size, size); return l

_ICONS = {}

def icon(kind):
    """Iconos de la vista previa: carpeta de backup (violeta), carpeta (cian) y playlist (verde)."""
    if kind in _ICONS: return _ICONS[kind]
    pm = QPixmap(44, 44); pm.setDevicePixelRatio(2.0); pm.fill(Qt.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing); p.setPen(Qt.NoPen)
    if kind == "playlist":
        p.setBrush(QColor(GREEN))
        for y, w in ((5, 13), (10, 13), (15, 8)): p.drawRoundedRect(3, y, w, 2, 1, 1)
        p.drawEllipse(14, 12, 6, 6)
    else:
        c1, c2 = (QColor(VIOLET), QColor("#c4adff")) if kind == "root" else (QColor(CYAN), QColor("#8fe3ff"))
        p.setBrush(c2); p.drawRoundedRect(2, 4, 9, 6, 2, 2)
        g = QLinearGradient(0, 6, 0, 19); g.setColorAt(0, c2); g.setColorAt(1, c1)
        p.setBrush(QBrush(g)); p.drawRoundedRect(2, 7, 18, 12, 3, 3)
    p.end(); _ICONS[kind] = QIcon(pm)
    return _ICONS[kind]

def program_label(key):
    return ADAPTERS[key].label if key in ADAPTERS else str(key)

class RestoreDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win; self.setWindowTitle(T("Restaurar backup")); self.resize(640, 420)
        v = QVBoxLayout(self); v.setContentsMargins(20, 18, 20, 18); v.setSpacing(12)
        h = QLabel(T("Elige un punto para volver atrás. Antes de restaurar se guarda tu estado actual."))
        h.setWordWrap(True); v.addWidget(h)
        self.lst = QListWidget(); v.addWidget(self.lst, 1)
        items = backup.list_backups()
        for b in items:
            extra = "   ·   " + T("(antes de restaurar)") if "prerestore" in b["run"] else ""
            it = QListWidgetItem(f"{b.get('created', '').replace('T', ' ')}   ·   {program_label(b.get('program'))}{extra}")
            it.setData(Qt.UserRole, b["run"]); self.lst.addItem(it)
        if not items:
            self.lst.addItem(T("Aún no hay backups. Se crean solos al crear o actualizar."))
        else:
            self.lst.setCurrentRow(0)
        row = QHBoxLayout(); row.setSpacing(10)
        b1 = QPushButton(T("Restaurar seleccionado")); b1.setObjectName("create"); b1.clicked.connect(self.go)
        b2 = QPushButton(T("Abrir carpeta de backups")); b2.setObjectName("ghost"); b2.clicked.connect(lambda: backup.open_folder(backup.backups_dir()))
        b3 = QPushButton(T("Cerrar")); b3.setObjectName("ghost"); b3.clicked.connect(self.reject)
        row.addWidget(b1); row.addWidget(b2); row.addStretch(); row.addWidget(b3); v.addLayout(row)

    def go(self):
        it = self.lst.currentItem(); run = it.data(Qt.UserRole) if it else None
        if not run: return
        if QMessageBox.question(self, APP_NAME, T("¿Restaurar este backup? Se reemplazarán tus crates/playlists actuales.")) != QMessageBox.Yes: return
        self.accept(); self.win.run_restore(run)

class RekordboxGuide(QDialog):
    """Ultimo paso para Rekordbox, con la ruta REAL de este usuario."""
    def __init__(self, win):
        super().__init__(win); self.setWindowTitle(T("Rekordbox: último paso")); self.setMinimumWidth(660)
        path = rb_current_xml(); first = not rb_is_configured(path)
        v = QVBoxLayout(self); v.setContentsMargins(24, 20, 24, 20); v.setSpacing(12)
        t = QLabel(T("<b>Tus playlists están listas.</b> Rekordbox no las muestra solo: falta un último paso en Rekordbox.")); t.setWordWrap(True); v.addWidget(t)
        items = []
        if first: items.append(T("En Rekordbox abre <b>Preferencias → Avanzado → Base de datos → rekordbox xml</b> y, en <b>Imported Library</b>, elige el archivo de abajo (solo la primera vez)."))
        items += [T("Cierra Rekordbox por completo y ábrelo otra vez: lee el XML al iniciar."),
                  T("En el panel izquierdo abre <b>rekordbox xml</b> (si no lo ves, actívalo en <b>Preferencias → Vista → Diseño</b>)."),
                  T("Clic derecho sobre la carpeta <b>DJ Sync Manager</b> → <b>Importar playlist</b>. Tus playlists actuales no se tocan.")]
        s = QLabel("<br><br>".join(f"{i}. {x}" for i, x in enumerate(items, 1))); s.setWordWrap(True); v.addWidget(s)
        v.addWidget(QLabel(T("Archivo XML:")))
        p = QLabel(path); p.setWordWrap(True); p.setTextInteractionFlags(Qt.TextSelectableByMouse)
        p.setStyleSheet("font-family: Menlo, monospace; font-size: 12px; background:#0b0f16; border:1px solid #1f2836; border-radius:8px; padding:8px;")
        v.addWidget(p)
        row = QHBoxLayout(); row.setSpacing(10)
        cp = QPushButton(T("Copiar ruta")); cp.setObjectName("create")
        def copy():
            QApplication.clipboard().setText(path); cp.setText(T("¡Copiado!"))
        cp.clicked.connect(copy)
        fd = QPushButton(T("Mostrar en Finder")); fd.setObjectName("ghost")
        fd.clicked.connect(lambda: sysutil.reveal(path))
        cl = QPushButton(T("Cerrar")); cl.setObjectName("ghost"); cl.clicked.connect(self.accept)
        row.addWidget(cp); row.addWidget(fd); row.addStretch(); row.addWidget(cl); v.addLayout(row)

class SummaryDialog(QDialog):
    """Resumen al terminar: listas y canciones por programa, errores y, si hace falta, el paso de Rekordbox."""
    def __init__(self, win, rows, errors, rekordbox):
        super().__init__(win); self.win = win
        self.setWindowTitle(T("Resumen")); self.setMinimumWidth(640)
        v = QVBoxLayout(self); v.setContentsMargins(24, 20, 24, 20); v.setSpacing(14)
        t = QLabel(T("¡Listo!") if rows else T("Algo no salió bien")); t.setStyleSheet("font-size:22px;font-weight:800;")
        v.addWidget(t)
        if rows:
            th = "".join(f"<th align='{a}'>{html.escape(T(h))}</th>" for h, a in (("Carpeta", "left"), ("Programa", "left"), ("Listas", "center"), ("Canciones", "center"), ("Detalle", "left")))
            tr = "".join(f"<tr><td>{html.escape(r.get('folder', ''))}</td><td><b>{html.escape(r['label'])}</b></td><td align='center'>{r['lists']}</td>"
                         f"<td align='center'>{r['songs']}</td><td>{html.escape(r['detail'])}</td></tr>" for r in rows)
            tb = QLabel(f"<table cellpadding='9' cellspacing='0'><tr>{th}</tr>{tr}</table>"); tb.setObjectName("page"); v.addWidget(tb)
        for e in errors:
            er = QLabel(f"✖  {html.escape(e)}"); er.setWordWrap(True); er.setStyleSheet(f"color:{RED};"); v.addWidget(er)
        row = QHBoxLayout(); row.setSpacing(10)
        if rekordbox:
            note = QLabel(T("Rekordbox necesita un último paso para mostrar tus playlists.")); note.setWordWrap(True)
            note.setStyleSheet("border:1px solid #ffb02e;border-radius:8px;padding:10px;color:#ffd58a;"); v.addWidget(note)
            b = QPushButton(T("Ver pasos de Rekordbox")); b.setObjectName("create"); b.clicked.connect(lambda: win.show_rb_guide(True)); row.addWidget(b)
        row.addStretch(); c = QPushButton(T("Cerrar")); c.setObjectName("ghost"); c.clicked.connect(self.accept); row.addWidget(c)
        v.addLayout(row)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME.upper()); self.setWindowIcon(QIcon(asset("icon.png")))
        av = self.screen().availableGeometry()
        self.resize(min(1000, av.width() - 40), min(720, av.height() - 40)); self.setMinimumSize(820, 540)
        self.busy, self.can_new, self.can_upd, self.sigs, self.worker, self.wworker = False, False, False, {}, None, None
        self.up_info, self.up_worker = None, None
        self.states, self.sum_open = {}, False
        self.last_op = None      # (carpeta, diff, snapshot) de la ultima actualizacion: evita mostrar 0 al terminar
        self.folders = [f for f in (settings.get("folders") or []) if isinstance(f, str)]
        if not settings.get("folders_seeded"):                  # primera vez: trae los backups que ya tenias registrados
            for k in ADAPTERS:
                for r in state.libs(k):
                    if os.path.isdir(r) and r not in self.folders: self.folders.append(r)
            settings.put("folders", self.folders); settings.put("folders_seeded", True)
        root = QWidget(); root.setObjectName("root"); self.setCentralWidget(root)
        outer = QVBoxLayout(root); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)

        head = QHBoxLayout(); head.setContentsMargins(32, 22, 32, 10); head.setSpacing(24)
        logo = QLabel(); pm = QPixmap(asset("icon.png"))
        if not pm.isNull():
            pm = pm.scaled(176, 176, Qt.KeepAspectRatio, Qt.SmoothTransformation); pm.setDevicePixelRatio(2.0); logo.setPixmap(pm)
        logo.setFixedSize(88, 88); head.addWidget(logo)
        brand = QLabel(f"SYNORA <span style='color:{CYAN}'>PRO</span>"); brand.setObjectName("brand"); brand.setTextFormat(Qt.RichText)
        head.addWidget(brand); head.addStretch(); outer.addLayout(head)

        bar = QWidget(); bar.setObjectName("tabs"); bl = QHBoxLayout(bar); bl.setContentsMargins(32, 0, 32, 12); bl.setSpacing(10)
        self.pages = QStackedWidget(); self.nav = []
        self.tab_kinds = ["home", "gear", "help", "info"]
        for i, name in enumerate(["Inicio", "Configuración", "Ayuda", "Acerca de"]):
            b = QPushButton("  " + T(name)); b.setObjectName("tab"); b.setCheckable(True); b.setChecked(i == 0)
            b.setIconSize(QSize(22, 22)); b.setCursor(Qt.PointingHandCursor); b.clicked.connect(lambda _=0, i=i: self.go(i))
            bl.addWidget(b); self.nav.append(b)
        bl.addStretch(); outer.addWidget(bar); outer.addWidget(self.pages, 1)

        self.pages.addWidget(self.scroll(self.home()))
        self.pages.addWidget(self.scroll(self.settings_page()))
        self.pages.addWidget(self.info_page(T("<b>Cómo usarlo</b><br><br>1. Pulsa <b>Añadir</b> y elige tus carpetas de música (puedes añadir varias).<br>2. Elige el programa(s): Serato, Rekordbox o Traktor.<br>"
            "3. <b>Crear playlist</b> la primera vez; <b>Actualizar</b> cuando agregues o quites música.<br>"
            "4. En <b>Resumen de operaciones</b> ves la vista previa de cambios y lo que se hizo. <b>Restaurar</b> te deja volver atrás si algo no te gusta.<br>"
            "5. <b>Discos externos:</b> Serato y Traktor funcionan con música en discos externos.<br>6. <b>Rekordbox:</b> al terminar te mostramos el último paso (importar la carpeta «DJ Sync Manager» desde Rekordbox).<br><br>"
            "Cierra Serato y Traktor antes de continuar."), (T("Ver pasos de Rekordbox"), lambda: self.show_rb_guide(True))))
        self.pages.addWidget(self.info_page(f"<b>{APP_NAME}</b> &nbsp;v{__version__}<br><br>" +
            T("Sincroniza tu carpeta de música con Serato, Rekordbox y Traktor.<br>Rápido · Seguro · Compatible.")))
        self.go(0)
        self.refresh_list()
        QApplication.instance().installEventFilter(self)     # arrastrar la ventana desde el fondo
        self.timer = QTimer(self); self.timer.timeout.connect(self.watch_tick); self.apply_watch()
        QTimer.singleShot(400, self.preview)
        if settings.get("auto_update_check"): QTimer.singleShot(2500, self.check_updates)

    # ---------- ventana ----------
    def eventFilter(self, obj, ev):
        if (ev.type() == QEvent.MouseButtonPress and ev.button() == Qt.LeftButton
                and isinstance(obj, QWidget) and obj.window() is self):
            w = obj
            while w is not None and w is not self:
                if isinstance(w, (QAbstractButton, QLineEdit, QAbstractItemView, QPlainTextEdit, QScrollBar, QComboBox)):
                    return False
                w = w.parentWidget()
            h = self.windowHandle()
            if h is not None and h.startSystemMove():
                return True
        return False

    def go(self, i):
        for j, b in enumerate(self.nav):
            b.setChecked(j == i); b.setIcon(ui_icon(self.tab_kinds[j], CYAN if j == i else TEXT, 22))
        self.pages.setCurrentIndex(i)

    def scroll(self, body):
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setFrameShape(QFrame.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff); sa.viewport().setAutoFillBackground(False)
        body.setObjectName("body"); sa.setWidget(body); return sa

    def info_page(self, html, button=None):
        wrap = QWidget(); wl = QVBoxLayout(wrap); wl.setContentsMargins(32, 14, 32, 14)
        card = QFrame(); card.setObjectName("card"); cl = QVBoxLayout(card); cl.setContentsMargins(24, 20, 24, 20)
        l = QLabel(html); l.setObjectName("page"); l.setAlignment(Qt.AlignTop | Qt.AlignLeft); l.setWordWrap(True)
        cl.addWidget(l)
        if button:
            bt = QPushButton(button[0]); bt.setObjectName("create"); bt.setCursor(Qt.PointingHandCursor); bt.clicked.connect(button[1])
            bt.setFixedWidth(280); cl.addWidget(bt)
        wl.addWidget(card); wl.addStretch(); return wrap

    def card(self, kind, title):
        f = QFrame(); f.setObjectName("card"); v = QVBoxLayout(f); v.setContentsMargins(20, 14, 20, 16); v.setSpacing(10)
        h = QHBoxLayout(); h.setSpacing(12); t = QLabel(title); t.setObjectName("h")
        h.addWidget(icon_label(kind, CYAN, 22)); h.addWidget(t); h.addStretch(); v.addLayout(h)
        return f, v

    # ---------- inicio ----------
    def home(self):
        w = QWidget(); g = QVBoxLayout(w); g.setContentsMargins(32, 18, 32, 20); g.setSpacing(18)

        # --- carpetas a sincronizar ---
        fc = QFrame(); fc.setObjectName("card"); fv = QVBoxLayout(fc); fv.setContentsMargins(20, 16, 20, 16); fv.setSpacing(12)
        top = QHBoxLayout(); top.setSpacing(14)
        accent = QFrame(); accent.setObjectName("accent"); accent.setFixedSize(3, 40)
        tv = QVBoxLayout(); tv.setSpacing(2)
        t = QLabel(T("Carpetas a sincronizar")); t.setObjectName("h2")
        self.folder_sub = QLabel(""); self.folder_sub.setObjectName("muted")
        tv.addWidget(t); tv.addWidget(self.folder_sub)
        self.btn_add = QPushButton(T("AÑADIR")); self.btn_remove = QPushButton(T("QUITAR"))
        for bt, fn in ((self.btn_add, self.add_folder), (self.btn_remove, self.remove_folder)):
            bt.setObjectName("chip"); bt.setCursor(Qt.PointingHandCursor); bt.clicked.connect(fn)
        top.addWidget(accent); top.addWidget(icon_label("drive", "#c9d3e0", 30)); top.addLayout(tv, 1)
        top.addWidget(self.btn_add); top.addWidget(self.btn_remove); fv.addLayout(top)

        self.flist = QListWidget(); self.flist.setIconSize(QSize(22, 22)); self.flist.setMinimumHeight(110); self.flist.setMaximumHeight(210)
        self.flist.currentItemChanged.connect(self.on_folder_sel); fv.addWidget(self.flist)

        prow = QHBoxLayout(); prow.setSpacing(10); pl = QLabel(T("Programas")); pl.setObjectName("muted"); prow.addWidget(pl)
        self.progs = {}; saved = settings.get("programs") or ["serato"]
        for k, a in ADAPTERS.items():
            b = QPushButton(); b.setObjectName("prog"); b.setCheckable(True); b.setChecked(k in saved)
            b.setCursor(Qt.PointingHandCursor)
            def upd(_=None, b=b, lbl=a.label): b.setText(("✔  " if b.isChecked() else "○  ") + lbl)
            b.toggled.connect(upd); upd(); self.progs[k] = b; prow.addWidget(b)
            b.clicked.connect(self.progs_changed)
        prow.addStretch(); fv.addLayout(prow); g.addWidget(fc)

        # --- acciones ---
        arow = QHBoxLayout(); arow.setSpacing(18); arow.addStretch()
        self.new_btn = QPushButton("  " + T("CREAR PLAYLIST")); self.new_btn.setObjectName("bigo"); self.new_btn.setEnabled(False)
        self.new_btn.setIcon(ui_icon("plus", CYAN, 26)); self.new_btn.setIconSize(QSize(26, 26))
        self.new_btn.setMinimumWidth(270); self.new_btn.setCursor(Qt.PointingHandCursor); self.new_btn.clicked.connect(self.create_backup)
        self.go_btn = QPushButton("  " + T("ACTUALIZAR")); self.go_btn.setObjectName("big"); self.go_btn.setEnabled(False)
        self.go_btn.setIcon(ui_icon("refresh", "#06151b", 30)); self.go_btn.setIconSize(QSize(30, 30))
        self.go_btn.setMinimumWidth(270); self.go_btn.setCursor(Qt.PointingHandCursor); self.go_btn.clicked.connect(self.update_now)
        glow = QGraphicsDropShadowEffect(self.go_btn); glow.setBlurRadius(30); glow.setOffset(0, 0); glow.setColor(QColor(79, 211, 236, 110))
        self.go_btn.setGraphicsEffect(glow)
        arow.addWidget(self.new_btn); arow.addWidget(self.go_btn); arow.addStretch(); g.addLayout(arow)

        # --- resumen de operaciones (plegable) ---
        sp = QFrame(); sp.setObjectName("card"); sv = QVBoxLayout(sp); sv.setContentsMargins(18, 4, 18, 8); sv.setSpacing(6)
        hd = QHBoxLayout(); hd.setSpacing(6)
        self.sum_btn = QPushButton("  " + T("Resumen de operaciones")); self.sum_btn.setObjectName("sumhead")
        self.sum_btn.setIcon(ui_icon("clipboard", MUTED, 26)); self.sum_btn.setIconSize(QSize(26, 26)); self.sum_btn.setCursor(Qt.PointingHandCursor)
        self.sum_chev = QPushButton(); self.sum_chev.setObjectName("sumhead"); self.sum_chev.setIconSize(QSize(24, 24)); self.sum_chev.setCursor(Qt.PointingHandCursor)
        for b in (self.sum_btn, self.sum_chev): b.clicked.connect(lambda: self.set_summary_open(not self.sum_open))
        self.status = QLabel(""); self.status.setObjectName("note")
        self.bar = QProgressBar(); self.bar.setTextVisible(False); self.bar.setFixedSize(160, 8); self.bar.hide()
        hd.addWidget(self.sum_btn); hd.addWidget(self.sum_chev); hd.addStretch(); hd.addWidget(self.status); hd.addWidget(self.bar); sv.addLayout(hd)

        self.sum_body = QWidget(); bv = QVBoxLayout(self.sum_body); bv.setContentsMargins(0, 0, 0, 6); bv.setSpacing(10)
        sr = QHBoxLayout(); sr.setSpacing(30)
        l1, self.n_new, t1 = stat_row(GREEN, "+"); t1.setText(T("Canciones nuevas"))
        l2, self.n_del, t2 = stat_row(RED, "−"); t2.setText(T("Canciones eliminadas"))
        l3, self.n_mv, t3 = stat_row(CYAN, "⇄"); t3.setText(T("Canciones movidas"))
        for l in (l1, l2, l3): sr.addLayout(l)
        sr.addStretch(); bv.addLayout(sr)
        self.tree = QTreeWidget(); self.tree.setHeaderHidden(True); self.tree.setColumnCount(3)
        self.tree.setIconSize(QSize(22, 22)); self.tree.setIndentation(24); self.tree.setMinimumHeight(150)
        hh = self.tree.header(); hh.setStretchLastSection(False)
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents); hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        bv.addWidget(self.tree)
        self.log = QPlainTextEdit(); self.log.setReadOnly(True); self.log.setMinimumHeight(110); bv.addWidget(self.log)
        br = QHBoxLayout(); br.setSpacing(10)
        rb = QPushButton(T("↩  Restaurar")); rb.setObjectName("ghost"); rb.setCursor(Qt.PointingHandCursor); rb.clicked.connect(self.open_restore)
        cl = QPushButton(T("Limpiar")); cl.setObjectName("ghost"); cl.setCursor(Qt.PointingHandCursor); cl.clicked.connect(self.log.clear)
        br.addWidget(rb); br.addWidget(cl); br.addStretch(); bv.addLayout(br)
        sv.addWidget(self.sum_body); g.addWidget(sp); g.addStretch(1)
        self.set_summary_open(False)
        return w

    def set_summary_open(self, on):
        self.sum_open = on; self.sum_body.setVisible(on)
        self.sum_chev.setIcon(ui_icon("chevup" if on else "chevdown", MUTED, 24))

    # ---------- carpetas ----------
    def save_folders(self): settings.put("folders", list(self.folders))

    def progs_changed(self):
        settings.put("programs", self.selected()); self.preview()

    def current(self):
        it = self.flist.currentItem()
        return it.data(Qt.UserRole) if it else None

    def refresh_list(self):
        cur = self.current(); progs = self.selected()
        fm = QFontMetrics(self.flist.font())
        self.flist.blockSignals(True); self.flist.clear()
        for f in self.folders:
            st = ""
            if progs and self.states:
                miss = [ADAPTERS[k].label for k in progs if self.states.get((f, k)) == "none"]
                rep = [ADAPTERS[k].label for k in progs if self.states.get((f, k)) == "repair"]
                if not os.path.isdir(f): st = T("No disponible")
                elif rep: st = T("Falta en: {l}", l=", ".join(rep))
                elif miss: st = T("Sin crear en: {l}", l=", ".join(miss))
                elif any((f, k) in self.states for k in progs): st = T("Creada ✔")
            it = QListWidgetItem(icon("root"), state.lib_name(f) + "\n" + fm.elidedText(f, Qt.ElideMiddle, 460) + (f"   ·   {st}" if st else ""))
            it.setData(Qt.UserRole, f); it.setToolTip(f); self.flist.addItem(it)
        row = self.folders.index(cur) if cur in self.folders else (0 if self.folders else -1)
        if row >= 0: self.flist.setCurrentRow(row)
        self.flist.blockSignals(False)
        n = len(self.folders)
        self.folder_sub.setText(T("Aún no hay carpetas. Pulsa «Añadir» para elegir tu música.") if n == 0
                                else T("{n} carpeta", n=n) if n == 1 else T("{n} carpetas", n=n))
        self.sync_buttons()

    def on_folder_sel(self, *_):
        self.sync_buttons(); QTimer.singleShot(0, self.preview)

    def add_folder(self):
        d = QFileDialog.getExistingDirectory(self, T("Carpeta de música"), os.path.expanduser("~/Music"))
        if not d: return
        d = os.path.abspath(d)
        if d in self.folders:
            self.say(T("Esa carpeta ya está en la lista.")); self.select_folder(d); return
        self.folders.append(d); self.save_folders(); self.refresh_list(); self.select_folder(d)
        self.say(T("Carpeta añadida: «{n}».", n=state.lib_name(d)))
        QTimer.singleShot(0, self.preview)

    def select_folder(self, path):
        if path in self.folders: self.flist.setCurrentRow(self.folders.index(path))

    def remove_folder(self):
        p = self.current()
        if self.busy or not p: return
        self.folders = [f for f in self.folders if f != p]; self.save_folders()
        self.say(T("Carpeta quitada de la lista (tus playlists en los programas no se borran)."))
        self.tree.clear(); self.refresh_list(); QTimer.singleShot(0, self.preview)

    # ---------- configuracion ----------
    def settings_page(self):
        w = QWidget(); g = QVBoxLayout(w); g.setContentsMargins(32, 10, 32, 14); g.setSpacing(12)
        def row(label, widget):
            r = QHBoxLayout(); l = QLabel(label); l.setMinimumWidth(300); r.addWidget(l); r.addWidget(widget); r.addStretch(); return r

        c, v = self.card("gear", T("General"))
        lang = QComboBox(); lang.addItems(["Español", "English"]); lang.setCurrentIndex(1 if settings.get("lang") == "en" else 0)
        lang.currentIndexChanged.connect(self.set_lang); v.addLayout(row(T("Idioma"), lang))
        keep = QComboBox(); keep.addItems(["5", "10", "15", "30"]); keep.setCurrentText(str(settings.get("keep")))
        keep.currentTextChanged.connect(lambda t: settings.put("keep", int(t))); v.addLayout(row(T("Backups a conservar por programa"), keep))
        so = QCheckBox(T("Serato: mantener mis crates en orden alfabético (reinicia el orden manual de crates)")); so.setChecked(bool(settings.get("serato_sort")))
        so.toggled.connect(lambda b: settings.put("serato_sort", b)); v.addWidget(so)
        lbl = QLabel(rb_user_xml() or T("No detectado (se creará uno nuevo)")); lbl.setWordWrap(True)
        lbl.setTextInteractionFlags(Qt.TextSelectableByMouse); lbl.setMinimumWidth(320)
        def pick_xml():
            f, _ = QFileDialog.getOpenFileName(self, T("XML de Rekordbox (opcional)"), os.path.expanduser("~"), "XML (*.xml)")
            if f: settings.put("rekordbox_xml", f); lbl.setText(f)
        def auto_xml():
            settings.put("rekordbox_xml", ""); lbl.setText(rb_user_xml() or T("No detectado (se creará uno nuevo)"))
        b1 = QPushButton(T("Cambiar…")); b2 = QPushButton(T("Automático"))
        for bt, fn in ((b1, pick_xml), (b2, auto_xml)):
            bt.setObjectName("ghost"); bt.setCursor(Qt.PointingHandCursor); bt.clicked.connect(fn)
        r2 = row(T("XML de Rekordbox en uso"), lbl); r2.insertWidget(r2.count() - 1, b1); r2.insertWidget(r2.count() - 1, b2)
        v.addLayout(r2); g.addWidget(c)

        c, v = self.card("refresh", T("Actualizaciones"))
        cur = QLabel(T("Versión instalada: <b>v{v}</b>", v=__version__)); cur.setObjectName("page"); v.addWidget(cur)
        self.up_state = QLabel(T("Aún no se ha comprobado.")); self.up_state.setObjectName("page"); self.up_state.setWordWrap(True); v.addWidget(self.up_state)
        self.up_notes = QLabel(""); self.up_notes.setObjectName("note"); self.up_notes.setWordWrap(True)
        self.up_notes.setTextInteractionFlags(Qt.TextSelectableByMouse); v.addWidget(self.up_notes)
        self.up_bar = QProgressBar(); self.up_bar.setTextVisible(False); self.up_bar.setFixedHeight(8); self.up_bar.hide(); v.addWidget(self.up_bar)
        row_u = QHBoxLayout(); row_u.setSpacing(10)
        self.up_check = QPushButton(T("Buscar actualizaciones")); self.up_check.setObjectName("create"); self.up_check.setFixedWidth(230)
        self.up_check.setCursor(Qt.PointingHandCursor); self.up_check.clicked.connect(lambda: self.check_updates(True))
        self.up_dl = QPushButton(T("Descargar")); self.up_dl.setObjectName("ghost"); self.up_dl.setEnabled(False); self.up_dl.setCursor(Qt.PointingHandCursor)
        self.up_dl.clicked.connect(lambda: self.up_info and webbrowser.open(self.up_info["page"]))
        self.up_inst = QPushButton(T("Instalar ahora")); self.up_inst.setObjectName("go"); self.up_inst.setEnabled(False)
        self.up_inst.setFixedWidth(200); self.up_inst.setCursor(Qt.PointingHandCursor); self.up_inst.clicked.connect(self.install_update)
        for b in (self.up_check, self.up_dl, self.up_inst): row_u.addWidget(b)
        row_u.addStretch(); v.addLayout(row_u)
        au = QCheckBox(T("Buscar actualizaciones al abrir la app")); au.setChecked(bool(settings.get("auto_update_check")))
        au.toggled.connect(lambda b: settings.put("auto_update_check", b)); v.addWidget(au)
        hint = QLabel(T("Las versiones se publican en GitHub. Si instalas desde aquí, macOS puede pedirte otra vez el permiso «Acceso total al disco».")); hint.setObjectName("note"); hint.setWordWrap(True); v.addWidget(hint)
        g.addWidget(c)

        c, v = self.card("eye", T("Carpeta vigilada"))
        wt = QCheckBox(T("Vigilar mis backups y avisar cuando agregues o quites música")); wt.setChecked(bool(settings.get("watch")))
        wt.toggled.connect(lambda b: [settings.put("watch", b), self.apply_watch()]); v.addWidget(wt)
        iv = QComboBox(); iv.addItems(["1", "5", "15", "30"]); iv.setCurrentText(str(settings.get("interval")))
        iv.currentTextChanged.connect(lambda t: [settings.put("interval", int(t)), self.apply_watch()])
        v.addLayout(row(T("Revisar cada (minutos)"), iv))
        au2 = QCheckBox(T("Actualizar automáticamente (solo si el programa DJ está cerrado)")); au2.setChecked(bool(settings.get("auto")))
        au2.toggled.connect(lambda b: settings.put("auto", b)); v.addWidget(au2); g.addWidget(c)

        c, v = self.card("box", T("Datos"))
        r = QHBoxLayout(); r.setSpacing(10); r_b = QHBoxLayout(); r_b.setSpacing(10)
        for n_, (text, fn) in enumerate([(T("Ver y restaurar backups…"), self.open_restore),
                         (T("Abrir carpeta de backups"), lambda: backup.open_folder(backup.backups_dir())),
                         (T("Pasos finales de Rekordbox"), lambda: self.show_rb_guide(True)),
                         (T("Diagnóstico de Rekordbox"), lambda: QMessageBox.information(self, APP_NAME, __import__("djsync.adapters.rekordbox", fromlist=["x"]).diagnose()))]):
            b = QPushButton(text); b.setObjectName("ghost"); b.setCursor(Qt.PointingHandCursor); b.clicked.connect(fn); (r if n_ < 2 else r_b).addWidget(b)
        r.addStretch(); r_b.addStretch(); v.addLayout(r); v.addLayout(r_b); g.addWidget(c); g.addStretch()
        return w

    def set_lang(self, i):
        settings.put("lang", "en" if i == 1 else "es")
        QMessageBox.information(self, APP_NAME, "Reinicia la app para aplicar el idioma.\nRestart the app to apply the language.")

    # ---------- actualizaciones de la app ----------
    def check_updates(self, manual=False):
        if self.up_worker is not None and self.up_worker.isRunning(): return
        self.up_state.setText(T("Comprobando…"))
        w = Worker(lambda log, prog: updater.latest()); self.up_worker = w
        w.done.connect(lambda info: self.on_update_info(info, manual))
        w.fail.connect(lambda e: self.up_state.setText(T("No pude comprobar las actualizaciones. Revisa tu conexión a internet.")))
        w.start()

    def on_update_info(self, info, manual):
        self.up_info = info; self.up_dl.setEnabled(False); self.up_inst.setEnabled(False); self.up_notes.setText("")
        self.nav[1].setText("  " + T("Configuración"))
        if not info or not info.get("version"):
            self.up_state.setText(T("Todavía no hay versiones publicadas en GitHub.")); return
        if not updater.is_newer(info["version"]):
            self.up_state.setText(T("Estás al día ✔ (v{v})", v=__version__)); return
        self.up_state.setText(T("<b style='color:#ffb02e'>Hay una versión nueva: v{v}</b>", v=info["version"]))
        notes = info.get("notes", "")
        if notes: self.up_notes.setText(notes[:500] + ("…" if len(notes) > 500 else ""))
        self.up_dl.setEnabled(True); self.up_inst.setEnabled(updater.can_self_install() and updater.pick_asset(info["assets"]) is not None)
        self.nav[1].setText("  " + T("Configuración") + "  ●")
        if not manual: self.say(T("Hay una versión nueva: v{v}. Ve a Configuración.", v=info["version"]))

    def install_update(self):
        info = self.up_info; pick = updater.pick_asset(info["assets"]) if info else None
        if self.busy or not pick: return
        name, url = pick
        if QMessageBox.question(self, APP_NAME, T("La app se cerrará y se abrirá de nuevo con la versión nueva. macOS puede pedirte otra vez el permiso «Acceso total al disco».\n\n¿Instalar ahora?")) != QMessageBox.Yes: return
        def job(log, prog):
            dest = os.path.join(tempfile.gettempdir(), name)
            updater.download(url, dest, lambda a, b: prog(a, b, T("Descargando… {p}%", p=int(100 * a / b) if b else 0)))
            prog(0, 0, T("Instalando…")); updater.install_mac(dest); return True
        self.busy = True; self.sync_buttons(); self.up_bar.setRange(0, 0); self.up_bar.show()
        w = Worker(job); self.up_worker = w
        w.prog.connect(self.on_up_prog)
        w.done.connect(lambda _: [self.up_state.setText(T("Instalando… la app se reiniciará sola.")), QTimer.singleShot(600, QApplication.quit)])
        w.fail.connect(self.install_failed); w.start()

    def on_up_prog(self, v, total, text):
        if total <= 0: self.up_bar.setRange(0, 0)
        else: self.up_bar.setRange(0, total); self.up_bar.setValue(v)
        if text: self.up_state.setText(text)

    def install_failed(self, e):
        self.busy = False; self.up_bar.hide(); self.sync_buttons()
        self.up_state.setText(T("No pude instalar la actualización: {e}\nPuedes usar «Descargar».", e=e))

    # ---------- utilidades ----------
    def say(self, m): self.log.appendPlainText("✔  " + m)
    def warn(self, m): self.log.appendPlainText("✖  " + m)

    def log_summary(self, title, rows):
        """Bloque fijo en 'Resumen de operaciones' con lo que se hizo."""
        self.log.appendPlainText(f"━━  {title}  ·  {datetime.now().strftime('%d/%m %H:%M')}  ━━")
        for r in rows:
            self.log.appendPlainText(f"     {r.get('folder', '')}  ·  {r['label']}:  {r['lists']} {T('Listas')}  ·  {r['songs']} {T('Canciones')}  —  {r['detail']}")

    def selected(self): return [k for k, b in self.progs.items() if b.isChecked()]

    def sync_buttons(self):
        self.new_btn.setEnabled(not self.busy and self.can_new)
        self.go_btn.setEnabled(not self.busy and self.can_upd)
        self.btn_add.setEnabled(not self.busy)
        self.btn_remove.setEnabled(not self.busy and self.flist.currentItem() is not None)

    def on_prog(self, v, total, text):
        if total <= 0: self.bar.setRange(0, 0)
        else: self.bar.setRange(0, total); self.bar.setValue(v)
        if text: self.status.setText(text)

    def run_job(self, job, on_done, refresh_on_fail=True, open_summary=True):
        if self.busy: return False
        self.busy = True; self.sync_buttons(); self.bar.setRange(0, 0); self.bar.show(); self.status.setText("")
        if open_summary: self.set_summary_open(True)
        w = Worker(job); self.worker = w
        w.msg.connect(self.say); w.prog.connect(self.on_prog)
        w.done.connect(lambda r: self.job_end(on_done, r))
        w.fail.connect(lambda e: self.job_fail(e, refresh_on_fail))
        w.start(); return True

    def job_end(self, cb, r):
        self.busy = False; self.bar.hide(); self.status.setText("")
        try: cb(r)
        except Exception as e:
            self.warn(f"{type(e).__name__}: {e}"); _log_exc()
        self.sync_buttons()

    def job_fail(self, e, refresh):
        self.busy = False; self.bar.hide(); self.status.setText(""); self.warn(e); self.sync_buttons()
        if refresh: self.preview()

    # ---------- vista previa ----------
    def render_diff(self, d, snap):
        self.tree.clear(); items = {}
        keys = set(snap) | set(d["per"]); parents = {k.rpartition("/")[0] for k in keys}
        def total(key): return sum(len(v) for k, v in snap.items() if k == key or k.startswith(key + "/"))
        def item(key):
            if key in items: return items[key]
            parent = key.rpartition("/")[0]
            it = QTreeWidgetItem(item(parent) if parent else self.tree, [key.rpartition("/")[2]]); items[key] = it
            it.setIcon(0, icon("root" if "/" not in key else "folder" if key in parents else "playlist"))
            return it
        for key in sorted(keys, key=scanner.path_key):
            it = item(key); c = d["per"].get(key, {}); n = total(key)
            it.setText(1, T("{n} pista", n=n) if n == 1 else T("{n} pistas", n=n)); it.setForeground(1, QColor("#8b97a9"))
            txt = " ".join(x for x in [T("+ {n} nuevas", n=c["new"]) if c.get("new") else "",
                                       T("− {n} eliminadas", n=c["removed"]) if c.get("removed") else "",
                                       T("⇄ {n} movidas", n=c["moved"]) if c.get("moved") else ""] if x)
            it.setText(2, txt); it.setForeground(2, QColor(GREEN if c.get("new") else RED if c.get("removed") else CYAN))
        self.tree.expandAll()
        self.n_new.setText(str(len(d["new"]))); self.n_del.setText(str(len(d["removed"]))); self.n_mv.setText(str(len(d["moved"])))

    def detail(self, d):
        for k, t in d["new"][:15]: self.say(T("＋ {t}  →  {k}", t=os.path.basename(t), k=k))
        for k, t in d["removed"][:15]: self.say(T("− {t}  (ya no está en {k})", t=os.path.basename(t), k=k))
        for a, b, t in d["moved"][:15]: self.say(T("⇄ {t}:  {a}  →  {b}", t=os.path.basename(t), a=a, b=b))
        for k in d.get("folders_new", [])[:15]: self.say(T("＋ carpeta vacía: {k}", k=k))
        for k in d.get("folders_removed", [])[:15]: self.say(T("− carpeta vacía eliminada: {k}", k=k))
        extra = len(d["new"]) + len(d["removed"]) + len(d["moved"]) - 45
        if extra > 0: self.say(T("... y {n} cambios más", n=extra))

    def preview(self):
        """Revisa TODAS las carpetas de la lista (estado) y muestra el detalle de cambios de la seleccionada."""
        if self.busy: return
        progs = self.selected(); folders = list(self.folders); path = self.current()
        if not folders or not progs:
            self.can_new = self.can_upd = False; self.states = {}
            self.render_diff({"new": [], "removed": [], "moved": [], "per": {}}, {}); self.refresh_list(); return
        if path: path = os.path.abspath(path)
        def job(log, prog):
            states = {}
            for f in folders:
                for k in progs:
                    ctx = ops.context(k, f) if os.path.isdir(f) else None
                    states[(f, k)] = "none" if not ctx else ("repair" if ops.is_missing(k, f) else "ok")
            res = None
            if path and os.path.isdir(path):
                ctxs = {k: ops.context(k, path) for k in progs}
                reg = [k for k in progs if ctxs[k]]
                log(T("Escaneando carpeta: {p} ...", p=path))
                node = scanner.scan(path, lambda n: prog(0, 0, T("Escaneando… {n} canciones", n=n)))
                if reg:
                    root, prefix = ctxs[reg[0]]; new = scanner.flatten(node, prefix)
                    d = state.diff(state.load(root, reg[0]), new, prefix); d["migrated"] = state.needs_migration(root, reg[0])
                    d["repair"] = []
                    for k in reg:                      # revisa que el backup siga DE VERDAD en cada programa
                        rk = ctxs[k][0]; ln = state.lib_name(rk)
                        sc = {a: b for a, b in state.load(rk, k).items() if a.split("/")[0] == ln}
                        try:
                            if sc and not d["migrated"] and not ADAPTERS[k]().is_present(sc, ln): d["repair"].append(ADAPTERS[k].label)
                        except Exception: pass
                    res = (new, d, [k for k in progs if not ctxs[k]], ctxs.get(reg[0]))
                else:
                    res = (scanner.flatten(node, state.lib_name(path)), None, list(progs), None)
            return states, res
        def done(r):
            states, res = r
            if path != (os.path.abspath(self.current()) if self.current() else None) or folders != self.folders:
                QTimer.singleShot(0, self.preview); return
            self.states = states
            empty = {path} if (res and not res[0]) else set()
            self.can_new = any(v in ("none", "repair") and f not in empty for (f, k), v in states.items())
            self.can_upd = any(v in ("ok", "repair") for v in states.values())
            self.refresh_list()
            if res is None:
                self.render_diff({"new": [], "removed": [], "moved": [], "per": {}}, {}); return
            snap, d, miss, ctx0 = res
            if d is None:
                self.render_diff({"new": [], "removed": [], "moved": [], "per": {}}, snap)
                self.say(T("Backup nuevo «{name}»: {c} crates, {s} canciones. Pulsa «Crear playlist».",
                           name=state.lib_name(path), c=len(snap), s=sum(len(v) for v in snap.values())))
            else:
                if self.last_op and self.last_op[0] != path: self.last_op = None
                if self.last_op and not state.changed(d):
                    self.render_diff(self.last_op[1], snap)      # muestra lo que hizo la ultima actualizacion
                else:
                    self.last_op = None
                    self.render_diff(d, snap); self.detail(d)
                self.say(T("Listo. {a} nuevas, {b} eliminadas, {c} movidas.", a=len(d["new"]), b=len(d["removed"]), c=len(d["moved"])))
                if d.get("repair"): self.say(T("«{n}» ya no está en {l}. Pulsa «Crear playlist» (o «Actualizar») para volver a crearlo.", n=state.lib_name(ctx0[0]), l=", ".join(d["repair"])))
                if d.get("migrated"): self.say(T("Este backup se actualizará al formato nuevo (lista aparte para los temas sueltos). Pulsa «Actualizar»."))
                if miss: self.say(T("Aún no está en: {l}. Pulsa «Crear playlist» para agregarlo.", l=", ".join(ADAPTERS[k].label for k in miss)))
                if state.changed(d): self.set_summary_open(True)
        self.run_job(job, done, refresh_on_fail=False, open_summary=False)

    def guard(self, progs):
        busy = [ADAPTERS[k].label for k in progs if k in ADAPTERS and ADAPTERS[k].needs_closed and app_running(ADAPTERS[k].process_name)]
        if busy:
            QMessageBox.warning(self, APP_NAME, T("Cierra estos programas antes de continuar:\n• {l}", l="\n• ".join(busy)))
        return not busy

    def need_inputs(self):
        if not self.folders: self.warn(T("Añade una carpeta de música para empezar.")); return False
        if not self.selected(): self.warn(T("Elige al menos un programa (Serato, Rekordbox o Traktor).")); return False
        return True

    # ---------- crear ----------
    def create_backup(self):
        if self.busy or not self.need_inputs(): return
        self.last_op = None
        progs = self.selected(); plan, seen = [], {}
        for path in list(self.folders):
            path = os.path.abspath(path); name = state.lib_name(path)
            if not os.path.isdir(path):
                self.warn(T("La carpeta «{n}» no está disponible (¿disco desconectado?).", n=name)); continue
            todo = [k for k in progs if not state.find_root(path, k) or ops.is_missing(k, path)]   # los que no lo tienen, o ya lo borraste
            for k in progs:
                if k not in todo: self.say(T("{label}: este backup ya está creado. Usa «Actualizar».", label=ADAPTERS[k].label) + f"  [{name}]")
            for k in list(todo):
                if [r for r in state.libs(k) if state.lib_name(r) == name and os.path.abspath(r) != path] or seen.get((k, name), path) != path:
                    self.warn(T("Ya existe otro backup llamado «{n}». Renombra la carpeta.", n=name)); todo.remove(k)
                else:
                    seen[(k, name)] = path
            if todo: plan.append((path, todo))
        if not plan:
            self.say(T("Nada que crear: todas las carpetas ya están creadas en los programas elegidos. Usa «Actualizar».")); return
        allp = sorted({k for _, t in plan for k in t})
        if not self.guard(allp): return
        if "rekordbox" in allp and not rb_user_xml():
            box = QMessageBox(self); box.setWindowTitle(APP_NAME)
            box.setText(T("No encontré el XML de Rekordbox donde están tus playlists.\n\nPuedes elegir tu XML (en Rekordbox: Archivo > Exportar colección en formato xml) para agregar ahí tus backups, o crear uno nuevo."))
            pick = box.addButton(T("Elegir mi XML…"), QMessageBox.ButtonRole.AcceptRole)
            new = box.addButton(T("Crear uno nuevo"), QMessageBox.ButtonRole.ActionRole)
            box.addButton(T("Cancelar"), QMessageBox.ButtonRole.RejectRole)
            box.exec(); clicked = box.clickedButton()
            if clicked == pick:
                f, _ = QFileDialog.getOpenFileName(self, T("XML de Rekordbox (opcional)"), os.path.expanduser("~"), "XML (*.xml)")
                if not f: return
                settings.put("rekordbox_xml", f)
            elif clicked == new:
                settings.put("rekordbox_xml", RB_OUT)          # recordar: los siguientes backups se suman a ese archivo
            else:
                return
        final = []
        for path, todo in plan:
            name = state.lib_name(path)
            found = [ADAPTERS[k].label for k in todo if name in ADAPTERS[k]().existing_top_names(path)]
            if found and QMessageBox.question(self, APP_NAME, T("En {l} ya existe una lista llamada «{n}» que no creó esta app (en Serato se reemplaza; en Traktor y Rekordbox quedaría duplicada).\n¿Crear de todos modos?",
                                                               l=", ".join(found), n=name)) != QMessageBox.Yes: continue
            final.append((path, todo))
        if not final: return
        def job(log, prog):
            outs, errs = [], []
            for path, todo in final:
                out, e = ops.create(path, todo, log, prog)
                for o in out: o["folder"] = state.lib_name(path)
                outs += out; errs += [f"{state.lib_name(path)}: {x}" for x in e]
            return outs, errs
        def done(r):
            out, errs = r
            for o in out: self.say(o["msg"])
            for e in errs: self.warn(e)
            rows = [{"folder": o["folder"], "label": o["label"], "lists": o["lists"], "songs": o["songs"], "detail": T("Creado")} for o in out]
            if rows: self.log_summary(T("Crear playlist"), rows)
            QTimer.singleShot(200, lambda: self.show_summary(rows, errs, any(o["k"] == "rekordbox" for o in out)))
            QTimer.singleShot(0, self.preview)
        self.run_job(job, done)

    # ---------- actualizar ----------
    def update_now(self):
        if self.busy or not self.need_inputs(): return
        self.last_op = None
        progs = self.selected(); plan = []
        for path in list(self.folders):
            path = os.path.abspath(path); name = state.lib_name(path)
            if not os.path.isdir(path):
                self.warn(T("La carpeta «{n}» no está disponible (¿disco desconectado?).", n=name)); continue
            ps = [k for k in progs if ops.context(k, path)]
            if not ps:
                self.warn(T("Primero crea las playlists de «{n}».", n=name)); continue
            miss = [ADAPTERS[k].label for k in progs if k not in ps]
            if miss: self.say(T("Aún no está en: {l}. Pulsa «Crear playlist» para agregarlo.", l=", ".join(miss)) + f"  [{name}]")
            plan.append((path, ps))
        if not plan or not self.guard(sorted({k for _, ps in plan for k in ps})): return
        self.do_update_many(plan)

    def do_update(self, path, progs, auto=False):
        self.do_update_many([(os.path.abspath(path), progs)], auto)

    def do_update_many(self, plan, auto=False):
        def job(log, prog):
            allres, allerrs = [], []
            for path, ps in plan:
                res, errs = ops.update(path, ps, log, prog)
                allres += [(os.path.abspath(path),) + tuple(r) for r in res]
                allerrs += [f"{state.lib_name(path)}: {e}" for e in errs]
            return allres, allerrs
        def done(r):
            res, errs = r
            cur = os.path.abspath(self.current()) if self.current() else None
            best = None
            for path, k, d, new, msg in res:
                self.say(msg)
                if state.changed(d):
                    if path == cur:
                        self.render_diff(d, new); self.detail(d)
                        n = len(d["new"]) + len(d["removed"]) + len(d["moved"])
                        if best is None or n > best[0]: best = (n, d, new)
                    self.say(T("{label}: {a} agregadas, {b} eliminadas, {c} movidas.", label=ADAPTERS[k].label,
                               a=len(d["new"]), b=len(d["removed"]), c=len(d["moved"])))
            for e in errs: self.warn(e)
            self.last_op = (cur, best[1], best[2]) if best else None
            rows, rb = [], False
            for path, k, d, new, msg in res:
                ch = state.changed(d); rb = rb or (k == "rekordbox" and bool(ch))
                rows.append({"folder": state.lib_name(path), "label": ADAPTERS[k].label, "lists": len(new), "songs": sum(len(x) for x in new.values()),
                             "detail": (f"+{len(d['new'])}  −{len(d['removed'])}  ⇄{len(d['moved'])}" if (d["new"] or d["removed"] or d["moved"]) else T("Carpetas: +{a} −{b}", a=len(d.get("folders_new", [])), b=len(d.get("folders_removed", []))) if (d.get("folders_new") or d.get("folders_removed")) else T("Reparado: se volvió a crear") if d.get("repaired") else T("Formato actualizado")) if ch else T("Sin cambios")})
            if rows: self.log_summary(T("Actualizar"), rows)
            QTimer.singleShot(200, lambda: self.show_summary(rows, errs, rb))
            QTimer.singleShot(0, self.preview)
        self.run_job(job, done)

    def show_summary(self, rows, errs, rekordbox):
        if rows or errs: SummaryDialog(self, rows, errs, rekordbox).exec()

    def show_rb_guide(self, force=False):
        if force or not settings.get("rb_guide_hide"): RekordboxGuide(self).exec()

    # ---------- restaurar ----------
    def open_restore(self):
        if not self.busy: RestoreDialog(self).exec()

    def run_restore(self, run):
        program = next((b.get("program") for b in backup.list_backups() if b["run"] == run), None)
        if program in ADAPTERS and not self.guard([program]): return
        def job(log, prog):
            prog(0, 0, T("Restaurando backup..."))
            return backup.restore(run, log)
        self.run_job(job, lambda n: [self.say(T("Backup restaurado ({n} elementos).", n=n)), self.preview()])

    # ---------- carpeta vigilada ----------
    def apply_watch(self):
        self.timer.stop(); self.sigs = {}
        if settings.get("watch"):
            self.timer.start(max(1, int(settings.get("interval"))) * 60000)
            QTimer.singleShot(1500, self.watch_tick)

    def watch_tick(self):
        if self.busy or (self.wworker is not None and self.wworker.isRunning()): return
        libs = {}
        for k in ADAPTERS:
            for r in state.libs(k):
                if os.path.isdir(r): libs.setdefault(r, []).append(k)
        if not libs: return
        w = Worker(lambda log, prog: {r: scanner.signature(r) for r in libs}); self.wworker = w
        w.done.connect(lambda sigs, libs=libs: self.watch_done(sigs, libs)); w.start()

    def watch_done(self, sigs, libs):
        changed = [r for r, s in sigs.items() if r in self.sigs and self.sigs[r] != s]
        for r, s in sigs.items(): self.sigs.setdefault(r, s)          # primera pasada = punto de partida
        if not changed or self.busy: return
        r = changed[0]; progs = libs[r]; self.sigs[r] = sigs[r]; name = state.lib_name(r)
        idle = not any(ADAPTERS[k].needs_closed and app_running(ADAPTERS[k].process_name) for k in progs)
        if settings.get("auto") and idle:
            self.say(T("Cambios detectados en «{n}». Actualizando automáticamente...", n=name)); self.do_update(r, progs, auto=True)
        else:
            self.say(T("Cambios detectados en «{n}». Selecciónala y pulsa Actualizar.", n=name))
            cur = self.current()
            if cur and os.path.abspath(cur).startswith(r): self.preview()
