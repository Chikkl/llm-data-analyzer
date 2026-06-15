"""Адаптер для OpenAI-совместимых API языковых моделей."""

from __future__ import annotations

import json
import logging
from typing import Any, Dict

import httpx

from pipeline.domain.models import ClassificationResult, Review, Sentiment

logger = logging.getLogger(__name__)

СИСТЕМНЫЙ_ПРОМПТ = (
    "Ты — эксперт по анализу тональности текстов на русском языке. "
    "Классифицируй отзыв по тональности (positive, negative, neutral), "
    "определи категорию товара, дай оценку уверенности (0.0–1.0) "
    "и краткое пояснение. "
    "Ответ верни строго в формате JSON без markdown-разметки:\n"
    '{"sentiment": "positive|negative|neutral", "topic": "...", '
    '"confidence": 0.95, "explanation": "..."}'
)


class OpenAILLMClient:
    """Адаптер для OpenAI-совместимых API (OpenAI, Qwen, DeepSeek)."""

    def __init__(
        self,
        api_url: str,
        api_key: str,
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> None:
        self._api_url = api_url
        self._model = model
        self._temperature = temperature
        self._max_tokens = max_tokens
        self._http = httpx.Client(
            timeout=httpx.Timeout(30.0, connect=10.0),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )

    def classify(self, review: Review) -> ClassificationResult:
        payload: Dict[str, Any] = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": СИСТЕМНЫЙ_ПРОМПТ},
                {"role": "user", "content": f"Отзыв: {review.text}"},
            ],
            "temperature": self._temperature,
            "max_tokens": self._max_tokens,
        }

        try:
            response = self._http.post(self._api_url, json=payload)
            response.raise_for_status()
            data = response.json()
            raw_content = data["choices"][0]["message"]["content"].strip()
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Ошибка API (HTTP {exc.response.status_code}): {exc.response.text}"
            ) from exc
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            raise RuntimeError(
                f"Неожиданный формат ответа API: {exc}"
            ) from exc

        return self._parse_response(review.id, raw_content)

    def _parse_response(self, review_id: int, raw: str) -> ClassificationResult:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            cleaned = "\n".join(
                line for line in lines if not line.strip().startswith("```")
            )

        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Не удалось распарсить ответ LLM как JSON: {exc}\nСырой ответ: {raw}"
            ) from exc

        sentiment_str = parsed.get("sentiment", "neutral").lower()
        if sentiment_str not in ("positive", "negative", "neutral"):
            sentiment_str = "neutral"

        return ClassificationResult(
            review_id=review_id,
            sentiment=Sentiment(sentiment_str),
            topic=parsed.get("topic", "unknown"),
            confidence=float(parsed.get("confidence", 0.0)),
            explanation=parsed.get("explanation", ""),
            raw_response=raw,
        )

    def close(self) -> None:
        self._http.close()
