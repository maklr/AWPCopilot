# awpcopilot/adapters/local_ollama.py
import json
from urllib.request import urlopen
from urllib.error import URLError
from langchain_ollama import OllamaEmbeddings
from langchain_ollama.llms import OllamaLLM
from awpcopilot.adapters.base import AbstractEmbeddings, AbstractLLM

# query the local ollama server for installed model base names
def installed_ollama_base_names(host: str = "127.0.0.1", port: int = 11434) -> list[str]:
    try:
        with urlopen(f"http://{host}:{port}/api/tags", timeout=0.8) as resp:
            data = json.load(resp)
        names = []
        for m in data.get("models", []):
            name = m.get("name", "")
            if name:
                names.append(name.split(":")[0])
        return names
    except Exception:
        return []

# check if a specific ollama model (by base name) is installed locally
def is_ollama_model_installed(model: str = "llama3", host: str = "127.0.0.1", port: int = 11434) -> bool:
    base = model.split(":")[0]
    return base in set(installed_ollama_base_names(host=host, port=port))

# adapter wrapping ollama embeddings to match abstractembeddings interface
class OllamaEmbedAdapter(AbstractEmbeddings):
    PROVIDER = "ollama"
    def __init__(self, model: str = "mxbai-embed-large"):
        self._emb = OllamaEmbeddings(model=model)
        self._model_name = model
    def embed_documents(self, texts): return self._emb.embed_documents(texts)
    def embed_query(self, text): return self._emb.embed_query(text)
    def embed(self, texts): return self.embed_documents(texts)
    @property
    def raw(self): return self._emb
    @property
    def model_name(self): return self._model_name

# adapter wrapping ollama llm to match abstractllm interface
class OllamaLLMAdapter(AbstractLLM):
    PROVIDER = "ollama"
    def __init__(self, model: str = "llama3"):
        self._llm = OllamaLLM(model=model)
        self._model_name = model
    def generate(self, prompt: str) -> str: return self._llm.invoke(prompt)
    @property
    def raw(self): return self._llm
    @property
    def model_name(self): return self._model_name

# specialization of ollamallmadapter for phi3 model
class OllamaPhiAdapter(OllamaLLMAdapter):
    def __init__(self): super().__init__(model="phi3")