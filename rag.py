# rag.py
import os
import pickle
from typing import List, Tuple
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss

# Config
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
INDEX_DIR = "faiss_index"
DOCS_PKL = os.path.join(INDEX_DIR, "docs.pkl")
INDEX_FILE = os.path.join(INDEX_DIR, "index.faiss")

# Parameters
CHUNK_SIZE = 500      # characters
CHUNK_OVERLAP = 100
EMBED_BATCH_SIZE = 32

_embedder = None

def _get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(EMBED_MODEL, device="cpu")
    return _embedder

def _chunk_text(text: str, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP) -> List[str]:
    text = text.replace("\n", " ").strip()
    if not text:
        return []
    chunks = []
    i = 0
    L = len(text)
    while i < L:
        end = min(i + chunk_size, L)
        chunk = text[i:end].strip()
        chunks.append(chunk)
        i += chunk_size - overlap
    return [c for c in chunks if c]

def build_index_from_pdfs(pdf_paths: List[str]):
    """Create FAISS index (cosine) from a list of PDFs and save to INDEX_DIR."""
    os.makedirs(INDEX_DIR, exist_ok=True)
    full_text = ""
    for pdf_path in pdf_paths:
        try:
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"
        except Exception as e:
            print(f"Error reading PDF {pdf_path}: {e}")
            continue

    chunks = _chunk_text(full_text)
    if not chunks:
        raise ValueError("No text extracted from PDFs.")
    embedder = _get_embedder()
    # compute embeddings in batches, with normalization (for cosine via inner product)
    embeddings = []
    for i in range(0, len(chunks), EMBED_BATCH_SIZE):
        batch = chunks[i:i+EMBED_BATCH_SIZE]
        embs = embedder.encode(batch, convert_to_numpy=True, show_progress_bar=False, normalize_embeddings=True)
        embeddings.append(embs)
    embeddings = np.vstack(embeddings).astype("float32")
    dim = embeddings.shape[1]
    # FAISS IndexFlatIP for cosine (after normalizing embeddings)
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)
    faiss.write_index(index, INDEX_FILE)
    with open(DOCS_PKL, "wb") as f:
        pickle.dump(chunks, f)
    return len(chunks)

def load_index():
    """Load FAISS index and chunks list."""
    if not os.path.exists(INDEX_FILE) or not os.path.exists(DOCS_PKL):
        raise FileNotFoundError("FAISS index or docs not found. Run build_index_from_pdf first.")
    index = faiss.read_index(INDEX_FILE)
    with open(DOCS_PKL, "rb") as f:
        chunks = pickle.load(f)
    return index, chunks

def query_index(question: str, k: int = 3) -> Tuple[List[str], List[float]]:
    """Return (top_chunks, top_similarities) where similarities are cosine (0..1)."""
    index, chunks = load_index()
    embedder = _get_embedder()
    q_emb = embedder.encode([question], convert_to_numpy=True, normalize_embeddings=True).astype("float32")
    D, I = index.search(q_emb, k)
    sims = D[0].tolist()  # inner product = cosine because vectors normalized
    idxs = I[0].tolist()
    results = []
    for i in idxs:
        if i < 0 or i >= len(chunks):
            results.append("")
        else:
            results.append(chunks[i])
    return results, sims
