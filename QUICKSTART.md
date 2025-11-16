# 🎯 Quick Start Guide - Performance-Optimized RAG Chatbot

## ✅ What's Installed & Ready

Your Multi-Modal RAG Chatbot is now fully configured with:

- ✅ **Web Interface** (Flask + HTML/CSS/JS) at `http://localhost:5000`
- ✅ **Speech-to-Text** (Web Speech API - speak your questions via 🎤 button)
- ✅ **Text-to-Speech** (pyttsx3 - hear AI responses)
- ✅ **Performance Optimizations** (Speed Mode, reduced latency)
- ✅ **Document Upload** (Now working! Upload PDFs, DOCX, XLSX, TXT)
- ✅ **Gemini 2.0-Flash API** (Fast, multimodal-capable)

## 🚀 Start the Chatbot

### From Project Root (one command):

```powershell
# If virtual environment is active:
python run_chatbot.py

# Or manually:
python web_app.py
```

Then open browser to: **http://localhost:5000**

## 🎯 Key Features You Can Use Now

### 1. **Fast Responses** (Speed Mode ⚡)
- Toggle **Speed Mode** in Settings sidebar
- **Enabled** (default): 1-2s responses (no reranking)
- **Disabled**: 2-4s responses (full quality with reranking)

### 2. **Speak Your Questions** 🎤
- Click the **Mic** button
- Say your question clearly
- Browser will transcribe and send automatically
- ✅ Works on Chrome, Edge, Safari (best in Chrome)

### 3. **Hear Responses** 🔊
- Enable **Text-to-Speech** in Settings
- Enable **Auto-play Audio** to hear responses automatically
- Or click **🔊 Play Audio** to manually replay

### 4. **Upload Documents** 📄
- Click **📤 Upload Document** in sidebar
- Select PDF, DOCX, XLSX, or TXT
- System will automatically index and make searchable
- First upload may take 1-5 minutes (indexing)

### 5. **See Retrieved Sources** 📚
- Click **📑 Retrieve** button to see which documents were used
- Helps verify the AI is using correct sources

## ⚡ Performance Expectations

**With Speed Mode Enabled (Default):**
- Response time: **1-2 seconds** (very fast)
- Best for: Quick queries, testing, development

**With Speed Mode Disabled:**
- Response time: **2-5 seconds** (thorough)
- Best for: Accuracy-critical queries, production

## 🔧 Setup Checklist

- ✅ `.env` file created with API keys
- ✅ Virtual environment (`venv`) created
- ✅ Dependencies installed (Flask, TTS, LangChain, etc.)
- ✅ Tesseract OCR path configured (for scanned PDFs)
- ✅ Poppler path configured (for PDF processing)
- ✅ Documents folder (`docs/`) ready

## 📝 Common Tasks

### Add Test Documents
1. Place PDF/DOCX files in `docs/` folder
2. Restart web server OR
3. Use **Upload Document** button in UI

### Change Response Speed
1. Open Settings (sidebar bottom)
2. Toggle **⚡ Speed Mode**
3. Refresh and test

### Listen to Responses
1. Open Settings (sidebar)
2. Enable **Text-to-Speech**
3. Enable **Auto-play Audio** (optional)
4. Send a message - you'll hear the response

### Debug Issues
- Check **browser console** (F12) for JavaScript errors
- Check **terminal** for Flask/Python errors
- Check **network tab** (F12) to see API call times

## 📚 Documentation

- **`WEB_APP_README.md`** - Detailed web interface guide
- **`PERFORMANCE_IMPROVEMENTS.md`** - Speed optimization details
- **`README.md`** - Main project documentation

## 🎨 Customization Ideas

### Change TTS Voice Speed
Edit `web_app.py`:
```python
tts_engine.setProperty('rate', 150)  # Adjust 75-200
```

### Adjust Retrieval Quality
Edit `rag_chain.py`:
```python
def retriever_lc_wrapper(query: str, k: int = 5):  # Increase to 8 for more context
```

### Customize System Prompt
Edit `rag_chain.py` and find:
```python
system_prompt = (
    "You are a maritime inspection assistant..."
    # Add your custom instructions here
)
```

## 🐛 Troubleshooting

### "Flask not found" error
```powershell
# Install Flask
python -m pip install flask flask-cors
```

### Mic not working
- Use Chrome or Edge browser (Safari supported on iOS 14.5+)
- Allow microphone permission when prompted
- Check browser volume (not on mute)

### Responses too slow still
- Enable Speed Mode (⚡) in Settings
- Check your internet connection to Gemini API
- Try with shorter/simpler queries first

### Documents not uploading
- Check file size (< 50 MB)
- Check file format (PDF, DOCX, XLSX, TXT)
- Check `docs/` folder exists
- Check terminal for errors

### Out of context/confusing responses
- Disable Speed Mode to enable reranking
- Upload more relevant documents
- Ask more specific questions
- Clear chat history and start fresh

## 🚀 Next Steps

1. **Upload some documents** to test indexing
2. **Try a chat query** with Speed Mode enabled
3. **Test the mic button** to speak a question
4. **Toggle Speed Mode** and compare response times
5. **Enable TTS** and listen to responses

## 📞 API Endpoints (For Integration)

```bash
# Chat with optional TTS
POST /api/chat
Body: {
  "message": "What are the key points?",
  "session_id": "session_1",
  "include_tts": true
}

# Retrieve context without response
POST /api/retrieve
Body: {
  "query": "Key points",
  "top_k": 5,
  "use_rerank": false  # For speed
}

# Upload document
POST /api/upload-doc
Body: multipart/form-data with 'file'

# Get chat history
GET /api/history

# Clear history
POST /api/clear-history

# Get status
GET /api/status
```

---

## 🎉 You're All Set!

Start the chatbot and enjoy fast, AI-powered document analysis with speech input/output!

```powershell
python run_chatbot.py
```

 
---

**Questions?** Check the docs folder or the detailed READMEs above.
