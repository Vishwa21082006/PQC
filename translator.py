import streamlit as st
from deep_translator import GoogleTranslator

# --- 1. CONFIGURATION & STYLE ---
# Set page layout to wide for a professional look
st.set_page_config(page_title="AI Language Translator", page_icon="🗣️", layout="centered")

# Custom CSS to make the output look like a professional card
st.markdown("""
    <style>
    .stTextArea textarea {
        font-size: 16px;
    }
    .output-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
        font-size: 18px;
        font-weight: 500;
        color: #2c3e50;
        margin-top: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# --- 2. TRANSLATION LOGIC (Cached for Performance) ---
@st.cache_data(show_spinner=False)
def perform_translation(text, target_lang):
    """
    Translates text using Google Translate engine via deep_translator.
    Cached to prevent unnecessary API calls for the same text.
    """
    # Language Mapping: UI Name -> ISO 639-1 Code
    lang_map = {
        "Tamil": "ta",
        "Hindi": "hi",
        "English": "en"
    }
    
    target_code = lang_map.get(target_lang)

    # Logic: If English is selected or text is empty, return original
    if target_code == "en" or not text.strip():
        return text

    try:
        # The actual translation call
        translator = GoogleTranslator(source='auto', target=target_code)
        translated_text = translator.translate(text)
        return translated_text
    except Exception as e:
        return f"Error: Could not translate. ({str(e)})"

# --- 3. UI LAYOUT ---
st.title("🗣️ Instant Language Translator")
st.markdown("### Translate definitions or sentences instantly.")

# Input Section
source_text = st.text_area(
    "Enter text to translate:", 
    height=150, 
    placeholder="Type something here... (e.g., 'Quantum computing is the future')"
)

# Controls Section (Layout Columns)
col1, col2 = st.columns([2, 1])

with col1:
    # The Dropdown
    target_language = st.selectbox(
        "Select Target Language:",
        ("Tamil", "Hindi", "English"),
        index=0  # Default to Tamil
    )

with col2:
    st.write("") # Spacer to align button
    st.write("") # Spacer
    translate_btn = st.button("Translate 🚀", type="primary", use_container_width=True)

# --- 4. OUTPUT DISPLAY ---
if translate_btn and source_text:
    with st.spinner("Translating..."):
        result = perform_translation(source_text, target_language)
    
    # Professional Output Display
    st.subheader("✨ Translated Result:")
    st.markdown(f'<div class="output-box">{result}</div>', unsafe_allow_html=True)
    
    # Copy Helper (Optional text display for easy copying)
    st.caption("You can copy the text above.")

elif translate_btn and not source_text:
    st.warning("⚠️ Please enter some text to translate first.")