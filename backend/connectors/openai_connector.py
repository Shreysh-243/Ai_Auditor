import os
from typing import Generator, List, Dict, Optional
from openai import OpenAI


class OpenAIConnector:
    """
    Handles real OpenAI calls
    - Non-streaming responses
    - Streaming responses
    - Structured prompt handling
    """

    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)

    # -------------------------------------------------
    # 🧠 INTERNAL: Build message structure
    # -------------------------------------------------
    def _build_messages(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        history: Optional[List[Dict[str, str]]] = None
    ) -> List[Dict[str, str]]:
        """
        Builds OpenAI-compatible messages array

        system_prompt → instructions to the model
        history → previous conversation (optional)
        """
        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })

        if history:
            messages.extend(history)

        messages.append({
            "role": "user",
            "content": prompt
        })

        return messages

    # -------------------------------------------------
    # ✅ NORMAL (NON-STREAMING) RESPONSE
    # -------------------------------------------------
    def run_prompt(
        self,
        model: str,
        prompt: str,
        system_prompt: Optional[str] = None,
        history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.7,
        max_tokens: int = 512
    ) -> str:
        """
        Executes a normal (non-streaming) OpenAI request
        """
        messages = self._build_messages(
            prompt=prompt,
            system_prompt=system_prompt,
            history=history
        )

        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    # -------------------------------------------------
    # 🔄 STREAMING RESPONSE
    # -------------------------------------------------
    def stream_prompt(
        self,
        model: str,
        prompt: str,
        system_prompt: Optional[str] = None,
        history: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.7,
        max_tokens: int = 512
    ) -> Generator[str, None, None]:
        """
        Executes a streaming OpenAI request
        Yields tokens as they arrive
        """
        messages = self._build_messages(
            prompt=prompt,
            system_prompt=system_prompt,
            history=history
        )

        stream = self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        )

        for chunk in stream:
            if chunk.choices:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    yield delta.content
