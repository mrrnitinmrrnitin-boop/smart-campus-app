import streamlit as st
from google import genai
import json

# तुमची API Key येथे जोडली आहे
API_KEY = "AQ.Ab8RN6LE9khrBUn0mAv-NoJZBLhV4ZSODVwb_nPS6p5xJFNnQA"
client = genai.Client(api_key=API_KEY)

def show_exam_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("📝 AI Smart Exam & Quiz Generator")
    st.write("तुमच्या नोट्स किंवा विषय टाका आणि तुम्हाला हवे तसे प्रश्न AI कडून तयार करून परीक्षा द्या!")

    # सुरुवातीचे नमुना प्रश्न
    if "exam_questions" not in st.session_state:
        st.session_state.exam_questions = [
            {
                "question": "Python मध्ये आउटपुट स्क्रीनवर दाखवण्यासाठी कोणते फंक्शन वापरतात?",
                "options": ["echo()", "print()", "printf()", "cout<<"],
                "answer": "print()"
            }
        ]

    # --- AI द्वारे नोट्सवरून प्रश्न तयार करण्याचा विभाग ---
    with st.container(border=True):
        st.subheader("🤖 AI कडून नवीन प्रश्न तयार करा")
        
        notes_input = st.text_area(
            "येथे तुमच्या नोट्स पेस्ट करा किंवा विषयाचे नाव लिहा:",
            height=130,
            placeholder="उदा. C++ मधील Inheritance चे प्रकार आणि माहिती येथे पेस्ट करा..."
        )
        
        col1, col2, col3 = st.columns(3)
        with col1:
            num_questions = st.number_input("किती प्रश्न हवेत?", min_value=1, max_value=20, value=5)
        with col2:
            q_type = st.selectbox("प्रश्नांचा प्रकार निवडा:", ["MCQ (4 पर्याय)", "True / False (चूक की बरोबर)", "Hard / Exam Level MCQ"])
        with col3:
            lang_choice = st.selectbox("भाषा निवडा:", ["English", "Marathi", "Mix (Marathi + English)"])

        if st.button("✨ AI कडून टेस्ट तयार करा", type="primary", use_container_width=True):
            if notes_input.strip() == "":
                st.warning("कृपया आधी नोट्स किंवा विषयाचे नाव टाका!")
            else:
                with st.spinner("AI तुमच्या नोट्स वाचून प्रश्न तयार करत आहे..."):
                    try:
                        prompt = f"""
                        Based on the following notes or topic, generate exactly {num_questions} questions of type '{q_type}' in '{lang_choice}' language.
                        Notes/Topic: {notes_input}

                        Return ONLY a valid JSON array in this exact format without any markdown or extra text:
                        [
                            {{
                                "question": "Question text here",
                                "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
                                "answer": "Exact matching option text here"
                            }}
                        ]
                        (Note: If type is True / False, options should be ["True", "False"]).
                        """
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt,
                        )
                        
                        raw_text = response.text.strip()
                        if raw_text.startswith("```json"):
                            raw_text = raw_text[7:]
                        if raw_text.startswith("```"):
                            raw_text = raw_text[3:]
                        if raw_text.endswith("```"):
                            raw_text = raw_text[:-3]
                            
                        generated_qs = json.loads(raw_text.strip())
                        st.session_state.exam_questions = generated_qs
                        st.success(f"✅ तुमचे {len(generated_qs)} नवीन प्रश्न तयार झाले आहेत! खाली परीक्षा द्या.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"प्रश्न तयार करताना अडचण आली, कृपया पुन्हा प्रयत्न करा: {e}")

    st.divider()

    # --- तयार झालेल्या प्रश्नांची परीक्षा ---
    st.subheader("✍️ तुमची परीक्षा (Test Paper):")
    user_answers = {}

    for i, q in enumerate(st.session_state.exam_questions):
        st.write(f"**प्रश्न {i+1}: {q['question']}**")
        user_answers[i] = st.radio(
            "तुमचा पर्याय निवडा:",
            q["options"],
            key=f"ai_q_{i}",
            index=None
        )
        st.write("")

    if st.button("✅ Exam Submit करा आणि निकाल पहा", type="primary"):
        score = 0
        total = len(st.session_state.exam_questions)
        for i, q in enumerate(st.session_state.exam_questions):
            if user_answers[i] == q["answer"]:
                score += 1
            else:
                st.error(f"प्रश्न {i+1} चुकला! बरोबर उत्तर: **{q['answer']}**")

        st.success(f"🎉 तुमचा एकूण स्कोर: **{total}** पैकी **{score}** गुण!")
        if score == total and total > 0:
            st.balloons()