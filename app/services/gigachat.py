import httpx
import base64
import uuid
from datetime import datetime, timedelta
from typing import Optional
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class GigachatService:
    def __init__(self):
        self.auth_url = settings.GIGACHAT_AUTH_URL
        self.api_url = settings.GIGACHAT_API_URL
        self.credentials = settings.GIGACHAT_CREDENTIALS
        self.rquid = settings.GIGACHAT_RQUID
        self.token: Optional[str] = None
        self.token_expires_at: Optional[datetime] = None

    async def _ensure_token(self):
        if self.token and self.token_expires_at and datetime.utcnow() < self.token_expires_at:
            return
        await self._get_token()

    async def _get_token(self):
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'RqUID': str(uuid.uuid4()),
            'Authorization': f"Basic {self.credentials}"
        }
        data = {'scope': 'GIGACHAT_API_PERS'}
        async with httpx.AsyncClient(verify=False) as client:
            try:
                response = await client.post(self.auth_url, headers=headers, data=data, timeout=30)
                response.raise_for_status()
                token_data = response.json()
                self.token = token_data["access_token"]
                expires_in = token_data.get("expires_in", 1800)
                self.token_expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
            except Exception as e:
                logger.error(f"Failed to get GigaChat token: {e}")
                raise

    async def explain(self, task_text: str, user_answer: str, is_correct: bool) -> str:
        await self._ensure_token()

        prompt = (
            f"Ты — AI-ассистент для подготовки к ЕГЭ. "
            f"Задание: {task_text}\n"
            f"Ответ ученика: {user_answer}\n"
        )
        if is_correct:
            prompt += "Ответ верный. Объясни, почему это правильный ответ, и дай дополнительные рекомендации для закрепления темы. Будь дружелюбным и поддерживающим."
        else:
            prompt += "Ответ неверный. Объясни, в чём ошибка, и подскажи правильное решение. Постарайся объяснить доступно, чтобы ученик понял свою ошибку."

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json"
        }
        payload = {
            "model": "GigaChat",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 500,
            "top_p": 0.9,
            "repetition_penalty": 1.1
        }

        try:
            async with httpx.AsyncClient(verify=False) as client:
                response = await client.post(self.api_url, headers=headers, json=payload, timeout=30)
                response.raise_for_status()
                data = response.json()
                explanation = data["choices"][0]["message"]["content"]
                return explanation
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                # Token expired, clear and retry once
                self.token = None
                return await self.explain(task_text, user_answer, is_correct)
            logger.error(f"GigaChat HTTP error: {e}")
            return "Не удалось получить пояснение от AI. Пожалуйста, попробуйте позже."
        except Exception as e:
            logger.error(f"GigaChat unexpected error: {e}")
            return "Произошла ошибка при обращении к AI-ассистенту."
