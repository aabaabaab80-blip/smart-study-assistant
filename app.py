"""الواجهة: Smart Study Assistant (Streamlit)."""
import streamlit as st

from read_file import clip_text, read_content
from study_tools import make_flashcards, make_questions, make_quiz, summarize

st.set_page_config(page_title="Smart Study Assistant", page_icon="📚")
st.markdown(
    "<style>.block-container{direction:rtl;text-align:right}</style>",
    unsafe_allow_html=True,
)

st.title("📚 المساعد الذكي للمذاكرة")
st.write("ارفع الدرس أو الصق النص، واختار: ملخص، أسئلة، بطاقات، أو اختبار قصير.")

tab_file, tab_text = st.tabs(["📁 رفع ملف", "✏️ لصق نص"])
with tab_file:
    uploaded = st.file_uploader("PDF أو DOCX أو TXT", type=["pdf", "docx", "txt"])
with tab_text:
    pasted = st.text_area("الصق نص الدرس هنا", height=200)

text = ""
try:
    if uploaded is not None:
        text = read_content(uploaded)
    elif pasted.strip():
        text = clip_text(pasted)
except Exception:
    st.error("مقدرتش أقرا الملف. جرّب ملف تاني أو الصق النص.")

if not text:
    st.info("ارفع ملف أو الصق نص عشان تبدأ.")
    st.stop()

st.caption(f"تم قراءة {len(text)} حرف.")

mode = st.radio(
    "عايز إيه؟",
    ["📝 ملخص", "❓ أسئلة", "🗂️ بطاقات", "🧠 اختبار قصير"],
    horizontal=True,
)

# تغيير المحتوى أو النوع يمسح النتيجة القديمة
signature = (hash(text), mode)
if st.session_state.get("signature") != signature:
    st.session_state["signature"] = signature
    st.session_state.pop("result", None)

if st.button("ابدأ", type="primary"):
    with st.spinner("بشتغل على الدرس..."):
        try:
            if mode.endswith("ملخص"):
                st.session_state["result"] = summarize(text)
            elif mode.endswith("أسئلة"):
                st.session_state["result"] = make_questions(text)
            elif mode.endswith("بطاقات"):
                st.session_state["result"] = make_flashcards(text)
            else:
                st.session_state["result"] = make_quiz(text)
                st.session_state.pop("submitted", None)
        except Exception as error:
            st.error(f"حصل خطأ: {error}. جرّب تاني.")

result = st.session_state.get("result")
if not result:
    st.stop()

if mode.endswith("ملخص") or mode.endswith("أسئلة"):
    st.markdown(result)
    st.download_button("⬇️ حفظ كملف TXT", result.encode("utf-8-sig"), "study.txt")

elif mode.endswith("بطاقات"):
    for i, card in enumerate(result, 1):
        with st.expander(f"{i}. {card['term']}"):
            st.write(card["definition"])

else:  # اختبار
    answers = []
    for i, q in enumerate(result):
        choice = st.radio(
            f"{i + 1}. {q['question']}",
            q["options"],
            index=None,
            key=f"q{i}_{hash(text)}",
        )
        answers.append(choice)

    if st.button("صحّح إجاباتي"):
        st.session_state["submitted"] = True

    if st.session_state.get("submitted"):
        score = 0
        for q, choice in zip(result, answers):
            right = q["options"][q["answer"]]
            if choice == right:
                score += 1
                st.success(f"✅ {q['question']}")
            else:
                st.error(f"❌ {q['question']} — الصحيح: {right}")
            if q.get("explanation"):
                st.caption(q["explanation"])
        st.subheader(f"النتيجة: {score} / {len(result)}")

st.caption("⚠️ نتائج الذكاء الاصطناعي مساعدة فقط، راجعها مع الكتاب أو مصدر موثوق.")
