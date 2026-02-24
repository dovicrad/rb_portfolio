import logging
import os
from typing import List, Any, Optional

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

logger = logging.getLogger(__name__)

class OpenAIService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(OpenAIService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            logger.critical("OPENAI_API_KEY missing")
            raise RuntimeError("OPENAI_API_KEY must be set")
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4.1-mini"

    def get_chat_completion(self, messages: List[ChatCompletionMessageParam], model: Optional[str] = None, **kwargs) -> Any:
        try:
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                **kwargs
            )
            return response
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            raise e
