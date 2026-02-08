# Mental Health RAG Chatbot

This repository contains a Streamlit-based RAG (Retrieval-Augmented Generation) chatbot that answers questions from uploaded mental health PDF.

## Features

- Build FAISS index from PDFs
- Query documents using a Groq API-backed LLM
- Interactive Streamlit UI with modern styling
- Adjustable similarity threshold and top-k results
- Chat history display and session state management

## Setup Instructions

1. Clone the repo:
 
  git clone https://github.com/baghrajput/Rag_based_Chatbot.git
  cd Rag_based_Chatbot

2. pip install -r requirements.txt

3.Create a .env file (not included in the repo) with your API key:

  GROQ_API_KEY=your_groq_api_key_here

4. Run the app.

streamlit run app1.py
