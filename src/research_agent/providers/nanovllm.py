import httpx

from research_agent.providers.base import LLMProvider, SYSTEM_PROMPT, strip_thinking_tags


DEFAULT_NANOVLLM_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"


class NanoVLLMProvider(LLMProvider):
    """Remote nano-vLLM OpenAI-compatible HTTP inference provider."""

    def __init__(
        self,
        base_url: str,
        default_model: str = DEFAULT_NANOVLLM_MODEL,
        api_key: str | None = None,
        timeout: float = 60.0,
        max_tokens: int = 512,
        temperature: float = 0.05,
        client: httpx.Client | None = None,
    ) -> None:
        cleaned_url = base_url.strip().rstrip("/")
        if not cleaned_url:
            raise ValueError("NANOVLLM_BASE_URL must be configured when using the nanovllm backend.")
        self.base_url = cleaned_url
        self.default_model = default_model.strip() or DEFAULT_NANOVLLM_MODEL
        self.api_key = (api_key or "").strip() or None
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.temperature = temperature
        self._client = client

    def _build_headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def generate(self, prompt: str, model: str | None = None) -> str:
        cleaned_prompt = prompt.strip()
        if not cleaned_prompt:
            raise ValueError("Prompt cannot be blank.")

        selected_model = (model or self.default_model).strip() or DEFAULT_NANOVLLM_MODEL
        endpoint = f"{self.base_url}/v1/chat/completions"
        payload = {
            "model": selected_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": cleaned_prompt},
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "stream": False,
        }

        try:
            if self._client is not None:
                response = self._client.post(
                    endpoint,
                    json=payload,
                    headers=self._build_headers(),
                    timeout=self.timeout,
                )
            else:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(
                        endpoint,
                        json=payload,
                        headers=self._build_headers(),
                    )
            response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise RuntimeError(
                f"nano-vLLM request timed out after {self.timeout}s ({endpoint})."
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"nano-vLLM server returned HTTP {exc.response.status_code}: {exc.response.text[:200]}"
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError(
                f"Failed to connect to nano-vLLM server at {endpoint}: {exc}"
            ) from exc

        try:
            data = response.json()
            raw_content = data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("nano-vLLM server returned an invalid response payload.") from exc

        if not isinstance(raw_content, str):
            raise RuntimeError("nano-vLLM server returned non-text message content.")

        cleaned_raw = raw_content.replace("<|im_end|>", "").replace("<|endoftext|>", "")
        answer = strip_thinking_tags(cleaned_raw)
        if not answer:
            raise RuntimeError("The language model returned an empty response.")
        return answer

    def fetch_metrics(self) -> dict:
        """Fetch live inference telemetry from the nano-vLLM /metrics endpoint."""
        endpoint = f"{self.base_url}/metrics"
        try:
            if self._client is not None:
                resp = self._client.get(endpoint, headers=self._build_headers(), timeout=self.timeout)
            else:
                with httpx.Client(timeout=self.timeout) as client:
                    resp = client.get(endpoint, headers=self._build_headers())
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            raise RuntimeError(f"Failed to fetch nano-vLLM telemetry from {endpoint}: {exc}") from exc
