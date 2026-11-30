"""Gemini-only LLM integration for Aurevia AI."""

import os

import requests

from services.market_data import market_context

GEMINI_FREE_MODEL = "gemini-3.5-flash-lite"
GEMINI_INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
GEMINI_API_REVISION = "2026-05-20"
GEMINI_FREE_MODELS = frozenset({GEMINI_FREE_MODEL})


class LLMServiceError(RuntimeError):
    """Safe, user-facing provider error without credentials or raw responses."""


def provider_name() -> str:
    return os.getenv("LLM_PROVIDER", "gemini").strip().lower()


def configured() -> bool:
    provider = provider_name()
    model = os.getenv("LLM_MODEL", "").strip()
    if provider == "gemini":
        return bool(os.getenv("GEMINI_API_KEY", "").strip()) and model in GEMINI_FREE_MODELS
    return False


def configuration_message() -> str:
    provider = provider_name()
    model = os.getenv("LLM_MODEL", "").strip()
    if provider == "gemini":
        if not os.getenv("GEMINI_API_KEY", "").strip():
            return "Add GEMINI_API_KEY to the local .env file. Get a Gemini API key in Google AI Studio; other pages remain usable without it."
        if model not in GEMINI_FREE_MODELS:
            return f"Gemini is locked to the free-tier model {GEMINI_FREE_MODEL}. Set LLM_MODEL={GEMINI_FREE_MODEL}; no paid model fallback is used."
        return "Gemini configuration is incomplete. Check GEMINI_API_KEY and LLM_MODEL in .env."
    return "Aurevia AI uses Gemini only. Set LLM_PROVIDER=gemini in .env."


def _contextual_input(question: str, context: str, conversation_history=None) -> str:
    history = []
    for message in (conversation_history or [])[-8:]:
        role = "Assistant" if message.get("role") == "assistant" else "User"
        content = str(message.get("content", "")).strip()
        if content:
            history.append(f"{role}: {content[:1200]}")
    history_text = "\n".join(history) if history else "(No earlier turns.)"
    return (
        "Verified application market context:\n"
        f"{context}\n\n"
        "Conversation so far (for conversational continuity only; not an independent source of market facts):\n"
        f"{history_text}\n\n"
        f"Current user question: {question.strip()}"
    )


def _raise_provider_error(response: requests.Response, provider: str) -> None:
    status = response.status_code
    if status < 400:
        return
    if status == 429:
        raise LLMServiceError(
            "Gemini free-tier rate or quota limit was reached. Wait before retrying and check the active project limits in Google AI Studio. No paid model fallback was attempted."
        )
    if status in (401, 403):
        raise LLMServiceError(f"{provider} rejected the API credentials or project access. Check the key and project configuration.")
    if status == 404:
        raise LLMServiceError(f"{provider} could not find the configured API model or endpoint. Check the provider configuration.")
    if status == 400:
        raise LLMServiceError(f"{provider} rejected the request. Check the model and request configuration.")
    if status >= 500:
        raise LLMServiceError(f"{provider} is temporarily unavailable. Try again later.")
    raise LLMServiceError(f"{provider} request failed with HTTP {status}.")


def _post(url: str, *, provider: str, **kwargs) -> requests.Response:
    try:
        response = requests.post(url, timeout=45, **kwargs)
    except requests.Timeout as exc:
        raise LLMServiceError(f"{provider} did not respond in time. Try again later.") from exc
    except requests.ConnectionError as exc:
        raise LLMServiceError(f"Could not connect to {provider}. Check your connection and try again.") from exc
    except requests.RequestException as exc:
        raise LLMServiceError(f"The {provider} request could not be completed.") from exc
    _raise_provider_error(response, provider)
    return response


def _gemini_text(payload: dict) -> str:
    if payload.get("status") in {"failed", "cancelled", "incomplete"}:
        raise LLMServiceError("Gemini did not complete this response. Please shorten the question or try again.")
    text_blocks = []
    for step in payload.get("steps", []):
        if step.get("type") == "model_output":
            text_blocks.extend(
                item.get("text", "")
                for item in step.get("content", [])
                if item.get("type") == "text" and item.get("text")
            )
    answer_text = "\n".join(text_blocks).strip()
    if not answer_text:
        raise LLMServiceError("Gemini returned no text answer. Please try a different question.")
    return answer_text


def answer(question: str, language: str, conversation_history=None) -> str:
    if not configured():
        raise LLMServiceError(configuration_message())
    context = market_context()
    system = (
        "You are Aurevia AI, a careful gold-market explainer. Reply in " + language + ". "
        "Use only the verified application market context supplied with this request for numerical market claims. "
        "Never invent current prices, historical values, future prices, or model accuracy. Conversation history is "
        "for continuity only and is not an independent source of market facts. Distinguish historical observations, "
        "latest available observations, persistence reference forecasts, international-parity INR estimates, and "
        "Indian retail prices. If the supplied context does not contain a requested value, say it is unavailable. "
        "Persistence forecasts hold the latest observed close constant; they are not learned ML predictions or guarantees. "
        "Do not provide guaranteed investment or purchase recommendations."
    )
    prompt = _contextual_input(question, context, conversation_history)

    if provider_name() == "gemini":
        model = os.getenv("LLM_MODEL", "").strip()
        # This is a hard allowlist, not a default/fallback. It prevents a paid
        # model name in .env from ever being sent while Gemini is selected.
        if model not in GEMINI_FREE_MODELS:
            raise LLMServiceError(configuration_message())
        response = _post(
            GEMINI_INTERACTIONS_URL,
            provider="Gemini",
            headers={
                "x-goog-api-key": os.environ["GEMINI_API_KEY"].strip(),
                "Content-Type": "application/json",
                "Api-Revision": GEMINI_API_REVISION,
            },
            json={
                "model": model,
                "system_instruction": system,
                "input": prompt,
                "store": False,
                "generation_config": {"max_output_tokens": 1024},
            },
        )
        try:
            return _gemini_text(response.json())
        except ValueError as exc:
            raise LLMServiceError("Gemini returned an unreadable response. Please try again later.") from exc

    raise LLMServiceError(configuration_message())
