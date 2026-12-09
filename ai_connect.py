"""الاتصال بالـ AI (Gemini). اسم النموذج والمفتاح متعرفين هنا بس."""
import os

from google import genai

MODEL_NAME = "gemini-3.5-flash-lite"


def get_api_key():
    """يجيب المفتاح من Streamlit Secrets أو من متغير بيئة GEMINI_API_KEY."""
    key = None
    try:
        import streamlit as st

        key = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        key = None
    return key or os.environ.get("GEMINI_API_KEY")


def ask_ai(prompt):
    """تبعت النص للـ AI وترجّع الرد كنص."""
    key = get_api_key()
    if not key:
        raise RuntimeError("مفتاح Gemini مش موجود. ضيف GEMINI_API_KEY في Secrets.")
    client = genai.Client(api_key=key)
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text or ""
