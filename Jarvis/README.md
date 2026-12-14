# Jarvis - AI Personal Assistant

An intelligent, voice-enabled personal assistant powered by Google's Gemini AI. Jarvis provides a realistic and helpful experience through natural conversations, file management, system automation, and web integration.

## ✨ What's New (Latest Updates)

### Version 2.0 - Enhanced User Experience
- **Upgraded Gemini API Integration**: Now using `gemini-2.0-flash-exp` with conversation history and context awareness
- **User Preferences System**: Personalized experience with configurable settings
- **Enhanced Error Handling**: Robust error recovery with detailed logging
- **Context-Aware Responses**: Maintains conversation history for better responses
- **Improved User Personalization**: Addresses users by name and remembers preferences
- **Updated Dependencies**: All packages upgraded to latest stable versions
- **Better Logging**: Comprehensive logging for debugging and diagnostics

## 🚀 Features

### Core Capabilities
- **Voice Interaction**: Speak commands and receive voice responses
- **AI Conversations**: Ask anything and get intelligent responses from Gemini
- **File Management**: Read, list, and manage files
- **Screenshot Capture**: Take screenshots and camera photos
- **Web Search**: Search Google and open websites
- **Weather Information**: Get weather for any location
- **System Control**: Open applications and run commands
- **File Transfer**: Securely transfer files with SHA-256 verification
- **Memory System**: Jarvis remembers information you teach it

### New Features
- **User Personalization**: Set your name and Jarvis will address you personally
- **Conversation Context**: Jarvis maintains context across messages for better understanding
- **Configurable Settings**: Toggle voice, set preferences, control verbosity
- **Session Logging**: All interactions are logged for review
- **Graceful Error Handling**: Better recovery from errors with helpful messages

## 📋 Requirements

- Python 3.8+
- Google Gemini API Key
- Microphone for voice input
- Speaker for voice output

## 🔧 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Jarvis
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the Jarvis directory:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-2.0-flash-exp
   GEMINI_VISION_MODEL=gemini-2.0-flash-exp
   GEMINI_IMAGE_MODEL=gemini-2.5-flash-image
   ```

   Get your Gemini API key from: https://ai.google.dev/

## 💬 Quick Start

### Running Jarvis
```bash
python main.py
```

### Basic Commands

**Greetings:**
- "Hello" or "Hi" - Greet Jarvis
- "Who are you?" - Learn about Jarvis

**Personalization:**
- "Set my name as [Name]" - Jarvis will call you by your name
- "Toggle voice" - Enable/disable voice output

**Information:**
- "What time is it?" - Get current time
- "What's the date?" - Get current date
- "Weather in [City]" - Get weather information

**Web:**
- "Search [Query]" - Google search
- "Open website [URL]" - Open website in browser

**Files:**
- "Take screenshot" - Capture screen
- "List files" - Show files in current directory
- "Read file [Path]" - Read file contents

**Memory:**
- "Remember [Key] as [Value]" - Store information
- "What do you remember?" - Retrieve stored info

**System:**
- "Open [Application]" - Launch applications
- "Run [Command]" - Execute system commands

**Exit:**
- "Exit" or "Goodbye" - Close Jarvis

## 🎯 Configuration

Jarvis stores settings in `data/jarvis_config.json`:

```json
{
  "user_name": "User",
  "use_voice": true,
  "verbose_mode": false,
  "temperature": 0.7,
  "max_context_messages": 10,
  "language": "en-US",
  "theme": "dark",
  "response_timeout": 30,
  "auto_save_memory": true,
  "enable_logging": true
}
```

## 📁 Project Structure

```
Jarvis/
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── jarvis.log             # Application logs
│
├── ai/
│   └── gemini.py          # Gemini AI integration
│
├── modules/
│   ├── config.py          # Configuration manager (NEW)
│   ├── context.py         # Conversation context (NEW)
│   ├── speech.py          # Speech processing
│   ├── memory.py          # Memory management
│   ├── system_manager.py  # System utilities
│   └── ...                # Other modules
│
├── commands/
│   ├── file_commands.py   # File operations
│   ├── system_commands.py # System commands
│   └── web_commands.py    # Web operations
│
├── voice/
│   ├── speech_to_text.py  # Voice recognition
│   └── text_to_speech.py  # Voice synthesis
│
├── transfer/
│   ├── sender.py          # File sending
│   ├── receiver.py        # File receiving
│   └── ...                # Transfer protocol
│
├── data/
│   ├── jarvis_config.json      # User settings (NEW)
│   ├── conversation_context.json # Conversation history (NEW)
│   ├── process_registry.json
│   └── screenshots/       # Captured screenshots
│
└── web/
    ├── app.js             # Web frontend
    ├── index.html         # Web interface
    └── styles.css         # Styling
```

## 🔑 Key Updates in This Version

### 1. Gemini AI Integration (`ai/gemini.py`)
- Context-aware conversations with history tracking
- Configurable temperature and output tokens
- Better error messages with recovery suggestions
- Support for multiple model types (text, vision, image generation)

### 2. Enhanced Main Application (`main.py`)
- User preference loading from configuration
- Better logging with structured messages
- Improved command parsing and error handling
- Voice fallback to text input if speech fails
- Personalized greetings and responses

### 3. Configuration System (`modules/config.py`)
- JSON-based configuration management
- Type-safe configuration access
- Default settings with customization
- Persistent storage of user preferences

### 4. Conversation Context (`modules/context.py`)
- Multi-turn conversation history
- Topic tracking for complex conversations
- User information storage
- Context-aware prompt building
- Conversation history persistence

## 🔍 Logging

Jarvis logs all activities to `jarvis.log`:

```bash
# View recent logs
tail -f jarvis.log

# Clear old logs
rm jarvis.log
```

Log levels:
- `INFO` - Normal operation
- `WARNING` - Recoverable issues
- `ERROR` - Command-level failures
- `CRITICAL` - System failures

## 🐛 Troubleshooting

### Microphone not detected
```bash
python mic_test.py
```

### Gemini API not responding
- Check your API key in `.env`
- Verify internet connection
- Check `jarvis.log` for error details

### Voice output not working
- Check speaker volume
- Verify text-to-speech library is installed
- Try text-only mode: say "Toggle voice"

### High memory usage
- Clear conversation context: "Remember clear as true"
- Reduce `max_context_messages` in config
- Restart Jarvis

## 📚 Additional Resources

- [Google Generative AI](https://ai.google.dev/)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [Python Speech Recognition](https://github.com/Uberi/speech_recognition)
- [pyttsx3 Documentation](https://pyttsx3.readthedocs.io/)

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Additional command handlers
- Improved NLP for command parsing
- More voice synthesis options
- Mobile client support
- Database backend for memory

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Google for Gemini AI API
- Community for feedback and suggestions
- Open source libraries: SpeechRecognition, pyttsx3, OpenCV

---

**Happy assisting! Enjoy your interaction with Jarvis.** 🤖
