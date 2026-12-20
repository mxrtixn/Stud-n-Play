# Optional AI models

Double-click `INSTALL_OPTIONAL_AI_WINDOWS.bat` to install optional dependencies and prepare the default Whisper, MiniLM and Kokoro models. If dependencies already exist, run the model preparation directly from the project folder.

```powershell
.\.venv\Scripts\python.exe server\prepare_models.py whisper minilm kokoro
```

You can select a subset by naming only the models you want. The initial downloads require internet and approximately 1 GB for the default model files. Keep the corresponding `HF_WHISPER`, `HF_SEMANTIC` and `HF_KOKORO` settings enabled in your local `.env` and restart. Requests use prepared local files. If voice inference is busy or unavailable, Practice can use supported browser speech recognition, and audio playback can use browser text-to-speech.

For provider order, model roles and links to the official documentation, see [AI architecture](AI_ARCHITECTURE.md).
