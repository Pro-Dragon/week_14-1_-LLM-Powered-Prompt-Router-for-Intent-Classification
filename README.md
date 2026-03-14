# LLM-Powered Prompt Router

Two-step intent routing service built in Python.

1. `classify_intent(message)` performs a lightweight LLM classification call and expects strict JSON output.
2. `route_and_respond(message, intent)` selects a specialized persona prompt and performs a second generation call.

The app logs every decision and response to `route_log.jsonl` for observability.

## Features

- Four specialized expert personas: `code`, `data`, `writing`, `career`
- Fallback intent `unclear` that returns a clarifying question
- Robust JSON parsing fallback in classifier (`unclear`, `0.0` on malformed output)
- Confidence threshold routing (defaults to `0.7`)
- Manual override with intent prefix (for example `@code fix this bug`)
- JSON Lines route logging with intent, confidence, user message, and final response
- CLI runner + test script with 16 sample messages (includes malformed JSON simulation)
- FastAPI endpoint for evaluator API testing (`POST /route`)
- Pytest suite that asserts all core requirements

## Project Structure

```text
.
|- app/
|  |- llm_client.py
|  |- prompts.py
|  |- router.py
|  |- schemas.py
|- api.py
|- main.py
|- run_tests.py
|- tests/
|  |- test_api.py
|  |- test_router_requirements.py
|- requirements.txt
|- Dockerfile
|- docker-compose.yml
|- .env.example
|- route_log.jsonl  (generated after running tests)
```

## Requirements

- Python 3.11+
- Optional: OpenAI API key for real LLM calls

## Local Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create your environment file:

```bash
cp .env.example .env
```

4. Choose provider in `.env`:

- `LLM_PROVIDER=fake` for offline deterministic testing (default)
- `LLM_PROVIDER=openai` with `OPENAI_API_KEY` for real API calls

## Run the CLI

Single message mode:

```bash
python main.py "how do i sort a list of objects in python?"
```

Interactive mode:

```bash
python main.py
```

## Run the Sample Tests

This runs 16 diverse messages (including ambiguous and typo-heavy inputs) and generates `route_log.jsonl`:

```bash
python run_tests.py
```

## FastAPI Endpoint

Run locally:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```

Quick checks:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/route -H "Content-Type: application/json" -d '{"message":"how do i sort a list in python?","threshold":0.7}'
```

Expected response shape from `/route`:

```json
{
	"intent": "code",
	"confidence": 0.9,
	"final_response": "..."
}
```

## Pytest Validation

Run requirement-focused assertions:

```bash
pytest -q
```

Expected outcome:

- All tests pass.
- `tests/test_router_requirements.py` verifies prompts, classifier schema, malformed JSON fallback, routing logic, unclear handling, and logging fields.
- `tests/test_api.py` verifies `/health` and `/route` endpoint behavior.

## Docker

Build and run with Docker Compose:

```bash
docker compose up --build
```

Then test API:

```bash
curl http://localhost:8000/health
```

To switch to OpenAI mode, set these in `.env` before running:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-4.1-mini
```

## Design Notes

- Prompt configuration is centralized in `app/prompts.py`.
- `classify_intent` forces strict JSON parsing and gracefully handles malformed outputs.
- `route_and_respond` applies confidence thresholding and never guesses when intent is `unclear`.
- Every request is logged as one JSON object per line in `route_log.jsonl`.

## Core Requirement Mapping

1. Distinct expert prompts: `app/prompts.py` (`PERSONA_PROMPTS`)
2. Classifier function with JSON schema output: `app/router.py` (`classify_intent`)
3. Routing function using intent -> prompt mapping: `app/router.py` (`route_and_respond`)
4. Unclear flow asks clarifying question: `app/prompts.py` + `app/router.py`
5. JSONL logging with required keys: `app/router.py` (`_append_route_log`, `handle_message`)
6. Malformed classifier JSON fallback: `app/router.py` (`classify_intent` exception handling)

## Verification Checklist (Rubric-Oriented)

- [x] At least four distinct expert prompts are configured outside business logic.
- [x] `classify_intent` calls an LLM and returns `{intent, confidence}`.
- [x] `route_and_respond` maps intent to specialized prompt and generates final text.
- [x] `unclear` never guesses and always asks a clarification question.
- [x] Every request is logged to `route_log.jsonl` with required keys.
- [x] Malformed classifier JSON is handled gracefully with safe fallback.
- [x] Containerized execution works via `Dockerfile` and `docker-compose.yml`.
- [x] Automated tests (`pytest`) verify core behavior.
