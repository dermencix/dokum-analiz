from __future__ import annotations

from app.core.models import Element
from app.storage.config_loader import load_elements


class ElementService:
    def __init__(self, elements: list[Element] | None = None) -> None:
        self._elements = list(elements) if elements is not None else load_elements()
        self._elements_by_key = {
            self._normalize_key(element.key): element for element in self._elements
        }

    def get_all_elements(self) -> list[Element]:
        return list(self._elements)

    def get_active_elements(self) -> list[Element]:
        return [element for element in self._elements if element.active]

    def get_element_by_key(self, key: str) -> Element | None:
        return self._elements_by_key.get(self._normalize_key(key))

    @staticmethod
    def _normalize_key(key: str) -> str:
        return key.strip().casefold()
