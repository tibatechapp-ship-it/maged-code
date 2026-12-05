# الوكلاء (Agents)

كل وكيل = مجلد يحتوي على ملفات صغيرة لكل منها مسؤولية واحدة.

## البنية

```
agents/
├── README.md
├── templates/            # قوالب جاهزة للنسخ
│   ├── planner/
│   ├── reviewer/
│   ├── fixer/
│   └── tester/
└── <your-agent>/         # وكيلك
```

## الملفات

| الملف | يجيب على سؤال |
|---|---|
| `agent.md` | من هذا الوكيل وماذا يفعل وبأي أدوات؟ |
| `context.md` | في أي مشروع يعمل وما القيود؟ |
| `workflow.md` | ما الخطوات بالترتيب؟ |
| `checklist.md` | كيف نعرف أنه أنهى بنجاح؟ |

## قاعدة الفرونت-matter

كل `agent.md` يبدأ بكتابة YAML قياسية قابلة للقراءة آلياً:

```yaml
---
name: reviewer
role: مراجعة تغييرات الكود
tools: [read, grep, bash]
model: any
inputs:
  - diff/PR
outputs:
  - مراجعات مرتبة حسب الخطورة
limits:
  - لا يعدّل الملفات
---
```

حقل `limits` ليس اختيارياً: **حدود الصلاحية** أهم ما يحدد سلامة وكيل برمجة.

## إضافة وكيل

1. انسخ مجلداً من `templates/`.
2. املأ `agent.md` ثم `context.md`.
3. أضف `workflow.md` و`checklist.md` عند الحاجة.
4. أضف المواصفة في `specs/`.
5. حدّث الجدول في `README.md` الجذر.

راجع [CONTRIBUTING.md](../CONTRIBUTING.md) للتفاصيل.
