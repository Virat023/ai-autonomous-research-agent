import os
from dataclasses import dataclass


DEFAULT_OLLAMA_MODEL = "qwen3:1.7b"
DEFAULT_NANOVLLM_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"


@dataclass(frozen=True)
class Settings:
    search_max_results: int
    page_fetch_timeout_seconds: float
    model: str = DEFAULT_OLLAMA_MODEL
    llm_backend: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    nanovllm_base_url: str = ""
    nanovllm_api_key: str | None = None
    llm_timeout: float = 60.0


def load_settings() -> Settings:
    backend = os.getenv("LLM_BACKEND", "ollama").strip().lower() or "ollama"
    default_model = DEFAULT_NANOVLLM_MODEL if backend == "nanovllm" else DEFAULT_OLLAMA_MODEL
    configured_model = os.getenv("RESEARCH_AGENT_MODEL", "").strip() or default_model
    api_key = os.getenv("NANOVLLM_API_KEY", "").strip() or None

    return Settings(
        search_max_results=int(os.getenv("RESEARCH_AGENT_SEARCH_MAX_RESULTS", "5")),
        page_fetch_timeout_seconds=float(
            os.getenv("RESEARCH_AGENT_PAGE_FETCH_TIMEOUT_SECONDS", "10")
        ),
        model=configured_model,
        llm_backend=backend,
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip()
        or "http://localhost:11434",
        nanovllm_base_url=os.getenv("NANOVLLM_BASE_URL", "").strip(),
        nanovllm_api_key=api_key,
        llm_timeout=float(os.getenv("LLM_TIMEOUT", "60")),
    )
