# awpcopilot/adapters/base.py
from abc import ABC, abstractmethod
from typing import List
from langchain_core.documents import Document

# abstract interface for embedding backends
class AbstractEmbeddings(ABC):
    # compute vector embeddings for a list of texts; returns one vector per input
    @abstractmethod
    def embed(self, texts: List[str]) -> List[List[float]]:
        ...
        
    # name or identifier of the underlying embedding model
    @property
    @abstractmethod
    def model_name(self) -> str:
        raise NotImplementedError
    
    # convenience: embed multiple documents using the core embed method
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.embed(texts)

    # convenience: embed a single query string and return its vector
    def embed_query(self, text: str) -> List[float]:
        return self.embed([text])[0]

# abstract interface for llm backends
class AbstractLLM(ABC):
    # run the model on a prompt and return the generated text
    @abstractmethod
    def generate(self, prompt: str) -> str:
        ...
        
    # access to the raw sdk/client object if available
    @property
    def raw(self):
        raise NotImplementedError

    # name of the underlying language model
    @property
    def model_name(self):
        raise NotImplementedError