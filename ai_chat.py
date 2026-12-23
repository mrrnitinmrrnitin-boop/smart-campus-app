import streamlit as st
from google import genai

# येथे तुमची Google AI Studio ची API Key टाका
API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)

def show_ai_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("🤖 Smart Campus AI Assistant")
    st.write("तुमचा अभ्यासाचा, कोडिंगचा किंवा कॉलेजचा कोणताही प्रश्न विचारा!")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["text"])

    user_prompt = st.chat_input("येथे तुमचा प्रश्न टाईप करा...")
    if user_prompt:
        st.session_state.chat_history.append({"role": "user", "text": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("उत्तर शोधत आहे..."):
                try:
                    response = client.models.generate_content(
                      model="gemini-3.5-flash-lite",
                        contents=user_prompt,
                    )
                    ai_reply = response.text
                    st.markdown(ai_reply)
                    st.session_state.chat_history.append({"role": "assistant", "text": ai_reply})
                except Exception as e:
                    st.error(f"API Key तपासा किंवा इंटरनेट तपासा: {e}")