import streamlit as st
from deep_translator import GoogleTranslator
import pyttsx3
import threading

def speak_text(text, language='en'):
    def _speak():
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 150)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as e:
            st.error(f"Text-to-speech error: {str(e)}")
    thread = threading.Thread(target=_speak)
    thread.start()

LANGUAGES = {
    'English': 'en',
    'Spanish': 'es',
    'French': 'fr',
    'German': 'de',
    'Italian': 'it',
    'Portuguese': 'pt',
    'Russian': 'ru',
    'Japanese': 'ja',
    'Korean': 'ko',
    'Chinese (Simplified)': 'zh-CN',
    'Chinese (Traditional)': 'zh-TW',
    'Arabic': 'ar',
    'Hindi': 'hi',
    'Bengali': 'bn',
    'Turkish': 'tr',
    'Dutch': 'nl',
    'Polish': 'pl',
    'Swedish': 'sv',
    'Danish': 'da',
    'Norwegian': 'no',
    'Finnish': 'fi',
    'Greek': 'el',
    'Czech': 'cs',
    'Romanian': 'ro',
    'Hungarian': 'hu',
    'Thai': 'th',
    'Vietnamese': 'vi',
    'Indonesian': 'id',
    'Malay': 'ms',
    'Filipino': 'fil',
    'Urdu': 'ur',
    'Persian': 'fa',
    'Hebrew': 'he',
    'Swahili': 'sw',
}

def main():
    st.set_page_config(page_title="Language Translator", page_icon="🌍", layout="wide")
    
    if 'translated_text' not in st.session_state:
        st.session_state.translated_text = ""
    
    st.title("🌍 Language Translator")
    st.markdown("Translate text between multiple languages with ease!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📝 Input")
        source_lang = st.selectbox("Source Language:", options=list(LANGUAGES.keys()), index=0)
        input_text = st.text_area("Enter text to translate:", height=200, placeholder="Type or paste your text here...", key="input_text_area")
        st.caption(f"Character count: {len(input_text)}" if input_text else "Character count: 0")
    
    with col2:
        st.subheader("🎯 Output")
        target_lang = st.selectbox("Target Language:", options=list(LANGUAGES.keys()), index=1)
        st.text_area("Translated text:", value=st.session_state.translated_text, height=200)
        st.caption(f"Character count: {len(st.session_state.translated_text)}" if st.session_state.translated_text else "Character count: 0")
    
    translate_btn = st.button("🔄 Translate", type="primary", use_container_width=True)
    
    if translate_btn:
        if not input_text:
            st.warning("⚠️ Please enter some text to translate!")
        elif source_lang == target_lang:
            st.warning("⚠️ Source and target languages are the same!")
        else:
            with st.spinner("Translating..."):
                try:
                    translator = GoogleTranslator(source=LANGUAGES[source_lang], target=LANGUAGES[target_lang])
                    st.session_state.translated_text = translator.translate(input_text)
                    st.success("✅ Translation completed!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Translation error: {str(e)}")
                    st.info("💡 Please check your internet connection.")
    
    if st.session_state.translated_text:
        if st.button("🔊 Speak Translation", use_container_width=True, key="speak_btn"):
            with st.spinner("Speaking..."):
                speak_text(st.session_state.translated_text)
            st.success("🔊 Playing audio...")
    
    st.sidebar.header("ℹ️ About")
    st.sidebar.info("""
        **Features:**
        - 🌐 35+ languages supported
        - 🔄 Real-time translation
        - 🔊 Text-to-speech
        - 🎨 Clean and intuitive UI
        
        **Powered by:**
        - Google Translate
        - Streamlit
        - pyttsx3
        """)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**How to use:**")
    st.sidebar.markdown("""
        1. Select source language
        2. Enter or paste your text
        3. Select target language
        4. Click 'Translate' button
        5. Use 'Speak' button for audio
        """)
    
    st.markdown("---")
    st.markdown("<div style='text-align: center; color: gray;'>Made with ❤️ using Python and Streamlit</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()