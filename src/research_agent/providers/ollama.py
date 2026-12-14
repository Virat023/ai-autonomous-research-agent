from collections.abc import Callable
from typing import Any

import ollama

from research_agent.providers.base import LLMProvider, SYSTEM_PROMPT, strip_thinking_tags


DEFAULT_OLLAMA_MODEL = "qwen3:1.7b"


class OllamaProvider(LLMProvider):
    """Local Ollama chat completion provider."""

    def __init__(
        self,
        default_model: str = DEFAULT_OLLAMA_MODEL,
        chat_fn: Callable[..., Any] | None = None,
    ) -> None:
        self.default_model = default_model.strip() or DEFAULT_OLLAMA_MODEL
        self._chat_fn = chat_fn

    def generate(self, prompt: str, model: str | None = None) -> str:
        cleaned_prompt = prompt.strip()
        if not cleaned_prompt:
            raise ValueError("Prompt cannot be blank.")

        selected_model = (model or self.default_model).strip() or DEFAULT_OLLAMA_MODEL
        chat_callable = self._chat_fn or ollama.chat

        response = chat_callable(
            model=selected_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"{cleaned_prompt}\n/no_think"},
            ],
            think=False,
            options={"temperature": 0},
        )

        answer = strip_thinking_tags(response.message.content)
        if not answer:
            raise RuntimeError("The language model returned an empty response.")
        return answer
