import os
import streamlit as st
from dotenv import load_dotenv, find_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

# Page Configuration
st.set_page_config(
    page_title="AI Chatbot | Groq & LangChain",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables (.env file)
load_dotenv(find_dotenv())

# Determine API keys from environment
default_groq_key = os.getenv("GROQ_API_KEY", "")
langchain_api_key = os.getenv("LANGCHAIN_API_KEY", "")

# Sidebar: Configuration
with st.sidebar:
    st.header("⚙️ Configuration")

    # Groq API Key Input
    groq_api_key = st.text_input(
        "Groq API Key",
        value=default_groq_key,
        type="password",
        help="Loaded automatically from .env if present."
    )

    # LangChain / LangSmith Tracing Setup
    st.markdown("---")
    st.subheader("🔍 LangSmith Tracing")
    if langchain_api_key:
        if langchain_api_key.startswith("lsv2_"):
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            os.environ["LANGCHAIN_API_KEY"] = langchain_api_key
            os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "Groq-Chatbot")
            st.success("✅ LangSmith Tracing: Active")
        else:
            os.environ["LANGCHAIN_TRACING_V2"] = "false"
            st.info("ℹ️ Tracing disabled (LANGCHAIN_API_KEY in .env must be a valid LangSmith key starting with `lsv2_`).")
    else:
        os.environ["LANGCHAIN_TRACING_V2"] = "false"
        st.caption("No LangSmith API key detected.")

    st.markdown("---")
    st.subheader("🧠 Model Settings")

    # Preferred English Groq Chat Models
    preferred_models = [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "qwen/qwen3.8-27b"
    ]
    available_models = list(preferred_models)
    
    # Attempt to fetch dynamic models if groq_api_key is available
    if groq_api_key:
        try:
            from groq import Groq
            client = Groq(api_key=groq_api_key)
            fetched_models = [
                m.id for m in client.models.list().data 
                if not any(x in m.id.lower() for x in ["whisper", "guard", "safeguard", "orpheus", "allam"])
            ]
            if fetched_models:
                # Keep preferred models at the top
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
        help="openai/gpt-oss-120b is recommended for high-quality English conversations."
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.05,
        help="Higher values make output more creative, lower values make it more deterministic."
    )

    system_prompt = st.text_area(
        "System Prompt",
        value="You are a helpful, respectful, and intelligent AI assistant powered by Groq and LangChain. Always respond clearly and fluently in English, unless the user explicitly asks you to speak in another language.",
        height=110
    )

    st.markdown("---")
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Main Header
st.title("🤖 AI Chatbot")
st.caption("Powered by **Groq High-Speed Inference** & **LangChain**")

# Initialize Chat History in Session State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your AI assistant powered by Groq and LangChain. How can I help you today?"}
    ]

# Render Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input & Response Generation
if user_input := st.chat_input("Type your message here..."):
    if not groq_api_key:
        st.error("⚠️ Please enter a valid Groq API key in the sidebar or provide it in your `.env` file.")
        st.stop()

    # Append user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate Assistant Response
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

        try:
            # Build LangChain prompt with chat history
            langchain_messages = [SystemMessage(content=system_prompt)]
            for msg in st.session_state.messages[:-1]:
                if msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    langchain_messages.append(AIMessage(content=msg["content"]))
            langchain_messages.append(HumanMessage(content=user_input))

            # Initialize LangChain Groq model
            llm = ChatGroq(
                groq_api_key=groq_api_key,
                model_name=selected_model,
                temperature=temperature
            )

            # Stream response
            for chunk in llm.stream(langchain_messages):
                full_response += chunk.content
                response_placeholder.markdown(full_response + "▌")

            response_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            error_message = f"❌ Error: {str(e)}"
            response_placeholder.error(error_message)
