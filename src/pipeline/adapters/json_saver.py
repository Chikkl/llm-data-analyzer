"""Адаптер для сохранения результатов в JSON-файл."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Dict, List

from pipeline.domain.models import ClassificationResult

logger = logging.getLogger(__name__)


class JSONResultSaver:
    """Записывает результаты классификации в структурированный JSON-файл."""

    def __init__(self, output_path: Path) -> None:
        self._output_path = output_path

    def save(self, results: List[ClassificationResult]) -> Path:
        sentiment_counts: Dict[str, int] = {
            "positive": 0,
            "negative": 0,
            "neutral": 0,
        }
        for r in results:
            sentiment_counts[r.sentiment.value] += 1

        output = {
            "pipeline_info": {
                "description": "Классификация отзывов с помощью LLM",
                "total_reviews": len(results),
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            },
            "results": [
                {
                    "review_id": r.review_id,
                    "sentiment": r.sentiment.value,
                    "topic": r.topic,
                    "confidence": r.confidence,
                    "explanation": r.explanation,
                }
                for r in results
            ],
            "summary": {
                "sentiment_distribution": sentiment_counts,
                "average_confidence": (
                    round(sum(r.confidence for r in results) / len(results), 4)
                    if results
                    else 0.0
                ),
            },
        }

        self._output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._output_path, mode="w", encoding="utf-8") as stream:
            json.dump(output, stream, ensure_ascii=False, indent=2)

        logger.info(
            "Сохранено %d результатов в %s", len(results), self._output_path
        )
        return self._output_path
