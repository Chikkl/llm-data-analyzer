"""Оркестратор пайплайна — координация чтения, обработки и сохранения."""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import List

from pipeline.domain.models import ClassificationResult, PipelineConfig, Review
from pipeline.ports.interfaces import DataReader, LLMClient, ResultSaver

logger = logging.getLogger(__name__)


class Pipeline:
    """Оркестрирует ETL-пайплайн: Чтение → Обработка → Сохранение."""

    def __init__(
        self,
        reader: DataReader,
        llm_client: LLMClient,
        saver: ResultSaver,
        config: PipelineConfig,
    ) -> None:
        self._reader = reader
        self._llm_client = llm_client
        self._saver = saver
        self._config = config

    def run(self) -> Path:
        logger.info("Запуск пайплайна классификации отзывов")
        logger.info("Шаг 1/3: Чтение данных...")

        try:
            reviews = self._reader.read()
        except (FileNotFoundError, ValueError) as exc:
            raise RuntimeError(f"Ошибка чтения данных: {exc}") from exc

        if not reviews:
            raise RuntimeError("Нет данных для обработки.")

        logger.info("Шаг 2/3: Обработка %d отзывов через LLM...", len(reviews))
        results: List[ClassificationResult] = []
        for idx, review in enumerate(reviews, start=1):
            logger.info("  Обработка отзыва #%d (id=%d)...", idx, review.id)
            try:
                result = self._llm_client.classify(review)
                results.append(result)
                logger.info(
                    "  -> тональность=%s тема=%s уверенность=%.2f",
                    result.sentiment.value,
                    result.topic,
                    result.confidence,
                )
            except RuntimeError as exc:
                logger.error("  Ошибка отзыва #%d: %s", review.id, exc)
                continue

            if idx < len(reviews):
                time.sleep(self._config.request_delay)

        if not results:
            raise RuntimeError("Не удалось обработать ни одного отзыва.")

        logger.info("Шаг 3/3: Сохранение результатов...")
        output_path = self._saver.save(results)

        logger.info(
            "Пайплайн завершён. Обработано %d/%d отзывов. Результат: %s",
            len(results),
            len(reviews),
            output_path,
        )
        return output_path
