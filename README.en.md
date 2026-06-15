# Lab 2: API Pipeline — Data → LLM → Result

**Task:** Review sentiment classification using a Large Language Model (LLM).

---

## Description

This project implements an ETL-like pipeline that:

1. Reads product reviews from a CSV file.
2. Sends each review to an LLM via API (OpenAI-compatible: OpenAI, Qwen, DeepSeek).
3. Receives a structured JSON response with sentiment, topic, confidence, and explanation.
4. Saves the aggregated results to a JSON file.

### Example Task

**Review classification:** read reviews → LLM determines sentiment (positive/negative/neutral) and topic → save structured JSON.

---

## Architecture

The project follows **hexagonal architecture (ports & adapters)** with these design patterns:

| Pattern | Description | Implementation |
|---|---|---|
| **Pipeline** | Sequential processing: Read → Process → Save | `Pipeline` class |
| **Strategy** | Interchangeable components | `DataReader`, `LLMClient`, `ResultSaver` protocols |
| **Factory Method** | LLM client creation | `LLMClientFactory` |
| **DTO** | Typed data structures | `Review`, `ClassificationResult`, `PipelineConfig` |

### Component Diagram

```
data/input/reviews.csv ──► CSVReader ──► Pipeline ──► OpenAILLMClient ──► JSONResultSaver ──► data/output/*.json
                               │                        │                          │
                          (adapter)                (adapter)                  (adapter)
```

---

## Project Structure

```
lab_2_analytics/
├── src/
│   ├── main.py                              # Entry point
│   └── pipeline/
│       ├── __init__.py
│       ├── domain/
│       │   ├── __init__.py
│       │   └── models.py                    # DTO: Review, ClassificationResult, etc.
│       ├── ports/
│       │   ├── __init__.py
│       │   └── interfaces.py                # Protocols: DataReader, LLMClient, ResultSaver
│       ├── adapters/
│       │   ├── __init__.py
│       │   ├── csv_reader.py                # CSV reader
│       │   ├── llm_client.py                # OpenAI-compatible API client
│       │   └── json_saver.py                # JSON saver
│       └── core/
│           ├── __init__.py
│           ├── pipeline.py                  # Pipeline orchestrator
│           └── factory.py                   # LLM client factory
├── data/
│   ├── input/
│   │   └── reviews.csv                      # Input data (15 reviews)
│   └── output/
│       └── classification_result.json       # Pipeline results
├── .env                                     # Local environment variables
├── .env.example                             # Environment template
├── pyproject.toml                           # Project config (uv)
└── README.md                                # Language selection
```

---

## Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- API key for an LLM provider (OpenAI, Qwen, DeepSeek)

---

## Installation & Usage

### Using uv (recommended)

```bash
cd lab_2_analytics

# Create virtual environment and install dependencies
uv sync

# Copy environment configuration
cp .env.example .env
# Edit .env with your LLM_API_KEY
```

### Using pip

```bash
cd lab_2_analytics
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install httpx python-dotenv
```

### Run with a real API

```bash
# Set API key via environment variable
set LLM_API_KEY=sk-your-api-key-here  # Windows CMD
$env:LLM_API_KEY="sk-your-api-key-here"  # PowerShell
export LLM_API_KEY=sk-your-api-key-here  # Linux/macOS

# Run the pipeline
python src/main.py
```

---

## Input Format

`data/input/reviews.csv`:

```csv
id,text
1,Этот телефон просто великолепен! Отличная камера...
2,Ужасное качество сборки. Телефон сломался через неделю...
```

---

## Output Format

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

## Extending

### Add a new LLM provider

1. Create a class implementing the `LLMClient` protocol (methods `classify` and `close`).
2. Add it to `LLMClientFactory.create_client()`.

### Add a new data source

1. Create a class implementing the `DataReader` protocol (method `read`).
2. Pass it to the `Pipeline` constructor.

---

## Grading Criteria

- **3 points:** Pipeline runs, JSON is parsed correctly, result is saved, README is clear.
- **2 points:** Script exists, partially works, or README is incomplete.
- **1 point:** Code exists but doesn't run, or no output file.
- **0 points:** Work not submitted.
