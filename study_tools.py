"""أدوات المذاكرة: ملخص، أسئلة، بطاقات، واختبار قصير."""
import json
import re

from ai_connect import ask_ai

RULES = (
    "اعتمد فقط على النص التالي ولا تضف معلومات من خارجه. "
    "اكتب بنفس لغة النص (عربي أو إنجليزي) وبأسلوب بسيط وواضح.\n\n"
    "النص:\n"
)


def summarize(text):
    """ملخص منظم فيه الأفكار الرئيسية."""
    prompt = (
        "لخّص النص التالي في: فقرة قصيرة تعطي الصورة العامة، ثم نقاط للأفكار "
        "الرئيسية، ثم أهم المصطلحات. " + RULES + text
    )
    return ask_ai(prompt)


def make_questions(text, count=5):
    """أسئلة تدريبية متنوعة مع إجاباتها."""
    prompt = (
        f"اكتب {count} أسئلة تدريبية متنوعة (سؤال مباشر، تعليل، ومقارنة) من النص، "
        "ومعها إجابة نموذجية مختصرة لكل سؤال. " + RULES + text
    )
    return ask_ai(prompt)


def _parse_json(raw):
    """تستخرج JSON من رد الـ AI حتى لو لفّه في علامات كود."""
    raw = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", raw.strip())
    start = min([i for i in (raw.find("["), raw.find("{")) if i != -1], default=-1)
    if start == -1:
        raise ValueError("الرد مش بصيغة صحيحة")
    return json.loads(raw[start:])


def make_flashcards(text, count=8):
    """بطاقات: قائمة من {term, definition}."""
    prompt = (
        f"استخرج {count} بطاقات تعليمية للمصطلحات والتعريفات من النص. "
        'ارجع JSON فقط على شكل قائمة: [{"term": "...", "definition": "..."}]. '
        + RULES + text
    )
    cards = _parse_json(ask_ai(prompt))
    return [c for c in cards if c.get("term") and c.get("definition")]


def make_quiz(text, count=5):
    """اختبار اختيار من متعدد: قائمة من {question, options, answer(index), explanation}."""
    prompt = (
        f"اكتب اختبار قصير من {count} أسئلة اختيار من متعدد، كل سؤال له 4 اختيارات "
        "وإجابة صحيحة واحدة فقط. ارجع JSON فقط على شكل قائمة: "
        '[{"question": "...", "options": ["...","...","...","..."], '
        '"answer": 0, "explanation": "..."}] '
        "حيث answer رقم الاختيار الصحيح (يبدأ من 0). " + RULES + text
    )
    quiz = _parse_json(ask_ai(prompt))
    valid = []
    for q in quiz:
        opts = q.get("options") or []
        ans = q.get("answer")
        if q.get("question") and len(opts) >= 2 and isinstance(ans, int) and 0 <= ans < len(opts):
            valid.append(q)
    return valid
