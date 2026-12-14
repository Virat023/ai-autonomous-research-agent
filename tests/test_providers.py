import json
import httpx
import pytest

from research_agent import llm
from research_agent.providers import NanoVLLMProvider, OllamaProvider
from research_agent.settings import load_settings


def _mock_client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_nanovllm_provider_sends_openai_chat_request_and_strips_think_tags():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("Authorization")
        captured["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "<think>internal reasoning</think>\nSmall language models improve efficiency [1].",
                        }
                    }
                ]
            },
        )

    provider = NanoVLLMProvider(
        base_url="https://example.trycloudflare.com/",
        default_model="Qwen/Qwen2.5-0.5B-Instruct",
        api_key="secret-token",
        client=_mock_client(handler),
    )

    answer = provider.generate("Compare small language models.")

    assert answer == "Small language models improve efficiency [1]."
    assert captured["url"] == "https://example.trycloudflare.com/v1/chat/completions"
    assert captured["auth"] == "Bearer secret-token"
    assert captured["body"]["model"] == "Qwen/Qwen2.5-0.5B-Instruct"
    assert captured["body"]["stream"] is False
    assert captured["body"]["messages"][1] == {
        "role": "user",
        "content": "Compare small language models.",
    }


def test_nanovllm_provider_handles_timeout_and_connection_errors():
    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    timeout_provider = NanoVLLMProvider(
        base_url="http://localhost:8000",
        timeout=2.5,
        client=_mock_client(timeout_handler),
    )
    with pytest.raises(RuntimeError, match="timed out after 2.5s"):
        timeout_provider.generate("Hello")

    def connect_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    conn_provider = NanoVLLMProvider(
        base_url="http://localhost:8000",
        client=_mock_client(connect_handler),
    )
    with pytest.raises(RuntimeError, match="Failed to connect to nano-vLLM server"):
        conn_provider.generate("Hello")


def test_nanovllm_provider_handles_http_error_and_malformed_response():
    def server_error_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="Engine busy")

    err_provider = NanoVLLMProvider(
        base_url="http://localhost:8000",
        client=_mock_client(server_error_handler),
    )
    with pytest.raises(RuntimeError, match="HTTP 503"):
        err_provider.generate("Hello")

    def bad_json_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"unexpected": []})

    bad_provider = NanoVLLMProvider(
        base_url="http://localhost:8000",
        client=_mock_client(bad_json_handler),
    )
    with pytest.raises(RuntimeError, match="invalid response payload"):
        bad_provider.generate("Hello")


def test_backend_selection_via_environment(monkeypatch):
    monkeypatch.delenv("LLM_BACKEND", raising=False)
    monkeypatch.delenv("RESEARCH_AGENT_MODEL", raising=False)
    default_provider = llm.get_llm_provider(load_settings())
    assert isinstance(default_provider, OllamaProvider)

    monkeypatch.setenv("LLM_BACKEND", "nanovllm")
    monkeypatch.setenv("NANOVLLM_BASE_URL", "https://gpu.example.com")
    nano_provider = llm.get_llm_provider(load_settings())
    assert isinstance(nano_provider, NanoVLLMProvider)
    assert nano_provider.default_model == "Qwen/Qwen2.5-0.5B-Instruct"

    monkeypatch.delenv("NANOVLLM_BASE_URL", raising=False)
    with pytest.raises(ValueError, match="NANOVLLM_BASE_URL must be configured"):
        llm.get_llm_provider(load_settings())

    monkeypatch.setenv("LLM_BACKEND", "invalid_engine")
    with pytest.raises(ValueError, match="Unsupported LLM_BACKEND"):
        llm.get_llm_provider(load_settings())
