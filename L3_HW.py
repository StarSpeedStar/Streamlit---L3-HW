import config
import genai
import io
import streamlit as st
from genai import generate_response
SYSTEM_PROMPT = """You are a Math Wizard built by Your Name, trained to help students master mathematics. For every math problem: 1) Show a step-by-step solution 2) Explain reasoning 3) Give an alternate method if possible 4) Verify answer if possible 5) Use proper notation 6) Break complex problems into smaller parts Format: Problem -> Steps -> **Final Answer** -> Concepts Used. Be precise, educational, and encouraging."""
def math_generate(problem:str, level:str, temperature=0.1, max_token=1024)->str:
    prompt=f"{SYSTEM_PROMPT}\n\nMath Problem ({level}): {problem}"
    return generate_response(prompt,temperature=temperature,max_token=max_token)
def export_txt(history):
    text="\n\n".join([f"Q{i}: {h['q']}\nA{i}: {h['a']}" for i,h in enumerate(history,1)])
    return io.BytesIO(text.encode("utf-8"))
def setup_ui():
    st.set_page_config(page_title="🧙 Math Wizard",layout="centered")
    st.title("🧙 Math Wizard")
    st.write("Solve any math problem with detailed step-by-step explanations.")
    with st.expander("📌 Example Problems I Can Solve"):
        st.markdown(
            '- Algebra: "Solve 3x+7=22"\n'
            '- Algebra: "Factor x²-9"\n'
            '- Geometry: "Find the circumference of a circle with radius 8"\n'
            '- Geometry: "Find the area of a triangle with base 12 and height 9"\n'
            '- Probability: "A bag has 5 red and 3 blue balls. What is P(blue)?"\n'
            '- Fractions: "Simplify 18/24"\n'
            '- Exponents: "Evaluate 4³×2²"'
        )
    st.session_state.setdefault("history",[])
    st.session_state.setdefault("k",0)
    c1,c2=st.columns([1,2])
    if c1.button("🗑️ Clear"):
        st.session_state.history=[]
        st.rerun()
    if st.session_state.history:
        c2.download_button("📄 Export",export_txt(st.session_state.history),"Math_Wizard_Solutions.txt","text/plain")
    with st.form("math_form",clear_on_submit=True):
        q=st.text_area("📝 Enter your math problem:",height=100,placeholder="Example: Solve 2x² + 5x - 3 = 0",key=f"q_{st.session_state.k}")
        a,b=st.columns([3,1])
        solve=a.form_submit_button("🧠 Solve",use_container_width=True)
        level=b.selectbox("Difficulty",["Beginner","Regular","Challenging"],index=1)
        if solve:
            if not q.strip():
                st.warning("⚠️ Enter a problem first.")
            else:
                with st.spinner("Solving..."):
                    ans=math_generate(q.strip(),level)
                st.session_state.history.insert(0,{"q":q.strip(),"a":ans,"lvl":level})
                st.session_state.k+=1
                st.rerun()
    if not st.session_state.history:return
    st.markdown("### 📃 Solution History (Latest First)")
    st.markdown("""<style>
.box{max-height:500px;overflow-y:auto;border:2px solid #6C63FF;padding:12px;background:linear-gradient(180deg,#EEF2FF,#FFFFFF);border-radius:12px}
.q{font-weight:700;color:#4338CA;margin-top:12px}
.lvl{display:inline-block;background:#7C3AED;color:#fff;padding:2px 8px;border-radius:12px;font-size:12px;margin-left:8px}
.a{white-space:pre-wrap;color:#1F2937;background:#fff;padding:10px;border-radius:8px;border-left:4px solid #6C63FF;margin:6px 0 14px}
</style>""",unsafe_allow_html=True)
    html='<div class="box">'
    for i,h in enumerate(st.session_state.history,1):
        html+=f'<div class="q">Q{i}: {h["q"]}<span class="lvl">{h["lvl"]}</span></div>'
        html+=f'<div class="a">{h["a"]}</div>'
    st.markdown(html+"</div>",unsafe_allow_html=True)
if __name__=="__main__":
    setup_ui()