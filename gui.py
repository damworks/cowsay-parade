from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QListWidget, QTextEdit, QPushButton, QLabel,
    QLineEdit,
)
from PySide6.QtGui import QFont

from cowsay_utils import get_cow_list, run_cowsay

DARK = {
    "bg": "#1e1e1e",
    "fg": "#d4d4d4",
    "select_bg": "#264f78",
    "border": "#3c3c3c",
}
LIGHT = {
    "bg": "#ffffff",
    "fg": "#1e1e1e",
    "select_bg": "#0078d7",
    "border": "#cccccc",
}


class CowsayParadeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cowsay Parade")
        self.resize(900, 600)

        self.cows = get_cow_list()
        self.dark_mode = True
        self.mono_font = QFont("Courier", 11)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(5, 5, 5, 5)

        # Top bar
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self.theme_btn = QPushButton("Tema Chiaro")
        self.theme_btn.clicked.connect(self._toggle_theme)
        top_bar.addWidget(self.theme_btn)
        layout.addLayout(top_bar)

        # Tabs
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.tabs.addTab(self._build_animals_tab(), "Animals")
        self.tabs.addTab(self._build_parade_tab(), "Parade")

        self._apply_theme()

    def _build_animals_tab(self):
        widget = QWidget()
        h_layout = QHBoxLayout(widget)

        # Left panel
        left = QVBoxLayout()

        left.addWidget(QLabel("Messaggio:"))

        msg_bar = QHBoxLayout()
        msg_bar.addStretch()
        clear_btn = QPushButton("Cancella")
        clear_btn.clicked.connect(self._clear_message)
        msg_bar.addWidget(clear_btn)
        left.addLayout(msg_bar)

        self.message_entry = QTextEdit()
        self.message_entry.setFont(self.mono_font)
        self.message_entry.setMaximumHeight(80)
        left.addWidget(self.message_entry)

        left.addWidget(QLabel("Animals:"))

        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("Cerca animale...")
        self.search_entry.textChanged.connect(self._filter_animals)
        left.addWidget(self.search_entry)

        self.animal_list = QListWidget()
        self.animal_list.setMaximumWidth(200)
        for cow in self.cows:
            self.animal_list.addItem(cow)
        self.animal_list.currentItemChanged.connect(self._on_animal_select)
        left.addWidget(self.animal_list)

        # Right panel
        right = QVBoxLayout()

        copy_bar = QHBoxLayout()
        copy_bar.addStretch()
        copy_btn = QPushButton("Copia")
        copy_btn.clicked.connect(lambda: self._copy_output(self.animal_output))
        copy_bar.addWidget(copy_btn)
        right.addLayout(copy_bar)

        self.animal_output = QTextEdit()
        self.animal_output.setFont(self.mono_font)
        self.animal_output.setReadOnly(True)
        self.animal_output.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        right.addWidget(self.animal_output)

        h_layout.addLayout(left)
        h_layout.addLayout(right, stretch=1)
        return widget

    def _build_parade_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        top = QHBoxLayout()
        self.parade_btn = QPushButton("Start Parade")
        self.parade_btn.clicked.connect(self._run_parade)
        top.addWidget(self.parade_btn)
        top.addStretch()
        copy_btn = QPushButton("Copia")
        copy_btn.clicked.connect(lambda: self._copy_output(self.parade_output))
        top.addWidget(copy_btn)
        layout.addLayout(top)

        self.parade_output = QTextEdit()
        self.parade_output.setFont(self.mono_font)
        self.parade_output.setReadOnly(True)
        self.parade_output.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        layout.addWidget(self.parade_output)

        return widget

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme_btn.setText("Tema Chiaro" if self.dark_mode else "Tema Scuro")
        self._apply_theme()

    def _apply_theme(self):
        t = DARK if self.dark_mode else LIGHT
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{
                background-color: {t["bg"]};
                color: {t["fg"]};
            }}
            QTextEdit, QListWidget, QLineEdit {{
                background-color: {t["bg"]};
                color: {t["fg"]};
                border: 1px solid {t["border"]};
                selection-background-color: {t["select_bg"]};
            }}
            QTabWidget::pane {{
                border: 1px solid {t["border"]};
            }}
            QTabBar::tab {{
                background-color: {t["bg"]};
                color: {t["fg"]};
                padding: 6px 16px;
                border: 1px solid {t["border"]};
            }}
            QTabBar::tab:selected {{
                background-color: {t["select_bg"]};
                color: #ffffff;
            }}
            QPushButton {{
                background-color: {t["border"]};
                color: {t["fg"]};
                border: 1px solid {t["border"]};
                padding: 4px 12px;
                border-radius: 3px;
            }}
            QPushButton:hover {{
                background-color: {t["select_bg"]};
                color: #ffffff;
            }}
            QLabel {{
                border: none;
            }}
        """)

    def _filter_animals(self, text):
        query = text.lower()
        self.animal_list.clear()
        for cow in self.cows:
            if query in cow.lower():
                self.animal_list.addItem(cow)

    def _copy_output(self, text_widget):
        content = text_widget.toPlainText().rstrip()
        if content:
            QApplication.clipboard().setText(content)

    def _get_message(self):
        msg = self.message_entry.toPlainText().strip()
        return msg if msg else None

    def _clear_message(self):
        self.message_entry.clear()
        self._refresh_animal()

    def _refresh_animal(self):
        item = self.animal_list.currentItem()
        if not item:
            return
        output = run_cowsay(item.text(), self._get_message())
        self.animal_output.setPlainText(output)

    def _on_animal_select(self, current, previous):
        if current:
            output = run_cowsay(current.text(), self._get_message())
            self.animal_output.setPlainText(output)

    def _run_parade(self):
        self.parade_btn.setEnabled(False)
        self.parade_output.clear()

        msg = self._get_message()
        for cow in self.cows:
            output = run_cowsay(cow, msg)
            self.parade_output.append(output)
            QApplication.processEvents()

        self.parade_btn.setEnabled(True)