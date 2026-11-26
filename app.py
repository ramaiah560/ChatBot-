import os
import streamlit as st
from dotenv import load_dotenv, find_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import pypdf
import io

# Page Configuration
st.set_page_config(
    page_title="AI Chatbot | Groq & LangChain",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables (.env file)
load_dotenv(find_dotenv())

# Load API keys silently from environment
groq_api_key = os.getenv("GROQ_API_KEY", "")
langchain_api_key = os.getenv("LANGCHAIN_API_KEY", "")

# Configure LangSmith Tracing silently if valid key exists
if langchain_api_key and langchain_api_key.startswith("lsv2_"):
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = langchain_api_key
    os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "Groq-Chatbot")
    tracing_active = True
else:
    os.environ["LANGCHAIN_TRACING_V2"] = "false"
    tracing_active = False

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your AI assistant powered by Groq and LangChain. How can I help you today?"}
    ]
if "doc_content" not in st.session_state:
    st.session_state.doc_content = ""
if "doc_name" not in st.session_state:
    st.session_state.doc_name = ""
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# Custom CSS for Visible UI Animations & Modern Design
st.markdown("""
<style>
/* Smooth Global Fade In */
@keyframes pageFadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

.main .block-container {
    animation: pageFadeIn 0.5s ease-out;
}

/* Animated Gradient Title */
@keyframes gradientFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.hero-title {
    font-size: 2.3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #FF4B4B, #8A2BE2, #00D2FF, #4FACFE);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientFlow 6s ease infinite;
    display: inline-flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 0px;
}

/* Floating Robot Animation */
@keyframes floatRobot {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    50% { transform: translateY(-6px) rotate(3deg); }
}

.hero-icon {
    display: inline-block;
    animation: floatRobot 3.5s ease-in-out infinite;
    font-size: 2.2rem;
}

/* Pulsing Online Dot */
@keyframes pulseDot {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 8px rgba(34, 197, 94, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
}

.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: 20px;
    background: rgba(34, 197, 94, 0.12);
    border: 1px solid rgba(34, 197, 94, 0.3);
    color: #22c55e;
    font-size: 0.82rem;
    font-weight: 600;
    margin-bottom: 12px;
}

.status-dot {
    width: 9px;
    height: 9px;
    background-color: #22c55e;
    border-radius: 50%;
    animation: pulseDot 1.8s infinite;
}

/* Chat Message Slide-Up & Fade Animation */
@keyframes slideUpMessage {
    from {
        opacity: 0;
        transform: translateY(14px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

div[data-testid="stChatMessage"] {
    animation: slideUpMessage 0.35s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    border-radius: 14px;
    padding: 12px 18px;
    margin-bottom: 10px;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    border: 1px solid rgba(128, 128, 128, 0.12);
}

div[data-testid="stChatMessage"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
}

/* Interactive Button Hover Animations */
div.stButton > button {
    border-radius: 12px;
    font-weight: 600;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    border: 1px solid rgba(128, 128, 128, 0.2);
}

div.stButton > button:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 8px 22px rgba(255, 75, 75, 0.25);
    border-color: #FF4B4B;
}

/* Quick Starter Cards Animation */
.starter-card {
    padding: 12px 16px;
    border-radius: 12px;
    background: rgba(128, 128, 128, 0.05);
    border: 1px solid rgba(128, 128, 128, 0.15);
    transition: all 0.3s ease;
    cursor: pointer;
}

/* Streaming Blinking Cursor */
@keyframes blinkCursor {
    0%, 100% { opacity: 1; }
    50% { opacity: 0; }
}

.cursor-blink {
    display: inline-block;
    width: 8px;
    height: 18px;
    background: #FF4B4B;
    margin-left: 4px;
    vertical-align: middle;
    border-radius: 2px;
    animation: blinkCursor 0.7s infinite;
}

/* Active Document Card Animation */
@keyframes docPulse {
    0%, 100% { border-color: rgba(59, 130, 246, 0.4); }
    50% { border-color: rgba(147, 51, 234, 0.8); }
}

.doc-badge {
    padding: 10px 14px;
    border-radius: 10px;
    background: rgba(59, 130, 246, 0.08);
    border: 1.5px solid rgba(59, 130, 246, 0.4);
    animation: docPulse 3s infinite;
    font-size: 0.85rem;
    font-weight: 500;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar: Controls & Settings (Cleanly without exposing API keys)
with st.sidebar:
    st.markdown("### ⚙️ Control Panel")

    # Animated Connection Status (No API Key shown)
    if groq_api_key:
        st.markdown("""
        <div class="status-badge">
            <span class="status-dot"></span>
            <span>Groq LPU Engine Active</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.error("⚠️ GROQ_API_KEY missing in .env file.")

    if tracing_active:
        st.caption("🔍 LangSmith Observability: **Connected**")

    st.markdown("---")
    st.subheader("🧠 Model Settings")

    preferred_models = [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "qwen/qwen3.8-27b"
    ]
    available_models = list(preferred_models)

    if groq_api_key:
        try:
            from groq import Groq
            client = Groq(api_key=groq_api_key)
            fetched_models = [
                m.id for m in client.models.list().data 
                if not any(x in m.id.lower() for x in ["whisper", "guard", "safeguard", "orpheus", "allam"])
            ]
            if fetched_models:
                available_models = [m for m in preferred_models if m in fetched_models] + [
                    m for m in fetched_models if m not in preferred_models
                ]
        except Exception:
            pass

    default_idx = available_models.index("openai/gpt-oss-120b") if "openai/gpt-oss-120b" in available_models else 0

    selected_model = st.selectbox(
        "Select Model",
        options=available_models,
        index=default_idx,
        help="openai/gpt-oss-120b provides advanced reasoning and fluent English responses."
    )

    temperature = st.slider(
        "Creativity (Temperature)",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.05,
        help="Higher values make output more creative, lower values make it more focused."
    )

    system_prompt = st.text_area(
        "System Prompt",
        value="You are a helpful, respectful, and intelligent AI assistant powered by Groq and LangChain. Always respond clearly and fluently in English, unless the user explicitly asks you to speak in another language.",
        height=100
    )

    # Document Upload (PDF / TXT Q&A)
    st.markdown("---")
    st.subheader("📄 Document Knowledge Base")
    uploaded_file = st.file_uploader("Attach PDF or TXT for context", type=["pdf", "txt"])

    if uploaded_file is not None and uploaded_file.name != st.session_state.doc_name:
        with st.spinner("Extracting text from document..."):
            try:
                extracted_text = ""
                if uploaded_file.name.endswith(".pdf"):
                    pdf_reader = pypdf.PdfReader(io.BytesIO(uploaded_file.read()))
                    pages_text = [page.extract_text() or "" for page in pdf_reader.pages]
                    extracted_text = "\n".join(pages_text)
                else:
                    extracted_text = uploaded_file.read().decode("utf-8", errors="ignore")

                max_chars = 25000
                if len(extracted_text) > max_chars:
                    extracted_text = extracted_text[:max_chars] + "\n...[Content truncated for context window]..."

                st.session_state.doc_content = extracted_text
                st.session_state.doc_name = uploaded_file.name
                st.toast(f"Document loaded: {uploaded_file.name}", icon="📄")
            except Exception as e:
                st.error(f"Failed to read file: {e}")

    if st.session_state.doc_content:
        st.markdown(f"""
        <div class="doc-badge">
            📄 <b>Active Document:</b> {st.session_state.doc_name}<br>
            <span style="opacity: 0.8; font-size: 0.78rem;">{len(st.session_state.doc_content):,} characters indexed</span>
        </div>
        """, unsafe_allow_html=True)
        if st.button("❌ Remove Attached Document", use_container_width=True):
            st.session_state.doc_content = ""
            st.session_state.doc_name = ""
            st.rerun()

    # Conversation Management & Export
    st.markdown("---")
    st.subheader("💾 Conversation")
    
    chat_export = f"# Chat Conversation Export\n**Model**: {selected_model}\n\n---\n\n"
    for m in st.session_state.messages:
        role_label = "**User**" if m["role"] == "user" else "**Assistant**"
        chat_export += f"{role_label}:\n{m['content']}\n\n"

    st.download_button(
        label="📥 Export Chat (.md)",
        data=chat_export,
        file_name="chat_conversation.md",
        mime="text/markdown",
        use_container_width=True
    )

    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I am your AI assistant powered by Groq and LangChain. How can I help you today?"}
        ]
        st.session_state.pending_prompt = None
        st.rerun()

# Main Header with Visible Floating Animation
st.markdown("""
<div style="margin-bottom: 18px;">
    <span class="hero-icon">🤖</span>
    <span class="hero-title">AI Chatbot</span>
    <p style="color: gray; margin-top: 4px; font-size: 0.95rem;">
        Powered by <b>Groq Ultra-Fast Inference</b> & <b>LangChain</b>
    </p>
</div>
""", unsafe_allow_html=True)

if st.session_state.doc_name:
    st.info(f"📄 **Context Attached**: Chatting with knowledge from `{st.session_state.doc_name}`.")

# Quick Starter Suggestions
if len(st.session_state.messages) <= 1:
    st.markdown("##### 💡 Quick Suggestions")
    col1, col2, col3 = st.columns(3)
    if st.session_state.doc_name:
        with col1:
            if st.button("📊 Summarize document", use_container_width=True):
                st.session_state.pending_prompt = "Please provide a clear and concise summary of the key points in this attached document."
                st.rerun()
        with col2:
            if st.button("🔍 Find key action items", use_container_width=True):
                st.session_state.pending_prompt = "What are the key action items and critical takeaways from this document?"
                st.rerun()
        with col3:
            if st.button("❓ Quiz me on this file", use_container_width=True):
                st.session_state.pending_prompt = "Create 3 engaging quiz questions with answers based on the attached document."
                st.rerun()
    else:
        with col1:
            if st.button("⚛️ Explain Quantum Computing", use_container_width=True):
                st.session_state.pending_prompt = "Explain quantum computing in simple terms with an analogy."
                st.rerun()
        with col2:
            if st.button("🐍 Python File Automation Script", use_container_width=True):
                st.session_state.pending_prompt = "Write a clean Python script to organize files in a directory by file extension."
                st.rerun()
        with col3:
            if st.button("✍️ Draft a Follow-up Email", use_container_width=True):
                st.session_state.pending_prompt = "Help me draft a professional and courteous follow-up email after an interview."
                st.rerun()

# Render Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle Input
user_input = st.chat_input("Type your message here...")
if not user_input and st.session_state.pending_prompt:
    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_input:
    if not groq_api_key:
        st.error("⚠️ Groq API key is missing. Please set `GROQ_API_KEY` in your `.env` file.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            augmented_system_prompt = system_prompt
            if st.session_state.doc_content:
                augmented_system_prompt += (
                    f"\n\n[ATTACHED DOCUMENT CONTEXT: {st.session_state.doc_name}]\n"
                    f"{st.session_state.doc_content}\n"
                    f"[END OF ATTACHED DOCUMENT CONTEXT]\n"
                    "Use the attached document context above to provide factual and accurate answers."
                )

            langchain_messages = [SystemMessage(content=augmented_system_prompt)]
            for msg in st.session_state.messages[:-1]:
                if msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    langchain_messages.append(AIMessage(content=msg["content"]))
            langchain_messages.append(HumanMessage(content=user_input))

            llm = ChatGroq(
                groq_api_key=groq_api_key,
                model_name=selected_model,
                temperature=temperature
            )

            # Stream response with animated blinking cursor
            for chunk in llm.stream(langchain_messages):
                full_response += chunk.content
                response_placeholder.markdown(
                    f"{full_response}<span class='cursor-blink'></span>",
                    unsafe_allow_html=True
                )

            # Final markdown output without cursor
            response_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            error_message = f"❌ Error: {str(e)}"
            response_placeholder.error(error_message)
