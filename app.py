import os
import json
import streamlit as st
from gtts import gTTS
from io import BytesIO
from deep_translator import GoogleTranslator
from streamlit_webrtc import webrtc_streamer, WebRtcMode

# -----------------------------
# User & directories
# -----------------------------
st.title("🌐 Multi-language AI Tutor")
username = st.text_input("Enter your name:", "Guest")
base_folder = "user_data"

languages = {
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it"
}

# Create folders if they don’t exist
for lang in languages.keys():
    os.makedirs(os.path.join(base_folder, lang), exist_ok=True)

# -----------------------------
# Sidebar: previous lessons
# -----------------------------
with st.sidebar.expander(f"📚 Previous Lessons for {username}", expanded=True):
    selected_lang = st.selectbox("Select language to view history:", list(languages.keys()))
    history_file = os.path.join(base_folder, selected_lang, f"{username}.json")
    
    if os.path.exists(history_file):
        with open(history_file, "r", encoding="utf-8") as f:
            past_messages = json.load(f)
        for msg in past_messages:
            st.markdown(f"**{msg['role']}**: {msg['message']}")
            st.markdown(f"**Translated**: {msg['translation']}")
    else:
        st.write("No previous messages for this language.")

# -----------------------------
# Input & translation
# -----------------------------
target_lang = st.selectbox("Choose target language:", list(languages.keys()))
user_text = st.text_area("Type your message:")

translate_button = st.button("🔄 Translate")
talk_button = st.button("🎤 Talk to AI")

# -----------------------------
# Conversation & translation logic
# -----------------------------
def save_history(role, message, translation):
    history_file_path = os.path.join(base_folder, target_lang, f"{username}.json")
    history = []
    if os.path.exists(history_file_path):
        with open(history_file_path, "r", encoding="utf-8") as f:
            history = json.load(f)
    history.append({"role": role, "message": message, "translation": translation})
    with open(history_file_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

if translate_button and user_text.strip():
    translated = GoogleTranslator(source='en', target=languages[target_lang]).translate(user_text)
    
    # Simple AI response placeholder
    ai_response = f"AI: I understood '{translated}' and here's a response in {target_lang}"
    ai_translation = GoogleTranslator(source='en', target=languages[target_lang]).translate(ai_response)
    
    save_history("You", user_text, translated)
    save_history("AI", ai_response, ai_translation)
    
    st.markdown(f"**You:** {user_text}")
    st.markdown(f"**Translation:** {translated}")
    st.markdown(f"**AI:** {ai_response}")
    st.markdown(f"**Translation:** {ai_translation}")

    # Audio for translation only
    tts = gTTS(text=translated, lang=languages[target_lang])
    audio_bytes = BytesIO()
    tts.write_to_fp(audio_bytes)
    audio_bytes.seek(0)
    st.audio(audio_bytes, format="audio/mp3")

# -----------------------------
# Talk to AI with microphone (browser-based)
# -----------------------------
if talk_button:
    st.write("🎙️ Speak now!")
    webrtc_streamer(key="ai-mic", mode=WebRtcMode.SENDONLY)
    st.info("Note: After speaking, your message will be processed and translated like text input.")



