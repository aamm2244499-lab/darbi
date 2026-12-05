import json
from pathlib import Path
from uuid import uuid4
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data.json"


def uid() -> str:
    return uuid4().hex[:8]


def seed_state() -> dict:
    return {
        "role": "student",
        "sched": [
            {"id": uid(), "day": 0, "s": "08:00", "e": "09:30", "title": "أساسيات البرمجة", "room": "مختبر الحاسب 2"},
            {"id": uid(), "day": 0, "s": "10:00", "e": "11:30", "title": "الرياضيات التطبيقية", "room": "مبنى B · قاعة 104"},
            {"id": uid(), "day": 1, "s": "09:00", "e": "10:30", "title": "قواعد البيانات", "room": "مبنى C · قاعة 210"},
            {"id": uid(), "day": 2, "s": "08:00", "e": "09:30", "title": "أساسيات البرمجة", "room": "مختبر الحاسب 2"},
            {"id": uid(), "day": 2, "s": "12:00", "e": "13:30", "title": "مهارات الاتصال الأكاديمي", "room": "مبنى A · قاعة 112"},
            {"id": uid(), "day": 3, "s": "10:00", "e": "11:30", "title": "إدارة المشاريع التقنية", "room": "مبنى B · قاعة 205"},
        ],
        "tasks": [
            {"id": uid(), "title": "حل تمارين الاستعلامات (SQL)", "course": "قواعد البيانات", "due": "2026-12-08", "done": False},
            {"id": uid(), "title": "تجهيز العرض التقديمي للمجموعة", "course": "مهارات الاتصال الأكاديمي", "due": "2026-12-10", "done": False},
        ],
        "assigned": [
            {"id": uid(), "course": "أساسيات البرمجة", "title": "مشروع مصغر: بناء تطبيق قائمة مهام", "due": "2026-12-09", "by": "أ. سارة العتيبي"},
            {"id": uid(), "course": "قواعد البيانات", "title": "تسليم مخطط ERD للمشروع", "due": "2026-12-12", "by": "أ. سارة العتيبي"},
        ],
        "doneA": {},
        "ann": [
            {"id": uid(), "from": "عمادة شؤون الطلاب", "course": "الكل", "title": "بدء التسجيل في برنامج التدريب التعاوني للفصل القادم"},
            {"id": uid(), "from": "أ. سارة العتيبي", "course": "أساسيات البرمجة", "title": "تم رفع نموذج الاختبار التجريبي على منصة المادة"},
        ],
        "opps": [
            {"id": "e1", "kind": "نادي طلابي", "org": "النادي العلمي", "title": "ورشة أساسيات الأردوينو والأنظمة الذكية", "date": "2026-12-08", "place": "قاعة الأنشطة T001"},
            {"id": "e2", "kind": "نادي طلابي", "org": "نادي ريادة الأعمال", "title": "لقاء حواري: كيف تبدأ مشروعك الطلابي؟", "date": "2026-12-11", "place": "مسرح الكلية"},
            {"id": "e3", "kind": "تدريب", "org": "مركز التوجيه الوظيفي", "title": "تدريب شتوي في تطوير تطبيقات الويب", "date": "2026-12-15", "place": "التقديم عبر البوابة"},
            {"id": "e4", "kind": "فعالية", "org": "عمادة شؤون الطلاب", "title": "معرض المشاريع الطلابية والابتكار", "date": "2026-12-17", "place": "القاعة الكبرى"},
            {"id": "e5", "kind": "تطوع", "org": "نادي العمل التطوعي", "title": "تنظيم استقبال الطلبة المستجدين", "date": "2026-12-20", "place": "بهو المبنى الرئيسي"},
        ],
        "sugg": [
            {"id": uid(), "kind": "نادي طلابي", "org": "نادي التصوير والإعلام", "title": "مسابقة أفضل صورة للحرم الجامعي", "date": "2026-12-14", "place": "الساحة الخارجية"}
        ],
        "saved": {},
        "staffSched": [
            {"id": uid(), "day": 0, "s": "08:00", "e": "09:30", "title": "محاضرة: أساسيات البرمجة", "room": "مختبر الحاسب 2"},
            {"id": uid(), "day": 1, "s": "10:00", "e": "12:00", "title": "الساعات المكتبية للطلاب", "room": "مكتب 12 · مبنى B"},
            {"id": uid(), "day": 2, "s": "13:00", "e": "14:00", "title": "اجتماع لجنة الأنشطة الطلابية", "room": "قاعة الاجتماعات"},
            {"id": uid(), "day": 3, "s": "09:30", "e": "10:30", "title": "مراجعة خطة المشاريع الفصلية", "room": "مكتب 12"},
        ],
        "staffTasks": [
            {"id": uid(), "title": "تصحيح مشاريع شعبة البرمجة", "pr": "عالية", "due": "2026-12-09", "done": False},
            {"id": uid(), "title": "اعتماد قائمة المشاركين في المعرض", "pr": "عادية", "due": "2026-12-13", "done": False},
        ],
    }


def load_state() -> dict:
    if not DATA_FILE.exists():
        state = seed_state()
        save_state(state)
        return state
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        state = seed_state()
        save_state(state)
        return state


def save_state(state: dict) -> None:
    DATA_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/state")
def get_state():
    return jsonify(load_state())


@app.post("/api/state")
def update_state():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "بيانات غير صالحة"}), 400
    save_state(payload)
    return jsonify({"ok": True})


@app.post("/api/reset")
def reset_state():
    state = seed_state()
    save_state(state)
    return jsonify(state)


if __name__ == "__main__":
    app.run(debug=True, port=5000)