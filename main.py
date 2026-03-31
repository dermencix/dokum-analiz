from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from app.core.calculation_service import CalculationService
from app.core.element_service import ElementService
from app.core.matching_service import MatchingService
from app.core.recipe_service import RecipeService
from app.core.validation_service import ValidationService
from app.storage.config_loader import ConfigLoaderError, load_elements, load_recipes, load_ui_settings
from app.ui.analysis_page import AnalysisPage
from app.ui.main_window import MainWindow
from app.ui.settings_page import SettingsPage


def main() -> int:
    try:
        elements = load_elements()
        recipes = load_recipes()
        ui_settings = load_ui_settings()
    except ConfigLoaderError as exc:
        print(f"Baslatma hatasi: {exc}")
        return 1

    element_service = ElementService(elements)
    recipe_service = RecipeService(recipes)
    matching_service = MatchingService(recipe_service)
    calculation_service = CalculationService(element_service)
    validation_service = ValidationService(element_service)

    app = QApplication(sys.argv)

    analysis_page = AnalysisPage(
        element_service=element_service,
        recipe_service=recipe_service,
        matching_service=matching_service,
        calculation_service=calculation_service,
        validation_service=validation_service,
    )
    settings_page = SettingsPage(elements=elements, recipes=recipes)

    def _on_settings_saved() -> None:
        fresh_elements = load_elements()
        fresh_recipes = load_recipes()
        analysis_page.refresh(fresh_elements, fresh_recipes)

    settings_page.settings_saved.connect(_on_settings_saved)

    window = MainWindow(
        ui_settings=ui_settings,
        analysis_page=analysis_page,
        settings_page=settings_page,
    )
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
