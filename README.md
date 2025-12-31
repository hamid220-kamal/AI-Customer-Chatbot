# AI Customer Service Chatbot 🤖

A sophisticated NLP-based customer service chatbot with a premium glassmorphism UI built with Flask and vanilla JavaScript.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-2.3+-green?logo=flask)
![NLTK](https://img.shields.io/badge/NLTK-NLP-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

### 🧠 NLP Backend
- **Intent Classification** - NLTK-based classifier with word tokenization & lemmatization
- **Entity Extraction** - Regex patterns for order IDs, emails, phone numbers
- **15+ Pre-built Intents** - Greetings, order tracking, returns, shipping, payments, support, and more
- **Session Management** - Multiple conversation sessions with history
- **REST API** - Flask with CORS support

### 💎 Premium UI
- **Glassmorphism Design** - Backdrop blur, translucent backgrounds, glowing effects
- **Animated Background** - Floating gradient orbs with smooth animations
- **Dark/Light Themes** - Toggle with localStorage persistence
- **Real-time Chat** - Smooth message animations, typing indicators
- **Quick Actions** - One-click buttons for common queries
- **Sound Effects** - Optional send/receive sounds
- **Responsive** - Works on desktop and mobile

## 📁 Project Structure

```
AI-Customer-Chatbot/
├── backend/
│   ├── app.py              # Flask REST API server
│   ├── nlp_engine.py       # NLP intent classifier & response generator
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html          # Premium chat interface
│   ├── styles.css          # Glassmorphism CSS with animations
│   └── app.js              # JavaScript chat functionality
├── data/
│   └── intents.json        # Intent patterns & responses
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/hamid220-kamal/AI-Customer-Chatbot.git
   cd AI-Customer-Chatbot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Download NLTK data** (automatically downloads on first run)

### Running the Application

1. **Start the backend server**
   ```bash
   python backend/app.py
   ```
   Server runs on: `http://localhost:5000`

2. **Open the frontend**
   - Open `frontend/index.html` in your browser
   - Or serve it with a local server for best experience

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | Send message, get bot response |
| `/api/history/<session_id>` | GET | Get conversation history |
| `/api/clear/<session_id>` | POST | Clear conversation |
| `/api/health` | GET | Health check |
| `/api/intents` | GET | List available intents |

### Example Request

```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "session_id": "user123"}'
```

### Example Response

```json
{
  "status": "success",
  "response": "Hello! Welcome to our Customer Service. How can I assist you today? 😊",
  "intent": "greeting",
  "confidence": 0.95,
  "entities": {},
  "timestamp": "2026-01-01T01:45:00"
}
```

## 🎯 Supported Intents

| Intent | Example Queries |
|--------|-----------------|
| `greeting` | "Hello", "Hi there", "Good morning" |
| `farewell` | "Bye", "Goodbye", "See you" |
| `order_status` | "Where is my order?", "Track order #12345" |
| `returns` | "I want to return", "Refund policy" |
| `shipping` | "Shipping options", "Delivery time" |
| `pricing` | "How much?", "Discount codes" |
| `payment` | "Payment methods", "Credit card" |
| `support` | "Help me", "Talk to human" |
| `hours` | "Working hours", "When are you open?" |
| `products` | "What do you sell?", "Browse products" |
| `account` | "Login issues", "Reset password" |
| `complaint` | "I want to complain", "Bad experience" |
| `feedback` | "Leave feedback", "Share opinion" |

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Flask-CORS
- **NLP**: NLTK (Natural Language Toolkit)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Design**: Glassmorphism, CSS Animations

## 👨‍💻 Author

**Hamid Kamal**
- GitHub: [@hamid220-kamal](https://github.com/hamid220-kamal)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

⭐ **Star this repo if you found it helpful!**
