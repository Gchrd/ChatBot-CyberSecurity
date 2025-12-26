import pickle
import os
from pathlib import Path
import google.generativeai as genai
import fitz  # PyMuPDF

# API Key - set via environment variable
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
if not GOOGLE_API_KEY:
    print("ERROR: Please set GOOGLE_API_KEY environment variable")
    print("  Windows: set GOOGLE_API_KEY=your_api_key")
    print("  Linux/Mac: export GOOGLE_API_KEY=your_api_key")
    exit(1)
genai.configure(api_key=GOOGLE_API_KEY)

def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from PDF"""
    text = ""
    try:
        doc = fitz.open(pdf_path)
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
    return text

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list:
    """Split text into chunks"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk.strip())
        start = end - overlap
    return chunks

def get_embedding(text: str) -> list:
    """Get embedding using Google Generative AI"""
    try:
        result = genai.embed_content(
            model="models/text-embedding-004",
            content=text
        )
        return result['embedding']
    except Exception as e:
        print(f"Embedding error: {e}")
        return None

# Main
print("=" * 60)
print("Generating embeddings cache...")
print("=" * 60)

pdf_folder = Path("pdf_materi")
pdf_files = list(pdf_folder.glob("*.pdf"))
print(f"Found {len(pdf_files)} PDF files")

all_chunks = []
for pdf_path in pdf_files:
    print(f"  Processing: {pdf_path.name}")
    text = extract_text_from_pdf(str(pdf_path))
    chunks = chunk_text(text)
    all_chunks.extend(chunks)
    print(f"    -> {len(chunks)} chunks extracted")

print(f"\nTotal chunks: {len(all_chunks)}")
print("\nGenerating embeddings (this will take a few minutes)...")

documents = []
embeddings = []

for i, chunk in enumerate(all_chunks):
    if i % 20 == 0:
        print(f"  Progress: {i}/{len(all_chunks)}")
    
    emb = get_embedding(chunk)
    if emb:
        documents.append(chunk)
        embeddings.append(emb)

print(f"\nSuccessfully generated {len(embeddings)} embeddings")

# Save cache
cache_file = "HuggingFaceSpace/vector_cache.pkl"
with open(cache_file, 'wb') as f:
    pickle.dump({'documents': documents, 'embeddings': embeddings}, f)

print(f"Cache saved to: {cache_file}")
print(f"File size: {os.path.getsize(cache_file) / 1024 / 1024:.2f} MB")
print("\nDone!")
