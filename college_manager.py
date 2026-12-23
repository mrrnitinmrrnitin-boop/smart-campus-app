import streamlit as st
import json
import os

COLLEGES_FILE = "colleges_registry.json"

def load_colleges():
    if os.path.exists(COLLEGES_FILE):
        with open(COLLEGES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_colleges(data):
    with open(COLLEGES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def get_college_by_code(code):
    colleges = load_colleges()
    clean_code = code.strip().upper()
    if clean_code in colleges:
        return clean_code, colleges[clean_code]["college_name"]
    return None, None

def get_principal_college(principal_username):
    colleges = load_colleges()
    for code, info in colleges.items():
        if info.get("principal", "").lower() == principal_username.strip().lower():
            return code, info["college_name"]
    return "", ""

def show_principal_college_setup():
    colleges = load_colleges()
    current_code, current_name = get_principal_college(st.session_state.username)

    with st.expander("🏛️ College Setup (कॉलेजचे नाव आणि कोड सेट करा)", expanded=(current_code == "")):
        st.write("येथे तुमच्या कॉलेजचे नाव आणि एक खास **College Code** तयार करा. हा कोड तुमच्या कॉलेजच्या सर्व विद्यार्थी आणि शिक्षकांना द्या.")
        
        c1, c2 = st.columns(2)
        with c1:
            c_name = st.text_input(
                "कॉलेजचे पूर्ण नाव (College Name):",
                value=current_name,
                placeholder="उदा. Rajarshi Shahu College"
            )
        with c2:
            c_code = st.text_input(
                "कॉलेजचा खास कोड (Secret College Code):",
                value=current_code,
                placeholder="उदा. SHAHU2026"
            )

        if st.button("💾 College Name & Code Save करा", type="primary"):
            clean_name = c_name.strip()
            clean_code = c_code.strip().upper()

            if clean_name == "" or clean_code == "":
                st.error("⚠️ कृपया कॉलेजचे नाव आणि कोड दोन्ही भरा!")
            elif clean_code in colleges and colleges[clean_code]["principal"].lower() != st.session_state.username.strip().lower():
                st.error("❌ हा College Code आधीच दुसऱ्या कॉलेजने वापरला आहे! कृपया दुसरा युनिक कोड निवडा.")
            else:
                # जर प्रिन्सिपलने जुना कोड बदलला असेल तर जुनी नोंद काढून नवीन अपडेट करा
                if current_code and current_code != clean_code and current_code in colleges:
                    del colleges[current_code]

                colleges[clean_code] = {
                    "college_name": clean_name,
                    "principal": st.session_state.username.strip()
                }
                save_colleges(colleges)

                st.session_state.college_code = clean_code
                st.session_state.college_name = clean_name
                st.query_params["ccode"] = clean_code
                st.query_params["cname"] = clean_name

                st.success(f"✅ अभिनंदन! **{clean_name}** साठी कोड **`{clean_code}`** सेव्ह झाला आहे! आता विद्यार्थी आणि शिक्षक या कोडने तुमच्या कॉलेजशी जोडू शकतात.")
                st.rerun()