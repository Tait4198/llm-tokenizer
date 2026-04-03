# Repository Guidelines

## Project Structure & Module Organization
This repository is a small FastAPI service with a flat layout at the repo root. [`api.py`](/Users/chenyitao/PY/llm-tokenizer/api.py) defines the HTTP API and tokenization logic. [`main.py`](/Users/chenyitao/PY/llm-tokenizer/main.py) starts the development server. [`deepseek_tokenizer.py`](/Users/chenyitao/PY/llm-tokenizer/deepseek_tokenizer.py) is a local script for tokenizer experiments. Model assets live in [`tokenizer.json`](/Users/chenyitao/PY/llm-tokenizer/tokenizer.json) and [`tokenizer_config.json`](/Users/chenyitao/PY/llm-tokenizer/tokenizer_config.json). Dependencies are declared in [`pyproject.toml`](/Users/chenyitao/PY/llm-tokenizer/pyproject.toml) and pinned in [`uv.lock`](/Users/chenyitao/PY/llm-tokenizer/uv.lock).

## Build, Test, and Development Commands
Use `uv` with Python 3.12+.

- `uv sync` installs project dependencies into the local environment.
- `uv run uvicorn api:app --reload --port 8000` starts the API with auto-reload.
- `uv run python main.py` launches the same FastAPI app through the local entrypoint.
- `uv run python deepseek_tokenizer.py` runs the tokenizer smoke script.
- `uv run python -m compileall api.py main.py deepseek_tokenizer.py` performs a quick syntax check.

After starting the server, verify `http://localhost:8000/docs`, `GET /health`, and `GET /tokenizers`.

## Coding Style & Naming Conventions
Follow existing Python style: 4-space indentation, type hints on public functions, and concise docstrings where behavior is not obvious. Use `snake_case` for functions and variables, `PascalCase` for Pydantic models, and keep FastAPI route handlers thin when possible. No formatter or linter is configured in this repo, so keep changes minimal and consistent with the surrounding file style. Avoid editing `.venv` and `__pycache__`.

## Testing Guidelines
There is no committed `tests/` package yet. For new behavior, add `pytest` tests under `tests/` using names like `test_tokenize_deepseek()` and `test_visualize_returns_offsets()`. Until a full suite exists, include manual API checks against `/docs` and representative payloads for `/tokenize`, `/detokenize`, and `/visualize`.

## Commit & Pull Request Guidelines
Git history is not available in this workspace, so commit conventions cannot be inferred from local logs. Use short, imperative commit subjects such as `Add visualize endpoint validation`. Pull requests should describe the API change, list test or manual verification steps, and include example requests/responses when endpoint behavior changes. If tokenizer assets change, note the source and version explicitly.
