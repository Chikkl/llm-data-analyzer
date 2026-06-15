"""Адаптер для чтения отзывов из CSV-файла."""

from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import List

from pipeline.domain.models import Review

logger = logging.getLogger(__name__)


class CSVReader:
    """Читает отзывы из CSV-файла с колонками id и text."""

    def __init__(self, file_path: Path) -> None:
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")
        self._file_path = file_path

    def read(self) -> List[Review]:
        reviews: List[Review] = []
        with open(self._file_path, mode="r", encoding="utf-8") as stream:
            reader = csv.DictReader(stream)
            if "id" not in reader.fieldnames or "text" not in reader.fieldnames:
                raise ValueError("CSV должен содержать колонки 'id' и 'text'.")
            for row in reader:
                try:
                    review = Review(
                        id=int(row["id"].strip()),
                        text=row["text"].strip(),
                    )
                    reviews.append(review)
                except (ValueError, KeyError):
                    logger.warning("Пропущена некорректная строка: %s", row)
                    continue
        logger.info("Загружено %d отзывов из %s", len(reviews), self._file_path)
        return reviews
