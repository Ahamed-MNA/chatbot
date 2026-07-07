import os
from typing import List, Dict, Any, Type, Optional
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage
from chatbot.app.config.settings import settings

class LLMService:
    def __init__(self):
        # Ensure API key is set
        api_key = settings.GOOGLE_API_KEY
        if not api_key:
            raise ValueError("GOOGLE_API_KEY is not set in the environment variables.")
        
        # We use langchain_google_genai's ChatGoogleGenerativeAI
        self.model = ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL,
            google_api_key=api_key,
            temperature=0.0
        )

    def get_model(self) -> ChatGoogleGenerativeAI:
        return self.model

    def generate(self, messages: List[BaseMessage]) -> BaseMessage:
        """
        Sends standard messages to LLM and returns response message.
        """
        return self.model.invoke(messages)

    def generate_structured(self, messages: List[BaseMessage], response_model: Type[BaseModel]) -> BaseModel:
        """
        Sends messages to LLM and returns structured output using response_model schema.
        """
        structured_llm = self.model.with_structured_output(response_model)
        return structured_llm.invoke(messages)

llm_service = LLMService()
