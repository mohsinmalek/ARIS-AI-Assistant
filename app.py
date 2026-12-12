?variant="standard" id="82641"}
```python
import os
import streamlit as st

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ARIS - AI Assistant",
    page_icon="🤖",
    layout="centered"
)

# ==========================================
# LOAD API KEY FROM STREAMLIT SECRETS
# ==========================================

try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
    model = st.secrets.get("GEMINI_MODEL", "")

    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key

    if model:
        os.environ["GEMINI_MODEL"] = model

except Exception:
    pass

# Import AFTER loading secrets because settings
# may read environment variables during import.

from brain.gemini_client import GeminiClient

# ==========================================
# CUSTOM STYLING
# ==========================================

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

.stChatMessage {
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🤖 ARIS</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Artificial Responsive Intelligent System</div>',
    unsafe_allow_html=True
)

st.divider()

# ==========================================
# INITIALIZE CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# ==========================================
# INITIALIZE GEMINI CLIENT
# ==========================================

@st.cache_resource
def get_ai_client():
    return GeminiClient()

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("⚙️ Settings")

    st.write("ARIS Web Assistant")

    st.success("Web interface is running.")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.caption("Powered by Google Gemini")

# ==========================================
# DISPLAY PREVIOUS MESSAGES
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==========================================
# CHAT INPUT
# ==========================================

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

            with st.spinner("ARIS is thinking..."):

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

                    conversation += (
                        f"\n{msg['role'].upper()}: {msg['content']}"
                    )

                conversation += "\nASSISTANT:"

                response = ai.ask(conversation)

                # Support both string and response-object formats
                if isinstance(response, str):
                    answer = response
                else:
                    answer = response.text

                if not answer:
                    answer = "Sorry, I couldn't generate a response."

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

        except Exception as error:

            st.error(f"ARIS Error: {error}")
```
