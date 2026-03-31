from __future__ import annotations

from PySide6.QtWidgets import QMainWindow, QTabWidget

from app.core.models import UISettings
from app.ui.analysis_page import AnalysisPage
from app.ui.settings_page import SettingsPage


class MainWindow(QMainWindow):
    def __init__(
        self,
        ui_settings: UISettings,
        analysis_page: AnalysisPage,
        settings_page: SettingsPage,
    ) -> None:
        super().__init__()
        self.setWindowTitle(ui_settings.window.title)
        self.resize(ui_settings.window.width, ui_settings.window.height)

        tabs = QTabWidget()
        tabs.addTab(analysis_page, "Analiz")
        tabs.addTab(settings_page, "Ayarlar")
        self.setCentralWidget(tabs)
