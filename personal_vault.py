import streamlit as st
import json
import os
from datetime import datetime

VAULT_SECRET_CODE = "876791"

LOGIN_LOG_FILE = "login_history.json"
VAULT_DB_FILE = "personal_vault_data.json"
VAULT_FOLDER = "personal_files"

if not os.path.exists(VAULT_FOLDER):
    os.makedirs(VAULT_FOLDER)

# --- लॉगिन रेकॉर्ड (नाव, रोल, रोल नंबर आणि Face Photo सह) सेव्ह करणे ---
def record_login(username, role, roll_no="", face_path=""):
    logs = []
    if os.path.exists(LOGIN_LOG_FILE):
        with open(LOGIN_LOG_FILE, "r", encoding="utf-8") as f:
            logs = json.load(f)
    
    logs.insert(0, {
        "name": username,
        "role": role,
        "roll_no": roll_no if roll_no else "-",
        "face_path": face_path,
        "time": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
    })
    with open(LOGIN_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=4)

def load_login_logs():
    if os.path.exists(LOGIN_LOG_FILE):
        with open(LOGIN_LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_login_logs(logs):
    with open(LOGIN_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=4)

# --- वैयक्तिक डेटा (Personal Storage) सेव्ह आणि लोड करणे ---
def load_vault_data():
    if os.path.exists(VAULT_DB_FILE):
        with open(VAULT_DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_vault_data(data):
    with open(VAULT_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def show_vault_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.vault_unlocked = False
        st.session_state.current_page = "Dashboard"
        st.rerun()

    if "vault_unlocked" not in st.session_state:
        st.session_state.vault_unlocked = False

    # =========================================================
    # Store All Data उघडण्यासाठी पासकोड लॉक (876791)
    # =========================================================
    if not st.session_state.vault_unlocked:
        st.header("🔐 Store All Data — Security Lock")
        st.write("हा सुरक्षित विभाग उघडण्यासाठी कृपया पासकोड टाका:")

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            with st.container(border=True):
                code_input = st.text_input("Access Code टाका:", type="password", placeholder="Enter Secret Code...")
                if st.button("🔓 Open All Data", type="primary", use_container_width=True):
                    if code_input == VAULT_SECRET_CODE:
                        st.session_state.vault_unlocked = True
                        st.rerun()
                    else:
                        st.error("❌ चुकीचा पासकोड! कृपया बरोबर कोड टाका.")
        return

    # =========================================================
    # पासकोड बरोबर टाकल्यावर आतील सर्व डेटा आणि Delete बटणे
    # =========================================================
    top1, top2 = st.columns([4, 1])
    with top1:
        st.header("🔒 Store All Data & Login Records")
    with top2:
        if st.button("🔒 Lock करा"):
            st.session_state.vault_unlocked = False
            st.rerun()

    tab_logs, tab_personal = st.tabs(["📋 कोणी-कोणी Login केले (Login History)", "🔐 माझा वैयक्तिक डेटा (Personal Storage)"])

    # --- TAB 1: Login History (Face Photo + नाव + रोल + Delete बटण) ---
    with tab_logs:
        logs = load_login_logs()
        
        c_head, c_del_all = st.columns([4, 1.5])
        with c_head:
            st.subheader(f"👥 लॉगिन केलेल्या सर्वांची यादी ({len(logs)})")
        with c_del_all:
            if len(logs) > 0:
                if st.button("🗑️ सर्व History Delete करा", type="secondary", use_container_width=True):
                    save_login_logs([])
                    st.success("सर्व लॉगिन रेकॉर्ड डिलीट केले गेले!")
                    st.rerun()

        if len(logs) == 0:
            st.info("अद्याप कोणाचेही लॉगिन रेकॉर्ड उपलब्ध नाही.")
        else:
            for idx, entry in enumerate(logs):
                with st.container(border=True):
                    col_face, col_info, col_btn = st.columns([1, 4, 1])
                    with col_face:
                        if entry.get("face_path") and os.path.exists(entry["face_path"]):
                            st.image(entry["face_path"], width=75)
                        else:
                            st.write("👤")
                    with col_info:
                        st.write(f"**👤 नाव:** {entry['name']}  |  **🎭 रोल:** {entry['role']}  |  **🔢 Roll No:** {entry['roll_no']}")
                        st.caption(f"🕒 वेळ व तारीख: {entry['time']}")
                    with col_btn:
                        if st.button("🗑️ Delete", key=f"del_log_{idx}", use_container_width=True):
                            if entry.get("face_path") and os.path.exists(entry["face_path"]):
                                try:
                                    os.remove(entry["face_path"])
                                except Exception:
                                    pass
                            logs.pop(idx)
                            save_login_logs(logs)
                            st.rerun()

    # --- TAB 2: Personal Storage (प्रत्येक डेटापुढे Delete पर्याय) ---
    with tab_personal:
        user_key = f"{st.session_state.role}_{st.session_state.username}"
        st.subheader(f"🔐 {st.session_state.username} यांचा वैयक्तिक डेटा")

        vault_data = load_vault_data()
        user_items = vault_data.get(user_key, [])

        with st.expander("➕ नवीन वैयक्तिक नोट किंवा फाइल सेव्ह करा", expanded=False):
            item_title = st.text_input("शीर्षक (Title):", placeholder="उदा. माझे महत्त्वाचे पासवर्ड / प्रोजेक्ट कल्पना")
            item_note = st.text_area("माहिती / नोट्स लिहा:", height=100, placeholder="येथे तुमची वैयक्तिक माहिती लिहा...")
            item_file = st.file_uploader("वैयक्तिक फाइल जोडा (ऐच्छिक - PDF, Photo, Doc):")

            if st.button("💾 वैयक्तिक डेटा सेव्ह करा", type="primary", use_container_width=True):
                if item_title.strip() == "":
                    st.error("कृपया शीर्षक (Title) नक्की टाका!")
                else:
                    saved_file_path = ""
                    saved_file_name = ""
                    if item_file is not None:
                        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                        saved_file_name = item_file.name
                        saved_file_path = os.path.join(VAULT_FOLDER, f"{ts}_{item_file.name}")
                        with open(saved_file_path, "wb") as f:
                            f.write(item_file.getbuffer())

                    user_items.insert(0, {
                        "title": item_title.strip(),
                        "note": item_note.strip(),
                        "date": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
                        "file_name": saved_file_name,
                        "file_path": saved_file_path
                    })
                    vault_data[user_key] = user_items
                    save_vault_data(vault_data)
                    st.success("✅ तुमचा वैयक्तिक डेटा सुरक्षित सेव्ह झाला आहे!")
                    st.rerun()

        st.divider()

        if len(user_items) == 0:
            st.info("तुमच्या वैयक्तिक व्हॉल्टमध्ये अद्याप कोणताही डेटा सेव्ह केलेला नाही.")
        else:
            for idx, item in enumerate(user_items):
                with st.container(border=True):
                    c_data, c_action = st.columns([5, 1.2])
                    with c_data:
                        st.subheader(f"📌 {item['title']}")
                        st.caption(f"📅 सेव्ह केलेली तारीख: {item['date']}")
                        if item.get("note"):
                            st.write(item["note"])
                        if item.get("file_path") and os.path.exists(item["file_path"]):
                            with open(item["file_path"], "rb") as fb:
                                st.download_button(
                                    label=f"⬇️ Download ({item['file_name']})",
                                    data=fb,
                                    file_name=item["file_name"],
                                    key=f"vault_dl_{idx}"
                                )
                    with c_action:
                        st.write("")
                        if st.button("🗑️ Delete", key=f"del_vault_{idx}", use_container_width=True):
                            if item.get("file_path") and os.path.exists(item["file_path"]):
                                try:
                                    os.remove(item["file_path"])
                                except Exception:
                                    pass
                            user_items.pop(idx)
                            vault_data[user_key] = user_items
                            save_vault_data(vault_data)
                            st.rerun()