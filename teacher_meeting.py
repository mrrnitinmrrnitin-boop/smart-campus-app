import streamlit as st
import json
import os
import urllib.parse
from datetime import datetime

MEETING_DB = "teacher_meetings.json"

def load_meetings():
    if os.path.exists(MEETING_DB):
        with open(MEETING_DB, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_meetings(data):
    with open(MEETING_DB, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# =========================================================
# १. PRINCIPAL साठी: मीटिंग मेसेज पाठवा (अ‍ॅपमध्ये + मोबाईल WhatsApp वर)
# =========================================================
def show_principal_meeting_box():
    if st.session_state.role != "Principal":
        return

    with st.expander("📢 Principal Message (फक्त शिक्षकांना मीटिंग संदेश पाठवा)", expanded=False):
        st.write("येथून पाठवलेला संदेश थेट सर्व **Teachers** च्या मोबाईल स्क्रीनवर वरच्या बाजूला दिसेल (Students ना दिसणार नाही).")
        
        c1, c2 = st.columns([2, 1])
        with c1:
            m_title = st.text_input("मीटिंगचा विषय:", placeholder="उदा. Urgent Staff Meeting")
        with c2:
            m_time = st.text_input("वेळ व ठिकाण:", placeholder="उदा. आज दुपारी 3:00 वा. (Staff Room)")
            
        m_msg = st.text_area("संदेश लिहा (Message):", height=90, placeholder="सर्व शिक्षकांनी वेळेवर उपस्थित राहावे...")

        if st.button("📩 Send Principal Message", type="primary", use_container_width=True):
            if m_title.strip() == "" or m_msg.strip() == "":
                st.error("⚠️ कृपया विषय आणि संदेश दोन्ही भरा!")
            else:
                meetings = load_meetings()
                meetings.insert(0, {
                    "id": datetime.now().strftime("%Y%m%d%H%M%S"),
                    "college_code": st.session_state.get("college_code", ""),
                    "principal": st.session_state.username,
                    "title": m_title.strip(),
                    "time": m_time.strip() if m_time.strip() else "लवकरच",
                    "message": m_msg.strip(),
                    "sent_at": datetime.now().strftime("%d-%m-%Y %I:%M %p")
                })
                save_meetings(meetings)
                st.success("✅ Principal Message पाठवला गेला आहे! आता सर्व शिक्षकांच्या स्क्रीनवर हा मेसेज दिसेल.")
                st.rerun()

        # प्रिन्सिपलने पाठवलेले मेसेज व मोबाईल WhatsApp शेअर बटण
        meetings = load_meetings()
        my_ccode = st.session_state.get("college_code", "")
        my_sent = [m for m in meetings if m.get("college_code", "") == my_ccode]

        if my_sent:
            st.divider()
            st.write("**पाठवलेले Principal Messages:**")
            for m in my_sent:
                col_txt, col_act = st.columns([4, 1.5])
                with col_txt:
                    st.info(f"🔔 **Principal Message: {m['title']}** | 🕒 {m['time']}\n\n{m['message']}")
                with col_act:
                    # मोबाईलच्या WhatsApp वर थेट पाठवण्याची लिंक
                    wa_text = urllib.parse.quote(f"🔔 *Principal Message*\n📌 *{m['title']}*\n🕒 वेळ: {m['time']}\n📝 {m['message']}")
                    st.link_button("📲 WhatsApp वर पाठवा", f"https://whatsapp.com{wa_text}", use_container_width=True)
                    if st.button("🗑️ Delete", key=f"del_pm_{m['id']}", use_container_width=True):
                        all_m = [item for item in meetings if item["id"] != m["id"]]
                        save_meetings(all_m)
                        st.rerun()

# =========================================================
# २. TEACHER साठी: मोबाईलच्या स्क्रीनवर अगदी वर 'Principal Message' दिसेल
# =========================================================
def show_teacher_meeting_banner():
    if st.session_state.role != "Teacher":
        return

    meetings = load_meetings()
    t_ccode = st.session_state.get("college_code", "")
    relevant_meetings = [m for m in meetings if m.get("college_code", "") == t_ccode]

    if relevant_meetings:
        latest = relevant_meetings[0]
        # मोबाईल नोटिफिकेशनसारखा तात्काळ पॉप-अप अलर्ट
        st.toast(f"🔔 Principal Message: {latest['title']} ({latest['time']})", icon="📢")

        # मोबाईल स्क्रीनच्या अगदी वर ठळक नोटिफिकेशन बॉक्स
        st.markdown(
            f"""
            <div style='background: linear-gradient(90deg, #b91c1c, #dc2626); color: white; padding: 14px 18px; border-radius: 12px; margin-bottom: 14px; box-shadow: 0 4px 12px rgba(220,38,38,0.35); border-left: 6px solid #fef08a;'>
                <div style='font-size: 13px; text-transform: uppercase; letter-spacing: 1px; color: #fef08a; font-weight: bold;'>🔔 Principal Message (फक्त शिक्षकांसाठी)</div>
                <div style='font-size: 18px; font-weight: bold; margin: 4px 0;'>📌 {latest['title']} — 🕒 {latest['time']}</div>
                <div style='font-size: 15px; margin-top: 4px;'>{latest['message']}</div>
                <div style='font-size: 12px; opacity: 0.85; margin-top: 6px;'>👨‍🎓 Principal: {latest['principal']} | 🕒 {latest['sent_at']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )