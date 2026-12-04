"""OpenAI-compatible client used by Fonic.

Groq is used by default because it offers a free tier and an API that is
compatible with the official OpenAI Python SDK. Any other compatible endpoint
can be selected with --base-url or FONIC_BASE_URL.
"""

from __future__ import annotations

from openai import OpenAI

DEFAULT_BASE_URL = "https://api.groq.com/openai/v1"
DEFAULT_MODEL = "llama-3.3-70b-versatile"


class Namer:
    """Ask an OpenAI-compatible chat model for a function name."""

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
    ) -> None:
        self.model = model
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=30.0,
            max_retries=2,
        )

    def name(self, prompt: str, code: str) -> str:
        """Return the model's raw answer for *code*."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": code},
            ],
            temperature=0.2,
            max_tokens=64,
        )
        return response.choices[0].message.content or ""


__all__ = ["DEFAULT_BASE_URL", "DEFAULT_MODEL", "Namer"]
