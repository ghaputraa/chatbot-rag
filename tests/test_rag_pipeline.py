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
<<<<<<< HEAD
    return [Document(page_content="HIMASISFOR adalah Himpunan Mahasiswa Sistem Informasi ITB Vinus.", metadata={"source": "02_profil_himasisfor.md", "page": 0, "total_pages": 1})]
=======
    return [
        Document(
            page_content=(
                "## 10. Kontak Informasi dan Narahubung Wilayah\n"
                "* **Wilayah Cibinong:** Angga — `083878739522`\n"
                "* **Wilayah Cileungsi:** Qissy — `085810278953`"
            ),
            metadata={"source": "02_profil_himasisfor.md", "page": 0, "total_pages": 1},
        )
    ]

>>>>>>> refs/remotes/origin/main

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

<<<<<<< HEAD
def test_clean_think_tags():
    assert clean_llm_output("<think>Proses...</think>Hasil akhir.") == "Hasil akhir."

def test_health_endpoint(rag_engine):
    with patch("app.main.init_rag_system", return_value=rag_engine):
        with TestClient(app) as client:
            assert client.get("/api/health").status_code == 200
=======
        with patch.object(rag_engine, "_invoke_chain_with_fallback") as mock_llm:
            result = rag_engine.ask("Berapa biaya UKT semester 1 di kampus?")

            assert "Informasi tidak tersedia di dalam dokumen" in result["answer"]
            assert result["citations"] == []
            assert result["relevance_score"] < 0.12
            mock_llm.assert_not_called()

    def test_accept_in_domain_high_similarity(self, rag_engine, mock_vectorstore):
        """Query relevan lolos Gatekeeper dan menghasilkan jawaban beserta sitasi valid."""
        mock_vectorstore.similarity_search_with_score.return_value = [
            (Document(page_content="Wilayah Cibinong: Angga — 083878739522"), 0.20)
        ]

        with patch.object(
            rag_engine,
            "_invoke_chain_with_fallback",
            return_value="Narahubung resmi HIMASISFOR Wilayah Cibinong adalah Angga (083878739522). [Sumber: 02_profil_himasisfor.md, Hal. 1]",
        ):
            result = rag_engine.ask("Siapa narahubung HIMASISFOR wilayah Cibinong?")

            assert "083878739522" in result["answer"]
            assert "\n\n[Sumber:" in result["answer"]
            assert len(result["citations"]) == 1
            assert result["citations"][0]["source"] == "02_profil_himasisfor.md"
            assert result["citations"][0]["page"] == 1


# ==============================================================================
# 2. PENGUJIAN INTEGRITAS SITASI & PEMBERSIHAN OUTPUT LLM
# ==============================================================================
class TestCitationAndOutputFormatting:
    def test_clean_think_tags_from_reasoning_models(self):
        """Blok internal <think>...</think> dari model reasoning wajib dibersihkan."""
        raw_output = "<think>Mencari harga di tabel baris 1...</think>Harga OTR adalah Rp 298.400.000."
        assert clean_llm_output(raw_output) == "Harga OTR adalah Rp 298.400.000."

    def test_citation_deduplication(self, rag_engine):
        """Beberapa chunk dari dokumen & halaman yang sama tidak boleh menghasilkan sitasi duplikat."""
        dup_docs = [
            Document(
                page_content="Bagian 1 tabel harga.",
                metadata={"source": "02_profil_himasisfor.md", "page": 0},
            ),
            Document(
                page_content="Bagian 2 tabel harga di halaman yang sama.",
                metadata={"source": "02_profil_himasisfor.md", "page": 0},
            ),
        ]
        rag_engine.retriever = DummyVectorRetriever(docs=dup_docs)

        with patch.object(
            rag_engine,
            "_invoke_chain_with_fallback",
            return_value="Kontak wilayah tersedia. [Sumber: 02_profil_himasisfor.md, Hal. 1]",
        ):
            result = rag_engine.ask("Tampilkan kontak wilayah HIMASISFOR")
            assert len(result["citations"]) == 1
            assert result["citations"][0]["page"] == 1


# ==============================================================================
# 3. PENGUJIAN MULTI-TURN MEMORY & NORMALISASI TYPO
# ==============================================================================
class TestConversationMemoryAndTypo:
    def test_short_followup_query_merges_previous_question(self, rag_engine):
        """Pertanyaan lanjutan singkat (<= 5 kata) digabungkan dengan konteks pertanyaan sebelumnya."""
        rag_engine.chat_history.append(
            ("Apa saja syarat menjadi pengurus HIMASISFOR?", "Calon pengurus wajib mengikuti Oprec dan LDH.")
        )
        merged = rag_engine._build_search_query("Apakah ada minimal semesternya?")
        assert "pengurus HIMASISFOR" in merged
        assert "semester" in merged

    def test_normalize_query_typos(self):
        """Fungsi normalisasi memperbaiki typo umum pelanggan sebelum masuk ke retriever."""
        assert normalize_query_typos("info oprek himasifor dan ldk") == "info Oprec HIMASISFOR dan LDH"


# ==============================================================================
# 4. PENGUJIAN ENDPOINT REST API FASTAPI (app/main.py)
# ==============================================================================
class TestFastAPIEndpoints:
    @pytest.fixture
    def client(self, rag_engine):
        with patch("app.main.init_rag_system", return_value=rag_engine):
            with TestClient(app) as test_client:
                yield test_client

    def test_health_endpoint(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

    def test_chat_endpoint_rejects_empty_query(self, client):
        response = client.post("/api/chat", json={"query": "   "})
        assert response.status_code == 400

    def test_chat_endpoint_hides_citations_when_out_of_domain(self, client, rag_engine):
        """Endpoint /api/chat wajib mengosongkan list citations saat jawaban berupa penolakan."""
        with patch.object(
            rag_engine,
            "ask",
            return_value={
                "answer": "Informasi tidak tersedia di dalam dokumen. (Skor relevansi terlalu rendah: 0.04)",
                "citations": [{"source": "02_profil_himasisfor.md", "page": 1, "snippet": "teks sisa"}],
            },
        ):
            response = client.post("/api/chat", json={"query": "Siapa presiden pertama Indonesia?"})
            assert response.status_code == 200
            data = response.json()
            assert "Informasi tidak tersedia" in data["answer"]
            assert data["citations"] == []
            assert "latency_sec" in data

    def test_reset_memory_endpoint(self, client, rag_engine):
        rag_engine.chat_history = [("Q1", "A1")]
        response = client.post("/api/reset")
        assert response.status_code == 200
        assert rag_engine.chat_history == []
>>>>>>> refs/remotes/origin/main
