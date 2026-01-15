import streamlit as st
import os
from dotenv import load_dotenv
from core.agent import VoiceAgent
from core.voice import listen, speak
import base64

# Load environment variables
load_dotenv()

# Page Config
st.set_page_config(
    page_title="Voice AI Agent",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Professional Look
st.markdown("""
    <style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    .stChatMessage {
        background-color: #262730;
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 10px;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 20px;
        height: 50px;
        width: 100%;
        font-weight: bold;
    }
    h1 {
        color: #4CAF50;
    }
    </style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("⚙️ Configuration")
    groq_key = st.text_input("Groq API Key", type="password", value=os.getenv("GROQ_API_KEY", ""))
    
    st.markdown("---")
    st.info("Ensure you have a valid Groq API key.")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    if groq_key:
        st.session_state.agent = VoiceAgent(groq_api_key=groq_key)
    else:
        st.warning("Please provide a Groq API Key to start.")

# Main Interface
st.title("🎙️ Voice AI Agent")
st.markdown("Ask me anything about software, people, organizations, or the weather!")

# Display Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "audio" in msg:
            st.audio(msg["audio"])

# Input Area
col1, col2 = st.columns([0.85, 0.15])

with col1:
    user_input = st.chat_input("Type your message here...")

with col2:
    if st.button("🎤 Speak"):
        with st.spinner("Listening..."):
            text = listen()
            if text:
                user_input = text
            else:
                st.error("Could not understand audio.")

# Logic
if user_input and "agent" in st.session_state:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Get agent response
    with st.spinner("Thinking..."):
        result = st.session_state.agent.chat(user_input)
        response_text = result["response"]
        
        # TTS
        audio_file = speak(response_text)
        
        # Add assistant message
        msg_data = {"role": "assistant", "content": response_text}
        
        with st.chat_message("assistant"):
            st.markdown(response_text)

            if audio_file and os.path.exists(audio_file):
                st.audio(audio_file)
        
        st.session_state.messages.append(msg_data)
        
elif user_input and "agent" not in st.session_state:
    st.error("Please configure the API keys first.")
