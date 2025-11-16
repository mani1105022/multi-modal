"""
run_chatbot.py - Simple script to run the web-based RAG chatbot
"""

import os
import sys
import time
import subprocess
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

print("\n" + "="*70)
print("  Multi-Modal RAG Chatbot - Web Interface")
print("="*70)

# Check for required packages
print("\n[1/3] Checking dependencies...")
required_packages = ['flask', 'flask_cors', 'pyttsx3']
missing_packages = []

for pkg in required_packages:
    try:
        __import__(pkg)
        print(f"  ✓ {pkg}")
    except ImportError:
        print(f"  ✗ {pkg} - MISSING")
        missing_packages.append(pkg)

if missing_packages:
    print(f"\n[INFO] Installing missing packages: {', '.join(missing_packages)}")
    for pkg in missing_packages:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', pkg])

# Run ingestion if needed
print("\n[2/3] Checking document indexing...")
try:
    from config import CHROMA_DIR, DOCS_DIR
    from indexing_retrieval import CORPUS_PATH, BM25_PATH
    
    index_exists = (
        CHROMA_DIR.exists() and len(list(CHROMA_DIR.glob('*'))) > 0 and
        CORPUS_PATH.exists() and
        BM25_PATH.exists()
    )
    
    docs_exist = DOCS_DIR.exists() and len(list(DOCS_DIR.glob('*'))) > 0
    
    if not index_exists and docs_exist:
        print("  [INFO] Running document ingestion...")
        from document_processing import load_all_documents
        from indexing_retrieval import prepare_documents_for_indexing, create_indexes, initialize_retriever
        
        raw_docs = load_all_documents(docs_path=DOCS_DIR)
        if raw_docs:
            index_texts, index_metadatas = prepare_documents_for_indexing(raw_docs)
            if index_texts:
                vector_db, bm25 = create_indexes(index_texts, index_metadatas, persist_dir=str(CHROMA_DIR))
                initialize_retriever(chroma_dir=str(CHROMA_DIR))
                print("  ✓ Ingestion complete")
        else:
            print("  [WARNING] No documents found in docs/ folder")
    elif index_exists:
        print("  ✓ Index exists, initializing retriever...")
        from indexing_retrieval import initialize_retriever
        initialize_retriever(chroma_dir=str(CHROMA_DIR))
    else:
        print("  [INFO] No documents to index yet. Upload documents via the web interface.")
        
except Exception as e:
    print(f"  [WARNING] Ingestion check failed: {e}")

# Start Flask app
print("\n[3/3] Starting Flask web server...")
print("-"*70)
print("\n  🚀 Server is running!")
print("  📱 Open your browser and go to: http://localhost:5000")
print("  🛑 Press Ctrl+C to stop\n")
print("-"*70 + "\n")

try:
    from web_app import app
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
except KeyboardInterrupt:
    print("\n\n[INFO] Server stopped by user")
except Exception as e:
    print(f"\n[ERROR] Failed to start server: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
