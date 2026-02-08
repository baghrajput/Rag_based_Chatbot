# app.py
import os
import requests
import streamlit as st
from dotenv import load_dotenv
from rag import build_index_from_pdfs, query_index

# ---------------- LOAD ENV ----------------
load_dotenv()  # load variables from .env
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_BASE = "https://api.groq.com/openai"

# ---------------- CONFIG ----------------
PDF_DIR = "upload"
INDEX_DIR = "faiss_index"
INDEX_FILE = os.path.join(INDEX_DIR, "index.faiss")
DOCS_FILE = os.path.join(INDEX_DIR, "docs.pkl")
SIMILARITY_THRESHOLD = 0.60
TOP_K = 3

# ---------------- MAROON & CREAM UI ----------------
def inject_modern_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
        .stApp {background: linear-gradient(135deg, #FFF8E7 0%, #FFE4B5 100%); font-family: 'Poppins', sans-serif;}
        #MainMenu, footer, header {visibility: hidden;}
        .block-container {padding: 2rem 1rem 1rem 1rem; max-width: 1100px;}
        .main-title {text-align:center;color:#8B0000;font-size:42px;font-weight:700;margin-bottom:10px;text-shadow:2px 2px 4px rgba(139,0,0,0.1);}
        .subtitle {text-align:center;color:#A0522D;font-size:17px;margin-bottom:25px;font-weight:500;}
        .chat-history {background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(255,250,240,0.95) 100%);
                        border-radius:25px; padding:30px; margin:20px 0 25px 0; box-shadow:0 10px 30px rgba(139,0,0,0.2);
                        border:3px solid #DC143C; max-height:450px; overflow-y:auto; position:relative;}
        .chat-history::before {content:"💬 Conversation History"; display:block; font-size:18px; font-weight:700; color:#8B0000; margin-bottom:20px; padding-bottom:15px; border-bottom:2px solid #DC143C;}
        .user-message {background: linear-gradient(135deg, #8B0000 0%, #DC143C 100%); color:white; padding:16px 22px; border-radius:22px 22px 5px 22px; margin:15px 0 15px auto; max-width:70%; font-size:16px; line-height:1.6; font-weight:500; box-shadow:0 5px 15px rgba(139,0,0,0.35);}
        .bot-message {background: linear-gradient(135deg, #FFEFD5 0%, #FFE4B5 100%); color:#2C1810; padding:16px 22px; border-radius:22px 22px 22px 5px; margin:15px auto 15px 0; max-width:70%; font-size:16px; line-height:1.6; font-weight:500; border:2px solid #DEB887; box-shadow:0 5px 15px rgba(139,69,19,0.25);}
        .stTextInput > div > div > input {border-radius:15px; border:3px solid #8B0000; padding:16px 20px; font-size:16px; background:white; color:#2C1810; font-weight:500; min-height:50px;}
        </style>
    """, unsafe_allow_html=True)

# ---------------- UI ----------------
st.set_page_config(page_title="📄 Smart Chatbot Using Mental Health PDFs", layout="wide")
inject_modern_css()

# Session state for chat
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'input_counter' not in st.session_state:
    st.session_state.input_counter = 0

# Title
st.markdown('<h1 class="main-title">📄 Smart Chatbot Using Mental Health PDFs</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">🤖 Powered by AI • Ask questions from your documents</p>', unsafe_allow_html=True)

# Build index if missing
pdf_files = [os.path.join(PDF_DIR, f) for f in os.listdir(PDF_DIR) if f.endswith(".pdf")]
if not (os.path.exists(INDEX_FILE) and os.path.exists(DOCS_FILE)):
    if pdf_files:
        with st.spinner("⚙️ Building FAISS index from PDFs..."):
            n = build_index_from_pdfs(pdf_files)
            st.success(f"✅ Built index with {n} chunks from {len(pdf_files)} PDFs.")
    else:
        st.error(f"❌ No PDFs found in {PDF_DIR}. Please upload them.")
        st.stop()

# Sidebar settings
st.sidebar.header("⚙️ Settings")
th = st.sidebar.slider("Similarity threshold", 0.0, 0.95, SIMILARITY_THRESHOLD, 0.05)
topk = st.sidebar.slider("Top-k results", 1, 6, TOP_K)

if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.chat_history = []
    st.rerun()

if st.sidebar.button("♻️ Rebuild Index"):
    pdf_files = [os.path.join(PDF_DIR, f) for f in os.listdir(PDF_DIR) if f.endswith(".pdf")]
    if pdf_files:
        with st.spinner("Rebuilding index..."):
            n = build_index_from_pdfs(pdf_files)
            st.success(f"Index rebuilt with {n} chunks from {len(pdf_files)} PDFs.")
            st.rerun()
    else:
        st.sidebar.error(f"No PDFs found in {PDF_DIR} to rebuild.")

# Show chat history
if len(st.session_state.chat_history) > 0:
    st.markdown('<div class="chat-history">', unsafe_allow_html=True)
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(f'<div class="user-message">🧑 <strong>You:</strong> {message["content"]}</div>', unsafe_allow_html=True)
        elif message["role"] == "assistant":
            st.markdown(f'<div class="bot-message">🤖 <strong>Assistant:</strong> {message["content"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Input
st.markdown("### 💬 Ask Your Question")
query = st.text_input("", placeholder="Hey, ask me a question! 💬", label_visibility="collapsed", key=f"query_input_{st.session_state.input_counter}", value="")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    ask_button = st.button("🚀 Ask Question")

# ---------------- Helpers ----------------
def call_groq(system_prompt: str, user_prompt: str, max_tokens: int = 200):
    url = f"{GROQ_BASE}/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.2
    }
    r = requests.post(url, json=payload, headers=headers, timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()

# ---------------- Main Logic ----------------
if ask_button and query.strip():
    st.session_state.chat_history.append({"role": "user", "content": query})
    with st.spinner("🔍 Searching through documents..."):
        chunks, sims = query_index(query, k=topk)
    filtered_chunks = [c for c, s in zip(chunks, sims) if s >= th]
    context = "\n\n".join(filtered_chunks)
    
    system_prompt = (
        "You are an expert assistant. Your task is to extract the specific answer to the user's question from the provided context. "
        "Your response must be a single, direct sentence containing only the answer. Do not include the question, the question number, "
        "or any other surrounding text from the context. Crucially, you must NOT use any external or general knowledge. "
        "If the answer is not present in the context, you MUST reply with: 'Sorry, this information is not available in the provided documents.'"
    )
    user_prompt = f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"
    
    try:
        answer = call_groq(system_prompt, user_prompt)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.session_state.input_counter += 1
        st.rerun()
    except Exception as e:
        st.error(f"❌ API Error: {e}")
