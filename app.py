import streamlit as st
import os
from datetime import datetime
import college_manager
import teacher_meeting
import ai_chat
import exam
import online_course
import attendance
import notes
import principal_query
import lab_program
import personal_vault

st.set_page_config(page_title="Smart Campus App", page_icon="🎓", layout="wide")

ROLE_PASSWORDS = {
    "Student": "11111",
    "Teacher": "99999",
    "Principal": "33333"
}

FACE_FOLDER = "user_faces"
if not os.path.exists(FACE_FOLDER):
    os.makedirs(FACE_FOLDER)

query_params = st.query_params

if "logged_in" not in st.session_state:
    if "user" in query_params and "role" in query_params:
        st.session_state.logged_in = True
        st.session_state.username = query_params["user"]
        st.session_state.role = query_params["role"]
        st.session_state.roll_no = query_params.get("roll", "")
        st.session_state.face_path = query_params.get("face", "")
        st.session_state.college_code = query_params.get("ccode", "")
        st.session_state.college_name = query_params.get("cname", "")
    else:
        st.session_state.logged_in = False
        st.session_state.role = ""
        st.session_state.username = ""
        st.session_state.roll_no = ""
        st.session_state.face_path = ""
        st.session_state.college_code = ""
        st.session_state.college_name = ""

if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

# --- STEP 1: LOGIN PAGE ---
if not st.session_state.logged_in:
    st.title("🎓 Smart Campus Portal - Login")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.container(border=True):
            role = st.selectbox("१. तुम्ही कोण आहात? (Select Role)", ["Student", "Teacher", "Principal"])
            
            entered_college_code = ""
            if role in ["Student", "Teacher"]:
                entered_college_code = st.text_input(
                    "२. तुमच्या कॉलेजचा कोड टाका (College Code):",
                    placeholder="उदा. SHAHU2026 (प्रिन्सिपलनी दिलेला कोड)"
                )

            username = st.text_input("३. तुमचे नाव टाका (Username)")
            
            roll_no = ""
            if role == "Student":
                roll_no = st.text_input("४. तुमचा रोल नंबर टाका (Roll Number)", placeholder="उदा. 15")
                
            password = st.text_input("५. पासवर्ड टाका (Password)", type="password")
            
            st.write("**६. तुमचा चेहरा कॅप्चर करा (Capture Face):**")
            face_photo = st.camera_input("कॅमेऱ्यासमोर पाहून फोटो क्लिक करा")
            
            if st.button("Login करा", type="primary", use_container_width=True):
                if username.strip() == "" or password == "":
                    st.error("कृपया नाव आणि पासवर्ड दोन्ही टाका!")
                elif role == "Student" and roll_no.strip() == "":
                    st.error("कृपया तुमचा रोल नंबर टाका!")
                elif password != ROLE_PASSWORDS[role]:
                    st.error(f"❌ {role} साठी चुकीचा पासवर्ड! कृपया योग्य पासवर्ड टाका.")
                elif face_photo is None:
                    st.error("📸 कृपया लॉगिन पूर्ण करण्यासाठी तुमचा Face Photo क्लिक करा!")
                else:
                    clean_user = username.strip()
                    clean_roll = roll_no.strip()
                    valid_ccode = ""
                    valid_cname = ""

                    if role in ["Student", "Teacher"]:
                        if entered_college_code.strip() == "":
                            st.error("⚠️ कृपया तुमच्या कॉलेजचा कोड (College Code) टाका!")
                            st.stop()
                        found_code, found_name = college_manager.get_college_by_code(entered_college_code)
                        if not found_code:
                            st.error("❌ चुकीचा College Code! असा कोणताही कॉलेज कोड नोंदवलेला नाही.")
                            st.stop()
                        valid_ccode = found_code
                        valid_cname = found_name
                    else:
                        valid_ccode, valid_cname = college_manager.get_principal_college(clean_user)

                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    face_filename = f"{ts}_{clean_user.replace(' ', '_')}.jpg"
                    saved_face_path = os.path.join(FACE_FOLDER, face_filename)
                    with open(saved_face_path, "wb") as f:
                        f.write(face_photo.getbuffer())

                    st.session_state.logged_in = True
                    st.session_state.role = role
                    st.session_state.username = clean_user
                    st.session_state.roll_no = clean_roll
                    st.session_state.face_path = saved_face_path
                    st.session_state.college_code = valid_ccode
                    st.session_state.college_name = valid_cname
                    st.session_state.current_page = "Dashboard"
                    
                    st.query_params["user"] = clean_user
                    st.query_params["role"] = role
                    st.query_params["face"] = saved_face_path
                    if clean_roll:
                        st.query_params["roll"] = clean_roll
                    if valid_ccode:
                        st.query_params["ccode"] = valid_ccode
                        st.query_params["cname"] = valid_cname

                    display_user_with_college = f"{clean_user} [{valid_cname}]" if valid_cname else clean_user
                    personal_vault.record_login(display_user_with_college, role, clean_roll, saved_face_path)
                    st.rerun()

# --- STEP 2: MAIN APPLICATION ---
else:
    if st.session_state.role == "Teacher":
        teacher_meeting.show_teacher_meeting_banner()

    if st.session_state.get("college_name"):
        st.markdown(
            f"<div style='background-color:#1e3a8a; color:white; padding:10px 18px; border-radius:8px; margin-bottom:10px; font-size:20px; font-weight:bold;'>🏛️ {st.session_state.college_name} &nbsp; <span style='font-size:13px; background:rgba(255,255,255,0.2); padding:3px 8px; border-radius:5px;'>Code: {st.session_state.college_code}</span></div>",
            unsafe_allow_html=True
        )

    top_img, top_col1, top_col2 = st.columns([0.8, 3.5, 1])
    with top_img:
        if st.session_state.get("face_path") and os.path.exists(st.session_state.face_path):
            st.image(st.session_state.face_path, width=70)
    with top_col1:
        st.title(f"👋 स्वागत आहे, {st.session_state.username}!")
        if st.session_state.role == "Student":
            st.caption(f"तुमचा रोल: **{st.session_state.role}** | रोल नंबर: **{st.session_state.roll_no}**")
        else:
            st.caption(f"तुमचा रोल: **{st.session_state.role}**")
    with top_col2:
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.vault_unlocked = False
            st.session_state.roll_no = ""
            st.session_state.face_path = ""
            st.session_state.college_code = ""
            st.session_state.college_name = ""
            st.session_state.current_page = "Dashboard"
            st.query_params.clear()
            st.rerun()

    if st.session_state.role == "Principal":
        college_manager.show_principal_college_setup()
        teacher_meeting.show_principal_meeting_box()

    st.divider()

    # सर्व ८ विभागांचे पेज राउटिंग
    if st.session_state.current_page == "AI":
        ai_chat.show_ai_page()

    elif st.session_state.current_page == "Exam":
        exam.show_exam_page()

    elif st.session_state.current_page == "Course":
        online_course.show_course_page()

    elif st.session_state.current_page == "Attendance":
        attendance.show_attendance_page()

    elif st.session_state.current_page == "Notes":
        notes.show_notes_page()

    elif st.session_state.current_page == "Principal":
        principal_query.show_principal_page()

    elif st.session_state.current_page == "Lab":
        lab_program.show_lab_page()

    elif st.session_state.current_page == "Vault":
        personal_vault.show_vault_page()

    elif st.session_state.current_page == "Dashboard":
        col1, col2, col3 = st.columns(3)
        with col1:
            with st.container(border=True):
                st.subheader("🤖 AI Assistant")
                st.write("अभ्यासातील शंका आणि प्रश्नांची उत्तरे.")
                if st.button("AI उघडा", key="btn_ai", use_container_width=True):
                    st.session_state.current_page = "AI"
                    st.rerun()

        with col2:
            with st.container(border=True):
                st.subheader("📝 Exam")
                st.write("ऑनलाइन टेस्ट आणि MCQ क्विझ.")
                if st.button("Exam उघडा", key="btn_exam", use_container_width=True):
                    st.session_state.current_page = "Exam"
                    st.rerun()

        with col3:
            with st.container(border=True):
                st.subheader("🎥 Online Course")
                st.write("व्हिडिओ लेक्चर्स आणि कोर्सेस.")
                if st.button("Course पहा", key="btn_course", use_container_width=True):
                    st.session_state.current_page = "Course"
                    st.rerun()

        col4, col5, col6 = st.columns(3)
        with col4:
            with st.container(border=True):
                st.subheader("📅 Attendance")
                st.write("दैनंदिन हजेरी आणि रेकॉर्ड.")
                if st.button("Attendance पहा", key="btn_att", use_container_width=True):
                    st.session_state.current_page = "Attendance"
                    st.rerun()

        with col5:
            with st.container(border=True):
                st.subheader("📚 Teacher / Student Notes")
                st.write("सर्व विषयांच्या नोट्स आणि अभ्यास साहित्य.")
                if st.button("Notes पहा", key="btn_notes", use_container_width=True):
                    st.session_state.current_page = "Notes"
                    st.rerun()