"""Абстрактные интерфейсы (порты) для гексагональной архитектуры."""

from __future__ import annotations

from pathlib import Path
from typing import List, Protocol

from pipeline.domain.models import ClassificationResult, Review


class DataReader(Protocol):
    """Читает входные данные и возвращает список отзывов."""

    def read(self) -> List[Review]:
        """Загрузить и вернуть все отзывы из источника данных."""
        ...


class LLMClient(Protocol):
    """Взаимодействует с API большой языковой модели."""

    def classify(self, review: Review) -> ClassificationResult:
        """Отправить отзыв в LLM и получить структурированную классификацию."""
        ...

    def close(self) -> None:
        """Освободить ресурсы клиента."""
        ...


class ResultSaver(Protocol):
    """Сохраняет результаты классификации."""

    def save(self, results: List[ClassificationResult]) -> Path:
        """Записать результаты в хранилище и вернуть путь к файлу."""
        ...
