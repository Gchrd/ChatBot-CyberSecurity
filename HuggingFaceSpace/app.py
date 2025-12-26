import gradio as gr
import os
import pickle
import numpy as np
from groq import Groq
import google.generativeai as genai

# ===== CONFIGURATION =====
GROQ_API_KEY = (
    os.environ.get("GROQ_API_KEY") or 
    os.environ.get("Groq_Api_Key") or 
    ""
)
GOOGLE_API_KEY = (
    os.environ.get("GOOGLE_API_KEY") or 
    os.environ.get("Google_Api_Key") or
    ""
)

print(f"GROQ_API_KEY found: {'Yes' if GROQ_API_KEY else 'No'}")
print(f"GOOGLE_API_KEY found: {'Yes' if GOOGLE_API_KEY else 'No'}")

# Initialize APIs
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

# ===== VECTOR DATABASE WITH SEMANTIC SEARCH =====
class VectorDB:
    def __init__(self):
        self.documents = []
        self.embeddings = []
    
    def load_cache(self, cache_file="vector_cache.pkl"):
        if os.path.exists(cache_file):
            with open(cache_file, 'rb') as f:
                data = pickle.load(f)
                self.documents = data['documents']
                self.embeddings = data['embeddings']
                return True
        return False
    
    def get_query_embedding(self, query: str) -> list:
        """Get embedding for query using Google API"""
        try:
            result = genai.embed_content(
                model="models/text-embedding-004",
                content=query
            )
            return result['embedding']
        except Exception as e:
            print(f"Embedding error: {e}")
            return None
    
    def cosine_similarity(self, vec1, vec2):
        """Calculate cosine similarity between two vectors"""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
    
    def search(self, query: str, top_k: int = 5) -> list:
        """Semantic search using vector similarity (RAG)"""
        if not self.documents or not self.embeddings:
            return []
        
        query_embedding = self.get_query_embedding(query)
        
        if query_embedding is None:
            print("Falling back to keyword search")
            return self.keyword_search(query, top_k)
        
        similarities = []
        for i, doc_embedding in enumerate(self.embeddings):
            sim = self.cosine_similarity(query_embedding, doc_embedding)
            similarities.append((sim, i))
        
        similarities.sort(key=lambda x: x[0], reverse=True)
        results = [self.documents[idx] for sim, idx in similarities[:top_k]]
        return results
    
    def keyword_search(self, query: str, top_k: int = 5) -> list:
        """Fallback keyword search"""
        query_lower = query.lower()
        scored_docs = []
        
        for doc in self.documents:
            doc_lower = doc.lower()
            score = 0
            if query_lower in doc_lower:
                score += 100
            keywords = query_lower.split()
            for word in keywords:
                if len(word) > 2 and word in doc_lower:
                    score += 10
            if score > 0:
                scored_docs.append((score, doc))
        
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored_docs[:top_k]]

# Initialize DB
vector_db = VectorDB()

# ===== CHATBOT =====
def get_response(question: str) -> str:
    """Get response using RAG"""
    if not question.strip():
        return "Silakan masukkan pertanyaan Anda."
    
    if not groq_client:
        return "⚠️ **Error:** GROQ_API_KEY belum dikonfigurasi."
    
    if not vector_db.documents:
        return "⚠️ **Error:** Database belum di-load."
    
    relevant_docs = vector_db.search(question, top_k=5)
    context = "\n\n---\n\n".join(relevant_docs)
    
    prompt = f"""Kamu adalah asisten belajar yang membantu menjawab pertanyaan tentang Cybersecurity.

ATURAN:
- Jawab berdasarkan konteks yang diberikan
- Jika informasi tidak ada dalam konteks, katakan "Maaf, informasi tersebut tidak ada dalam materi."
- Jawab dalam Bahasa Indonesia
- Berikan jawaban yang jelas dan terstruktur
- Gunakan format markdown untuk membuat jawaban lebih mudah dibaca:
  - Gunakan **teks tebal** untuk istilah penting
  - Gunakan *teks miring* untuk penekanan
  - Gunakan bullet points atau numbered list untuk daftar
  - Gunakan heading (##, ###) jika perlu untuk struktur

KONTEKS DARI MATERI:
{context}

PERTANYAAN:
{question}

JAWABAN (dalam format markdown):"""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1024
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"⚠️ **Error:** {str(e)}"

# ===== INITIALIZE =====
print("=" * 60)
print("Initializing ChatBot CyberSecurity with RAG...")
print("=" * 60)

if vector_db.load_cache():
    print(f"✓ Loaded {len(vector_db.documents)} documents from cache.")
    print(f"✓ Loaded {len(vector_db.embeddings)} embeddings")
else:
    print("✗ No cache found!")

print("Initialization complete!")
print("=" * 60)

# ===== GRADIO INTERFACE =====
with gr.Blocks(
    title="ChatBot CyberSecurity - IF571",
    theme=gr.themes.Soft()
) as demo:
    gr.Markdown("""
    # 🔐 ChatBot CyberSecurity - IF571 (RAG)
    
    Chatbot berbasis **RAG (Retrieval-Augmented Generation)** dengan **Vector Semantic Search**.
    
    **Teknologi:** Google Embeddings + Cosine Similarity + Groq LLM
    
    **Contoh pertanyaan:** Apa itu incident response? | Jelaskan tentang IDS dan IPS | Apa perbedaan DAC, MAC, dan RBAC?
    """)
    
    with gr.Row():
        with gr.Column(scale=1):
            question_input = gr.Textbox(
                label="Pertanyaan Anda",
                placeholder="Ketik pertanyaan tentang Cybersecurity...",
                lines=3
            )
            with gr.Row():
                clear_btn = gr.Button("Clear", variant="secondary")
                submit_btn = gr.Button("Submit", variant="primary")
        
        with gr.Column(scale=2):
            # Use Markdown component for rendered output
            answer_output = gr.Markdown(
                label="Jawaban",
                value="*Jawaban akan muncul di sini...*"
            )
    
    gr.Markdown("---\n*Dibuat oleh Richard G - Universitas Multimedia Nusantara*")
    
    # Event handlers
    submit_btn.click(fn=get_response, inputs=question_input, outputs=answer_output)
    question_input.submit(fn=get_response, inputs=question_input, outputs=answer_output)
    clear_btn.click(fn=lambda: ("", "*Jawaban akan muncul di sini...*"), outputs=[question_input, answer_output])

if __name__ == "__main__":
    demo.launch()
