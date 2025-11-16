# Multi-Modal RAG Chatbot - Web Interface Guide

## 🎯 Overview

This is a modern web-based interface for the Multi-Modal RAG (Retrieval-Augmented Generation) chatbot. It features:

- **💬 Interactive Chat**: Ask questions about your documents with AI-powered responses
- **🎤 Speech-to-Text**: Click the mic button to speak your questions (Web Speech API)
- **🔊 Text-to-Speech**: AI responses read aloud automatically (pyttsx3)
- **📄 Document Management**: Upload and index multiple document types (PDF, DOCX, XLSX, TXT)
- **📚 Context Transparency**: See which documents were used to generate each answer
- **💾 Chat History**: View and revisit previous questions and answers
- **🎨 Modern UI**: Beautiful, responsive interface that works on desktop and mobile

## 📦 Installation

### 1. Install Required Packages

```bash
# From the project root directory, install Flask and TTS packages
pip install flask flask-cors pyttsx3
```

Or update requirements.txt:

```bash
pip install -r requirements.txt
```

### 2. Ensure .env Configuration

Make sure your `.env` file is set up with:

```env
GEMINI_API_KEY="your-api-key-here"
TESSERACT_PATH="C:\\Program Files\\Tesseract-OCR\\tesseract.exe"  # Windows
POPPLER_PATH="C:\\path\\to\\poppler\\bin"  # Windows
```

### 3. Prepare Documents

Place your source documents in the `docs/` folder:

```
multi-modal-rag/
├── docs/
│   ├── document1.pdf
│   ├── document2.docx
│   └── document3.txt
├── ...
```

## 🚀 Running the Web App

### Option 1: Direct Python Execution

```bash
# From project root
python run_chatbot.py
```

### Option 2: Direct Flask Execution

```bash
# First-time setup: create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell
source venv/bin/activate     # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Run the app
python web_app.py
```

The server will start at: **http://localhost:5000**

## 🎯 Usage Guide

### Chat Interface

1. **Type a Question**: Enter your question in the text input box
   - Example: "What are the main inspection points in this document?"

2. **Or Use Mic**: Click the **🎤 Mic** button to speak your question
   - Your speech will be transcribed in real-time
   - Requires a microphone and modern browser (Chrome, Edge, Safari)

3. **View Response**: The AI will retrieve relevant context and provide an answer
   - **Sources** listed below each answer show which documents were used
   - Click **📑 Retrieve** to see all available context for a query

4. **Hear the Response**: If **Text-to-Speech** is enabled, the response will be read aloud
   - Click **🔊 Play Audio** to manually replay the response
   - Check **Auto-play Audio** to automatically play responses

### Document Management

1. **Upload Documents**: Click **📤 Upload Document** and select a file
   - Supported formats: PDF, DOCX, XLSX, TXT
   - Large files may take time to process and index
   - The system will automatically re-index when new documents are added

2. **View Document Count**: The header shows how many documents have been uploaded

### Settings

- **Enable Text-to-Speech**: Toggle whether AI responses are read aloud
- **Auto-play Audio**: When enabled, audio plays automatically without clicking

### Chat History

- **View History**: The sidebar shows recent questions you've asked
- **Reuse Query**: Click any history item to reload that question into the input box
- **Clear History**: Click **Clear History** to remove all previous messages

## 🔊 Text-to-Speech Details

### How It Works

1. When you send a message with TTS enabled, the backend uses **pyttsx3** to generate audio
2. Audio is encoded as Base64 and sent back to the browser
3. The browser plays the audio using the HTML5 Audio API
4. Or you can click **🔊 Play Audio** to manually replay

### Supported Voices

The TTS engine uses your system's default voice. On Windows, this is typically:
- **Windows TTS voices** (installed with Windows)
- You can change the voice via Windows Settings > Speech

### Audio Quality & Speed

You can modify TTS settings in `web_app.py`:

```python
tts_engine.setProperty('rate', 150)      # Speed (75-200 typical)
tts_engine.setProperty('volume', 0.9)    # Volume (0.0-1.0)
```

## 🎤 Speech-to-Text Details

### How It Works

1. Click the **🎤 Mic** button or press the mic icon
2. Your browser's Web Speech API (built-in) captures audio from your microphone
3. Speech is transcribed in real-time and appears in the input box
4. Click **Send** or press Enter to ask the question

### Browser Support

| Browser | Support | Notes |
|---------|---------|-------|
| Chrome  | ✅ Yes | Best support, most reliable |
| Edge    | ✅ Yes | Chromium-based, good support |
| Safari  | ✅ Yes | iOS 14.5+ required |
| Firefox | ⚠️ Limited | Experimental support |

### Requirements

1. **HTTPS or localhost**: Web Speech API requires secure context
   - Works on `http://localhost` for local testing
   - Requires HTTPS in production
2. **Microphone Permission**: Browser will ask for permission on first use
3. **Internet Connection**: For best results (fallback to device processing on Chrome)

## 📱 API Endpoints

If you want to integrate with other apps, the chatbot exposes these API endpoints:

### POST `/api/chat`
Send a message and get a response with optional audio.

**Request:**
```json
{
    "message": "What is this document about?",
    "session_id": "session_123",
    "include_tts": true
}
```

**Response:**
```json
{
    "response": "This document is about...",
    "sources": [
        {"source": "document.pdf", "text": "..."}
    ],
    "audio": "base64-encoded-mp3",
    "timestamp": "2025-11-15T10:30:00"
}
```

### POST `/api/retrieve`
Get context documents for a query without generating a response.

**Request:**
```json
{
    "query": "Main topics",
    "top_k": 5
}
```

**Response:**
```json
{
    "results": [
        {
            "source": "document.pdf",
            "kind": "text",
            "text": "...",
            "score": 0.95
        }
    ]
}
```

### POST `/api/upload-doc`
Upload a new document to the system.

**Request:** (multipart/form-data)
```
file: <binary file data>
```

**Response:**
```json
{
    "success": true,
    "message": "Document uploaded and indexed",
    "filename": "newdoc.pdf"
}
```

### GET `/api/history`
Get chat history for the current session.

**Response:**
```json
{
    "history": [
        {
            "user": "Question here?",
            "assistant": "Answer here...",
            "timestamp": "2025-11-15T10:30:00",
            "sources": [...]
        }
    ]
}
```

### POST `/api/clear-history`
Clear all chat history.

**Response:**
```json
{
    "success": true,
    "message": "History cleared"
}
```

### GET `/api/status`
Get application status.

**Response:**
```json
{
    "status": "ready",
    "documents_uploaded": 5,
    "index_exists": true,
    "api_key_set": true,
    "project_root": "/path/to/project"
}
```

## 🐛 Troubleshooting

### Issue: "Flask not found" error
**Solution:**
```bash
pip install flask flask-cors
```

### Issue: Speech-to-text not working
**Solution:**
1. Check browser support (Chrome/Edge best)
2. Ensure you allowed microphone permission
3. Try localhost:5000 (not an IP address)
4. Check browser console for errors (F12 → Console tab)

### Issue: Text-to-speech not working
**Solution:**
1. Check if TTS is enabled in settings
2. Verify pyttsx3 is installed: `pip install pyttsx3`
3. Check browser volume settings
4. Try clicking "Play Audio" manually

### Issue: No documents showing up
**Solution:**
1. Place documents in `docs/` folder
2. Restart the web server
3. Click the upload button to add new documents
4. Check `db/` folder - if empty, index needs to be rebuilt

### Issue: Index build taking too long
**Solution:**
- Large PDFs with many images take longer to process
- OCR on scanned PDFs is slow (can be 5-10 minutes per document)
- Processing happens in background; you can continue using the app
- Check terminal output for progress

### Issue: CORS errors in browser console
**Solution:**
- This is already handled by flask-cors
- Make sure you're accessing `http://localhost:5000`, not an IP

## 📊 Performance Tips

1. **Batch Upload**: Upload all documents at once for faster indexing
2. **Document Size**: Smaller documents (< 50 pages) index faster
3. **Scanned PDFs**: Digital PDFs (with text) are much faster than scanned PDFs with OCR
4. **Query Specificity**: More specific questions return faster, more relevant results
5. **Browser Cache**: Results are cached; subsequent similar queries are faster

## 🔐 Security Notes

- **API Key**: Keep your GEMINI_API_KEY private; never commit `.env` to git
- **Local Deployment**: Default setup is for localhost only
- **Production**: For production use:
  - Enable HTTPS/SSL
  - Implement authentication
  - Use environment variables, not hardcoded keys
  - Restrict API endpoints
  - Add rate limiting

## 📝 File Structure

```
multi-modal-rag-gemini/
├── web_app.py              # Flask application
├── run_chatbot.py          # Startup script
├── static/
│   ├── app.js              # Frontend JavaScript (speech-to-text, TTS)
│   └── style.css           # Modern UI styling
├── templates/
│   └── index.html          # Main chat interface
├── docs/                   # Your documents (to upload)
├── db/                     # Chroma and BM25 indexes
├── images/                 # Extracted images from PDFs
├── config.py               # Configuration
├── rag_chain.py            # RAG chain logic
├── indexing_retrieval.py   # Retrieval functions
└── .env                    # Environment variables
```

## 🚀 Advanced Usage

### Custom TTS Voices (Windows)

Edit `web_app.py` to select a specific voice:

```python
# List available voices
for voice in tts_engine.getProperty('voices'):
    print(voice.id, voice.name)

# Set a specific voice
tts_engine.setProperty('voice', voices[1].id)  # 0=male, 1=female typically
```

### Modify System Prompt

The RAG system prompt can be customized in `rag_chain.py`:

```python
system_prompt = (
    "You are a maritime inspection assistant... "
    # Add your custom instructions here
)
```

### Deployment

To deploy to a server:

1. Install Python 3.10+ on the server
2. Clone the project and install dependencies
3. Set up `.env` with your API key
4. Use a production WSGI server:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_app:app
```

5. Use a reverse proxy (Nginx) and enable HTTPS

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review browser console for errors (F12)
3. Check terminal output for backend errors
4. Verify all dependencies are installed: `pip list | grep flask`

## 📄 License

Same as the main Multi-Modal RAG project.

---

**Enjoy your AI-powered document analysis chatbot! 🚀**
