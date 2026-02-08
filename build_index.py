import os
from rag import build_index_from_pdfs

PDF_DIR = "upload"

if __name__ == "__main__":
    pdf_files = [os.path.join(PDF_DIR, f) for f in os.listdir(PDF_DIR) if f.endswith(".pdf")]
    if pdf_files:
        print(f"Found {len(pdf_files)} PDFs: {pdf_files}")
        try:
            n = build_index_from_pdfs(pdf_files)
            print(f"Successfully built index with {n} chunks.")
        except Exception as e:
            print(f"Error building index: {e}")
    else:
        print(f"No PDFs found in {PDF_DIR}.")
