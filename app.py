import os
import streamlit as st

# Load API key from Streamlit Secrets
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

    if "GEMINI_MODEL" in st.secrets:
        os.environ["GEMINI_MODEL"] = st.secrets["GEMINI_MODEL"]

except Exception:
    pass

from brain.gemini_client import GeminiClient


# Page configuration
st.set_page_config(
    page_title="ARIS - AI Assistant",
    page_icon="🤖",
    layout="centered"
)

# Custom styling
st.markdown("""
<style>
    .main-title {
        text-align: center;
        font-size: 42px;
        font-weight: bold;
        color: #D4AF37;
    }
    .subtitle {
        text-align: center;
        color: #AAAAAA;
        font-size: 16px;
    }
</style>
""", unsafe_allow_html=True)


# Header
st.markdown('<div class="main-title">🤖 ARIS</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Artificial Responsive Intelligent System</div>',
    unsafe_allow_html=True
)

st.divider()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Initialize Gemini client
@st.cache_resource
def get_ai_client():
    return GeminiClient()


# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")
    st.write("ARIS Web Assistant")
    st.success("Web interface is running.")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.caption("Powered by Google Gemini")


# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
user_input = st.chat_input("Message ARIS...")

if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            ai = get_ai_client()

            conversation = """
You are ARIS (Artificial Responsive Intelligent System),
a helpful personal AI assistant.

Instructions:
- Reply naturally and helpfully.
- Understand English, Hindi and Hinglish.
- Keep answers clear and useful.
- Remember the conversation context provided below.
- Do not claim to perform actions on the user's computer.
- If asked to open applications or folders, explain that this web version
  cannot directly control the user's computer.

Conversation:
"""

            for msg in st.session_state.messages:
                conversation += f"\n{msg['role'].upper()}: {msg['content']}"

            conversation += "\nASSISTANT:"

            response = ai.ask(conversation)

            st.markdown(response)

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

        except Exception as error:
            st.error(f"ARIS Error: {error}")