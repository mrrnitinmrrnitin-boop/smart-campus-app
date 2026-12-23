import streamlit as st
import json
import os
import pandas as pd
from datetime import date, datetime

ATT_FILE = "attendance_data.json"

def load_attendance():
    if os.path.exists(ATT_FILE):
        with open(ATT_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
            if isinstance(raw, dict):
                converted = []
                for d_key, val in raw.items():
                    converted.append({
                        "date": d_key,
                        "subject": "General",
                        "teacher": val.get("teacher", "Teacher"),
                        "records": val.get("records", {})
                    })
                return converted
            return raw
    return []

def save_attendance(data_list):
    with open(ATT_FILE, "w", encoding="utf-8") as f:
        json.dump(data_list, f, ensure_ascii=False, indent=4)

def format_date_slash(iso_date_str):
    try:
        dt = datetime.strptime(iso_date_str, "%Y-%m-%d")
        return dt.strftime("%d/%m/%Y")
    except Exception:
        return iso_date_str

def get_month_label(iso_date_str):
    try:
        dt = datetime.strptime(iso_date_str, "%Y-%m-%d")
        return dt.strftime("%B %Y")
    except Exception:
        return iso_date_str[:7]

def show_attendance_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("📅 Unlimited Teachers & Multiple Subjects Attendance")
    att_list = load_attendance()

    # =========================================================
    # १. MULTIPLE TEACHERS आणि PRINCIPAL साठी
    # =========================================================
    if st.session_state.role in ["Teacher", "Principal"]:
        tab_mark, tab_monthly = st.tabs(["✍️ विषयानुसार हजेरी लावा (Mark Attendance)", "📊 १ महिन्याचा पूर्ण रेकॉर्ड (Monthly Report)"])

        # --- TAB 1: कोणताही शिक्षक कितीही विषयांची स्वतंत्र हजेरी लावू शकेल ---
        with tab_mark:
            current_teacher = st.session_state.username.strip()
            st.info(f"👨‍🏫 लॉगिन शिक्षक: **{current_teacher}** — तुमचा विषय टाका आणि हजेरी सेव्ह करा (कितीही शिक्षक व विषय जोडू शकता).")
            
            # आधी वापरलेले विषय सुचवण्यासाठी
            existing_subs = sorted(list(set(e["subject"] for e in att_list if e.get("subject"))))
            
            c_sub, c_d, c_s, c_e = st.columns([2, 1.5, 1.2, 1.2])
            with c_sub:
                subject_name = st.text_input(
                    "तुमचा विषय टाका (Subject Name):",
                    placeholder="उदा. Math, Fundamental, English, Physics..."
                )
                if existing_subs:
                    st.caption("आधी जोडलेले विषय: " + ", ".join(existing_subs))
            with c_d:
                selected_date = str(st.date_input("तारीख निवडा:", value=date.today()))
            with c_s:
                start_roll = st.number_input("सुरुवात Roll:", min_value=1, max_value=1000, value=1)
            with c_e:
                end_roll = st.number_input("शेवट Roll:", min_value=1, max_value=1000, value=10)

            clean_sub = subject_name.strip()

            if start_roll > end_roll:
                st.error("सुरुवातीचा नंबर शेवटच्या नंबरपेक्षा लहान असावा!")
            else:
                st.divider()
                display_sub = clean_sub if clean_sub else "Subject"
                st.write(f"**विषय: {display_sub} | शिक्षक: {current_teacher} | तारीख: {format_date_slash(selected_date)}**")

                existing_records = {}
                for entry in att_list:
                    if (
                        entry["date"] == selected_date
                        and entry["subject"].lower() == clean_sub.lower()
                        and entry.get("teacher", "").lower() == current_teacher.lower()
                    ):
                        existing_records = entry.get("records", {})
                        break

                current_records = {}
                for roll in range(int(start_roll), int(end_roll) + 1):
                    roll_str = str(roll)
                    default_idx = 1 if existing_records.get(roll_str) == "Absent" else 0

                    c1, c2, c3 = st.columns([1.5, 2.5, 2])
                    with c1:
                        st.write(f"**Roll No: {roll}**")
                    with c2:
                        status = st.radio(
                            f"Status_{roll}",
                            ["Present", "Absent"],
                            index=default_idx,
                            horizontal=True,
                            label_visibility="collapsed",
                            key=f"att_{selected_date}_{clean_sub}_{current_teacher}_{roll}"
                        )
                        current_records[roll_str] = status
                    with c3:
                        if status == "Present":
                            st.success("🟢 Present")
                        else:
                            st.error("🔴 Absent")

                st.write("")
                if st.button("💾 या विषयाची Attendance Save करा", type="primary", use_container_width=True):
                    if clean_sub == "":
                        st.error("⚠️ कृपया आधी तुमच्या विषयाचे नाव (Subject Name) टाका!")
                    else:
                        updated = False
                        for idx, entry in enumerate(att_list):
                            if (
                                entry["date"] == selected_date
                                and entry["subject"].lower() == clean_sub.lower()
                                and entry.get("teacher", "").lower() == current_teacher.lower()
                            ):
                                att_list[idx] = {
                                    "date": selected_date,
                                    "subject": clean_sub,
                                    "teacher": current_teacher,
                                    "records": current_records
                                }
                                updated = True
                                break
                        if not updated:
                            att_list.append({
                                "date": selected_date,
                                "subject": clean_sub,
                                "teacher": current_teacher,
                                "records": current_records
                            })

                        save_attendance(att_list)
                        st.success(f"✅ **{clean_sub}** ({current_teacher}) ची {format_date_slash(selected_date)} ची हजेरी स्वतंत्रपणे सेव्ह झाली आहे!")

        # --- TAB 2: १ महिन्याचा पूर्ण तक्ता (Multiple Teachers व Multiple Subjects फिल्टरसह) ---
        with tab_monthly:
            if not att_list:
                st.info("अद्याप कोणतीही हजेरी सेव्ह केलेली नाही.")
            else:
                months_map = {}
                for entry in sorted(att_list, key=lambda x: x["date"]):
                    m_key = entry["date"][:7]
                    months_map[m_key] = get_month_label(entry["date"])

                selected_m_key = st.selectbox(
                    "महिना निवडा (Select Month):",
                    options=list(months_map.keys())[::-1],
                    format_func=lambda x: months_map[x]
                )

                month_entries = [e for e in att_list if e["date"].startswith(selected_m_key)]
                all_subjects = sorted(list(set(e["subject"] for e in month_entries)))
                all_teachers = sorted(list(set(e.get("teacher", "Teacher") for e in month_entries)))

                col_f_sub, col_f_teach = st.columns(2)
                with col_f_sub:
                    selected_subs = st.multiselect("विषय निवडा (Multiple Subjects):", options=all_subjects, default=all_subjects)
                with col_f_teach:
                    selected_teachs = st.multiselect("शिक्षक निवडा (Multiple Teachers):", options=all_teachers, default=all_teachers)

                filtered_entries = [
                    e for e in month_entries
                    if e["subject"] in selected_subs and e.get("teacher", "Teacher") in selected_teachs
                ]
                filtered_entries = sorted(filtered_entries, key=lambda x: (x["date"], x["subject"]))

                if not filtered_entries:
                    st.warning("निवडलेल्या फिल्टरसाठी कोणतीही हजेरी आढळली नाही.")
                else:
                    all_rolls = set()
                    for e in filtered_entries:
                        all_rolls.update(e.get("records", {}).keys())
                    sorted_rolls = sorted(list(all_rolls), key=lambda x: int(x) if x.isdigit() else 9999)

                    table_rows = []
                    for r in sorted_rolls:
                        row_dict = {"Roll No": r}
                        p_cnt = 0
                        t_cnt = 0
                        for e in filtered_entries:
                            col_header = f"{e['subject']} - {e.get('teacher', '')} ({format_date_slash(e['date'])})"
                            val = e.get("records", {}).get(r, "-")
                            if val == "Present":
                                row_dict[col_header] = "🟢 P"
                                p_cnt += 1
                                t_cnt += 1
                            elif val == "Absent":
                                row_dict[col_header] = "🔴 A"
                                t_cnt += 1
                            else:
                                row_dict[col_header] = "-"
                        row_dict["Total Present"] = f"{p_cnt}/{t_cnt}"
                        row_dict["Percentage"] = f"{(p_cnt/t_cnt*100):.1f}%" if t_cnt > 0 else "0%"
                        table_rows.append(row_dict)

                    df_month = pd.DataFrame(table_rows)