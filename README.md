# maged-code

> قالب مفتوح لإنشاء وكلاء برمجة (Coding Agents) قابلة لإعادة الاستخدام والتخصيص.

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## نظرة عامة

**maged code** مستودع قالب يوفّر البنية والمقوالب والمواصفات (specs) والمهام (prompts) اللازمة لبناء وكلاء برمجة يعملون داخل مشاريعك: وكيل تخطيط، وكيل مراجعة كود، وكيل إصلاح أخطاء، وكيل اختبار.

الفلسفة: الوكيل الجيد ليس برومبت طويلاً، بل **تعريف منظم** (دور + أدوات + مدخلات + مخرجات) + **مواصفة قابلة للمراجعة** + **مهام قابلة للقياس**. هذا القالب يجعل إنشاء وكيل جديد عملية نسخ وتعبئة، لا كتابة من الصفر.

## ما الذي يتضمنه

```
maged-code/
├── agents/                 # تعريفات الوكلاء
│   ├── README.md           # كيف تضيف وكيلاً جديداً
│   └── templates/          # قوالب جاهزة للنسخ (planner / reviewer / fixer / tester)
├── specs/                  # مواصفات الوكلاء (المصدر الحقيقي للسلوك)
│   └── templates/
├── prompts/                # قوالب المهام التشغيلية
├── templates/              # ملفات جاهزة للنسخ (CI، إعداد محلي)
├── .github/                # قوالب المساهمات والطلبات
├── AGENTS.md               # تعليمات التشغيل للوكلاء داخل هذا المستودع
└── CONTRIBUTING.md
```

## البدء السريع

```bash
git clone https://github.com/tibatechapp-ship-it/maged-code.git
cd maged-code
cp -r agents/templates/reviewer agents/my-reviewer   # 1) انسخ قالب وكيل
cp specs/templates/agent-spec.md specs/my-reviewer.md # 2) اكتب المواصفة
cp prompts/templates/task.md prompts/my-reviewer-task.md # 3) جهّز المهمة
```

ثم عدّل фронт-matter داخل `agents/my-reviewer/agent.md` (الاسم، الدور، الأدوات، حدود الصلاحية) وأكمل المواصفة في `specs/my-reviewer.md`.

## بنية تعريف الوكيل

| الملف | الوظيفة | إلزامي |
|---|---|---|
| `agents/<name>/agent.md` | الهوية والدور والأدوات والحدود | نعم |
| `agents/<name>/context.md` | السياق: المستودع، المعايير، القيود | نعم |
| `agents/<name>/workflow.md` | خطوات التنفيذ بالترتيب | عند الحاجة |
| `agents/<name>/checklist.md` | معايير القبول قبل التسليم | عند الحاجة |
| `specs/<name>.md` | المواصفة الكاملة للوكيل | نعم |
| `prompts/<name>-task.md` | مهمة تشغيلية جاهزة | عند الحاجة |

## الوكلاء المتوفرون في القوالب

| الوكيل | الغرض | مخرجه الأساسي |
|---|---|---|
| `planner` | تحويل طلب غير واضح إلى خطة تنفيذ قابلة للتنفيذ | خطة بخطوات ومخاطر |
| `reviewer` | مراجعة التغييرات مقابل معايير المشروع | مراجعات مرتبة حسب الخطورة |
| `fixer` | تشخيص عطل ثم إصلاحه باختبار إعادة إنتاج | إصلاح + اختبار |
| `tester` | كتابة اختبارات تغطي الحالات الحديّة | اختبارات قابلة للتشغيل |
| `nexus-reviewer` | مثال معتمَد: مراجعة PR أمني في `nexus-core` | حكم قابلية دمج + ملاحظات مرتّبة |

## مبادئ التصميم

1. **السلوك في المواصفة، لا في البرومبت** — المواصفة قابلة للمراجعة والتعليق كأي كود.
2. **الصلاحية محددة** — كل وكيل يذكر ما لا يحق له فعله صراحةً.
3. **المخرجات قابلة للتحقق** — لكل وكيل معيار قبول واضح.
4. **إعادة الاستخدام** — الوكيل المكوّن من ملفات صغيرة أسهل في الصيانة من برومبت واحد عملاق.
5. **العربية أولاً** — القوالب مكتوبة بالعربية مع مصطلحات تقنية بالإنجليزية حيث aids الاستخدام.

## وكيل مُعتمَد (Case Study)

`agents/nexus-reviewer/` وكيل حقيقي مبني من هذا القالب ومُختبَر مقابل PR أمني في `nexus-core`.
نتيجة الاختبار ومقارنة المخرجات موثّقة في [`docs/case-study/`](docs/case-study/README.md).

## المساهمة

راجع [CONTRIBUTING.md](CONTRIBUTING.md). نرحّب بإضافة وكلاء جدد طالماfollowed نفس البنية.

## الترخيص

[MIT](LICENSE) — استخدمه وعدّله كما تشاء.

---

## English

**maged-code** is a copy-ready template for building reusable coding agents. It ships agent definitions, a spec format, task prompts, and ready-to-copy CI/local setup, so creating a new agent is a copy-and-fill task instead of writing a monolithic prompt from scratch.

- `agents/` — agent definitions (identity, tools, workflow, checklist)
- `specs/` — the reviewable source of truth for each agent's behavior
- `prompts/` — runnable task prompts
- `templates/` — drop-in CI and local setup files

License: MIT.
