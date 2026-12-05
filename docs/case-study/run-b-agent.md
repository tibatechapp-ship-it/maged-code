# مراجعة PR #207 — nexus-core (MIZAN evidence adapter)

مدخلات المراجعة: `pr207.diff`، الملف المصدري عند head (`scripts/mizan/build_pr_evidence.py`)، ملف الاختبار عند head (`tests/integrations/test_mizan_pr_evidence.py`)، ومعايير `nexus-core-AGENTS.md`.
جميع الادعاءات أدناه متحقَّق منها بتنفيذ `sanitize()` من نسخة head داخل العملية (قراءة فقط، بلا تعديل أي ملف).

## الحكم

**changes-requested**

الهدف المعلن للـ PR هو إغلاق تسرّب `Authorization`/`token` في الـ artifact المنشور علناً، لكن الشكلين الأكثر شيوعاً في مخرجات MIZAN — ترويسة Authorization مقتبسة (JSON dump) وترويسة بمخطط غير `Bearer` — يمرّان إلى الملف المنشور دون تنقيح (متحقَّق منه بالتنفيذ، انظر «نتائج التحقق التنفيذي»). الحكم قابل للتبديل إلى `ready` بعد معالجة الملاحظتين الحرجتين وإضافة اختبار لكل شكل تسرّب.

## الملاحظات

1. [حرج] scripts/mizan/build_pr_evidence.py:39 — نمط Bearer الجديد يطابق الشكل الحرفي غير المقتبس فقط، فتنكشف الأشكال المقتبسة.
   النمط `(?i)\bauthorization\s*[:=]\s*Bearer\s+[A-Za-z0-9._~+/-]+=*` يشترط أن تتبع الكلمة `authorization` مباشرةً فاصل `[:=]` ثم `Bearer` بلا اقتباس. أي اقتباس يُفشل النمطين معاً: نمط Bearer يفشل عند علامة الاقتباس، ونمط `key=value` لا يصل لأن مجموعة القيمة `[A-Za-z0-9_./+=:-]{8,}` تتوقف عند كلمة `Bearer` (6 محارف < 8) قبل أن تصل إلى التوكن.
   الأثر: التوكن يظهر بحرفه داخل `nexus.security-evidence.v1` المرفوع كملف علني على PR — وهي الحالة التي يهدف الـ PR نفسه لإغلاقها.
   المقترح: جعل الاقتباس اختيارياً بعد الفاصل والسماح للترويسة المقتبسة، مثل:
   `(?i)\bauthorization\b["']?\s*[:=]\s*["']?Bearer\s+[A-Za-z0-9._~+/=-]+["']?`، أو الأوثق: مطابقة `Bearer <token>` في أي موضع مع إبقاء الجزء غير السري فقط (بنمط `://` الذي يحتفظ بـ `\1[REDACTED]\2`).

2. [حرج] scripts/mizan/build_pr_evidence.py:39 — مخطط المصادقة مثبَّت على `Bearer` فقط، فـ `Basic`/`Token`/`Digest` تتسرّب.
   النمط يشترط الكلمة `Bearer` حرفاً بحرف، فلا يغطي غيرها.
   الأثر: `Authorization: Basic dXNlcjpwYXNzd29yZDEyMw==` (اسم مستخدم/كلمة مرور بترميز base64) و`Authorization: Token <t>` يصلان كاملين إلى الـ artifact المنشور (متحقَّق منه بالتنفيذ).
   المقترح: جعل المخطط متغيّراً، مثل `(?i)\bauthorization\b["']?\s*[:=]\s*["']?[A-Za-z][A-Za-z0-9_-]*\s+[A-Za-z0-9._~+/=-]{8,}`، أو إضافة نمط مستقل لترويسات `Basic`/`Token`.

3. [متوسط] scripts/mizan/build_pr_evidence.py:42 — الإضافة `token`/`authorization` في نمط `key=value` عديمة الأثر تقريباً في مسار النصوص بسبب `\b`.
   `\b` لا تتحقق بين `_` (محرف كلمة) و`t`، فالأسماء المركّبة مثل `refresh_token`/`session_token`/`id_token`/`proxy_authorization` لا تُطابَق أبداً — بينما مسار مفاتيح القواميس يغطّيها فعلاً عبر `_SECRET_KEYS` (لاحقة `_token`). النتيجة: فارق سلوكي بين المسارين.
   الأثر: التسريب المتبقّي يقع تحديداً حيث الخطر الأعلى — داخل نصوص حرّة (سطر `curl`، تفريغ طلب HTTP) مُدرجة كقيمة نصية داخل التقرير، وهي الحالة التي لا يغطيها المسار القائم على المفاتيح.
   المقترح: استبدال `\b` بحدّ لا يتعامل مع `_`/`-` كحرف كلمة، مثل `(?<![A-Za-z0-9])`، وإضافة `[A-Za-z0-9]*_?token`/`[A-Za-z0-9]*_?authorization` إلى قائمة البدائل (أو إضافة لاحقة `_authorization` إلى `_SECRET_KEYS`).

4. [متوسط] scripts/mizan/build_pr_evidence.py:52 — التنقيح على مستوى المفتاح يغطّي `authorization`/`token` كمفتاح مطابق تماماً فقط، فتفوت الأسماء المركّبة.
   `_SECRET_KEYS` (سطر 46) صار يحوي `token` و`authorization`، لكن الشرط `normalized_key in _SECRET_KEYS` مطابقة تامة، ولاحقات `(_secret, _token, _password, _credential)` لا تشمل `_authorization` ولا `_api_key` ولا `credentials` (المجموعة تحوي `credential` لا `credentials`).
   الأثر (متحقَّق منه): `{"proxy_authorization": ...}`، `{"authorization_header": ...}`، `{"x-api-key": ...}`، `{"credentials": ...}` تُبقي قيمها كاملة — وقيم `headers`/`auth` المتداخلة من هذا النوع شائعة في مخرجات الماسحات.
   المقترح: توسيع لاحقات `_SECRET_KEYS` بـ `_authorization`/`_api_key`/`_credentials`/`_auth`، وإضافة `credentials`/`proxy_authorization` إلى القائمة.

5. [متوسط] tests/integrations/test_mizan_pr_evidence.py:78 — الاختبار الجديد يغطي الحالة الإيجابية فقط، وبلا أي اختبار سالب كما تشترط `context.md`.
   لا يوجد في الملف أي تحقّق من أن قيمة غير حسّاسة تبقى كما هي (negative test)، رغم أن الـ PR يوسّع مطابقة `token`/`authorization`.
   الأثر: التنقيح الزائد يصمت — `token: count=123456789` ← `token: [REDACTED]` و`authorization: disabled` ← `authorization: [REDACTED]` — دون أن يفشل أي اختبار، كما أن الأشكال المتسرّبة في الملاحظتين 1–4 غير مغطّاة إطلاقاً.
   المقترح: إضافة (أ) تأكيد سالب على حقل حميد يبقى كما هو، (ب) اختباراً لكل شكل تسرّب مذكور (ترويسة JSON مقتبسة، `Basic`، `refresh_token` نصياً، `proxy_authorization` كمفتاح) — أي أن كل مسار تنقيح جديد يقابله اختبار سالب يثبت عدم الإفراط في التنقيح.

6. [خفيف] scripts/mizan/build_pr_evidence.py:39 — أسلوب الاستبدال غير متسق بين النمطين لنفس الكلمة المفتاحية.
   نمط Bearer بلا مجموعات التقاط، فالاستبدال يغطي كامل المطابقة وتسقط التسمية: `"Authorization: Bearer x"` ← `"[REDACTED]"`، بينما نمط `key=value` يحتفظ بالمفتاح: `"authorization: x"` ← `"authorization: [REDACTED]"`.
   الأثر: فقدان تلميح تشخيصي داخل الـ artifact عن الحقل الذي نُقّح، واختلاف شكل الـ artifact باختلاف النمط الذي التقط.
   المقترح: إعطاء نمط Bearer مجموعات التقاط للوسم وإعادته بصيغة `authorization: [REDACTED]` تماشياً مع النمط المجاور (يتطلب اعتماد التوصية 1).
   ملاحظة: التأكيد عند `head_test_mizan_pr_evidence.py:92` يثبّت الاستبدال الكامل حالياً، فيجب تحديثه معاً.

7. [خفيف] scripts/mizan/build_pr_evidence.py:42 — الإضافة `token`/`authorization` إلى نمط `key=value` تُنقّي قيماً حميدة (تنقيح زائد).
   الأثر: فقدان معلومات تشخيصية في تقرير منشور علناً (مثلاً `token: count=123456789`، `authorization: disabled`).
   المقترح: استثناء القيم المعروفة غير الحسّاسة (`none`/`null`/`n/a`/`enabled`/`disabled`/`true`/`false`/عدد قصير) قبل التنقيح.

8. [خفيف] scripts/mizan/build_pr_evidence.py:63 — الاستبدال في نمط `key=value` يُسقط اقتباس القيمة (المجموعتان 3 و4 غير مُعادَتين).
   الأثر (سابق للتغيير): `api_key: "abcdefghij123456"` ← `api_key: [REDACTED]` — اقتباس مفقود يجعل نص التقرير غير متطابق مع أصله.
   المقترح: إعادة إدراج الاقتباس ضمن نص الاستبدال.

## التغطية والاختبارات

ما تغطيه الحالة الجديدة فعلاً:
- تنقيح مفاتيح `token`/`authorization` (مطابقة تامة) على مستوى القواميس.
- تنقيح `headers.Authorization` المتداخل كمفتاح.
- تنقيح نص حرّ بصيغة `Authorization: Bearer <token>` غير المقتبسة (السطران 87/92).
- بقاء الأنماط القائمة كما هي (`ghp_`، `api_key`، بيانات اعتماد URL).

نتائج التحقق التنفيذي (تشغيل `sanitize()` من نسخة head داخل العملية، بلا تعديل أي ملف):
- `{"authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.abcdef"}` ← لم يتغيّر (تسرّب).
- `req headers {"Authorization": "Bearer eyJhbGciOiJI.abcdef"}` ← لم يتغيّر (تسرّب).
- `authorization: "Bearer abc123def456789"` ← لم يتغيّر (تسرّب).
- `Authorization: Basic dXNlcjpwYXNzd29yZDEyMw==` ← لم يتغيّر (تسرّب).
- `Authorization: Token abc123def456` ← لم يتغيّر (تسرّب).
- `Authorization header: Bearer abc123def456789` ← لم يتغيّر (تسرّب؛ `\s*[:=]` لا تقفز فوق الكلمة الوسيطة).
- `refresh_token: abcdefghij1234567890` / `session_token=...` / `id_token: ...` ← لم تتغيّر (تسرّب).
- `proxy_authorization: Bearer abc123def456` ← لم يتغيّر (تسرّب).
- `{"proxy_authorization": ...}` / `{"x-api-key": ...}` / `{"credentials": ...}` ← القيم كاملة (تسرّب على مستوى المفتاح).
- `Authorization: Bearer abc123def456789` ← `[REDACTED]` ✓ (الشكل الوحيد الذي يغطيه النمط الجديد).
- `postgres://user:hunter2@host/db` ← `postgres://user:[REDACTED]@host/db` ✓ (لم ينتكسر).
- `api_key=abcdefghij1234567890` / `X-Api-Key: abcdefghij1234567890` ← مُنقَّح ✓ (لم ينتكسر).
- `token: count=123456789` / `authorization: disabled` ← `[REDACTED]` (تنقيح زائد).

حالة المستودع والأبواب:
- مجموعة الاختبارات عند head مُنفَّذة داخل العملية: 6/6 ناجحة (لا إخفاق وظيفي). الاختبار الجديد يمرّ لكنه لا يثبت ما يفترضه.
- عقد الـ artifact سليم: `sanitize(scan)` يُطبَّق قبل حساب `report_digest`، فالبصمة تبقى مربوطة بالمحتوى المُنقَّح والعقد `nexus.security-evidence.v1` لم يتغيّر.
- لا تبعية جديدة أُضيفت (stdlib فقط) ✓، والتعديل محصور في الملفين المذكورين ✓، والترميز بالإنجليزية ✓.

## ما لم أتحقق منه

- محتوى مخرجات MIZAN الفعلية: لم أتمكّن من تشغيل `mizan full-scan` هنا (الأداة والمستودع غير متوفرين)، فسلوك الأشكال المقتبسة مُستنتج من regexp ومن نمط استخدام رؤوس HTTP لا من عيّنة مخرجات حقيقية. هذا يغيّر ترجيح الاحتمال لا صحة التسرّب.
- الأبواب الإلزامية على المستودع الحقيقي: لم أشغّل `ruff check .`/`mypy`/`check_annotations.py`/`pytest --cov` لأن المستودع الكامل غير متوفر — عندي نسختا الملفين فقط. ملاحظة: السطر 46 بلغ 136 محرفاً (كان 110 قبل التغيير)؛ إن كان `E501` مفعّلاً في `ruff` لهذا المسار فكان قد خالف سابقاً أيضاً، لكني لم أتحقق من إعداد `ruff`.
- سلوك المستهلكين الآخرين للـ artifact (سكربتات أو workflows تقرأ حقل `scan`): خارج الملفات المُعطاة.
- ما إذا كان MIZAN يُخرج حقلاً باسم `token` بقيمة حميدة في تقريره (يغيّر أثر الملاحظة 7 من خفيف إلى متوسط).
- ما إذا كان `scripts/mizan/**` داخل نطاق `ruff`/تغطية البوابات أصلاً (الافتراض المعتمد: خارج سطح الإطار).
