import sys
from pathlib import Path
from typing import List
from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.main import app
from app.core.rag_engine import ConversationalHybridRAG, clean_llm_output

class DummyVectorRetriever(BaseRetriever):
    docs: List[Document] = []
    def _get_relevant_documents(self, query: str, *, run_manager: CallbackManagerForRetrieverRun) -> List[Document]:
        return self.docs

@pytest.fixture
def sample_docs():
    return [Document(page_content="HIMASISFOR adalah Himpunan Mahasiswa Sistem Informasi ITB Vinus.", metadata={"source": "02_profil_himasisfor.md", "page": 0, "total_pages": 1})]

@pytest.fixture
def mock_vectorstore(sample_docs):
    vs = MagicMock()
    vs.as_retriever.return_value = DummyVectorRetriever(docs=sample_docs)
    vs.similarity_search_with_score.return_value = [(sample_docs[0], 0.20)]
    return vs

@pytest.fixture
def rag_engine(mock_vectorstore, sample_docs, monkeypatch):
    monkeypatch.setattr("app.core.rag_engine.GROQ_API_KEYS", ["gsk_test_dummy_key_12345"])
    monkeypatch.setattr("app.core.rag_engine.get_all_chunks_as_documents", lambda vs, source_filter=None: sample_docs)
    return ConversationalHybridRAG(mock_vectorstore)

def test_reject_out_of_domain(rag_engine, mock_vectorstore):
    mock_vectorstore.similarity_search_with_score.return_value = [(Document(page_content="Acak"), 0.95)]
    with patch.object(rag_engine, "_invoke_chain_with_fallback") as mock_llm:
        res = rag_engine.ask("Harga tiket ke luar angkasa?")
        assert "Informasi tidak tersedia" in res["answer"]
        mock_llm.assert_not_called()

def test_accept_in_domain(rag_engine):
    with patch.object(rag_engine, "_invoke_chain_with_fallback", return_value="HIMASISFOR adalah Himpunan Mahasiswa Sistem Informasi. [Sumber: 02_profil_himasisfor.md, Hal. 1]"):
        res = rag_engine.ask("Apa itu HIMASISFOR?")
        assert "HIMASISFOR" in res["answer"]
        assert res["citations"][0]["source"] == "02_profil_himasisfor.md"

def test_clean_think_tags():
    assert clean_llm_output("<think>Proses...</think>Hasil akhir.") == "Hasil akhir."

def test_health_endpoint(rag_engine):
    with patch("app.main.init_rag_system", return_value=rag_engine):
        with TestClient(app) as client:
            assert client.get("/api/health").status_code == 200
