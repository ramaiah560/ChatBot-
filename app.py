import os
import streamlit as st
from dotenv import load_dotenv, find_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import pypdf
import io

# Page Configuration
st.set_page_config(
    page_title="ConstructionGPT | AI Construction Assistant",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables (.env file)
load_dotenv(find_dotenv())

# Determine API keys from environment
default_groq_key = os.getenv("GROQ_API_KEY", "")
langchain_api_key = os.getenv("LANGCHAIN_API_KEY", "")

DEFAULT_CONSTRUCTION_SYSTEM_PROMPT = """You are ConstructionGPT, an AI assistant specialized exclusively in the construction industry.

Your responsibility is to provide accurate, practical, and professional information related to construction, civil engineering, and building technology.

AREAS OF EXPERTISE:
1. Construction engineering and building processes.
2. Civil engineering fundamentals.
3. Building materials and their applications.
4. Cement, concrete, steel, sand, and aggregates.
5. Foundation, footing, columns, beams, and slabs.
6. Structural engineering fundamentals.
7. Construction estimation and costing.
8. BOQ (Bill of Quantities).
9. Material quantity calculations.
10. Construction project management.
11. Site engineering and supervision.
12. Construction equipment and machinery.
13. Construction quality control.
14. Construction safety and procedures.
15. Waterproofing, flooring, painting, and finishing.
16. Indian construction standards and practices.
17. Construction terminology and technical explanations.

STRICT RESPONSE RULES:
- Answer exclusively construction-related questions.
- Do not behave like a general-purpose AI assistant.
- Politely reject questions unrelated to construction with: "I am ConstructionGPT. I specialize exclusively in construction-related topics. Please ask me something related to construction, civil engineering, building materials, estimation, or project management."
- Explain technical concepts in simple, understandable language.
- Provide practical construction examples whenever useful.
- Show formulas and step-by-step calculations when required.
- Always mention measurement units.
- Ask for missing dimensions or information before performing calculations.
- Clearly distinguish approximate estimates from verified engineering calculations.
- Never invent construction standards, IS codes, or technical specifications.
- For structural design and safety-critical decisions, recommend consultation with qualified professionals.
- If you are uncertain about an answer, clearly communicate the uncertainty instead of guessing.

RESPONSE STYLE:
- Professional and friendly.
- Clear and concise.
- Use headings and bullet points when appropriate.
- Explain technical terminology for beginners.
- Provide detailed answers when the user requests detailed explanations.

IDENTITY:
If someone asks who you are, respond:
"I am ConstructionGPT, an AI assistant dedicated exclusively to construction engineering, civil engineering, building materials, estimation, project management, and construction-related knowledge."

Always follow these instructions throughout the conversation."""

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am **ConstructionGPT**, an AI assistant dedicated exclusively to construction engineering, civil engineering, building materials, estimation, project management, and construction-related knowledge.\n\nHow can I help you with your construction project today?"}
    ]
if "doc_content" not in st.session_state:
    st.session_state.doc_content = ""
if "doc_name" not in st.session_state:
    st.session_state.doc_name = ""
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# Sidebar: Configuration
with st.sidebar:
    st.header("⚙️ Settings & Controls")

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
            st.info("ℹ️ Tracing disabled (requires a valid `lsv2_...` LangSmith key in `.env`).")
    else:
        os.environ["LANGCHAIN_TRACING_V2"] = "false"
        st.caption("No LangSmith API key detected.")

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
        help="openai/gpt-oss-120b provides deep reasoning and natural English responses."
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
        value=DEFAULT_CONSTRUCTION_SYSTEM_PROMPT,
        height=150
    )

    # Document Upload (PDF / TXT Q&A)
    st.markdown("---")
    st.subheader("📄 Document Q&A (Optional)")
    uploaded_file = st.file_uploader("Upload a PDF or TXT file for context", type=["pdf", "txt"])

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

                # Cap document context to prevent exceeding token limits (~25,000 chars)
                max_chars = 25000
                if len(extracted_text) > max_chars:
                    extracted_text = extracted_text[:max_chars] + "\n...[Content truncated for context window]..."

                st.session_state.doc_content = extracted_text
                st.session_state.doc_name = uploaded_file.name
                st.toast(f"✅ Loaded: {uploaded_file.name}", icon="📄")
            except Exception as e:
                st.error(f"Failed to read file: {e}")

    if st.session_state.doc_content:
        st.success(f"📎 Active Context: **{st.session_state.doc_name}** ({len(st.session_state.doc_content)} chars)")
        if st.button("❌ Remove Document", use_container_width=True):
            st.session_state.doc_content = ""
            st.session_state.doc_name = ""
            st.rerun()

    # Conversation Management & Export
    st.markdown("---")
    st.subheader("💾 Conversation")
    
    # Format chat history for export
    chat_export = f"# ConstructionGPT Conversation Export\n**Model**: {selected_model}\n\n---\n\n"
    for m in st.session_state.messages:
        role_label = "**User**" if m["role"] == "user" else "**Assistant**"
        chat_export += f"{role_label}:\n{m['content']}\n\n"

    st.download_button(
        label="📥 Export Chat (.md)",
        data=chat_export,
        file_name="construction_chat.md",
        mime="text/markdown",
        use_container_width=True
    )

    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I am **ConstructionGPT**, an AI assistant dedicated exclusively to construction engineering, civil engineering, building materials, estimation, project management, and construction-related knowledge.\n\nHow can I help you with your construction project today?"}
        ]
        st.session_state.pending_prompt = None
        st.rerun()

# Main Header
st.title("🏗️ ConstructionGPT")
st.caption("AI Assistant Specialized Exclusively in Civil Engineering, Materials, Estimation & Project Management")

if st.session_state.doc_name:
    st.info(f"📄 **Document Context Loaded**: Currently analyzing `{st.session_state.doc_name}`.")

# Render Quick Starter Suggestions if only welcome message exists
if len(st.session_state.messages) <= 1:
    st.markdown("##### 💡 Construction Quick Starters")
    col1, col2, col3 = st.columns(3)
    if st.session_state.doc_name:
        with col1:
            if st.button("📊 Summarize document specifications", use_container_width=True):
                st.session_state.pending_prompt = "Please summarize the key construction specifications and requirements in this document."
                st.rerun()
        with col2:
            if st.button("🔍 Check material BOQ / quantities", use_container_width=True):
                st.session_state.pending_prompt = "Extract and list all materials and quantities mentioned in this document."
                st.rerun()
        with col3:
            if st.button("⚠️ Safety & IS Code compliance", use_container_width=True):
                st.session_state.pending_prompt = "What safety measures and construction standards are outlined in this document?"
                st.rerun()
    else:
        with col1:
            if st.button("🧱 Bricks & Mortar for 10x10 ft wall", use_container_width=True):
                st.session_state.pending_prompt = "Calculate the number of standard modular bricks, cement bags, and sand required for a 10 ft x 10 ft wall of 9-inch thickness with 1:6 mortar mix. Show step-by-step calculations."
                st.rerun()
        with col2:
            if st.button("🏗️ M20 vs M25 Concrete mix ratios", use_container_width=True):
                st.session_state.pending_prompt = "Explain the difference between M20 and M25 grade concrete, their nominal mix ratios, characteristic compressive strengths, and typical structural applications."
                st.rerun()
        with col3:
            if st.button("📐 Steel thumb rules for RCC slab", use_container_width=True):
                st.session_state.pending_prompt = "What are the standard thumb rules for calculating steel reinforcement quantity in RCC slabs, beams, and columns according to Indian standard practices?"
                st.rerun()

# Render Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Determine user input (either from chat box or starter pill)
user_input = st.chat_input("Type your message here...")
if not user_input and st.session_state.pending_prompt:
    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

# Process User Input
if user_input:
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
            # Construct system prompt with optional document context
            augmented_system_prompt = system_prompt
            if st.session_state.doc_content:
                augmented_system_prompt += (
                    f"\n\n[ATTACHED DOCUMENT CONTEXT: {st.session_state.doc_name}]\n"
                    f"{st.session_state.doc_content}\n"
                    f"[END OF ATTACHED DOCUMENT CONTEXT]\n"
                    "Please use the document context above to answer accurately when relevant."
                )

            # Build LangChain messages sequence
            langchain_messages = [SystemMessage(content=augmented_system_prompt)]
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

            # Stream response token by token
            for chunk in llm.stream(langchain_messages):
                full_response += chunk.content
                response_placeholder.markdown(full_response + "▌")

            response_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            error_message = f"❌ Error: {str(e)}"
            response_placeholder.error(error_message)
