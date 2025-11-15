# awpcopilot/adapters/openai.py
import os
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from awpcopilot.adapters.base import AbstractEmbeddings, AbstractLLM
from awpcopilot.config import settings

# adapter wrapping openai embeddings to match abstractembeddings interface
class OpenAIEmbedAdapter(AbstractEmbeddings):
    def __init__(self, model: str = "text-embedding-3-small"):
        self._emb = OpenAIEmbeddings(model=model, api_key=settings.openai_api_key)
        self._model_name = model

    def embed_documents(self, texts):
        return self._emb.embed_documents(texts)

    def embed_query(self, text):
        return self._emb.embed_query(text)

    def embed(self, texts):
        return self.embed_documents(texts)
    
    @property
    def raw(self):
        return self._emb
    
    @property
    def model_name(self):
        return self._model_name

# adapter wrapping openai chat model to match abstractllm interface
class OpenAIChatAdapter(AbstractLLM):
    def __init__(self, model: str = "gpt-4o-mini"):
        self._chat = ChatOpenAI(model_name=model, api_key=settings.openai_api_key)
        self._model_name = model 

    def generate(self, prompt: str) -> str:
        return self._chat.invoke(prompt).content
    
    @property
    def raw(self):
        return self._chat

    @property
    def model_name(self):
        return self._model_name

# specialization of openaichatadapter for the gpt-4o model
class OpenAIChat4oAdapter(OpenAIChatAdapter):
    def __init__(self):
        super().__init__(model="gpt-4o")