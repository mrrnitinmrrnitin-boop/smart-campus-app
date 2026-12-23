import streamlit as st
import json
import os

DATA_FILE = "courses_data.json"
VIDEO_FOLDER = "uploaded_videos"

# अपलोड केलेले व्हिडिओ सेव्ह करण्यासाठी फोल्डर
if not os.path.exists(VIDEO_FOLDER):
    os.makedirs(VIDEO_FOLDER)

def load_videos():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_videos(videos):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(videos, f, ensure_ascii=False, indent=4)

def show_course_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    # वरच्या बाजूला टायटल आणि फक्त शिक्षकांसाठी '+' बटण
    head_col1, head_col2 = st.columns([5, 1])
    with head_col1:
        st.header("🎥 Online Course Videos")

    if "show_video_upload" not in st.session_state:
        st.session_state.show_video_upload = False

    # फक्त Teacher आणि Principal ला '+' बटण दिसेल
    if st.session_state.role in ["Teacher", "Principal"]:
        with head_col2:
            st.write("")
            if st.button("➕", help="नवीन व्हिडिओ अपलोड करा", type="primary", use_container_width=True):
                st.session_state.show_video_upload = not st.session_state.show_video_upload

    # '+' बटणावर क्लिक केल्यावर व्हिडिओ अपलोड करण्याचा बॉक्स उघडेल
    if st.session_state.show_video_upload and st.session_state.role in ["Teacher", "Principal"]:
        with st.container(border=True):
            st.subheader("📤 व्हिडिओ अपलोड करा")
            v_title = st.text_input("व्हिडिओचे नाव (Video Title):", placeholder="उदा. Chapter 1 Lecture")
            uploaded_vid = st.file_uploader("तुमचा व्हिडिओ निवडा (MP4, MOV, AVI)", type=["mp4", "mov", "avi", "mkv"])

            col_up, col_close = st.columns(2)
            with col_up:
                if st.button("✅ अपलोड करा", type="primary", use_container_width=True):
                    if v_title.strip() == "":
                        st.error("कृपया व्हिडिओचे नाव टाका!")
                    elif uploaded_vid is None:
                        st.error("कृपया व्हिडिओ फाइल निवडा!")
                    else:
                        saved_path = os.path.join(VIDEO_FOLDER, uploaded_vid.name)
                        with open(saved_path, "wb") as f:
                            f.write(uploaded_vid.getbuffer())

                        videos = load_videos()
                        videos.insert(0, {
                            "title": v_title,
                            "teacher": st.session_state.username,
                            "video_path": saved_path
                        })
                        save_videos(videos)
                        st.session_state.show_video_upload = False
                        st.success("व्हिडिओ अपलोड झाला आहे!")
                        st.rerun()
            with col_close:
                if st.button("❌ बंद करा", use_container_width=True):
                    st.session_state.show_video_upload = False
                    st.rerun()

    st.divider()

    # --- फक्त शिक्षकांनी अपलोड केलेले व्हिडिओ विद्यार्थ्यांना दिसतील ---
    videos = load_videos()
    if len(videos) == 0:
        st.info("सध्या कोणताही व्हिडिओ अपलोड केलेला नाही.")
    else:
        for vid in videos:
            with st.container(border=True):
                st.subheader(f"🎬 {vid['title']}")
                st.caption(f"👨‍🏫 Teacher: **{vid['teacher']}**")
                if os.path.exists(vid["video_path"]):
                    st.video(vid["video_path"])