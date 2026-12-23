import streamlit as st
import json
import os
import io
import contextlib
import subprocess
import tempfile
from google import genai

# C++ कोड ऑनलाइन/बॅकअप चालवण्यासाठी तुमची API Key
API_KEY = "AQ.Ab8RN6LE9khrBUn0mAv-NoJZBLhV4ZSODVwb_nPS6p5xJFNnQA"
client = genai.Client(api_key=API_KEY)

LAB_DB = "lab_programs.json"

def load_programs():
    if os.path.exists(LAB_DB):
        with open(LAB_DB, "r", encoding="utf-8") as f:
            return json.load(f)
    return [
        {
            "language": "Python",
            "title": "1. Addition of Two Numbers (Python)",
            "teacher": "Prof. Sharma",
            "code": "a = 10\nb = 20\nprint('Sum =', a + b)",
            "output": "Sum = 30"
        },
        {
            "language": "C++",
            "title": "1. Addition of Two Numbers (C++)",
            "teacher": "Prof. Patil",
            "code": "#include <iostream>\nusing namespace std;\n\nint main() {\n    int a = 10, b = 20;\n    cout << \"Sum = \" << a + b;\n    return 0;\n}",
            "output": "Sum = 30"
        }
    ]

def save_programs(data):
    with open(LAB_DB, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def show_lab_page():
    if st.button("⬅️ मुख्य डॅशबोर्डवर परत जा"):
        st.session_state.current_page = "Dashboard"
        st.rerun()

    st.header("💻 Lab Course Program")
    st.write("खालीलपैकी एक भाषा निवडा (Choose Language):")

    if "selected_lab" not in st.session_state:
        st.session_state.selected_lab = "Python"

    # --- दोन मोठे पर्याय: Python आणि C++ ---
    opt1, opt2 = st.columns(2)
    with opt1:
        if st.button("🐍 Python", type="primary" if st.session_state.selected_lab == "Python" else "secondary", use_container_width=True):
            st.session_state.selected_lab = "Python"
            st.rerun()
    with opt2:
        if st.button("🔵 C++", type="primary" if st.session_state.selected_lab == "C++" else "secondary", use_container_width=True):
            st.session_state.selected_lab = "C++"
            st.rerun()

    st.divider()
    current_lang = st.session_state.selected_lab
    programs = load_programs()

    # --- शिक्षकांसाठी निवडलेल्या भाषेचा नवीन प्रोग्रॅम जोडण्याचा पर्याय ---
    if st.session_state.role in ["Teacher", "Principal"]:
        with st.expander(f"➕ नवीन {current_lang} Program जोडा (फक्त शिक्षकांसाठी)"):
            prog_title = st.text_input("प्रोग्रॅमचे नाव (Title):", placeholder=f"उदा. {current_lang} Factorial Program")
            prog_code = st.text_area("कोड टाका (Code):", height=140)
            prog_output = st.text_area("अपेक्षित आउटपुट (Output):", height=70)

            if st.button(f"✅ {current_lang} Program Save करा", type="primary"):
                if prog_title.strip() and prog_code.strip():
                    programs.append({
                        "language": current_lang,
                        "title": prog_title.strip(),
                        "teacher": st.session_state.username,
                        "code": prog_code,
                        "output": prog_output.strip()
                    })
                    save_programs(programs)
                    st.success("प्रोग्रॅम सेव्ह झाला आहे!")
                    st.rerun()
                else:
                    st.error("कृपया नाव आणि कोड दोन्ही भरा.")

    # =========================================================
    # जर PYTHON निवडले असेल तर: Python Compiler + Programs
    # =========================================================
    if current_lang == "Python":
        st.subheader("🐍 Python Live Compiler (कोड लिहा आणि Run करा)")
        py_code = st.text_area(
            "येथे Python कोड लिहा:",
            value="for i in range(1, 6):\n    print('Number:', i)",
            height=160,
            key="py_editor"
        )
        if st.button("▶️ Run Python Code", type="primary"):
            out_buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(out_buf):
                    exec(py_code, {})
                res = out_buf.getvalue()
                st.success("✅ Output:")
                st.code(res if res else "(कोणतेही आउटपुट प्रिंट झाले नाही)", language="text")
            except Exception as e:
                st.error(f"❌ Python Error:\n{e}")

    # =========================================================
    # जर C++ निवडले असेल तर: C++ Compiler + Programs
    # =========================================================
    elif current_lang == "C++":
        st.subheader("🔵 C++ Live Compiler (कोड लिहा आणि Run करा)")
        cpp_code = st.text_area(
            "येथे C++ कोड लिहा:",
            value='#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello from C++ Lab!" << endl;\n    return 0;\n}',
            height=180,
            key="cpp_editor"
        )
        cpp_input = st.text_input("जर कोडमध्ये cin (User Input) असेल तर येथे व्हॅल्यू टाका (ऐच्छिक):", placeholder="उदा. 5 10")

        if st.button("▶️ Run C++ Code", type="primary"):
            with st.spinner("C++ कोड Compile आणि Run होत आहे..."):
                # आधी कॉम्प्युटरमध्ये g++ असल्यास त्याने रन करण्याचा प्रयत्न करा
                ran_locally = False
                try:
                    with tempfile.TemporaryDirectory() as tmpdir:
                        src_file = os.path.join(tmpdir, "main.cpp")
                        exe_file = os.path.join(tmpdir, "main.exe")
                        with open(src_file, "w", encoding="utf-8") as f:
                            f.write(cpp_code)
                        comp = subprocess.run(["g++", src_file, "-o", exe_file], capture_output=True, text=True, timeout=10)
                        if comp.returncode == 0:
                            run_res = subprocess.run([exe_file], input=cpp_input, capture_output=True, text=True, timeout=10)
                            st.success("✅ C++ Output:")
                            st.code(run_res.stdout if run_res.stdout else "(कोणतेही आउटपुट प्रिंट झाले नाही)", language="text")
                            ran_locally = True
                        else:
                            st.error(f"❌ C++ Compilation Error:\n{comp.stderr}")
                            ran_locally = True
                except FileNotFoundError:
                    ran_locally = False

                # जर कॉम्प्युटरमध्ये g++ नसेल तर AI Compiler मधून अचूक आउटपुट द्या
                if not ran_locally:
                    try:
                        prompt = f"""Act strictly as a C++ compiler and execution engine. Compile and execute the following C++ code with standard input: '{cpp_input}'.
If there is a syntax or compilation error, output ONLY the exact compiler error message.
If it compiles cleanly, output ONLY the exact console stdout output without any explanation or markdown formatting.

C++ Code:
{cpp_code}"""
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )
                        st.success("✅ C++ Output:")
                        st.code(response.text.strip(), language="text")
                    except Exception as e:
                        st.error(f"❌ C++ रन करताना अडचण आली: {e}")

    st.divider()

    # --- निवडलेल्या भाषेचे (Python किंवा C++) सराव प्रोग्रॅम्स ---
    st.subheader(f"📚 शिक्षकांनी दिलेले {current_lang} Programs")
    filtered_progs = [p for p in programs if p["language"] == current_lang]

    if not filtered_progs:
        st.info(f"सध्या कोणताही {current_lang} प्रोग्रॅम जोडलेला नाही.")
    else:
        for p in filtered_progs:
            with st.container(border=True):
                st.write(f"### {p['title']}")
                st.caption(f"👨‍🏫 शिक्षक: **{p['teacher']}**")
                st.code(p["code"], language="python" if current_lang == "Python" else "cpp")
                if p.get("output"):
                    st.write("**🖥️ Output:**")
                    st.code(p["output"], language="text")