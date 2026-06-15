"""Фабрика для создания клиентов LLM на основе конфигурации."""

from __future__ import annotations

from pipeline.adapters.llm_client import OpenAILLMClient
from pipeline.domain.models import PipelineConfig


class LLMClientFactory:
    """Создаёт экземпляр клиента LLM в зависимости от конфигурации."""

    @staticmethod
    def create_client(config: PipelineConfig) -> OpenAILLMClient:
        return OpenAILLMClient(
            api_url=config.llm_api_url,
            api_key=config.llm_api_key,
            model=config.llm_model,
            temperature=config.llm_temperature,
            max_tokens=config.llm_max_tokens,
        )
