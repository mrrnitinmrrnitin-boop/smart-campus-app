import streamlit as st
import os
import json
from datetime import datetime

NOTES_FOLDER = "uploaded_notes"
NOTES_DATA_FILE = "notes_registry.json"

if not os.path.exists(NOTES_FOLDER):
    os.makedirs(NOTES_FOLDER)

def load_notes():
    if os.path.exists(NOTES_DATA_FILE):
        with open(NOTES_DATA_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []

def save_notes(notes_list):
    with open(NOTES_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(notes_list, f, ensure_ascii=False, indent=4)

def show_notes_page():
    if st.button("⬅️ डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("📚 Teacher / Student Notes")
    role = st.session_state.get("role", "Student")
    college_code = st.session_state.get("college_code", "")
    username = st.session_state.get("username", "User")

    notes_list = load_notes()

    # फक्त TEACHER साठी नोट्स अपलोड करण्याचा टूल
    if role == "Teacher":
        st.success("👨‍🏫 Teacher Mode: तुम्ही नवीन नोट्स अपलोड करू शकता आणि जुन्या नोट्स डिलीट करू शकता.")
        with st.container(border=True):
            st.subheader("📤 नवीन नोट्स अपलोड करा (Upload Notes)")
            subject = st.text_input("विषयाचे नाव (Subject):", placeholder="उदा. Python / Data Structures")
            title = st.text_input("नोट्सचे शीर्षक (Title):", placeholder="उदा. Unit 1 - Complete Notes")
            uploaded_file = st.file_uploader(
                "फाइल निवडा (PDF, DOCX, PPTX, TXT, Photo):",
                type=["pdf", "docx", "pptx", "txt", "png", "jpg", "jpeg"]
            )

            if st.button("Notes अपलोड करा", type="primary", use_container_width=True):
                if subject.strip() == "" or title.strip() == "" or uploaded_file is None:
                    st.error("⚠️ कृपया विषय, शीर्षक आणि फाइल तिन्ही गोष्टी निवडा!")
                else:
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    safe_filename = f"{ts}_{uploaded_file.name}"
                    file_path = os.path.join(NOTES_FOLDER, safe_filename)

                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    new_note = {
                        "id": ts,
                        "college_code": college_code,
                        "teacher": username,
                        "subject": subject.strip(),
                        "title": title.strip(),
                        "filename": uploaded_file.name,
                        "filepath": file_path,
                        "date": datetime.now().strftime("%d-%m-%Y %I:%M %p")
                    }
                    notes_list.insert(0, new_note)
                    save_notes(notes_list)
                    st.success(f"✅ '{title}' या नोट्स यशस्वीरित्या अपलोड झाल्या आहेत!")
                    st.rerun()
        st.divider()

    # STUDENT साठी फक्त पाहणे आणि डाउनलोड करणे (Upload ऑप्शन दिसणार नाही)
    elif role == "Student":
        st.info("🎓 Student Mode: शिक्षकांनी अपलोड केलेल्या नोट्स खाली पाहू आणि डाउनलोड करू शकता.")

    filtered_notes = [
        n for n in notes_list
        if not college_code or n.get("college_code") == college_code or n.get("college_code") == ""
    ]

    st.subheader("📑 उपलब्ध नोट्स (Available Notes)")

    if not filtered_notes:
        st.warning("सध्या कोणत्याही नोट्स अपलोड केलेल्या नाहीत.")
    else:
        for idx, note in enumerate(filtered_notes):
            with st.container(border=True):
                c1, c2 = st.columns([3.5, 1.5])
                with c1:
                    st.markdown(f"### 📖 {note['title']}")
                    st.write(f"**विषय:** {note['subject']} &nbsp;|&nbsp; **शिक्षक:** {note['teacher']} &nbsp;|&nbsp; **तारीख:** {note['date']}")
                with c2:
                    if os.path.exists(note["filepath"]):
                        with open(note["filepath"], "rb") as file_data:
                            st.download_button(
                                label="⬇️ Download Notes",
                                data=file_data,
                                file_name=note["filename"],
                                key=f"dl_{note['id']}_{idx}",
                                use_container_width=True
                            )
                    else:
                        st.error("फाइल सापडली नाही.")

                    if role == "Teacher":
                        if st.button("🗑️ Delete", key=f"del_{note['id']}_{idx}", use_container_width=True):
                            if os.path.exists(note["filepath"]):
                                os.remove(note["filepath"])
                            notes_list = [n for n in notes_list if n["id"] != note["id"]]
                            save_notes(notes_list)
                            st.rerun()