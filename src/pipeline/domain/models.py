"""Модели данных и перечисления для пайплайна классификации."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict


class Sentiment(str, Enum):
    """Тональность отзыва."""

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


@dataclass(frozen=True)
class Review:
    """Входной отзыв."""

    id: int
    text: str


@dataclass
class ClassificationResult:
    """Результат классификации отзыва от LLM."""

    review_id: int
    sentiment: Sentiment
    topic: str
    confidence: float
    explanation: str
    raw_response: str = ""


@dataclass
class PipelineConfig:
    """Конфигурация пайплайна, загружаемая из окружения."""

    input_path: Path
    output_path: Path
    llm_api_url: str = "https://api.openai.com/v1/chat/completions"
    llm_api_key: str = ""
    llm_model: str = "gpt-3.5-turbo"
    llm_temperature: float = 0.1
    llm_max_tokens: int = 1024
    request_delay: float = 0.5


@dataclass
class PipelineSummary:
    """Агрегированная статистика после выполнения пайплайна."""

    total_reviews: int
    processed_count: int
    sentiment_distribution: Dict[str, int]
    average_confidence: float
