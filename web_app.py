"""
web_app.py - Flask-based web interface for RAG chatbot with speech-to-text and text-to-speech.
"""

import os
import json
import base64
import io
from pathlib import Path
from datetime import datetime
from threading import Thread
from queue import Queue
import time

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

try:
    from flask import Flask, render_template, request, jsonify, session
    from flask_cors import CORS
    from werkzeug.utils import secure_filename
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False

# Import RAG components
from config import CHROMA_DIR, DOCS_DIR, PROJECT_ROOT, GOOGLE_API_KEY
from document_processing import load_all_documents
from indexing_retrieval import (
    prepare_documents_for_indexing, create_indexes, initialize_retriever,
    hybrid_retrieve, corpus_texts, CORPUS_PATH, BM25_PATH
)
from rag_chain import answer_with_chain, get_session_history

if not FLASK_AVAILABLE:
    raise RuntimeError("Flask and flask_cors required. Install: pip install flask flask_cors")

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.urandom(24)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB max file upload
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'xlsx', 'txt'}

# Initialize text-to-speech engine if available
tts_engine = None
if TTS_AVAILABLE:
    try:
        tts_engine = pyttsx3.init()
        tts_engine.setProperty('rate', 150)  # Speed
        tts_engine.setProperty('volume', 0.9)  # Volume
    except Exception as e:
        print(f"[WARNING] TTS engine initialization failed: {e}")
        TTS_AVAILABLE = False

# TTS queue for async synthesis
tts_queue = Queue()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def synthesize_text_to_speech(text, output_path=None):
    """Synthesize text to speech and return audio bytes or save to file."""
    try:
        if output_path is None:
            # Save to bytes buffer
            output_path = io.BytesIO()
        
        tts_engine.save_to_file(text, str(output_path) if isinstance(output_path, Path) else output_path)
        tts_engine.runAndWait()
        
        if isinstance(output_path, io.BytesIO):
            output_path.seek(0)
            return base64.b64encode(output_path.getvalue()).decode('utf-8')
        return None
    except Exception as e:
        print(f"TTS Error: {e}")
        return None


# --- Ingestion helper used by upload endpoint and on-startup ---
def run_rag_ingestion_if_needed(force_reindex: bool = False):
    """Runs the document ingestion & indexing pipeline when needed or forced.

    This function is safe to call from the upload endpoint and will perform a
    reindex when `force_reindex=True`. It performs document loading, splitting,
    optional image captioning, and index creation, then initializes the retriever.
    """
    try:
        print(f"[INFO] run_rag_ingestion_if_needed called (force_reindex={force_reindex})")

        # If not forcing reindex, do a quick existence check
        index_exists = CHROMA_DIR.exists() and (CHROMA_DIR / "chroma.sqlite3").exists() and CORPUS_PATH.exists() and BM25_PATH.exists()
        if index_exists and not force_reindex:
            print("[INFO] Index exists and force_reindex is False — skipping ingestion.")
            # Ensure retriever is initialized
            initialize_retriever(chroma_dir=str(CHROMA_DIR))
            return True

        # Load documents
        raw_docs = load_all_documents(docs_path=DOCS_DIR)
        if not raw_docs:
            print("[WARNING] No documents found to index.")
            return False

        # Prepare index texts/metadatas
        index_texts, index_metadatas = prepare_documents_for_indexing(raw_docs)
        if not index_texts:
            print("[WARNING] No content prepared for indexing.")
            return False

        # Create indexes and persist
        print("[INFO] Creating indexes (this may take a while)...")
        create_indexes(index_texts, index_metadatas, persist_dir=str(CHROMA_DIR))

        # Initialize retriever after creation
        initialize_retriever(chroma_dir=str(CHROMA_DIR))
        print("[INFO] Ingestion and initialization complete.")
        return True

    except Exception as e:
        print(f"[ERROR] Ingestion failed: {e}")
        import traceback
        traceback.print_exc()
        return False


@app.route('/')
def index():
    """Serve the main chatbot interface."""
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages with RAG retrieval and response generation."""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', 'default')
        include_tts = data.get('include_tts', False)
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        # Get or create session
        if 'session_history' not in session:
            session['session_history'] = []
        
        # Call RAG chain directly
        response_text, context_docs = answer_with_chain(user_message, session_id=session_id)
        
        # Get retrieval context for transparency
        sources = []
        if context_docs:
            sources = [
                {
                    'source': doc.metadata.get('source', 'unknown'),
                    'text': doc.page_content[:200] + '...' if len(doc.page_content) > 200 else doc.page_content
                }
                for doc in context_docs[:3]
            ]
        
        # Generate TTS if requested and available
        audio_base64 = None
        if include_tts and TTS_AVAILABLE and tts_engine:
            try:
                # Use a temporary file for pyttsx3
                temp_audio = PROJECT_ROOT / 'temp_audio.mp3'
                tts_engine.save_to_file(response_text, str(temp_audio))
                tts_engine.runAndWait()
                
                if temp_audio.exists():
                    with open(temp_audio, 'rb') as f:
                        audio_base64 = base64.b64encode(f.read()).decode('utf-8')
                    try:
                        temp_audio.unlink()
                    except:
                        pass
            except Exception as e:
                print(f"TTS generation error: {e}")
        
        # Store in session history
        session['session_history'].append({
            'user': user_message,
            'assistant': response_text,
            'timestamp': datetime.now().isoformat(),
            'sources': sources
        })
        session.modified = True
        
        return jsonify({
            'response': response_text,
            'sources': sources,
            'audio': audio_base64,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        print(f"Chat error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/retrieve', methods=['POST'])
def retrieve():
    """Retrieve documents based on query without generating response."""
    try:
        data = request.json
        query = data.get('query', '').strip()
        top_k = int(data.get('top_k', 5))
        # Allow client to disable reranking for much faster responses
        use_rerank = bool(data.get('use_rerank', False))
        
        if not query:
            return jsonify({'error': 'Empty query'}), 400
        
        retrieved_docs = hybrid_retrieve(query, top_k=top_k, use_rerank=use_rerank)
        
        results = [
            {
                'source': doc.get('metadata', {}).get('source', 'unknown'),
                'kind': doc.get('metadata', {}).get('kind', 'text'),
                'text': (doc.get('text', '')[:300] + '...') if len(doc.get('text', '')) > 300 else doc.get('text', ''),
                'score': doc.get('score', 0)
            }
            for doc in retrieved_docs
        ]
        
        return jsonify({'results': results})
    
    except Exception as e:
        print(f"Retrieval error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload-doc', methods=['POST'])
def upload_document():
    """Upload a new document and re-index if needed."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed. Allowed: pdf, docx, xlsx, txt'}), 400
        
        filename = secure_filename(file.filename)
        filepath = DOCS_DIR / filename
        file.save(filepath)
        
        # Re-run ingestion to include new document
        print(f"New document uploaded: {filename}. Re-running ingestion...")
        run_rag_ingestion_if_needed(force_reindex=True)
        
        return jsonify({
            'success': True,
            'message': f'Document "{filename}" uploaded and indexed successfully',
            'filename': filename
        })
    
    except Exception as e:
        print(f"Upload error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get chat history for current session."""
    return jsonify({
        'history': session.get('session_history', [])
    })


@app.route('/api/clear-history', methods=['POST'])
def clear_history():
    """Clear chat history."""
    session.pop('session_history', None)
    session.modified = True
    return jsonify({'success': True, 'message': 'History cleared'})


@app.route('/api/status', methods=['GET'])
def status():
    """Get application status and document info."""
    try:
        docs_count = len(list(DOCS_DIR.glob('*'))) if DOCS_DIR.exists() else 0
        db_exists = CHROMA_DIR.exists() and len(list(CHROMA_DIR.glob('*'))) > 0
        
        return jsonify({
            'status': 'ready',
            'documents_uploaded': docs_count,
            'index_exists': db_exists,
            'api_key_set': bool(GOOGLE_API_KEY),
            'project_root': str(PROJECT_ROOT)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def run_ingestion_on_startup():
    """Run ingestion in background on app startup."""
    try:
        print("\n[INFO] Running RAG ingestion on startup...")
        run_rag_ingestion_if_needed(force_reindex=False)
        print("[INFO] Ingestion complete. App ready for chat.")
    except Exception as e:
        print(f"[WARNING] Ingestion error on startup: {e}")


if __name__ == '__main__':
    # Run ingestion on startup
    run_ingestion_on_startup()
    
    # Start Flask app
    print("\n" + "="*60)
    print("RAG Chatbot Web Interface")
    print("="*60)
    print("Server running at: http://localhost:5000")
    print("Open your browser and navigate to the URL above.")
    print("="*60 + "\n")
    
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
