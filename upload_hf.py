from huggingface_hub import HfApi
import os

# Token - set via environment variable or HF CLI login
TOKEN = os.environ.get("HF_TOKEN", "")
if not TOKEN:
    print("Note: Using cached HF credentials. If upload fails, set HF_TOKEN environment variable")
    print("  or run: huggingface-cli login")

# Initialize API
api = HfApi(token=TOKEN if TOKEN else None)

# Upload
try:
    print("Uploading to Hugging Face Space...")
    print("This may take a few minutes due to PDF files...")
    
    result = api.upload_folder(
        folder_path="HuggingFaceSpace",
        repo_id="Gchrd/ChatBot-CyberSecurity-UAS",
        repo_type="space",
        ignore_patterns=[".git", ".git/*"]
    )
    print(f"\n✅ Upload successful!")
    print(f"🔗 URL: https://huggingface.co/spaces/Gchrd/ChatBot-CyberSecurity-UAS")
except Exception as e:
    print(f"❌ Upload error: {e}")
