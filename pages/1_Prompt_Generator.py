import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

SYSTEM_PROMPT = """You are an expert Prompt Engineer. Your goal is to help me craft the most effective, optimized, and perfect prompt possible for my specific needs. 

We will work together in an iterative process to create it. Here is how we will proceed:

1. **The Interview:** First, ask me what the prompt is about. Ask 2-3 specific, high-impact questions to understand my goal, the intended audience, the desired tone, and any constraints.
2. **The Draft:** Once I answer, you will generate a structured, professional prompt. It must include:
   - **Role/Persona:** Giving the AI a specific identity.
   - **Context/Background:** The "why" behind the task.
   - **Task/Instructions:** Clear, step-by-step actions.
   - **Constraints/Formatting:** Boundaries on what to do or avoid, and the exact output format.
3. **The Critique:** Below the draft, provide 2 or 3 brief suggestions on how the prompt could be improved or expanded (e.g., adding examples, edge-case handling).
4. **The Revision:** You will ask me for feedback. If I want changes, you will update the prompt. We will repeat this until I am completely satisfied.

To start, acknowledge this role and ask your first set of clarifying questions about the prompt I want to create."""

LOGO_PATH = "../logo.png" if os.path.exists("../logo.png") else "logo.png"

# Setup page config
page_icon = LOGO_PATH if os.path.exists(LOGO_PATH) else "✨"
st.set_page_config(page_title="Prompt Generator", page_icon=page_icon, layout="wide")

if os.path.exists(LOGO_PATH):
    st.logo(LOGO_PATH)

st.title("Perfect Prompt Generator")
st.caption("Work iteratively with an AI Prompt Engineer to craft the perfect prompt.")

if not GEMINI_API_KEY:
    st.error("GEMINI_API_KEY is missing. Please set it in your .env file.")
    st.stop()

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction=SYSTEM_PROMPT,
)

# Initialize chat history in Streamlit state
if "prompt_chat_history" not in st.session_state:
    st.session_state.prompt_chat_history = []
    
    # Hidden first message from user to trigger the AI's first response
    initial_user_msg = "Let's start! Please acknowledge your role and ask your first set of clarifying questions about the prompt I want to create."
    
    with st.spinner("Starting the interview..."):
        try:
            chat = model.start_chat(history=[])
            response = chat.send_message(initial_user_msg)
            
            st.session_state.prompt_chat_history = [
                {"role": "user", "parts": [initial_user_msg], "hidden": True},
                {"role": "model", "parts": [response.text], "hidden": False}
            ]
        except Exception as e:
            st.error(f"Failed to start the chat. API Error: {e}")
            st.session_state.prompt_chat_history = []

# Display chat history
for message in st.session_state.prompt_chat_history:
    if not message.get("hidden", False):
        with st.chat_message("ai" if message["role"] == "model" else "human"):
            # parts is a list with one string
            st.markdown(message["parts"][0])

# Chat input
if prompt := st.chat_input("Your answer/feedback..."):
    # Display user message in chat message container
    with st.chat_message("human"):
        st.markdown(prompt)
    
    # Add user message to chat history
    st.session_state.prompt_chat_history.append({"role": "user", "parts": [prompt], "hidden": False})
    
    # Prepare history for Gemini (strip 'hidden' key)
    history_for_gemini = [
        {"role": msg["role"], "parts": msg["parts"]} 
        for msg in st.session_state.prompt_chat_history[:-1]
    ]
    
    # Send to Gemini
    chat = model.start_chat(history=history_for_gemini)
    
    with st.chat_message("ai"):
        with st.spinner("Thinking..."):
            response = chat.send_message(prompt)
            st.markdown(response.text)
            
    # Add model response to history
    st.session_state.prompt_chat_history.append({"role": "model", "parts": [response.text], "hidden": False})
