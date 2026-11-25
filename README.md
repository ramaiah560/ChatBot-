# 🤖 Groq & LangChain AI Chatbot

A high-performance, real-time conversational AI web application built with **Streamlit**, **LangChain**, and **Groq's Ultra-Fast LPU Inference Engine**.

[![Streamlit](https://img.shields.io/badge/Streamlit-1.58+-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/LangChain-v0.2+-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Groq](https://img.shields.io/badge/Groq-Ultra--Fast_Inference-F05A28?style=for-the-badge&logo=fastapi&logoColor=white)](https://groq.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

---

## 🌟 Overview

This project provides a clean, responsive, and production-ready chat interface powered by modern open-weight language models via Groq. By utilizing **LangChain** for orchestration and **Groq's LPUs (Language Processing Units)**, the chatbot achieves near-instant token streaming with full multi-turn conversational context, document analysis, and chat export features.

---

## ✨ Features

- ⚡ **Ultra-Fast Token Streaming**: Real-time response streaming with negligible latency powered by Groq.
- 💬 **Multi-Turn Conversational Memory**: Preserves context and conversation flow across interactions using Streamlit session state and LangChain message history.
- 📄 **Document Q&A & Analysis (PDF & TXT)**: Upload any PDF or text file in the sidebar to ask questions and summarize documents in real-time.
- 💡 **Quick Starter Prompts**: Context-aware starter suggestions to kickstart conversations instantly.
- 📥 **Export Chat History**: Download the entire conversation as a formatted Markdown (`.md`) file with one click.
- 🧠 **Dynamic Model Switching**: Select among state-of-the-art open models (e.g., `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`) directly from the sidebar.
- ⚙️ **Interactive Controls**:
  - **Temperature Tuning**: Adjust output randomness/creativity on the fly (0.0 to 1.0).
  - **Custom System Prompt**: Modify the persona and behavior of the AI assistant in real-time.
  - **One-Click Conversation Reset**: Clear message history at any time.
- 🔍 **LangSmith Tracing Integration**: Built-in support for observability and run tracking with LangChain / LangSmith.
- 🛡️ **Clean & Secure Environment Handling**: Uses `python-dotenv` and `.gitignore` to safeguard API credentials.

---

## 📁 Project Structure

```text
CHATBOT/
├── .env                # API keys and secrets (never committed to git)
├── .gitignore          # Protects sensitive and cache files
├── app.py              # Main Streamlit web application
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.10+**
- A **Groq API Key** (obtainable for free at [console.groq.com](https://console.groq.com/keys))
- *(Optional)* A **LangSmith API Key** for monitoring (from [smith.langchain.com](https://smith.langchain.com/))

### 2. Clone the Repository
```bash
git clone https://github.com/ramaiah560/ChatBot-.git
cd ChatBot-
```

### 3. Create and Activate a Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Create a `.env` file in the project root directory:
```env
# Required: Your Groq API Key
GROQ_API_KEY=gsk_your_groq_api_key_here

# Optional: LangSmith Observability Tracing (starts with lsv2_...)
LANGCHAIN_API_KEY=lsv2_your_langsmith_api_key_here
LANGCHAIN_PROJECT=Groq-Chatbot
```

### 6. Run the Application
```bash
streamlit run app.py
```

Once started, open your browser and navigate to:
```
http://localhost:8501
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| **Python** | Core programming language |
| **Streamlit** | Web UI and reactive frontend |
| **LangChain Core & Community** | Prompt orchestration and message modeling |
| **LangChain Groq (`langchain-groq`)** | Integration with Groq's high-speed chat models |
| **PyPDF** | PDF text extraction and document processing |
| **Python-Dotenv** | Secure environment variable management |

---

## 🔒 Security Best Practices

- Never commit your `.env` file to public version control.
- The `.gitignore` file included in this repository prevents `.env` and `__pycache__` directories from being pushed to GitHub.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
