"""Точка входа для пайплайна классификации отзывов через LLM."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from pipeline.adapters.csv_reader import CSVReader
from pipeline.adapters.json_saver import JSONResultSaver
from pipeline.core.factory import LLMClientFactory
from pipeline.core.pipeline import Pipeline
from pipeline.domain.models import PipelineConfig

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("main")


def load_config() -> PipelineConfig:
    """Загрузить конфигурацию из переменных окружения."""
    base_dir = Path(__file__).resolve().parent.parent
    return PipelineConfig(
        input_path=base_dir / "data" / "input" / "reviews.csv",
        output_path=base_dir / "data" / "output" / "classification_result.json",
        llm_api_url=os.getenv(
            "LLM_API_URL",
            "https://api.openai.com/v1/chat/completions",
        ),
        llm_api_key=os.getenv("LLM_API_KEY", ""),
        llm_model=os.getenv("LLM_MODEL", "gpt-3.5-turbo"),
        llm_temperature=0.1,
        llm_max_tokens=1024,
        request_delay=0.5,
    )


def main() -> None:
    """Запустить пайплайн классификации отзывов."""
    base_dir = Path(__file__).resolve().parent.parent
    env_path = base_dir / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=True)
    config = load_config()

    if not config.llm_api_key:
        logger.warning(
            "LLM_API_KEY не задан. Укажите в .env или переменной окружения."
        )

    reader = CSVReader(config.input_path)
    llm_client = LLMClientFactory.create_client(config)
    saver = JSONResultSaver(config.output_path)

    pipeline = Pipeline(
        reader=reader,
        llm_client=llm_client,
        saver=saver,
        config=config,
    )

    try:
        output_path = pipeline.run()
        logger.info("Результат сохранён: %s", output_path)
    except RuntimeError as exc:
        logger.error("Пайплайн завершился ошибкой: %s", exc)
        raise SystemExit(1) from exc
    finally:
        llm_client.close()


if __name__ == "__main__":
    main()
