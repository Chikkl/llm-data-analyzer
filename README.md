# Лабораторная работа 2: API-пайплайн — Данные → LLM → Результат

**Задача:** Классификация тональности отзывов с помощью большой языковой модели (LLM).

---

## Описание

Проект реализует ETL-пайплайн, который:

1. Читает отзывы на товары из CSV-файла.
2. Отправляет каждый отзыв в LLM через API (OpenAI-совместимые: OpenAI, Qwen, DeepSeek).
3. Получает структурированный JSON-ответ с тональностью, темой, уверенностью и пояснением.
4. Сохраняет агрегированные результаты в JSON-файл.

### Пример задачи

**Классификация отзывов:** чтение отзывов → LLM определяет тональность (positive/negative/neutral) и тему → сохранение структурированного JSON.

---

## Архитектура

Проект построен по **гексагональной архитектуре (порты и адаптеры)** с использованием следующих паттернов проектирования:

| Паттерн | Описание | Реализация |
|---|---|---|
| **Pipeline** | Последовательная обработка: Чтение → Обработка → Сохранение | `Pipeline` |
| **Strategy** | Взаимозаменяемые компоненты | Протоколы `DataReader`, `LLMClient`, `ResultSaver` |
| **Factory Method** | Создание клиента LLM | `LLMClientFactory` |
| **DTO** | Типизированные структуры данных | `Review`, `ClassificationResult`, `PipelineConfig` |

### Схема компонентов

```
data/input/reviews.csv ──► CSVReader ──► Pipeline ──► OpenAILLMClient ──► JSONResultSaver ──► data/output/*.json
                               │                        │                          │
                         (адаптер)                (адаптер)                  (адаптер)
```

---

## Структура проекта

```
lab_2_analytics/
├── src/
│   ├── main.py                              # Точка входа
│   └── pipeline/
│       ├── __init__.py
│       ├── domain/
│       │   ├── __init__.py
│       │   └── models.py                    # DTO: Review, ClassificationResult и др.
│       ├── ports/
│       │   ├── __init__.py
│       │   └── interfaces.py                # Протоколы: DataReader, LLMClient, ResultSaver
│       ├── adapters/
│       │   ├── __init__.py
│       │   ├── csv_reader.py                # Чтение CSV
│       │   ├── llm_client.py                # Клиент OpenAI-совместимого API
│       │   └── json_saver.py                # Сохранение JSON
│       └── core/
│           ├── __init__.py
│           ├── pipeline.py                  # Оркестратор пайплайна
│           └── factory.py                   # Фабрика клиентов LLM
├── data/
│   ├── input/
│   │   └── reviews.csv                      # Входные данные (15 отзывов)
│   └── output/
│       └── classification_result.json       # Результаты работы
├── .env                                     # Локальные переменные окружения
├── .env.example                             # Шаблон переменных окружения
├── pyproject.toml                           # Конфигурация проекта (uv)
└── README.md                                # Этот файл
```

---

## Требования

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (рекомендуется) или pip
- API-ключ для LLM-провайдера (OpenAI, Qwen, DeepSeek)

---

## Установка и запуск

### Через uv (рекомендуется)

```bash
cd lab_2_analytics

# Создать виртуальное окружение и установить зависимости
uv sync

# Скопировать конфигурацию окружения
cp .env.example .env
# Отредактировать .env, указав LLM_API_KEY
```

### Через pip

```bash
cd lab_2_analytics
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install httpx
```

### Запуск с реальным API

```bash
# Установить API-ключ через переменную окружения
set LLM_API_KEY=sk-your-api-key-here  # Windows CMD
$env:LLM_API_KEY="sk-your-api-key-here"  # PowerShell
export LLM_API_KEY=sk-your-api-key-here  # Linux/macOS

# Запустить пайплайн
python src/main.py
```

---

## Формат входных данных

`data/input/reviews.csv`:

```csv
id,text
1,Этот телефон просто великолепен! Отличная камера...
2,Ужасное качество сборки. Телефон сломался через неделю...
```

---

## Формат выходных данных

`data/output/classification_result.json`:

```json
{
  "pipeline_info": {
    "description": "Классификация отзывов с помощью LLM",
    "total_reviews": 15,
    "timestamp": "2026-06-15 17:00:00"
  },
  "results": [
    {
      "review_id": 1,
      "sentiment": "positive",
      "topic": "смартфон",
      "confidence": 0.97,
      "explanation": "Явно выраженная положительная тональность..."
    }
  ],
  "summary": {
    "sentiment_distribution": {
      "positive": 6,
      "negative": 5,
      "neutral": 4
    },
    "average_confidence": 0.8753
  }
}
```

---

## Расширение

### Добавить нового LLM-провайдера

1. Создать класс, реализующий протокол `LLMClient` (методы `classify` и `close`).
2. Добавить его в `LLMClientFactory.create_client()`.

### Добавить новый источник данных

1. Создать класс, реализующий протокол `DataReader` (метод `read`).
2. Передать его в конструктор `Pipeline`.

---

## Критерии оценки

- **3 балла:** Пайплайн запускается, JSON парсится корректно, результат сохранён, README понятен.
- **2 балла:** Скрипт есть, частично работает или README неполный.
- **1 балл:** Код есть, но не запускается, или нет выходного файла.
- **0 баллов:** Работа не сдана.

---

## Lab 2: API Pipeline — Data → LLM → Result

**Task:** Review sentiment classification using a Large Language Model (LLM).

### Description

This project implements an ETL-like pipeline that:
1. Reads product reviews from a CSV file.
2. Sends each review to an LLM via API (OpenAI-compatible: OpenAI, Qwen, DeepSeek).
3. Receives a structured JSON response with sentiment, topic, confidence, and explanation.
4. Saves the aggregated results to a JSON file.

### Architecture

The project follows **hexagonal architecture (ports & adapters)** with these design patterns:

| Pattern | Description | Implementation |
|---|---|---|
| **Pipeline** | Sequential processing: Read → Process → Save | `Pipeline` class |
| **Strategy** | Interchangeable components | `DataReader`, `LLMClient`, `ResultSaver` protocols |
| **Factory Method** | LLM client creation | `LLMClientFactory` |
| **DTO** | Typed data structures | `Review`, `ClassificationResult`, `PipelineConfig` |

### Quick Start

```bash
cd lab_2_analytics
uv sync
cp .env.example .env
# Edit .env with your LLM_API_KEY
python src/main.py
```

### Input

`data/input/reviews.csv` with columns `id` and `text`.

### Output

`data/output/classification_result.json` with classification results and summary statistics.
