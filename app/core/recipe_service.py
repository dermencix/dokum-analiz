from __future__ import annotations

from app.core.models import Recipe
from app.storage.config_loader import load_recipes


class RecipeService:
    def __init__(self, recipes: list[Recipe] | None = None) -> None:
        self._recipes = list(recipes) if recipes is not None else load_recipes()
        self._recipes_by_code = {
            self._normalize_value(recipe.code): recipe for recipe in self._recipes
        }
        self._recipes_by_alias = self._build_alias_index(self._recipes)

    def get_all_recipes(self) -> list[Recipe]:
        return list(self._recipes)

    def get_recipe_by_code(self, code: str) -> Recipe | None:
        return self._recipes_by_code.get(self._normalize_value(code))

    def find_recipe_by_alias(self, alias: str) -> Recipe | None:
        return self._recipes_by_alias.get(self._normalize_value(alias))

    def _build_alias_index(self, recipes: list[Recipe]) -> dict[str, Recipe]:
        alias_index: dict[str, Recipe] = {}

        for recipe in recipes:
            for alias in recipe.aliases:
                alias_index[self._normalize_value(alias)] = recipe

        return alias_index

    @staticmethod
    def _normalize_value(value: str) -> str:
        return value.strip().casefold()
