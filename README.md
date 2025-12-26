# 🔐 ChatBot CyberSecurity - IF571

<div align="center">

![ChatBot Preview](Screenshot/preview.png)

[![Hugging Face Spaces](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-Spaces-blue)](https://huggingface.co/spaces/Gchrd/ChatBot-CyberSecurity-UAS)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Langflow](https://img.shields.io/badge/Langflow-1.0-purple.svg)](https://www.langflow.org/)
[![Gradio](https://img.shields.io/badge/Gradio-5.0-orange.svg)](https://gradio.app/)

**Chatbot berbasis RAG (Retrieval-Augmented Generation) untuk menjawab pertanyaan seputar materi Cybersecurity (IF571)**

[Demo Langsung](https://huggingface.co/spaces/Gchrd/ChatBot-CyberSecurity-UAS) • [Dokumentasi](#dokumentasi) • [Instalasi](#instalasi)

</div>

---

## Deskripsi

ChatBot CyberSecurity adalah asisten pembelajaran berbasis AI yang dirancang untuk membantu mahasiswa memahami materi **Cybersecurity (IF571)**. Chatbot ini menggunakan teknologi **RAG (Retrieval-Augmented Generation)** untuk memberikan jawaban yang akurat berdasarkan materi kuliah.

### Fitur Utama

- **Semantic Search** - Pencarian berbasis vektor untuk menemukan konteks yang relevan
- **RAG Architecture** - Menggabungkan retrieval dan generation untuk jawaban akurat
- **Knowledge Base** - 386 chunk dokumen dari 7 PDF materi kuliah
- **Natural Language** - Jawaban dalam Bahasa Indonesia yang mudah dipahami
- **Markdown Rendering** - Output dengan formatting (bold, italic, list, dll.)

---

## Arsitektur RAG

```mermaid
flowchart TB
    subgraph Indexing["INDEXING PHASE (Offline)"]
        PDF["PDF Documents<br/>(7 files)"]
        Extract["Text Extraction<br/>(PyMuPDF)"]
        Chunk["Text Chunking<br/>(1000 chars, 200 overlap)"]
        Embed["Google Embeddings<br/>(text-embedding-004)"]
        Cache["Vector Cache<br/>(vector_cache.pkl)"]
        
        PDF --> Extract --> Chunk --> Embed --> Cache
    end
    
    subgraph Query["QUERY PHASE (Runtime)"]
        Question["User Question"]
        QueryEmbed["Query Embedding"]
        Search["Cosine Similarity<br/>Search"]
        Context["Top-5 Relevant<br/>Documents"]
        LLM["Groq LLM<br/>(Llama 3.3 70B)"]
        Answer["Generated Answer"]
        
        Question --> QueryEmbed --> Search --> Context --> LLM --> Answer
    end
    
    Cache -.->|"Load embeddings"| Search
    
    style Indexing fill:#e8f4fd,stroke:#1976d2
    style Query fill:#fff3e0,stroke:#f57c00
    style PDF fill:#ffcdd2
    style Answer fill:#c8e6c9
```

### Alur Kerja Detail

| Phase | Step | Description |
|-------|------|-------------|
| **Indexing** | 1. Text Extraction | Ekstraksi teks dari PDF menggunakan PyMuPDF |
| | 2. Chunking | Memecah teks menjadi 386 chunks (1000 karakter, 200 overlap) |
| | 3. Embedding | Konversi chunks ke vektor 768-dimensi menggunakan Google AI |
| | 4. Caching | Menyimpan embeddings ke file untuk deployment |
| **Query** | 1. Query Embedding | Mengubah pertanyaan user menjadi vektor |
| | 2. Similarity Search | Mencari dokumen paling relevan (cosine similarity) |
| | 3. Context Retrieval | Mengambil top-5 dokumen sebagai konteks |
| | 4. Generation | LLM menghasilkan jawaban berdasarkan konteks |

---

## Tech Stack

| Kategori | Teknologi |
|----------|-----------|
| **Prototyping** | Langflow, ChromaDB |
| **Embeddings** | Google Generative AI (text-embedding-004) |
| **LLM** | Groq (Llama 3.3 70B Versatile) |
| **Vector Search** | NumPy (Cosine Similarity) |
| **Frontend** | Gradio 5.x |
| **Deployment** | Hugging Face Spaces |
| **PDF Processing** | PyMuPDF (fitz) |

---

## 📁 Struktur Proyek

```
ChatBot/
├── 📂 pdf_materi/              # PDF materi kuliah (7 files)
│   ├── Pertemuan 1.pdf
│   ├── Pertemuan 2.pdf
│   └── ...
├── 📂 HuggingFaceSpace/        # Deployment files
│   ├── app.py                  # Main Gradio application
│   ├── requirements.txt        # Dependencies
│   ├── README.md               # HF Space metadata
│   └── vector_cache.pkl        # Pre-computed embeddings
├── 📂 Screenshot/              # Images for README
│   └── preview.png
├── 📂 chroma_langflow_db/      # Langflow ChromaDB (local)
├── generate_cache.py           # Script to generate embeddings
├── upload_hf.py                # Script to upload to HF
├── .gitignore
└── README.md                   # This file
```

---

## 🚀 Instalasi

### Prerequisites

- Python 3.10+
- Google API Key (untuk embeddings)
- Groq API Key (untuk LLM)

### Setup Lokal

1. **Clone repository**
   ```bash
   git clone https://github.com/Gchrd/ChatBot-CyberSecurity.git
   cd ChatBot-CyberSecurity
   ```

2. **Buat virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # atau
   source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r HuggingFaceSpace/requirements.txt
   ```

4. **Set environment variables**
   ```bash
   set GOOGLE_API_KEY=your_google_api_key
   set GROQ_API_KEY=your_groq_api_key
   ```

5. **Generate embeddings cache**
   ```bash
   python generate_cache.py
   ```

6. **Jalankan aplikasi**
   ```bash
   cd HuggingFaceSpace
   python app.py
   ```

---

## 📚 Dokumentasi

### Knowledge Base

Chatbot dilatih menggunakan materi dari 7 PDF kuliah Cybersecurity (IF571):

| Pertemuan | Topik |
|-----------|-------|
| 1 | Introduction to Cybersecurity |
| 2 | Network Security Architecture |
| 3 | Secure Network Design |
| 4 | Firewalls & IDS/IPS |
| 5 | Endpoint Protection |
| 6 | Access Control Models (DAC, MAC, RBAC, ABAC) |
| 7 | Incident Response |

### Contoh Pertanyaan

- "Apa itu incident response?"
- "Jelaskan tentang IDS dan IPS"
- "Apa perbedaan DAC, MAC, dan RBAC?"
- "Bagaimana cara kerja firewall?"
- "Apa itu endpoint protection?"

---

## 🌐 Deployment

### Hugging Face Spaces

Aplikasi di-deploy ke [Hugging Face Spaces](https://huggingface.co/spaces/Gchrd/ChatBot-CyberSecurity-UAS) menggunakan Gradio SDK.

**Environment Secrets yang diperlukan:**
- `GOOGLE_API_KEY` - Untuk query embedding
- `GROQ_API_KEY` - Untuk LLM generation

---

## 👨‍💻 Author

**Richard G**  
Universitas Multimedia Nusantara  
Mata Kuliah: Cybersecurity (IF571)  
Semester Gasal 2024/2025

---


## 🙏 Acknowledgements

- [Langflow](https://www.langflow.org/) - Visual framework for RAG prototyping
- [Gradio](https://gradio.app/) - Frontend framework
- [Groq](https://groq.com/) - Fast LLM inference
- [Google AI](https://ai.google.dev/) - Embedding model
- [Hugging Face](https://huggingface.co/) - Deployment platform

---

<div align="center">

**⭐ Star this repo if you find it helpful! ⭐**

</div>
