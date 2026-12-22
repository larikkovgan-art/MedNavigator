import os
import sys
import shutil
import subprocess
from datetime import datetime, timedelta

from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QStackedWidget, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox, QFileDialog,
    QMessageBox, QScrollArea, QDoubleSpinBox, QSpinBox, QDateEdit,
    QDialog, QFormLayout, QProgressBar, QAbstractSpinBox, QInputDialog,
    QTabWidget, QTextEdit
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

import db
import docs_gen

APP_DIR = os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(APP_DIR, "storage")
os.makedirs(STORAGE_DIR, exist_ok=True)


def _no_buttons(spin):
    spin.setButtonSymbols(QAbstractSpinBox.NoButtons)
    return spin


def make_stylesheet(dark=False, font_size=13, font_family="Segoe UI"):
    fs = font_size
    fs_title = fs + 7
    fs_sub = fs + 2

    if dark:
        bg = "#0B0F19"
        sidebar = "#0F172A"
        card = "#111827"
        border = "#1F2937"
        text = "#F8FAFC"
        muted = "#94A3B8"
        accent = "#38BDF8"
        accent_soft = "#0C4A6E"
        input_bg = "#020617"
        hover = "#1E293B"
    else:
        bg = "#F4F7FA"
        sidebar = "#FFFFFF"
        card = "#FFFFFF"
        border = "#E2E8F0"
        text = "#1F2937"
        muted = "#64748B"
        accent = "#1E88E5"
        accent_soft = "#E3F2FD"
        input_bg = "#FFFFFF"
        hover = "#F1F5F9"

    return f"""
        QMainWindow, QWidget#root, QWidget#pageInner, QScrollArea > QWidget > QWidget {{
            background-color: {bg};
            color: {text};
            font-family: "{font_family}", Arial, sans-serif;
            font-size: {fs}px;
        }}
        QScrollArea {{
            border: none;
            background-color: {bg};
        }}
        QFrame#sidebar {{
            background-color: {sidebar};
            border-right: 1px solid {border};
        }}
        QFrame#topbar {{
            background-color: {sidebar};
            border-bottom: 1px solid {border};
        }}
        QFrame#card {{
            background-color: {card};
            border: 1px solid {border};
            border-radius: 10px;
        }}
        QLabel {{
            color: {text};
            background: transparent;
        }}
        QLabel#pageTitle {{
            font-size: {fs_title}px;
            font-weight: 700;
            color: {text};
        }}
        QLabel#subTitle {{
            font-size: {fs_sub}px;
            font-weight: 600;
            color: {text};
        }}
        QLabel#muted {{
            color: {muted};
        }}
        QLabel#kpiValue {{
            font-size: {fs_title}px;
            font-weight: 700;
            color: {text};
        }}
        QPushButton#navBtn {{
            text-align: left;
            padding: 9px 14px;
            border-radius: 8px;
            border: none;
            color: {text};
            background: transparent;
            font-size: {fs}px;
        }}
        QPushButton#navBtn:hover {{
            background-color: {hover};
        }}
        QPushButton#navBtn[active="true"] {{
            background-color: {accent_soft};
            color: {accent};
            font-weight: 600;
        }}
        QPushButton#primaryBtn {{
            background-color: {accent};
            color: #FFFFFF;
            border: none;
            border-radius: 8px;
            padding: 8px 16px;
            font-weight: 600;
        }}
        QPushButton#primaryBtn:hover {{
            background-color: {"#0EA5E9" if dark else "#1976D2"};
        }}
        QPushButton#secondaryBtn {{
            background-color: {card};
            color: {text};
            border: 1px solid {border};
            border-radius: 8px;
            padding: 7px 14px;
        }}
        QPushButton#secondaryBtn:hover {{
            background-color: {hover};
        }}
        QPushButton#dangerBtn {{
            background-color: #DC2626;
            color: #FFFFFF;
            border: none;
            border-radius: 8px;
            padding: 7px 14px;
            font-weight: 600;
        }}
        QPushButton#dangerBtn:hover {{
            background-color: #B91C1C;
        }}
        QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox, QDateEdit, QTextEdit {{
            background-color: {input_bg};
            color: {text};
            border: 1px solid {border};
            border-radius: 8px;
            padding: 6px 10px;
            font-size: {fs}px;
        }}
        QComboBox::drop-down {{
            border: none;
            width: 24px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {card};
            color: {text};
            selection-background-color: {accent_soft};
            selection-color: {accent};
            border: 1px solid {border};
        }}
        QTabWidget::pane {{
            border: 1px solid {border};
            border-radius: 8px;
            background-color: {card};
        }}
        QTabBar::tab {{
            background-color: {hover};
            color: {text};
            padding: 8px 18px;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
            margin-right: 4px;
        }}
        QTabBar::tab:selected {{
            background-color: {accent_soft};
            color: {accent};
            font-weight: 600;
        }}
        QTableWidget {{
            background-color: {card};
            color: {text};
            border: 1px solid {border};
            border-radius: 8px;
            gridline-color: {border};
        }}
        QTableWidget::item:selected {{
            background-color: {accent_soft};
            color: {text};
        }}
        QHeaderView::section {{
            background-color: {hover};
            color: {text};
            padding: 7px;
            border: none;
            border-bottom: 1px solid {border};
            font-weight: 600;
        }}
        QProgressBar {{
            background-color: {input_bg};
            border: 1px solid {border};
            border-radius: 6px;
            text-align: center;
            color: {text};
            height: 20px;
        }}
        QProgressBar::chunk {{
            background-color: {accent};
            border-radius: 5px;
        }}
        QCheckBox {{
            spacing: 8px;
            color: {text};
        }}
        QDialog, QMessageBox {{
            background-color: {bg};
            color: {text};
        }}
        QDialogButtonBox QPushButton, QMessageBox QPushButton {{
            background-color: {card};
            color: {text};
            border: 1px solid {border};
            border-radius: 8px;
            padding: 6px 16px;
            min-width: 80px;
        }}
        QDialogButtonBox QPushButton:hover, QMessageBox QPushButton:hover {{
            background-color: {hover};
        }}
    """


class Card(QFrame):
    def __init__(self, padding=16):
        super().__init__()
        self.setObjectName("card")
        self.layout_box = QVBoxLayout(self)
        self.layout_box.setContentsMargins(padding, padding, padding, padding)
        self.layout_box.setSpacing(10)


class MetricChartCanvas(FigureCanvas):
    def __init__(self, parent=None):
        self.fig = Figure(figsize=(7, 3.2), dpi=100)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)

    def plot(self, metric_type, rows, dark=False):
        self.ax.clear()
        bg = "#111827" if dark else "#FFFFFF"
        fg = "#F8FAFC" if dark else "#1F2937"
        grid = "#1F2937" if dark else "#E2E8F0"

        self.fig.patch.set_facecolor(bg)
        self.ax.set_facecolor(bg)
        self.ax.tick_params(colors=fg, labelsize=9)
        for spine in ["top", "right"]:
            self.ax.spines[spine].set_visible(False)
        for spine in ["left", "bottom"]:
            self.ax.spines[spine].set_color(grid)
        self.ax.grid(True, linestyle="--", alpha=0.5, color=grid)

        if not rows:
            self.ax.text(0.5, 0.5, "Нет замеров за выбранный период", ha="center", va="center", color=fg)
            self.draw()
            return

        labels = [r["measured_at"][5:10] for r in rows]
        x = list(range(len(rows)))

        if metric_type == "bp":
            sys_vals = [r["val1"] for r in rows]
            dia_vals = [r["val2"] for r in rows]
            self.ax.axhline(120, color="#16A34A", linestyle="--", linewidth=1, alpha=0.7, label="Ориентир систол. (120)")
            self.ax.axhline(80, color="#0284C7", linestyle="--", linewidth=1, alpha=0.7, label="Ориентир диастол. (80)")
            self.ax.plot(x, sys_vals, marker="o", color="#EF4444", linewidth=2, label="Систолическое")
            self.ax.plot(x, dia_vals, marker="o", color="#38BDF8", linewidth=2, label="Диастолическое")
            self.ax.set_title("Артериальное давление (мм рт. ст.)", color=fg, fontsize=11, pad=10)
        elif metric_type == "sugar":
            vals = [r["val1"] for r in rows]
            self.ax.axhspan(3.9, 5.9, color="#16A34A", alpha=0.14, label="Ориентир натощак (3.9–5.9)")
            self.ax.plot(x, vals, marker="o", color="#F59E0B", linewidth=2, label="Сахар (ммоль/л)")
            self.ax.set_title("Уровень сахара в крови (ммоль/л)", color=fg, fontsize=11, pad=10)
        else:
            vals = [r["val1"] for r in rows]
            self.ax.plot(x, vals, marker="o", color="#10B981", linewidth=2, label="Вес (кг)")
            self.ax.set_title("Динамика веса (кг)", color=fg, fontsize=11, pad=10)

        self.ax.set_xticks(x)
        self.ax.set_xticklabels(labels, rotation=25)
        self.ax.legend(facecolor=bg, edgecolor=grid, labelcolor=fg, fontsize=8, loc="best")
        self.fig.tight_layout()
        self.draw()


class ProfilesDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Управление профилями семьи")
        self.setMinimumSize(420, 340)
        layout = QVBoxLayout(self)

        self.table = QTableWidget(0, 1)
        self.table.setHorizontalHeaderLabels(["Имя / ФИО"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)

        row = QHBoxLayout()
        add_btn = QPushButton("Добавить")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_profile)
        ren_btn = QPushButton("Переименовать")
        ren_btn.setObjectName("secondaryBtn")
        ren_btn.clicked.connect(self.rename_profile)
        del_btn = QPushButton("Удалить")
        del_btn.setObjectName("dangerBtn")
        del_btn.clicked.connect(self.delete_profile)
        row.addWidget(add_btn)
        row.addWidget(ren_btn)
        row.addWidget(del_btn)
        layout.addLayout(row)

        close_btn = QPushButton("Готово")
        close_btn.setObjectName("secondaryBtn")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

        self.load()

    def load(self):
        conn = db.get_conn()
        rows = conn.execute("SELECT * FROM profiles ORDER BY id").fetchall()
        conn.close()
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            it = QTableWidgetItem(r["name"])
            it.setData(Qt.UserRole, r["id"])
            self.table.setItem(i, 0, it)

    def _ask_profile_name(self, title, label, text=""):
        dlg = QDialog(self)
        dlg.setWindowTitle(title)
        dlg.setMinimumWidth(340)
        lay = QVBoxLayout(dlg)
        lbl = QLabel(label)
        lay.addWidget(lbl)
        edit = QLineEdit(text)
        lay.addWidget(edit)
        btns = QHBoxLayout()
        ok_btn = QPushButton("Сохранить")
        ok_btn.setObjectName("primaryBtn")
        ok_btn.clicked.connect(dlg.accept)
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(dlg.reject)
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        lay.addLayout(btns)
        if dlg.exec() == QDialog.Accepted:
            return edit.text().strip(), True
        return "", False

    def add_profile(self):
        name, ok = self._ask_profile_name("Новый профиль", "Введите имя или ФИО:")
        if not ok or not name:
            return
        conn = db.get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO profiles (name) VALUES (?)", (name,))
        pid = cur.lastrowid
        db.seed_vaccines_for_profile(cur, pid)
        db.seed_checkups_for_profile(cur, pid, datetime.now().year, with_demo=False)
        conn.commit()
        conn.close()
        self.load()

    def rename_profile(self):
        row = self.table.currentRow()
        if row < 0:
            return
        pid = self.table.item(row, 0).data(Qt.UserRole)
        old = self.table.item(row, 0).text()
        name, ok = self._ask_profile_name("Переименовать", "Новое имя / ФИО:", text=old)
        if not ok or not name:
            return
        conn = db.get_conn()
        conn.execute("UPDATE profiles SET name=? WHERE id=?", (name, pid))
        conn.commit()
        conn.close()
        self.load()

    def delete_profile(self):
        if self.table.rowCount() <= 1:
            QMessageBox.warning(self, "Нельзя удалить", "В программе должен оставаться хотя бы один профиль.")
            return
        row = self.table.currentRow()
        if row < 0:
            return
        pid = self.table.item(row, 0).data(Qt.UserRole)
        if QMessageBox.question(self, "Удалить профиль?", "Удалить выбранный профиль?") != QMessageBox.Yes:
            return
        conn = db.get_conn()
        conn.execute("DELETE FROM profiles WHERE id=?", (pid,))
        conn.commit()
        conn.close()
        self.load()


class EditVaccineDialog(QDialog):
    def __init__(self, row_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактировать прививку")
        self.setMinimumWidth(420)
        layout = QFormLayout(self)

        self.name_edit = QLineEdit(row_data["name"])
        self.group_edit = QLineEdit(row_data["age_group"])
        self.interval_spin = _no_buttons(QSpinBox())
        self.interval_spin.setRange(0, 50)
        self.interval_spin.setValue(int(row_data["interval_years"] or 0))
        self.done_chk = QCheckBox("Выполнена")
        self.done_chk.setChecked(bool(row_data["done"]))
        self.done_date = QLineEdit(row_data["done_date"] or "")
        self.done_date.setPlaceholderText("ГГГГ-ММ-ДД")
        self.next_date = QLineEdit(row_data["next_date"] or "")
        self.next_date.setPlaceholderText("ГГГГ-ММ-ДД")
        self.note_edit = QLineEdit(row_data["note"] or "")

        layout.addRow("Прививка:", self.name_edit)
        layout.addRow("График / возраст:", self.group_edit)
        layout.addRow("Интервал ревакцинации (лет):", self.interval_spin)
        layout.addRow("Статус:", self.done_chk)
        layout.addRow("Дата выполнения:", self.done_date)
        layout.addRow("Следующая дата:", self.next_date)
        layout.addRow("Примечание:", self.note_edit)

        btns = QHBoxLayout()
        ok_b = QPushButton("Сохранить")
        ok_b.setObjectName("primaryBtn")
        ok_b.clicked.connect(self.accept)
        cn_b = QPushButton("Отмена")
        cn_b.setObjectName("secondaryBtn")
        cn_b.clicked.connect(self.reject)
        btns.addWidget(ok_b)
        btns.addWidget(cn_b)
        layout.addRow(btns)

    def get_data(self):
        return (
            self.name_edit.text().strip(),
            self.group_edit.text().strip(),
            self.interval_spin.value(),
            1 if self.done_chk.isChecked() else 0,
            self.done_date.text().strip(),
            self.next_date.text().strip(),
            self.note_edit.text().strip(),
        )


class EditCheckupDialog(QDialog):
    def __init__(self, row_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактировать обследование")
        self.setMinimumWidth(420)
        layout = QFormLayout(self)

        self.stage_edit = QComboBox()
        self.stage_edit.addItems(["Этап 1", "Этап 2", "Индивидуально"])
        self.stage_edit.setCurrentText(row_data["stage"])
        self.item_edit = QLineEdit(row_data["item_name"])
        self.period_edit = QLineEdit(row_data["periodicity"] or "1 раз в год")
        self.done_chk = QCheckBox("Пройдено")
        self.done_chk.setChecked(bool(row_data["done"]))
        self.done_date = QLineEdit(row_data["done_date"] or "")
        self.done_date.setPlaceholderText("ГГГГ-ММ-ДД")
        self.note_edit = QLineEdit(row_data["note"] or "")

        layout.addRow("Этап:", self.stage_edit)
        layout.addRow("Обследование:", self.item_edit)
        layout.addRow("Периодичность:", self.period_edit)
        layout.addRow("Статус:", self.done_chk)
        layout.addRow("Дата прохождения:", self.done_date)
        layout.addRow("Примечание:", self.note_edit)

        btns = QHBoxLayout()
        ok_b = QPushButton("Сохранить")
        ok_b.setObjectName("primaryBtn")
        ok_b.clicked.connect(self.accept)
        cn_b = QPushButton("Отмена")
        cn_b.setObjectName("secondaryBtn")
        cn_b.clicked.connect(self.reject)
        btns.addWidget(ok_b)
        btns.addWidget(cn_b)
        layout.addRow(btns)

    def get_data(self):
        return (
            self.stage_edit.currentText(),
            self.item_edit.text().strip(),
            self.period_edit.text().strip(),
            1 if self.done_chk.isChecked() else 0,
            self.done_date.text().strip(),
            self.note_edit.text().strip(),
        )


class EditContactDialog(QDialog):
    def __init__(self, row_data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Контакт врача / клиники")
        self.setMinimumWidth(420)
        layout = QFormLayout(self)

        self.title_edit = QLineEdit(row_data["title"] if row_data else "")
        self.spec_edit = QLineEdit(row_data["specialty"] if row_data else "")
        self.phone_edit = QLineEdit(row_data["phone"] if row_data else "")
        self.addr_edit = QLineEdit(row_data["address"] if row_data else "")
        self.sched_edit = QLineEdit(row_data["schedule"] if row_data else "")
        self.notes_edit = QLineEdit(row_data["notes"] if row_data else "")

        layout.addRow("ФИО / клиника:", self.title_edit)
        layout.addRow("Специальность:", self.spec_edit)
        layout.addRow("Телефон:", self.phone_edit)
        layout.addRow("Адрес:", self.addr_edit)
        layout.addRow("Режим работы:", self.sched_edit)
        layout.addRow("Заметка:", self.notes_edit)

        btns = QHBoxLayout()
        ok_b = QPushButton("Сохранить")
        ok_b.setObjectName("primaryBtn")
        ok_b.clicked.connect(self.accept)
        cn_b = QPushButton("Отмена")
        cn_b.setObjectName("secondaryBtn")
        cn_b.clicked.connect(self.reject)
        btns.addWidget(ok_b)
        btns.addWidget(cn_b)
        layout.addRow(btns)

    def get_data(self):
        return (
            self.title_edit.text().strip(),
            self.spec_edit.text().strip(),
            self.phone_edit.text().strip(),
            self.addr_edit.text().strip(),
            self.sched_edit.text().strip(),
            self.notes_edit.text().strip(),
        )


class AddMedicineDialog(QDialog):
    def __init__(self, row_data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Лекарство" if row_data else "Добавить лекарство")
        self.setMinimumWidth(380)
        layout = QFormLayout(self)

        self.name_edit = QLineEdit(row_data["name"] if row_data else "")
        self.cat_edit = QComboBox()
        self.cat_edit.addItems([
            "Жаропонижающее", "Обезболивающее", "От аллергии",
            "Антисептик", "Сорбент", "От ожогов", "Перевязка", "Рецептурное", "Другое"
        ])
        if row_data:
            self.cat_edit.setCurrentText(row_data["category"])
        self.qty_edit = QLineEdit(row_data["quantity"] if row_data else "1 уп.")
        self.exp_edit = QDateEdit()
        self.exp_edit.setCalendarPopup(True)
        self.exp_edit.setDisplayFormat("yyyy-MM-dd")
        if row_data:
            d = QDate.fromString(row_data["expiry_date"], "yyyy-MM-dd")
            self.exp_edit.setDate(d if d.isValid() else QDate.currentDate().addMonths(6))
        else:
            self.exp_edit.setDate(QDate.currentDate().addMonths(6))
        self.notes_edit = QLineEdit(row_data["notes"] if row_data else "")

        layout.addRow("Название:", self.name_edit)
        layout.addRow("Категория:", self.cat_edit)
        layout.addRow("Количество:", self.qty_edit)
        layout.addRow("Годен до:", self.exp_edit)
        layout.addRow("Примечание:", self.notes_edit)

        btns = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        save_btn.setObjectName("primaryBtn")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addRow(btns)

    def get_data(self):
        return (
            self.name_edit.text().strip(),
            self.cat_edit.currentText(),
            self.qty_edit.text().strip(),
            self.exp_edit.date().toString("yyyy-MM-dd"),
            self.notes_edit.text().strip(),
        )


class MedNavigatorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        db.init_db()
        self.dark_mode = db.get_setting("dark_mode", "0") == "1"
        try:
            self.font_size = int(db.get_setting("font_size", "13"))
        except Exception:
            self.font_size = 13
        self.font_family = "Segoe UI"
        self.current_profile_id = 1
        self.current_metric_type = "bp"
        self.current_metric_days = 30
        self.current_sym_days = 30
        self.current_checkup_year = datetime.now().year

        self.setWindowTitle("Мед.Навигатор — Домашняя медицинская станция")
        self.resize(1260, 800)
        self.setMinimumSize(1000, 640)

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        main_layout = QHBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(250)
        sb_layout = QVBoxLayout(self.sidebar)
        sb_layout.setContentsMargins(14, 18, 14, 14)
        sb_layout.setSpacing(6)

        brand = QLabel("Мед.Навигатор")
        brand.setObjectName("pageTitle")
        brand_sub = QLabel("Домашняя медстанция • Офлайн")
        brand_sub.setObjectName("muted")
        sb_layout.addWidget(brand)
        sb_layout.addWidget(brand_sub)
        sb_layout.addSpacing(8)

        lbl_prof = QLabel("Профиль семьи:")
        lbl_prof.setObjectName("muted")
        sb_layout.addWidget(lbl_prof)

        prof_row = QHBoxLayout()
        self.profile_combo = QComboBox()
        self.profile_combo.currentIndexChanged.connect(self.on_profile_changed)
        prof_row.addWidget(self.profile_combo, 1)
        prof_edit_btn = QPushButton("...")
        prof_edit_btn.setObjectName("secondaryBtn")
        prof_edit_btn.setFixedWidth(36)
        prof_edit_btn.setToolTip("Управление профилями семьи")
        prof_edit_btn.clicked.connect(self.open_profiles_dialog)
        prof_row.addWidget(prof_edit_btn)
        sb_layout.addLayout(prof_row)
        sb_layout.addSpacing(10)

        self.nav_buttons = []
        nav_items = [
            ("Обзор", 0),
            ("Аптечка (лекарства)", 1),
            ("Курсы и таблетница", 2),
            ("Дневник показателей", 3),
            ("Симптомы и сон", 4),
            ("Калькуляторы здоровья", 5),
            ("Профилактика и прививки", 6),
            ("Медархив (файлы)", 7),
            ("Мои контакты", 8),
            ("Настройки", 9),
        ]
        for text, idx in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("navBtn")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, i=idx: self.switch_page(i))
            sb_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sb_layout.addStretch()



        main_layout.addWidget(self.sidebar)

        # Right column (no global search bar)
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar.setFixedHeight(52)
        tb_layout = QHBoxLayout(topbar)
        tb_layout.setContentsMargins(24, 8, 24, 8)
        self.tb_profile_lbl = QLabel("Профиль: —")
        self.tb_profile_lbl.setObjectName("muted")
        tb_layout.addWidget(self.tb_profile_lbl)
        tb_layout.addStretch()
        date_lbl = QLabel(datetime.now().strftime("%d.%m.%Y"))
        date_lbl.setObjectName("muted")
        tb_layout.addWidget(date_lbl)
        right_layout.addWidget(topbar)

        self.stack = QStackedWidget()
        right_layout.addWidget(self.stack, 1)
        main_layout.addWidget(right, 1)

        # Build pages
        self.build_overview_page()      # 0
        self.build_medicines_page()     # 1
        self.build_courses_page()       # 2
        self.build_metrics_page()       # 3
        self.build_symptoms_page()      # 4
        self.build_calculators_page()   # 5
        self.build_prevention_page()    # 6
        self.build_archive_page()       # 7
        self.build_contacts_page()      # 8
        self.build_settings_page()      # 9

        self.load_profiles()
        self.apply_theme()
        self.switch_page(0)

    def _wrap_page(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        inner.setObjectName("pageInner")
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)
        scroll.setWidget(inner)
        return scroll, layout

    def apply_theme(self):
        self.setStyleSheet(make_stylesheet(self.dark_mode, self.font_size, self.font_family))
        self.refresh_metrics_chart()

    def toggle_dark_mode(self, checked):
        self.dark_mode = checked
        db.set_setting("dark_mode", "1" if checked else "0")
        self.apply_theme()

    def load_profiles(self):
        conn = db.get_conn()
        rows = conn.execute("SELECT * FROM profiles ORDER BY id").fetchall()
        conn.close()
        prev_id = self.current_profile_id
        self.profile_combo.blockSignals(True)
        self.profile_combo.clear()
        found_idx = 0
        for i, r in enumerate(rows):
            self.profile_combo.addItem(r["name"], r["id"])
            if r["id"] == prev_id:
                found_idx = i
        self.profile_combo.setCurrentIndex(found_idx)
        self.profile_combo.blockSignals(False)
        if rows:
            self.current_profile_id = self.profile_combo.currentData()
        self.tb_profile_lbl.setText(f"Активный профиль: {self.get_current_profile_name()}")

    def open_profiles_dialog(self):
        dlg = ProfilesDialog(self)
        dlg.exec()
        self.load_profiles()
        self.refresh_all()

    def get_current_profile_name(self):
        return self.profile_combo.currentText() or "Пользователь"

    def on_profile_changed(self):
        pid = self.profile_combo.currentData()
        if pid is not None:
            self.current_profile_id = pid
            self.tb_profile_lbl.setText(f"Активный профиль: {self.get_current_profile_name()}")
            self.refresh_all()

    def switch_page(self, idx):
        self.stack.setCurrentIndex(idx)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if i == idx else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self.refresh_all()

    def refresh_all(self):
        self.refresh_overview()
        self.refresh_medicines()
        self.refresh_courses()
        self.refresh_metrics()
        self.refresh_symptoms()
        self.refresh_prevention()
        self.refresh_archive()
        self.refresh_contacts()

    # ---------------- 0. OVERVIEW ----------------
    def build_overview_page(self):
        page, layout = self._wrap_page()
        ov_hdr = QHBoxLayout()
        self.ov_title = QLabel("Обзор здоровья")
        self.ov_title.setObjectName("pageTitle")
        ov_hdr.addWidget(self.ov_title)
        ov_hdr.addStretch()
        sum_btn = QPushButton("Сводка для врача (.docx)")
        sum_btn.setObjectName("primaryBtn")
        sum_btn.clicked.connect(self.export_doctor_summary)
        ov_hdr.addWidget(sum_btn)
        layout.addLayout(ov_hdr)

        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(14)

        c1 = Card()
        c1.layout_box.addWidget(QLabel("Домашняя аптечка"))
        self.kpi_meds_val = QLabel("0")
        self.kpi_meds_val.setObjectName("kpiValue")
        self.kpi_meds_sub = QLabel("")
        self.kpi_meds_sub.setObjectName("muted")
        c1.layout_box.addWidget(self.kpi_meds_val)
        c1.layout_box.addWidget(self.kpi_meds_sub)
        kpi_grid.addWidget(c1, 0, 0)

        c2 = Card()
        c2.layout_box.addWidget(QLabel("Активные курсы"))
        self.kpi_courses_val = QLabel("0")
        self.kpi_courses_val.setObjectName("kpiValue")
        self.kpi_courses_sub = QLabel("Приём лекарств")
        self.kpi_courses_sub.setObjectName("muted")
        c2.layout_box.addWidget(self.kpi_courses_val)
        c2.layout_box.addWidget(self.kpi_courses_sub)
        kpi_grid.addWidget(c2, 0, 1)

        c3 = Card()
        c3.layout_box.addWidget(QLabel("Профилактика"))
        self.kpi_tasks_val = QLabel("0")
        self.kpi_tasks_val.setObjectName("kpiValue")
        self.kpi_tasks_sub = QLabel("Осталось выполнить")
        self.kpi_tasks_sub.setObjectName("muted")
        c3.layout_box.addWidget(self.kpi_tasks_val)
        c3.layout_box.addWidget(self.kpi_tasks_sub)
        kpi_grid.addWidget(c3, 0, 2)

        c4 = Card()
        c4.layout_box.addWidget(QLabel("Медархив"))
        self.kpi_arch_val = QLabel("0")
        self.kpi_arch_val.setObjectName("kpiValue")
        self.kpi_arch_sub = QLabel("Файлы и анализы")
        self.kpi_arch_sub.setObjectName("muted")
        c4.layout_box.addWidget(self.kpi_arch_val)
        c4.layout_box.addWidget(self.kpi_arch_sub)
        kpi_grid.addWidget(c4, 0, 3)

        layout.addLayout(kpi_grid)



        self.ov_chart_card = Card()
        ct = QLabel("Динамика давления (последние замеры)")
        ct.setObjectName("subTitle")
        self.ov_chart_card.layout_box.addWidget(ct)
        self.ov_canvas = MetricChartCanvas()
        self.ov_canvas.setMinimumHeight(270)
        self.ov_chart_card.layout_box.addWidget(self.ov_canvas)
        layout.addWidget(self.ov_chart_card)

        layout.addStretch()
        self.stack.addWidget(page)

    def refresh_overview(self):
        self.ov_title.setText(f"Обзор здоровья • {self.get_current_profile_name()}")
        conn = db.get_conn()
        today = datetime.now().date()
        meds = conn.execute("SELECT expiry_date FROM medicines").fetchall()
        expired = 0
        soon = 0
        for m in meds:
            try:
                d = datetime.strptime(m["expiry_date"], "%Y-%m-%d").date()
                delta = (d - today).days
                if delta < 0:
                    expired += 1
                elif delta <= 30:
                    soon += 1
            except Exception:
                pass
        self.kpi_meds_val.setText(f"{len(meds)} шт.")
        self.kpi_meds_sub.setText(f"Просрочено: {expired} • Скоро: {soon}")

        c_cnt = conn.execute(
            "SELECT COUNT(*) FROM med_courses WHERE profile_id=? AND days_done < days_total",
            (self.current_profile_id,)
        ).fetchone()[0]
        self.kpi_courses_val.setText(str(c_cnt))

        vac_left = conn.execute(
            "SELECT COUNT(*) FROM vaccines WHERE profile_id=? AND done=0",
            (self.current_profile_id,)
        ).fetchone()[0]
        chk_left = conn.execute(
            "SELECT COUNT(*) FROM checkups WHERE profile_id=? AND year=? AND done=0",
            (self.current_profile_id, self.current_checkup_year)
        ).fetchone()[0]
        self.kpi_tasks_val.setText(str(vac_left + chk_left))

        arch_cnt = conn.execute(
            "SELECT COUNT(*) FROM archive WHERE profile_id=?",
            (self.current_profile_id,)
        ).fetchone()[0]
        self.kpi_arch_val.setText(str(arch_cnt))

        bp_rows = conn.execute(
            "SELECT * FROM metrics WHERE profile_id=? AND metric_type='bp' ORDER BY measured_at",
            (self.current_profile_id,)
        ).fetchall()
        conn.close()
        self.ov_canvas.plot("bp", bp_rows[-12:], dark=self.dark_mode)

    def export_doctor_summary(self):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить сводку для врача", "Сводка_для_врача.docx", "Word (*.docx)")
        if not path:
            return
        conn = db.get_conn()
        metrics_rows = conn.execute(
            "SELECT * FROM metrics WHERE profile_id=? ORDER BY measured_at DESC LIMIT 20",
            (self.current_profile_id,)
        ).fetchall()
        courses_rows = conn.execute(
            "SELECT * FROM med_courses WHERE profile_id=? ORDER BY id DESC",
            (self.current_profile_id,)
        ).fetchall()
        symptoms_rows = conn.execute(
            "SELECT * FROM symptoms WHERE profile_id=? ORDER BY recorded_at DESC LIMIT 20",
            (self.current_profile_id,)
        ).fetchall()
        conn.close()
        docs_gen.generate_doctor_summary_docx(path, self.get_current_profile_name(), metrics_rows, courses_rows, symptoms_rows)
        QMessageBox.information(self, "Готово", f"Сводка для врача сохранена:\n{path}")

    # ---------------- 1. MEDICINES ----------------
    def build_medicines_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Домашняя аптечка (отслеживание лекарств)")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        ctrl = QHBoxLayout()
        self.med_filter = QComboBox()
        self.med_filter.addItems(["Все лекарства", "Просрочено", "Скоро истекает (≤30 дн.)", "В норме"])
        self.med_filter.currentIndexChanged.connect(self.refresh_medicines)
        ctrl.addWidget(self.med_filter)
        ctrl.addStretch()

        add_btn = QPushButton("Добавить лекарство")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_medicine)
        ctrl.addWidget(add_btn)

        edit_btn = QPushButton("Редактировать")
        edit_btn.setObjectName("secondaryBtn")
        edit_btn.clicked.connect(self.edit_medicine)
        ctrl.addWidget(edit_btn)

        del_btn = QPushButton("Удалить")
        del_btn.setObjectName("secondaryBtn")
        del_btn.clicked.connect(self.delete_medicine)
        ctrl.addWidget(del_btn)

        exp_btn = QPushButton("Список покупок (.txt)")
        exp_btn.setObjectName("secondaryBtn")
        exp_btn.clicked.connect(self.export_shopping_list)
        ctrl.addWidget(exp_btn)
        layout.addLayout(ctrl)

        self.med_table = QTableWidget(0, 6)
        self.med_table.setHorizontalHeaderLabels(["Название", "Категория", "Кол-во", "Годен до", "Статус", "Примечание"])
        self.med_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.med_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.med_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.med_table.cellDoubleClicked.connect(lambda r, c: self.edit_medicine())
        self.med_table.setMinimumHeight(440)
        layout.addWidget(self.med_table)
        self.stack.addWidget(page)

    def refresh_medicines(self):
        conn = db.get_conn()
        rows = conn.execute("SELECT * FROM medicines ORDER BY expiry_date").fetchall()
        conn.close()
        today = datetime.now().date()
        flt = self.med_filter.currentText()

        filtered = []
        for r in rows:
            try:
                d = datetime.strptime(r["expiry_date"], "%Y-%m-%d").date()
                delta = (d - today).days
            except Exception:
                delta = 999
            if delta < 0:
                status = "Просрочено"
                color = QColor("#FEE2E2") if not self.dark_mode else QColor("#7F1D1D")
            elif delta <= 30:
                status = f"Осталось {delta} дн."
                color = QColor("#FEF3C7") if not self.dark_mode else QColor("#78350F")
            else:
                status = "В норме"
                color = QColor("#DCFCE7") if not self.dark_mode else QColor("#14532D")

            if flt == "Просрочено" and delta >= 0:
                continue
            if flt == "Скоро истекает (≤30 дн.)" and not (0 <= delta <= 30):
                continue
            if flt == "В норме" and delta <= 30:
                continue
            filtered.append((r, status, color))

        self.med_table.setRowCount(len(filtered))
        for i, (r, status, color) in enumerate(filtered):
            items = [
                QTableWidgetItem(r["name"]),
                QTableWidgetItem(r["category"]),
                QTableWidgetItem(r["quantity"]),
                QTableWidgetItem(r["expiry_date"]),
                QTableWidgetItem(status),
                QTableWidgetItem(r["notes"] or ""),
            ]
            items[0].setData(Qt.UserRole, r["id"])
            for col, it in enumerate(items):
                if col == 4:
                    it.setBackground(color)
                self.med_table.setItem(i, col, it)

    def add_medicine(self):
        dlg = AddMedicineDialog(parent=self)
        if dlg.exec():
            name, cat, qty, exp, notes = dlg.get_data()
            if not name:
                return
            conn = db.get_conn()
            conn.execute(
                "INSERT INTO medicines (name, category, quantity, expiry_date, notes) VALUES (?, ?, ?, ?, ?)",
                (name, cat, qty, exp, notes)
            )
            conn.commit()
            conn.close()
            self.refresh_all()

    def edit_medicine(self):
        row = self.med_table.currentRow()
        if row < 0:
            return
        mid = self.med_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        rec = conn.execute("SELECT * FROM medicines WHERE id=?", (mid,)).fetchone()
        conn.close()
        if not rec:
            return
        dlg = AddMedicineDialog(row_data=rec, parent=self)
        if dlg.exec():
            name, cat, qty, exp, notes = dlg.get_data()
            if not name:
                return
            conn = db.get_conn()
            conn.execute(
                "UPDATE medicines SET name=?, category=?, quantity=?, expiry_date=?, notes=? WHERE id=?",
                (name, cat, qty, exp, notes, mid)
            )
            conn.commit()
            conn.close()
            self.refresh_all()

    def delete_medicine(self):
        row = self.med_table.currentRow()
        if row < 0:
            return
        mid = self.med_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        conn.execute("DELETE FROM medicines WHERE id=?", (mid,))
        conn.commit()
        conn.close()
        self.refresh_all()

    def export_shopping_list(self):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить список покупок", "Список_покупок_аптечка.txt", "Text (*.txt)")
        if not path:
            return
        today = (datetime.now().date() + timedelta(days=30)).strftime("%Y-%m-%d")
        conn = db.get_conn()
        meds = conn.execute("SELECT * FROM medicines WHERE expiry_date <= ? ORDER BY expiry_date", (today,)).fetchall()
        conn.close()
        docs_gen.export_shopping_list_txt(path, meds)
        QMessageBox.information(self, "Готово", f"Список покупок сохранён:\n{path}")

    # ---------------- 2. COURSES & PILLBOX ----------------
    def build_courses_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Курсы приёма лекарств (таблетница)")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        hint = QLabel("Отмечайте приёмы за сегодня в нужном порядке — когда все приёмы дня отмечены, день курса засчитывается автоматически.")
        hint.setObjectName("muted")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        add_card = Card()
        row = QHBoxLayout()
        self.cr_name = QLineEdit()
        self.cr_name.setPlaceholderText("Препарат (например: Витамин D3)")
        self.cr_dose = QLineEdit()
        self.cr_dose.setPlaceholderText("Дозировка (2000 МЕ)")
        self.cr_times = QComboBox()
        self.cr_times.addItems(["1 раз в день", "2 раза в день", "3 раза в день"])
        self.cr_days = _no_buttons(QSpinBox())
        self.cr_days.setRange(1, 365)
        self.cr_days.setValue(14)
        self.cr_days.setFixedWidth(70)
        self.cr_note = QLineEdit()
        self.cr_note.setPlaceholderText("Когда принимать (утром с едой)")
        add_btn = QPushButton("Добавить курс")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_course)
        row.addWidget(self.cr_name, 2)
        row.addWidget(self.cr_dose, 1)
        row.addWidget(self.cr_times)
        row.addWidget(QLabel("Дней:"))
        row.addWidget(self.cr_days)
        row.addWidget(self.cr_note, 2)
        row.addWidget(add_btn)
        add_card.layout_box.addLayout(row)
        layout.addWidget(add_card)

        self.courses_box = QVBoxLayout()
        self.courses_box.setSpacing(12)
        layout.addLayout(self.courses_box)
        layout.addStretch()
        self.stack.addWidget(page)

    def _clear_layout(self, lay):
        while lay.count():
            item = lay.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def refresh_courses(self):
        self._clear_layout(self.courses_box)
        conn = db.get_conn()
        rows = conn.execute(
            "SELECT * FROM med_courses WHERE profile_id=? ORDER BY id DESC",
            (self.current_profile_id,)
        ).fetchall()
        conn.close()

        if not rows:
            c = Card()
            c.layout_box.addWidget(QLabel("Активных курсов пока нет. Добавьте первый выше."))
            self.courses_box.addWidget(c)
            return

        for r in rows:
            c = Card()
            top = QHBoxLayout()
            done_badge = "  [Курс завершён]" if r["days_done"] >= r["days_total"] else ""
            name_lbl = QLabel(f"{r['name']} — {r['dosage']} ({r['times_per_day']} р./день){done_badge}")
            name_lbl.setObjectName("subTitle")
            top.addWidget(name_lbl)
            top.addStretch()
            del_btn = QPushButton("Удалить")
            del_btn.setObjectName("secondaryBtn")
            del_btn.clicked.connect(lambda checked=False, cid=r["id"]: self.delete_course(cid))
            top.addWidget(del_btn)
            c.layout_box.addLayout(top)

            if r["notes"]:
                nl = QLabel(r["notes"])
                nl.setObjectName("muted")
                c.layout_box.addWidget(nl)

            pb = QProgressBar()
            pb.setMaximum(max(1, r["days_total"]))
            pb.setValue(min(r["days_done"], r["days_total"]))
            pb.setFormat(f"Пройдено: {r['days_done']} из {r['days_total']} дн. (%p%)")
            c.layout_box.addWidget(pb)

            checks = QHBoxLayout()
            lbl_today = QLabel("Сегодня:")
            lbl_today.setObjectName("muted")
            checks.addWidget(lbl_today)

            # Strict logical order: Утро -> День -> Вечер
            cb_m = QCheckBox("Утро")
            cb_m.setChecked(bool(r["morning_done"]))
            cb_m.toggled.connect(lambda ch, cid=r["id"]: self._toggle_course_slot(cid, "morning_done", ch))
            checks.addWidget(cb_m)

            if r["times_per_day"] >= 3:
                cb_a = QCheckBox("День")
                cb_a.setChecked(bool(r["afternoon_done"]))
                cb_a.toggled.connect(lambda ch, cid=r["id"]: self._toggle_course_slot(cid, "afternoon_done", ch))
                checks.addWidget(cb_a)

            if r["times_per_day"] >= 2:
                cb_e = QCheckBox("Вечер")
                cb_e.setChecked(bool(r["evening_done"]))
                cb_e.toggled.connect(lambda ch, cid=r["id"]: self._toggle_course_slot(cid, "evening_done", ch))
                checks.addWidget(cb_e)

            checks.addStretch()
            toggle_det_btn = QPushButton("Подробнее ▾")
            toggle_det_btn.setObjectName("secondaryBtn")
            checks.addWidget(toggle_det_btn)

            undo_btn = QPushButton("−1 день")
            undo_btn.setObjectName("secondaryBtn")
            undo_btn.clicked.connect(lambda checked=False, cid=r["id"]: self._step_course_day(cid, -1))
            checks.addWidget(undo_btn)
            c.layout_box.addLayout(checks)

            # Expandable details panel
            details_frame = QFrame()
            details_frame.setObjectName("card")
            details_frame.setVisible(False)
            det_lay = QVBoxLayout(details_frame)
            det_lay.setContentsMargins(12, 10, 12, 10)
            det_lay.setSpacing(4)
            try:
                start_dt = datetime.strptime(r["start_date"], "%Y-%m-%d").date()
                end_dt = start_dt + timedelta(days=int(r["days_total"]))
                start_str = start_dt.strftime("%d.%m.%Y")
                end_str = end_dt.strftime("%d.%m.%Y")
            except Exception:
                start_str = r["start_date"] or "—"
                end_str = "—"
            days_left = max(0, int(r["days_total"]) - int(r["days_done"]))
            det_text = (
                f"Дата начала: {start_str}\n"
                f"Всего дней: {r['days_total']}   |   Пройдено: {r['days_done']}   |   Осталось: {days_left}\n"
                f"Ориентировочное окончание: {end_str}"
            )
            det_lbl = QLabel(det_text)
            det_lbl.setObjectName("muted")
            det_lay.addWidget(det_lbl)
            c.layout_box.addWidget(details_frame)

            def _make_toggle(df=details_frame, btn=toggle_det_btn):
                def _toggle():
                    vis = not df.isVisible()
                    df.setVisible(vis)
                    btn.setText("Скрыть ▴" if vis else "Подробнее ▾")
                return _toggle

            toggle_det_btn.clicked.connect(_make_toggle())
            self.courses_box.addWidget(c)

    def add_course(self):
        name = self.cr_name.text().strip()
        if not name:
            return
        times = self.cr_times.currentIndex() + 1
        conn = db.get_conn()
        conn.execute(
            """INSERT INTO med_courses
               (profile_id, name, dosage, times_per_day, days_total, days_done, start_date, morning_done, afternoon_done, evening_done, notes)
               VALUES (?, ?, ?, ?, ?, 0, ?, 0, 0, 0, ?)""",
            (
                self.current_profile_id,
                name,
                self.cr_dose.text().strip() or "1 доза",
                times,
                self.cr_days.value(),
                datetime.now().strftime("%Y-%m-%d"),
                self.cr_note.text().strip(),
            )
        )
        conn.commit()
        conn.close()
        self.cr_name.clear()
        self.cr_dose.clear()
        self.cr_note.clear()
        self.refresh_all()

    def _toggle_course_slot(self, cid, col, checked):
        conn = db.get_conn()
        conn.execute(f"UPDATE med_courses SET {col}=? WHERE id=?", (1 if checked else 0, cid))
        row = conn.execute("SELECT * FROM med_courses WHERE id=?", (cid,)).fetchone()
        # Auto-advance day when all required slots for today are checked
        complete = False
        if row:
            if row["times_per_day"] == 1 and row["morning_done"]:
                complete = True
            elif row["times_per_day"] == 2 and row["morning_done"] and row["evening_done"]:
                complete = True
            elif row["times_per_day"] >= 3 and row["morning_done"] and row["afternoon_done"] and row["evening_done"]:
                complete = True
        if complete and row["days_done"] < row["days_total"]:
            conn.execute(
                "UPDATE med_courses SET days_done=MIN(days_done+1, days_total), morning_done=0, afternoon_done=0, evening_done=0 WHERE id=?",
                (cid,)
            )
        conn.commit()
        conn.close()
        if complete:
            self.refresh_all()

    def _step_course_day(self, cid, delta):
        conn = db.get_conn()
        conn.execute(
            "UPDATE med_courses SET days_done=MAX(0, MIN(days_done+?, days_total)) WHERE id=?",
            (delta, cid)
        )
        conn.commit()
        conn.close()
        self.refresh_all()

    def _reset_course_today(self, cid):
        conn = db.get_conn()
        conn.execute(
            "UPDATE med_courses SET morning_done=0, afternoon_done=0, evening_done=0 WHERE id=?",
            (cid,)
        )
        conn.commit()
        conn.close()
        self.refresh_courses()

    def delete_course(self, cid):
        conn = db.get_conn()
        conn.execute("DELETE FROM med_courses WHERE id=?", (cid,))
        conn.commit()
        conn.close()
        self.refresh_all()

    # ---------------- 3. METRICS ----------------
    def build_metrics_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Дневник показателей (давление, сахар, вес)")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        top = QHBoxLayout()
        for label, mtype in [("Давление и пульс", "bp"), ("Сахар в крови", "sugar"), ("Вес", "weight")]:
            b = QPushButton(label)
            b.setObjectName("secondaryBtn")
            b.clicked.connect(lambda checked=False, t=mtype: self.set_metric_type(t))
            top.addWidget(b)
        top.addStretch()

        self.metric_period = QComboBox()
        self.metric_period.addItems(["7 дней", "30 дней", "90 дней", "Всё время"])
        self.metric_period.setCurrentIndex(1)
        self.metric_period.currentIndexChanged.connect(self.on_metric_period_changed)
        top.addWidget(QLabel("Период:"))
        top.addWidget(self.metric_period)

        exp_btn = QPushButton("Отчёт врачу (.docx)")
        exp_btn.setObjectName("primaryBtn")
        exp_btn.clicked.connect(self.export_metrics_docx)
        top.addWidget(exp_btn)
        layout.addLayout(top)

        add_card = Card()
        form = QHBoxLayout()
        self.m_val1 = _no_buttons(QDoubleSpinBox())
        self.m_val1.setRange(0, 300)
        self.m_val1.setDecimals(1)
        self.m_val1.setValue(120)
        self.m_val1.setFixedWidth(90)
        self.m_val2 = _no_buttons(QDoubleSpinBox())
        self.m_val2.setRange(0, 200)
        self.m_val2.setDecimals(0)
        self.m_val2.setValue(80)
        self.m_val2.setFixedWidth(85)
        self.m_val3 = _no_buttons(QSpinBox())
        self.m_val3.setRange(0, 220)
        self.m_val3.setValue(72)
        self.m_val3.setFixedWidth(80)
        self.m_note = QLineEdit()
        self.m_note.setPlaceholderText("Примечание (например: утро, натощак)")

        self.m_lbl1 = QLabel("Систол.:")
        self.m_lbl2 = QLabel("Диастол.:")
        self.m_lbl3 = QLabel("Пульс:")
        form.addWidget(self.m_lbl1)
        form.addWidget(self.m_val1)
        form.addWidget(self.m_lbl2)
        form.addWidget(self.m_val2)
        form.addWidget(self.m_lbl3)
        form.addWidget(self.m_val3)
        form.addWidget(self.m_note, 1)

        save_btn = QPushButton("Добавить замер")
        save_btn.setObjectName("primaryBtn")
        save_btn.clicked.connect(self.add_metric)
        form.addWidget(save_btn)
        add_card.layout_box.addLayout(form)
        layout.addWidget(add_card)

        chart_card = Card()
        self.metric_canvas = MetricChartCanvas()
        self.metric_canvas.setMinimumHeight(300)
        chart_card.layout_box.addWidget(self.metric_canvas)
        self.metric_stats = QLabel("")
        self.metric_stats.setObjectName("muted")
        chart_card.layout_box.addWidget(self.metric_stats)
        layout.addWidget(chart_card)

        tbl_bar = QHBoxLayout()
        tbl_lbl = QLabel("Последние записи (показано до 15 строк за период):")
        tbl_lbl.setObjectName("muted")
        tbl_bar.addWidget(tbl_lbl)
        tbl_bar.addStretch()
        del_m_btn = QPushButton("Удалить выбранный замер")
        del_m_btn.setObjectName("secondaryBtn")
        del_m_btn.clicked.connect(self.delete_metric)
        tbl_bar.addWidget(del_m_btn)
        layout.addLayout(tbl_bar)

        self.metric_table = QTableWidget(0, 3)
        self.metric_table.setHorizontalHeaderLabels(["Дата и время", "Значение", "Примечание"])
        self.metric_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.metric_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.metric_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.metric_table.setMinimumHeight(210)
        layout.addWidget(self.metric_table)
        self.stack.addWidget(page)

    def on_metric_period_changed(self):
        mapping = {0: 7, 1: 30, 2: 90, 3: 3650}
        self.current_metric_days = mapping.get(self.metric_period.currentIndex(), 30)
        self.refresh_metrics()

    def set_metric_type(self, mtype):
        self.current_metric_type = mtype
        if mtype == "bp":
            self.m_lbl1.setText("Систол.:")
            self.m_val1.setDecimals(0)
            self.m_val1.setValue(120)
            self.m_lbl2.setVisible(True)
            self.m_val2.setVisible(True)
            self.m_lbl3.setVisible(True)
            self.m_val3.setVisible(True)
        elif mtype == "sugar":
            self.m_lbl1.setText("Сахар (ммоль/л):")
            self.m_val1.setDecimals(1)
            self.m_val1.setValue(5.2)
            self.m_lbl2.setVisible(False)
            self.m_val2.setVisible(False)
            self.m_lbl3.setVisible(False)
            self.m_val3.setVisible(False)
        else:
            self.m_lbl1.setText("Вес (кг):")
            self.m_val1.setDecimals(1)
            self.m_val1.setValue(73.5)
            self.m_lbl2.setVisible(False)
            self.m_val2.setVisible(False)
            self.m_lbl3.setVisible(False)
            self.m_val3.setVisible(False)
        self.refresh_metrics()

    def _get_metric_rows(self):
        since = (datetime.now() - timedelta(days=self.current_metric_days)).strftime("%Y-%m-%d")
        conn = db.get_conn()
        rows = conn.execute(
            "SELECT * FROM metrics WHERE profile_id=? AND metric_type=? AND measured_at >= ? ORDER BY measured_at",
            (self.current_profile_id, self.current_metric_type, since)
        ).fetchall()
        conn.close()
        return rows

    def refresh_metrics(self):
        rows = self._get_metric_rows()
        self.metric_canvas.plot(self.current_metric_type, rows, dark=self.dark_mode)
        if rows:
            vals = [r["val1"] for r in rows]
            self.metric_stats.setText(
                f"Замеров: {len(rows)}   |   Среднее: {sum(vals)/len(vals):.1f}   |   Мин: {min(vals):.1f}   |   Макс: {max(vals):.1f}"
            )
        else:
            self.metric_stats.setText("Замеров нет.")

        shown = list(reversed(rows))[:15]
        self.metric_table.setRowCount(len(shown))
        for i, r in enumerate(shown):
            it0 = QTableWidgetItem(r["measured_at"])
            it0.setData(Qt.UserRole, r["id"])
            self.metric_table.setItem(i, 0, it0)
            if r["metric_type"] == "bp":
                val = f"{int(r['val1'])}/{int(r['val2'])} мм рт. ст. (пульс {int(r['val3'])})"
            elif r["metric_type"] == "sugar":
                val = f"{r['val1']:.1f} ммоль/л"
            else:
                val = f"{r['val1']:.1f} кг"
            self.metric_table.setItem(i, 1, QTableWidgetItem(val))
            self.metric_table.setItem(i, 2, QTableWidgetItem(r["note"] or ""))

    def refresh_metrics_chart(self):
        if hasattr(self, "metric_canvas"):
            self.metric_canvas.plot(self.current_metric_type, self._get_metric_rows(), dark=self.dark_mode)
        if hasattr(self, "ov_canvas"):
            self.refresh_overview()

    def add_metric(self):
        dt = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = db.get_conn()
        conn.execute(
            "INSERT INTO metrics (profile_id, metric_type, measured_at, val1, val2, val3, note) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                self.current_profile_id,
                self.current_metric_type,
                dt,
                self.m_val1.value(),
                self.m_val2.value() if self.current_metric_type == "bp" else 0,
                self.m_val3.value() if self.current_metric_type == "bp" else 0,
                self.m_note.text().strip(),
            )
        )
        conn.commit()
        conn.close()
        self.m_note.clear()
        self.refresh_all()

    def delete_metric(self):
        row = self.metric_table.currentRow()
        if row < 0:
            return
        mid = self.metric_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        conn.execute("DELETE FROM metrics WHERE id=?", (mid,))
        conn.commit()
        conn.close()
        self.refresh_all()

    def export_metrics_docx(self):
        labels = {"bp": "Давление и пульс", "sugar": "Сахар в крови", "weight": "Вес"}
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить отчёт", f"Дневник_{self.current_metric_type}.docx", "Word (*.docx)")
        if not path:
            return
        docs_gen.generate_metrics_report_docx(path, self.get_current_profile_name(), labels[self.current_metric_type], self._get_metric_rows())
        QMessageBox.information(self, "Готово", f"Отчёт для врача сохранён:\n{path}")

    # ---------------- 4. SYMPTOMS & WELLNESS ----------------
    def build_symptoms_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Дневник симптомов и самочувствия")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        card = Card()
        row = QHBoxLayout()
        self.s_temp = _no_buttons(QDoubleSpinBox())
        self.s_temp.setRange(34.0, 42.0)
        self.s_temp.setDecimals(1)
        self.s_temp.setSingleStep(0.1)
        self.s_temp.setValue(36.6)
        self.s_temp.setFixedWidth(72)

        self.s_text = QLineEdit()
        self.s_text.setPlaceholderText("Симптом или жалоба (например: головная боль)")

        self.s_sev = QComboBox()
        self.s_sev.addItems(["1 (едва заметно)", "2 (слабо)", "3 (средне)", "4 (сильно)", "5 (очень сильно)"])
        self.s_sev.setCurrentIndex(2)

        self.s_mood = QComboBox()
        self.s_mood.addItems(["Бодрое", "Нормальное", "Усталое", "Плохое"])

        self.s_sleep = _no_buttons(QDoubleSpinBox())
        self.s_sleep.setRange(0.0, 20.0)
        self.s_sleep.setDecimals(1)
        self.s_sleep.setValue(7.5)
        self.s_sleep.setFixedWidth(64)

        add_btn = QPushButton("Записать")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_symptom)

        row.addWidget(QLabel("Темп. °C:"))
        row.addWidget(self.s_temp)
        row.addWidget(self.s_text, 2)
        row.addWidget(self.s_sev)
        row.addWidget(self.s_mood)
        row.addWidget(QLabel("Сон (ч):"))
        row.addWidget(self.s_sleep)
        row.addWidget(add_btn)
        card.layout_box.addLayout(row)

        self.s_note = QLineEdit()
        self.s_note.setPlaceholderText("Комментарий (возможная причина, что приняли, когда прошло)")
        card.layout_box.addWidget(self.s_note)
        layout.addWidget(card)

        bar = QHBoxLayout()
        bar.addWidget(QLabel("Период:"))
        self.sym_period = QComboBox()
        self.sym_period.addItems(["7 дней", "30 дней", "90 дней", "Всё время"])
        self.sym_period.setCurrentIndex(1)
        self.sym_period.currentIndexChanged.connect(self.on_sym_period_changed)
        bar.addWidget(self.sym_period)
        bar.addStretch()

        del_s_btn = QPushButton("Удалить запись")
        del_s_btn.setObjectName("secondaryBtn")
        del_s_btn.clicked.connect(self.delete_symptom)
        bar.addWidget(del_s_btn)

        exp_s_btn = QPushButton("Отчёт врачу (.docx)")
        exp_s_btn.setObjectName("primaryBtn")
        exp_s_btn.clicked.connect(self.export_symptoms_docx)
        bar.addWidget(exp_s_btn)
        layout.addLayout(bar)

        self.sym_table = QTableWidget(0, 6)
        self.sym_table.setHorizontalHeaderLabels(["Дата и время", "Темп.", "Симптом", "Сила", "Сон / Настроение", "Комментарий"])
        hdr = self.sym_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Interactive)
        self.sym_table.setColumnWidth(0, 145)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.Stretch)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(5, QHeaderView.Stretch)
        self.sym_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.sym_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.sym_table.setMinimumHeight(360)
        layout.addWidget(self.sym_table)
        self.stack.addWidget(page)

    def on_sym_period_changed(self):
        mapping = {0: 7, 1: 30, 2: 90, 3: 3650}
        self.current_sym_days = mapping.get(self.sym_period.currentIndex(), 30)
        self.refresh_symptoms()

    def _get_symptom_rows(self):
        since = (datetime.now() - timedelta(days=self.current_sym_days)).strftime("%Y-%m-%d")
        conn = db.get_conn()
        rows = conn.execute(
            "SELECT * FROM symptoms WHERE profile_id=? AND recorded_at >= ? ORDER BY recorded_at DESC",
            (self.current_profile_id, since)
        ).fetchall()
        conn.close()
        return rows

    def refresh_symptoms(self):
        rows = self._get_symptom_rows()[:20]
        self.sym_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            it0 = QTableWidgetItem(r["recorded_at"])
            it0.setData(Qt.UserRole, r["id"])
            self.sym_table.setItem(i, 0, it0)
            self.sym_table.setItem(i, 1, QTableWidgetItem(f"{r['temperature']:.1f} °C"))
            self.sym_table.setItem(i, 2, QTableWidgetItem(r["symptom"]))
            self.sym_table.setItem(i, 3, QTableWidgetItem(f"{r['severity']}/5"))
            self.sym_table.setItem(i, 4, QTableWidgetItem(f"{r['sleep_hours']:.1f} ч • {r['mood']}"))
            self.sym_table.setItem(i, 5, QTableWidgetItem(r["note"] or ""))

    def add_symptom(self):
        txt = self.s_text.text().strip()
        if not txt:
            return
        conn = db.get_conn()
        conn.execute(
            """INSERT INTO symptoms
               (profile_id, recorded_at, temperature, symptom, severity, mood, sleep_hours, note)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                self.current_profile_id,
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                self.s_temp.value(),
                txt,
                self.s_sev.currentIndex() + 1,
                self.s_mood.currentText(),
                self.s_sleep.value(),
                self.s_note.text().strip(),
            )
        )
        conn.commit()
        conn.close()
        self.s_text.clear()
        self.s_note.clear()
        self.refresh_symptoms()

    def delete_symptom(self):
        row = self.sym_table.currentRow()
        if row < 0:
            return
        sid = self.sym_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        conn.execute("DELETE FROM symptoms WHERE id=?", (sid,))
        conn.commit()
        conn.close()
        self.refresh_symptoms()

    def export_symptoms_docx(self):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить отчёт по симптомам", "Дневник_симптомов.docx", "Word (*.docx)")
        if not path:
            return
        docs_gen.generate_symptoms_report_docx(path, self.get_current_profile_name(), self.sym_period.currentText(), self._get_symptom_rows())
        QMessageBox.information(self, "Готово", f"Отчёт для врача сохранён:\n{path}")

    # ---------------- 5. HEALTH CALCULATORS ----------------
    def build_calculators_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Калькуляторы здоровья (локальный расчёт)")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        card = Card()
        form = QFormLayout()
        self.calc_gender = QComboBox()
        self.calc_gender.addItems(["Мужской", "Женский"])
        self.calc_age = _no_buttons(QSpinBox())
        self.calc_age.setRange(1, 120)
        self.calc_age.setValue(21)
        self.calc_height = _no_buttons(QSpinBox())
        self.calc_height.setRange(50, 240)
        self.calc_height.setValue(178)
        self.calc_weight = _no_buttons(QDoubleSpinBox())
        self.calc_weight.setRange(5, 250)
        self.calc_weight.setDecimals(1)
        self.calc_weight.setValue(74.0)
        self.calc_act = QComboBox()
        self.calc_act.addItems([
            "Низкая (в основном дома, мало ходьбы)",
            "Умеренная (лёгкие прогулки, 1–3 занятия в нед.)",
            "Средняя (регулярная активность 3–5 раз в нед.)",
            "Высокая (ежедневные нагрузки)",
        ])
        self.calc_act.setCurrentIndex(1)

        form.addRow("Пол:", self.calc_gender)
        form.addRow("Возраст (лет):", self.calc_age)
        form.addRow("Рост (см):", self.calc_height)
        form.addRow("Вес (кг):", self.calc_weight)
        form.addRow("Уровень активности:", self.calc_act)
        card.layout_box.addLayout(form)

        calc_btn = QPushButton("Рассчитать показатели")
        calc_btn.setObjectName("primaryBtn")
        calc_btn.clicked.connect(self.run_calculators)
        card.layout_box.addWidget(calc_btn)
        layout.addWidget(card)

        self.calc_child_note = QLabel("")
        self.calc_child_note.setObjectName("muted")
        self.calc_child_note.setWordWrap(True)
        layout.addWidget(self.calc_child_note)

        grid = QGridLayout()
        grid.setSpacing(14)
        self.res_bmi = self._make_res_card(grid, 0, 0, "Индекс массы тела (ИМТ)")
        self.res_water = self._make_res_card(grid, 0, 1, "Норма воды в день")
        self.res_bmr = self._make_res_card(grid, 1, 0, "Базовый обмен (BMR) / Калории")
        self.res_hr = self._make_res_card(grid, 1, 1, "Целевой пульс (кардио-зона)")
        layout.addLayout(grid)

        layout.addStretch()
        self.run_calculators()
        self.stack.addWidget(page)

    def _make_res_card(self, grid, r, c, label):
        card = Card()
        card.layout_box.addWidget(QLabel(label))
        val = QLabel("—")
        val.setObjectName("kpiValue")
        sub = QLabel("")
        sub.setObjectName("muted")
        sub.setWordWrap(True)
        card.layout_box.addWidget(val)
        card.layout_box.addWidget(sub)
        grid.addWidget(card, r, c)
        return val, sub

    def run_calculators(self):
        w = self.calc_weight.value()
        h_cm = self.calc_height.value()
        h_m = h_cm / 100.0
        age = self.calc_age.value()
        is_male = self.calc_gender.currentIndex() == 0

        if age < 18:
            self.calc_child_note.setText("Примечание: для детей и подростков до 18 лет нормы ИМТ, калорий и пульса оцениваются по возрастным центильным таблицам у педиатра. Ниже приведены ориентировочные значения по взрослым формулам.")
        else:
            self.calc_child_note.setText("")

        bmi = w / (h_m * h_m)
        if bmi < 18.5:
            cat = "Дефицит массы тела"
        elif bmi < 25:
            cat = "Нормальный вес"
        elif bmi < 30:
            cat = "Избыточная масса тела"
        else:
            cat = "Ожирение"
        self.res_bmi[0].setText(f"{bmi:.1f}")
        self.res_bmi[1].setText(cat)

        water_l = w * 0.032
        self.res_water[0].setText(f"{water_l:.2f} л")
        self.res_water[1].setText(f"Ориентировочно {int(round(water_l * 1000 / 250))} стаканов по 250 мл.")

        bmr = 10 * w + 6.25 * h_cm - 5 * age + (5 if is_male else -161)
        mult = [1.2, 1.375, 1.55, 1.725][self.calc_act.currentIndex()]
        tdee = bmr * mult
        self.res_bmr[0].setText(f"{int(round(bmr))} ккал")
        self.res_bmr[1].setText(f"Поддержание веса: ~{int(round(tdee))} ккал/день.")

        hr_max = 220 - age
        self.res_hr[0].setText(f"{int(hr_max*0.6)}–{int(hr_max*0.75)} уд/мин")
        self.res_hr[1].setText(f"Расчётный максимум: {hr_max} уд/мин.")

    # ---------------- 6. PREVENTION & VACCINES ----------------
    def build_prevention_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Профилактика: прививки и диспансеризация")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        prog_card = Card()
        row = QHBoxLayout()
        v1 = QVBoxLayout()
        v1.addWidget(QLabel("Выполнение прививок"))
        self.vac_prog = QProgressBar()
        v1.addWidget(self.vac_prog)
        v2 = QVBoxLayout()
        self.chk_prog_lbl = QLabel(f"Диспансеризация ({self.current_checkup_year})")
        v2.addWidget(self.chk_prog_lbl)
        self.chk_prog = QProgressBar()
        v2.addWidget(self.chk_prog)
        row.addLayout(v1, 1)
        row.addSpacing(20)
        row.addLayout(v2, 1)
        prog_card.layout_box.addLayout(row)
        layout.addWidget(prog_card)

        tabs = QTabWidget()

        # Tab 1: Vaccines
        vac_tab = QWidget()
        vl = QVBoxLayout(vac_tab)
        vl.setContentsMargins(14, 14, 14, 14)
        self.vac_table = QTableWidget(0, 5)
        self.vac_table.setHorizontalHeaderLabels(["Прививка", "График / возраст", "Статус", "След. дата", "Примечание"])
        vh = self.vac_table.horizontalHeader()
        vh.setSectionResizeMode(0, QHeaderView.Stretch)
        vh.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        vh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        vh.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        vh.setSectionResizeMode(4, QHeaderView.Stretch)
        self.vac_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.vac_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.vac_table.cellDoubleClicked.connect(lambda r, c: self.edit_selected_vac())
        self.vac_table.setMinimumHeight(300)
        vl.addWidget(self.vac_table)

        vbtns = QHBoxLayout()
        b_vac_add = QPushButton("+ Добавить прививку")
        b_vac_add.setObjectName("secondaryBtn")
        b_vac_add.clicked.connect(self.add_vac)
        b_vac_edit = QPushButton("Редактировать / примечание")
        b_vac_edit.setObjectName("secondaryBtn")
        b_vac_edit.clicked.connect(self.edit_selected_vac)
        b_vac_toggle = QPushButton("Отметить / снять выполнение")
        b_vac_toggle.setObjectName("primaryBtn")
        b_vac_toggle.clicked.connect(self.toggle_selected_vac)
        vbtns.addWidget(b_vac_add)
        vbtns.addWidget(b_vac_edit)
        vbtns.addStretch()
        vbtns.addWidget(b_vac_toggle)
        vl.addLayout(vbtns)
        tabs.addTab(vac_tab, "Календарь прививок")

        # Tab 2: Checkups by year
        chk_tab = QWidget()
        cl = QVBoxLayout(chk_tab)
        cl.setContentsMargins(14, 14, 14, 14)
        yr_bar = QHBoxLayout()
        yr_bar.addWidget(QLabel("Год диспансеризации:"))
        self.chk_year_combo = QComboBox()
        self.chk_year_combo.currentIndexChanged.connect(self.on_checkup_year_changed)
        yr_bar.addWidget(self.chk_year_combo)
        new_yr_btn = QPushButton("Начать новый год")
        new_yr_btn.setObjectName("secondaryBtn")
        new_yr_btn.clicked.connect(self.create_new_checkup_year)
        yr_bar.addWidget(new_yr_btn)
        yr_bar.addStretch()
        b_chk_add = QPushButton("+ Добавить пункт")
        b_chk_add.setObjectName("secondaryBtn")
        b_chk_add.clicked.connect(self.add_checkup)
        yr_bar.addWidget(b_chk_add)
        cl.addLayout(yr_bar)

        self.chk_table = QTableWidget(0, 5)
        self.chk_table.setHorizontalHeaderLabels(["Этап", "Обследование", "Периодичность", "Статус", "Примечание"])
        ch = self.chk_table.horizontalHeader()
        ch.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        ch.setSectionResizeMode(1, QHeaderView.Stretch)
        ch.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        ch.setSectionResizeMode(3, QHeaderView.Interactive)
        self.chk_table.setColumnWidth(3, 175)
        ch.setSectionResizeMode(4, QHeaderView.Stretch)
        self.chk_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.chk_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.chk_table.cellDoubleClicked.connect(lambda r, c: self.edit_selected_chk())
        self.chk_table.setMinimumHeight(300)
        cl.addWidget(self.chk_table)

        cbtns = QHBoxLayout()
        b_chk_edit = QPushButton("Редактировать / примечание")
        b_chk_edit.setObjectName("secondaryBtn")
        b_chk_edit.clicked.connect(self.edit_selected_chk)
        b_chk_toggle = QPushButton("Отметить / снять выполнение")
        b_chk_toggle.setObjectName("primaryBtn")
        b_chk_toggle.clicked.connect(self.toggle_selected_chk)
        cbtns.addWidget(b_chk_edit)
        cbtns.addStretch()
        cbtns.addWidget(b_chk_toggle)
        cl.addLayout(cbtns)
        tabs.addTab(chk_tab, "План диспансеризации")

        layout.addWidget(tabs)
        self.stack.addWidget(page)

    def _reload_checkup_years(self, conn):
        years = [r[0] for r in conn.execute(
            "SELECT DISTINCT year FROM checkups WHERE profile_id=? ORDER BY year DESC",
            (self.current_profile_id,)
        ).fetchall()]
        if not years:
            years = [datetime.now().year]
        self.chk_year_combo.blockSignals(True)
        self.chk_year_combo.clear()
        for y in years:
            self.chk_year_combo.addItem(str(y), y)
        if self.current_checkup_year in years:
            self.chk_year_combo.setCurrentText(str(self.current_checkup_year))
        else:
            self.current_checkup_year = years[0]
            self.chk_year_combo.setCurrentIndex(0)
        self.chk_year_combo.blockSignals(False)

    def on_checkup_year_changed(self):
        y = self.chk_year_combo.currentData()
        if y:
            self.current_checkup_year = int(y)
            self.refresh_prevention()
            self.refresh_overview()

    def create_new_checkup_year(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Новый год диспансеризации")
        dlg.setMinimumWidth(320)
        lay = QVBoxLayout(dlg)
        lay.addWidget(QLabel("Введите год:"))
        yr_edit = QLineEdit(str(datetime.now().year + 1))
        yr_edit.selectAll()
        lay.addWidget(yr_edit)
        btns = QHBoxLayout()
        ok_btn = QPushButton("Создать")
        ok_btn.setObjectName("primaryBtn")
        ok_btn.clicked.connect(dlg.accept)
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(dlg.reject)
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        lay.addLayout(btns)
        if dlg.exec() != QDialog.Accepted:
            return
        try:
            year = int(yr_edit.text().strip())
            if not (2000 <= year <= 2100):
                raise ValueError()
        except ValueError:
            QMessageBox.warning(self, "Неверный год", "Введите корректный год (например, 2027).")
            return
        conn = db.get_conn()
        exists = conn.execute(
            "SELECT COUNT(*) FROM checkups WHERE profile_id=? AND year=?",
            (self.current_profile_id, year)
        ).fetchone()[0]
        if exists == 0:
            db.seed_checkups_for_profile(conn.cursor(), self.current_profile_id, year, with_demo=False)
            conn.commit()
        conn.close()
        self.current_checkup_year = year
        self.refresh_prevention()
        self.refresh_overview()

    def refresh_prevention(self):
        conn = db.get_conn()
        self._reload_checkup_years(conn)
        vacs = conn.execute("SELECT * FROM vaccines WHERE profile_id=? ORDER BY id", (self.current_profile_id,)).fetchall()
        chks = conn.execute(
            "SELECT * FROM checkups WHERE profile_id=? AND year=? ORDER BY id",
            (self.current_profile_id, self.current_checkup_year)
        ).fetchall()
        conn.close()

        self.chk_prog_lbl.setText(f"Диспансеризация ({self.current_checkup_year})")

        done_v = sum(1 for v in vacs if v["done"])
        self.vac_prog.setMaximum(max(1, len(vacs)))
        self.vac_prog.setValue(done_v)
        self.vac_prog.setFormat(f"{done_v} из {len(vacs)} (%p%)")

        done_c = sum(1 for c in chks if c["done"])
        self.chk_prog.setMaximum(max(1, len(chks)))
        self.chk_prog.setValue(done_c)
        self.chk_prog.setFormat(f"{done_c} из {len(chks)} (%p%)")

        self.vac_table.setRowCount(len(vacs))
        for i, v in enumerate(vacs):
            st = f"Выполнено ({v['done_date']})" if v["done"] else "Ожидается"
            col_bg = (QColor("#14532D") if self.dark_mode else QColor("#DCFCE7")) if v["done"] else (QColor("#78350F") if self.dark_mode else QColor("#FEF3C7"))
            it0 = QTableWidgetItem(v["name"])
            it0.setData(Qt.UserRole, v["id"])
            self.vac_table.setItem(i, 0, it0)
            self.vac_table.setItem(i, 1, QTableWidgetItem(v["age_group"]))
            it_st = QTableWidgetItem(st)
            it_st.setBackground(col_bg)
            self.vac_table.setItem(i, 2, it_st)
            self.vac_table.setItem(i, 3, QTableWidgetItem(v["next_date"] or "—"))
            self.vac_table.setItem(i, 4, QTableWidgetItem(v["note"] or ""))

        self.chk_table.setRowCount(len(chks))
        for i, c in enumerate(chks):
            st = f"Пройдено ({c['done_date']})" if c["done"] else "Не пройдено"
            col_bg = (QColor("#14532D") if self.dark_mode else QColor("#DCFCE7")) if c["done"] else (QColor("#7F1D1D") if self.dark_mode else QColor("#FEE2E2"))
            it0 = QTableWidgetItem(c["stage"])
            it0.setData(Qt.UserRole, c["id"])
            self.chk_table.setItem(i, 0, it0)
            self.chk_table.setItem(i, 1, QTableWidgetItem(c["item_name"]))
            self.chk_table.setItem(i, 2, QTableWidgetItem(c["periodicity"] or "1 раз в год"))
            it_st = QTableWidgetItem(st)
            it_st.setBackground(col_bg)
            self.chk_table.setItem(i, 3, it_st)
            self.chk_table.setItem(i, 4, QTableWidgetItem(c["note"] or ""))

    def add_vac(self):
        dummy = {"name": "", "age_group": "Взрослые", "interval_years": 1, "done": 0, "done_date": "", "next_date": "", "note": ""}
        dlg = EditVaccineDialog(dummy, self)
        if dlg.exec():
            name, grp, iv, done, ddate, ndate, note = dlg.get_data()
            if not name:
                return
            conn = db.get_conn()
            conn.execute(
                "INSERT INTO vaccines (profile_id, name, age_group, interval_years, done, done_date, next_date, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (self.current_profile_id, name, grp, iv, done, ddate, ndate, note)
            )
            conn.commit()
            conn.close()
            self.refresh_prevention()
            self.refresh_overview()

    def edit_selected_vac(self):
        row = self.vac_table.currentRow()
        if row < 0:
            return
        vid = self.vac_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        rec = conn.execute("SELECT * FROM vaccines WHERE id=?", (vid,)).fetchone()
        conn.close()
        if not rec:
            return
        dlg = EditVaccineDialog(rec, self)
        if dlg.exec():
            name, grp, iv, done, ddate, ndate, note = dlg.get_data()
            if not name:
                return
            conn = db.get_conn()
            conn.execute(
                "UPDATE vaccines SET name=?, age_group=?, interval_years=?, done=?, done_date=?, next_date=?, note=? WHERE id=?",
                (name, grp, iv, done, ddate, ndate, note, vid)
            )
            conn.commit()
            conn.close()
            self.refresh_prevention()
            self.refresh_overview()

    def toggle_selected_vac(self):
        row = self.vac_table.currentRow()
        if row < 0:
            return
        vid = self.vac_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        rec = conn.execute("SELECT done, interval_years FROM vaccines WHERE id=?", (vid,)).fetchone()
        new_val = 0 if rec["done"] else 1
        today = datetime.now().date()
        ddate = today.strftime("%Y-%m-%d") if new_val else ""
        ndate = ""
        if new_val and rec["interval_years"] and int(rec["interval_years"]) > 0:
            ndate = today.replace(year=today.year + int(rec["interval_years"])).strftime("%Y-%m-%d")
        conn.execute(
            "UPDATE vaccines SET done=?, done_date=?, next_date=? WHERE id=?",
            (new_val, ddate, ndate, vid)
        )
        conn.commit()
        conn.close()
        self.refresh_prevention()
        self.refresh_overview()

    def add_checkup(self):
        dummy = {"stage": "Этап 1", "item_name": "", "periodicity": "1 раз в год", "done": 0, "done_date": "", "note": ""}
        dlg = EditCheckupDialog(dummy, self)
        if dlg.exec():
            stage, item, period, done, ddate, note = dlg.get_data()
            if not item:
                return
            conn = db.get_conn()
            conn.execute(
                "INSERT INTO checkups (profile_id, year, stage, item_name, periodicity, done, done_date, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (self.current_profile_id, self.current_checkup_year, stage, item, period, done, ddate, note)
            )
            conn.commit()
            conn.close()
            self.refresh_prevention()
            self.refresh_overview()

    def edit_selected_chk(self):
        row = self.chk_table.currentRow()
        if row < 0:
            return
        cid = self.chk_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        rec = conn.execute("SELECT * FROM checkups WHERE id=?", (cid,)).fetchone()
        conn.close()
        if not rec:
            return
        dlg = EditCheckupDialog(rec, self)
        if dlg.exec():
            stage, item, period, done, ddate, note = dlg.get_data()
            if not item:
                return
            conn = db.get_conn()
            conn.execute(
                "UPDATE checkups SET stage=?, item_name=?, periodicity=?, done=?, done_date=?, note=? WHERE id=?",
                (stage, item, period, done, ddate, note, cid)
            )
            conn.commit()
            conn.close()
            self.refresh_prevention()
            self.refresh_overview()

    def toggle_selected_chk(self):
        row = self.chk_table.currentRow()
        if row < 0:
            return
        cid = self.chk_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        cur_val = conn.execute("SELECT done FROM checkups WHERE id=?", (cid,)).fetchone()[0]
        new_val = 0 if cur_val else 1
        conn.execute(
            "UPDATE checkups SET done=?, done_date=? WHERE id=?",
            (new_val, datetime.now().strftime("%Y-%m-%d") if new_val else "", cid)
        )
        conn.commit()
        conn.close()
        self.refresh_prevention()
        self.refresh_overview()

    # ---------------- 7. ARCHIVE ----------------
    def build_archive_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Медархив (сканы, анализы, PDF)")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        ctrl = QHBoxLayout()
        self.arch_title = QLineEdit()
        self.arch_title.setPlaceholderText("Название документа (например: Общий анализ крови)")
        self.arch_tag = QComboBox()
        self.arch_tag.addItems(["Анализ", "Справка", "Выписка", "Рецепт", "Снимок", "Другое"])
        add_btn = QPushButton("Прикрепить файл...")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_archive_file)
        open_btn = QPushButton("Открыть выбранный")
        open_btn.setObjectName("secondaryBtn")
        open_btn.clicked.connect(self.open_archive_file)
        del_btn = QPushButton("Удалить")
        del_btn.setObjectName("secondaryBtn")
        del_btn.clicked.connect(self.delete_archive_file)
        ctrl.addWidget(self.arch_title, 2)
        ctrl.addWidget(self.arch_tag, 1)
        ctrl.addWidget(add_btn)
        ctrl.addWidget(open_btn)
        ctrl.addWidget(del_btn)
        layout.addLayout(ctrl)

        self.arch_table = QTableWidget(0, 4)
        self.arch_table.setHorizontalHeaderLabels(["Документ", "Тег", "Дата", "Файл"])
        self.arch_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.arch_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.arch_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.arch_table.cellDoubleClicked.connect(lambda r, c: self.open_archive_file())
        self.arch_table.setMinimumHeight(400)
        layout.addWidget(self.arch_table)
        self.stack.addWidget(page)

    def refresh_archive(self):
        conn = db.get_conn()
        rows = conn.execute("SELECT * FROM archive WHERE profile_id=? ORDER BY doc_date DESC", (self.current_profile_id,)).fetchall()
        conn.close()
        self.arch_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            it0 = QTableWidgetItem(r["title"])
            it0.setData(Qt.UserRole, (r["id"], r["file_path"]))
            self.arch_table.setItem(i, 0, it0)
            self.arch_table.setItem(i, 1, QTableWidgetItem(r["tag"]))
            self.arch_table.setItem(i, 2, QTableWidgetItem(r["doc_date"]))
            self.arch_table.setItem(i, 3, QTableWidgetItem(os.path.basename(r["file_path"])))

    def add_archive_file(self):
        src, _ = QFileDialog.getOpenFileName(self, "Выберите файл", "", "Все файлы (*.*)")
        if not src:
            return
        name = self.arch_title.text().strip() or os.path.basename(src)
        dst_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.path.basename(src)}"
        dst = os.path.join(STORAGE_DIR, dst_name)
        shutil.copy2(src, dst)
        conn = db.get_conn()
        conn.execute(
            "INSERT INTO archive (profile_id, title, tag, doc_date, file_path) VALUES (?, ?, ?, ?, ?)",
            (self.current_profile_id, name, self.arch_tag.currentText(), datetime.now().strftime("%Y-%m-%d"), dst)
        )
        conn.commit()
        conn.close()
        self.arch_title.clear()
        self.refresh_all()

    def open_archive_file(self):
        row = self.arch_table.currentRow()
        if row < 0:
            return
        _, fp = self.arch_table.item(row, 0).data(Qt.UserRole)
        if not fp or not os.path.exists(fp):
            QMessageBox.warning(self, "Файл не найден", "Не удалось найти прикреплённый файл.")
            return
        if sys.platform.startswith("win"):
            os.startfile(fp)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", fp])
        else:
            subprocess.Popen(["xdg-open", fp])

    def delete_archive_file(self):
        row = self.arch_table.currentRow()
        if row < 0:
            return
        aid, _ = self.arch_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        conn.execute("DELETE FROM archive WHERE id=?", (aid,))
        conn.commit()
        conn.close()
        self.refresh_all()

    # ---------------- 8. CONTACTS ----------------
    def build_contacts_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Мои контакты и врачи")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        bar = QHBoxLayout()
        add_btn = QPushButton("+ Добавить контакт")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_contact)
        edit_btn = QPushButton("Редактировать")
        edit_btn.setObjectName("secondaryBtn")
        edit_btn.clicked.connect(self.edit_contact)
        copy_btn = QPushButton("Копировать телефон")
        copy_btn.setObjectName("secondaryBtn")
        copy_btn.clicked.connect(self.copy_contact_phone)
        del_btn = QPushButton("Удалить")
        del_btn.setObjectName("secondaryBtn")
        del_btn.clicked.connect(self.delete_contact)
        bar.addWidget(add_btn)
        bar.addWidget(edit_btn)
        bar.addWidget(copy_btn)
        bar.addStretch()
        bar.addWidget(del_btn)
        layout.addLayout(bar)

        self.c_table = QTableWidget(0, 5)
        self.c_table.setHorizontalHeaderLabels(["Название / ФИО", "Специальность", "Телефон", "Адрес", "Режим / Заметка"])
        ch = self.c_table.horizontalHeader()
        ch.setSectionResizeMode(0, QHeaderView.Stretch)
        ch.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        ch.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        ch.setSectionResizeMode(3, QHeaderView.Stretch)
        ch.setSectionResizeMode(4, QHeaderView.Stretch)
        self.c_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.c_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.c_table.cellDoubleClicked.connect(lambda r, c: self.edit_contact())
        self.c_table.setMinimumHeight(400)
        layout.addWidget(self.c_table)
        self.stack.addWidget(page)

    def refresh_contacts(self):
        conn = db.get_conn()
        rows = conn.execute("SELECT * FROM contacts ORDER BY id DESC").fetchall()
        conn.close()
        self.c_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            it0 = QTableWidgetItem(r["title"])
            it0.setData(Qt.UserRole, r["id"])
            self.c_table.setItem(i, 0, it0)
            self.c_table.setItem(i, 1, QTableWidgetItem(r["specialty"] or ""))
            self.c_table.setItem(i, 2, QTableWidgetItem(r["phone"] or ""))
            self.c_table.setItem(i, 3, QTableWidgetItem(r["address"] or ""))
            note = " • ".join(x for x in [r["schedule"] or "", r["notes"] or ""] if x)
            self.c_table.setItem(i, 4, QTableWidgetItem(note))

    def add_contact(self):
        dlg = EditContactDialog(parent=self)
        if dlg.exec():
            t, sp, ph, ad, sc, nt = dlg.get_data()
            if not t:
                return
            conn = db.get_conn()
            conn.execute(
                "INSERT INTO contacts (profile_id, title, specialty, phone, address, schedule, notes) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (self.current_profile_id, t, sp, ph, ad, sc, nt)
            )
            conn.commit()
            conn.close()
            self.refresh_contacts()

    def edit_contact(self):
        row = self.c_table.currentRow()
        if row < 0:
            return
        cid = self.c_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        rec = conn.execute("SELECT * FROM contacts WHERE id=?", (cid,)).fetchone()
        conn.close()
        if not rec:
            return
        dlg = EditContactDialog(row_data=rec, parent=self)
        if dlg.exec():
            t, sp, ph, ad, sc, nt = dlg.get_data()
            if not t:
                return
            conn = db.get_conn()
            conn.execute(
                "UPDATE contacts SET title=?, specialty=?, phone=?, address=?, schedule=?, notes=? WHERE id=?",
                (t, sp, ph, ad, sc, nt, cid)
            )
            conn.commit()
            conn.close()
            self.refresh_contacts()

    def copy_contact_phone(self):
        row = self.c_table.currentRow()
        if row < 0:
            return
        phone = self.c_table.item(row, 2).text()
        if phone:
            QApplication.clipboard().setText(phone)
            QMessageBox.information(self, "Скопировано", f"Номер скопирован в буфер обмена:\n{phone}")

    def delete_contact(self):
        row = self.c_table.currentRow()
        if row < 0:
            return
        cid = self.c_table.item(row, 0).data(Qt.UserRole)
        conn = db.get_conn()
        conn.execute("DELETE FROM contacts WHERE id=?", (cid,))
        conn.commit()
        conn.close()
        self.refresh_contacts()


    # ---------------- 9. SETTINGS ----------------
    def build_settings_page(self):
        page, layout = self._wrap_page()
        title = QLabel("Настройки")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        # Appearance & fonts card
        app_card = Card()
        st = QLabel("Оформление и шрифты")
        st.setObjectName("subTitle")
        app_card.layout_box.addWidget(st)

        form = QFormLayout()
        self.dark_chk = QCheckBox("Тёмная тема")
        self.dark_chk.setChecked(self.dark_mode)
        self.dark_chk.toggled.connect(self.toggle_dark_mode)
        form.addRow("Тема интерфейса:", self.dark_chk)

        self.font_size_combo = QComboBox()
        for sz in [11, 12, 13, 14, 15, 16, 18, 20]:
            self.font_size_combo.addItem(f"{sz} px", sz)
        self.font_size_combo.setCurrentText(f"{self.font_size} px")
        self.font_size_combo.currentIndexChanged.connect(self.on_font_size_changed)
        form.addRow("Размер шрифта:", self.font_size_combo)

        app_card.layout_box.addLayout(form)
        layout.addWidget(app_card)

        # Danger zone: clear all data to start completely empty
        data_card = Card()
        dt = QLabel("Данные приложения")
        dt.setObjectName("subTitle")
        data_card.layout_box.addWidget(dt)

        desc = QLabel("Удалить все записи и начать заново.")
        desc.setObjectName("muted")
        desc.setWordWrap(True)
        data_card.layout_box.addWidget(desc)

        btn_row = QHBoxLayout()
        clear_btn = QPushButton("Очистить всё")
        clear_btn.setObjectName("dangerBtn")
        clear_btn.clicked.connect(self.clear_all_app_data)
        btn_row.addWidget(clear_btn)
        btn_row.addStretch()
        data_card.layout_box.addLayout(btn_row)
        layout.addWidget(data_card)

        layout.addStretch()
        self.stack.addWidget(page)

    def on_font_size_changed(self):
        sz = self.font_size_combo.currentData()
        if sz:
            self.font_size = int(sz)
            db.set_setting("font_size", str(self.font_size))
            self.apply_theme()

    def clear_all_app_data(self):
        res = QMessageBox.question(
            self,
            "Очистить все данные?",
            "Все записи во всех разделах будут удалены без возможности восстановления. Продолжить?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if res != QMessageBox.Yes:
            return
        db.clear_all_data()
        # Also clear copied files in storage/
        try:
            for fn in os.listdir(STORAGE_DIR):
                fp = os.path.join(STORAGE_DIR, fn)
                if os.path.isfile(fp):
                    os.remove(fp)
        except Exception:
            pass
        self.current_profile_id = 1
        self.load_profiles()
        self.refresh_all()
        QMessageBox.information(self, "Готово", "Все данные удалены. Приложение полностью очищено.")


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    win = MedNavigatorApp()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
