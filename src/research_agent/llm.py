import ollama

from research_agent.providers import LLMProvider, NanoVLLMProvider, OllamaProvider
from research_agent.settings import Settings, load_settings


DEFAULT_MODEL = "qwen3:1.7b"


def get_llm_provider(settings: Settings | None = None) -> LLMProvider:
    """Instantiate the configured LLM backend provider."""
    cfg = settings or load_settings()
    backend = cfg.llm_backend.strip().lower()

    if backend == "ollama":
        return OllamaProvider(default_model=cfg.model, chat_fn=ollama.chat)
    if backend == "nanovllm":
        return NanoVLLMProvider(
            base_url=cfg.nanovllm_base_url,
            default_model=cfg.model,
            api_key=cfg.nanovllm_api_key,
            timeout=cfg.llm_timeout,
        )

    raise ValueError(
        f"Unsupported LLM_BACKEND '{cfg.llm_backend}'. Supported backends: 'ollama', 'nanovllm'."
    )


def generate_response(prompt: str, model: str | None = None) -> str:
    """Send a prompt to the active LLM backend and return its response."""
    cleaned_prompt = prompt.strip()
    if not cleaned_prompt:
        raise ValueError("Prompt cannot be blank.")

    cfg = load_settings()
    provider = get_llm_provider(cfg)
    return provider.generate(cleaned_prompt, model=model)
