from __future__ import annotations

from app.core.models import Recipe
from app.core.recipe_service import RecipeService


class MatchingService:
    def __init__(self, recipe_service: RecipeService | None = None) -> None:
        self._recipe_service = recipe_service or RecipeService()

    def match_recipe_by_analysis_code(self, analysis_code: str) -> Recipe | None:
        normalized_code = self._normalize_value(analysis_code)

        if not normalized_code:
            return None

        recipe = self._recipe_service.get_recipe_by_code(normalized_code)
        if recipe is not None:
            return recipe

        return self._recipe_service.find_recipe_by_alias(normalized_code)

    @staticmethod
    def _normalize_value(value: str) -> str:
        return value.strip().casefold()
