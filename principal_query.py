import streamlit as st
import json
import os
from datetime import datetime

QUERY_DB = "principal_queries.json"

def load_queries():
    if os.path.exists(QUERY_DB):
        with open(QUERY_DB, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_queries(queries):
    with open(QUERY_DB, "w", encoding="utf-8") as f:
        json.dump(queries, f, ensure_ascii=False, indent=4)

def show_principal_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("🛡️ Direct Message to Principal")
    queries = load_queries()

    # =========================================================
    # १. STUDENT आणि TEACHER साठी: प्रिन्सिपलना प्रश्न पाठवा
    # =========================================================
    if st.session_state.role in ["Student", "Teacher"]:
        st.write("तुमचा कोणताही प्रश्न, समस्या किंवा सूचना थेट प्रिन्सिपलना पाठवा. हा मेसेज इतर कोणालाही दिसणार नाही.")

        with st.container(border=True):
            subject = st.text_input("विषय (Subject):", placeholder="उदा. लायब्ररी पुस्तके / प्रॅक्टिकल लॅब वेळ / तक्रार")
            message = st.text_area("तुमचा संदेश सविस्तर लिहा:", height=120, placeholder="येथे तुमचा प्रश्न लिहा...")
            hide_name = st.checkbox("माझे नाव गुप्त ठेवा (Send Anonymously)")

            if st.button("📩 प्रिन्सिपलना पाठवा", type="primary", use_container_width=True):
                if subject.strip() == "" or message.strip() == "":
                    st.error("कृपया विषय आणि संदेश दोन्ही भरा!")
                else:
                    sender_display = "Anonymous (गुप्त नाव)" if hide_name else f"{st.session_state.username} ({st.session_state.role})"
                    if st.session_state.role == "Student" and not hide_name and st.session_state.get("roll_no"):
                        sender_display += f" - Roll No: {st.session_state.roll_no}"

                    new_q = {
                        "id": datetime.now().strftime("%Y%m%d%H%M%S"),
                        "sender_username": st.session_state.username,
                        "sender_display": sender_display,
                        "subject": subject.strip(),
                        "message": message.strip(),
                        "date": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
                        "reply": ""
                    }
                    queries.insert(0, new_q)
                    save_queries(queries)
                    st.success("✅ तुमचा संदेश यशस्वीरित्या थेट प्रिन्सिपलकडे पाठवला गेला आहे!")
                    st.rerun()

        st.divider()

        # फक्त स्वतः पाठवलेले प्रश्न आणि प्रिन्सिपलचे उत्तर पहा
        my_queries = [q for q in queries if q.get("sender_username") == st.session_state.username]
        st.subheader(f"📬 तुम्ही पाठवलेले प्रश्न ({len(my_queries)})")

        if len(my_queries) == 0:
            st.info("तुम्ही अद्याप प्रिन्सिपलना कोणताही प्रश्न पाठवलेला नाही.")
        else:
            for q in my_queries:
                with st.container(border=True):
                    st.subheader(f"📌 {q['subject']}")
                    st.caption(f"📅 पाठवलेली तारीख: {q['date']}")
                    st.write(f"**तुमचा प्रश्न:** {q['message']}")
                    if q.get("reply"):
                        st.success(f"🎓 **Principal चे उत्तर:** {q['reply']}")
                    else:
                        st.warning("⏳ अद्याप प्रिन्सिपलकडून उत्तर आलेले नाही.")

    # =========================================================
    # २. फक्त PRINCIPAL साठी: सर्व प्रश्न पहा आणि उत्तर (Reply) द्या
    # =========================================================
    elif st.session_state.role == "Principal":
        st.write("येथे विद्यार्थी आणि शिक्षकांनी पाठवलेले सर्व खाजगी प्रश्न व तक्रारी दिसतील.")
        st.divider()

        if len(queries) == 0:
            st.info("सध्या कोणताही नवीन प्रश्न आलेला नाही.")
        else:
            st.subheader(f"📥 आलेले सर्व प्रश्न ({len(queries)})")
            for idx, q in enumerate(queries):
                with st.container(border=True):
                    st.subheader(f"📌 {q['subject']}")
                    st.caption(f"👤 पाठवणारे: **{q['sender_display']}** | 📅 तारीख: {q['date']}")
                    st.write(f"**प्रश्न / संदेश:** {q['message']}")

                    reply_text = st.text_input(
                        "येथे उत्तर टाईप करा (Reply):",
                        value=q.get("reply", ""),
                        key=f"reply_input_{q['id']}"
                    )
                    if st.button("💬 उत्तर पाठवा (Send Reply)", key=f"btn_reply_{q['id']}", type="primary"):
                        queries[idx]["reply"] = reply_text.strip()
                        save_queries(queries)
                        st.success("✅ तुमचे उत्तर पाठवले गेले आहे!")
                        st.rerun()