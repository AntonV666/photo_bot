import base64
import json
from typing import Any, Dict

import requests

from .config import Settings
from .prompts import SHADE_ASSISTANT_SYSTEM_PROMPT, USER_INSTRUCTION_PROMPT


class OpenAIClient:
    def __init__(self, settings: Settings):
        self.api_key = settings.openai_api_key
        self.api_base = settings.openai_api_base.rstrip("/")
        self.model = settings.openai_model

    def _image_bytes_to_data_url(self, image_bytes: bytes) -> str:
        """Конвертируем bytes в data:image/jpeg;base64,..."""
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        # Можно считать, что фото JPG, для Telegram это ок
        return f"data:image/jpeg;base64,{b64}"

    def analyze_face_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Отправка фото + промпта в GPT-модель.
        Возвращает распарсенный JSON (dict).
        """
        data_url = self._image_bytes_to_data_url(image_bytes)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        # Используем Chat Completions endpoint с vision
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": SHADE_ASSISTANT_SYSTEM_PROMPT.strip(),
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": USER_INSTRUCTION_PROMPT.strip(),
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": data_url,
                                # Можно добавить detail: "high" при необходимости
                                # "detail": "high"
                            },
                        },
                    ],
                },
            ],
            # Просим модель строго JSON
            "response_format": {"type": "json_object"},
            "max_tokens": 900,
        }

        url = f"{self.api_base}/chat/completions"
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()

        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        # content — строка с JSON
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            # fallback: если модель всё же сболтнула что-то лишнее
            raise ValueError(f"Модель вернула невалидный JSON: {content!r}")

        return parsed
