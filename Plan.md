# خطة مشروع Blood Bank Manager (LifeLink) — النسخة 3

> المرجع الرسمي للفريق: أسماء الملفات والكلاسات والـ functions والرسائل والجداول، وكل واحد بيعمل إيه.
> الملف ده **شرح مش كود**: بيقولك كل حاجة المفروض تعمل إيه وتاخد إيه وترجع إيه، والكود عليك.
> أي تعديل على **العقود** (أسماء الـ functions وشكل اللي بترجعه) أو على الـ **Schema** لازم يتفق عليه الفريق كله ويتحدث هنا.

**التقنيات:** Python 3.15+، وإدارة البيئة والتشغيل بـ`uv`، و`sqlite3`، و`tkinter` + `ttk`، و`pytest` للاختبارات.
`sqlite3` و`tkinter` من مكتبات Python القياسية. أدوات التطوير (`pytest` و`ruff`) معرفة في `pyproject.toml` وبيثبتها `uv`؛ ما تستخدموش `pip` أو تثبيت يدوي للحزم.

### تجهيز وتشغيل المشروع باستخدام `uv`

ثبتوا `uv` مرة واحدة على الجهاز، وتأكدوا إن Python 3.15 متاح. لو مش موجود:

```bash
uv python install 3.15
```

من جذر المشروع، جهزوا البيئة وثبتوا الاعتماديات:

```bash
uv sync
```

`uv sync` بيجهز `.venv` وبيثبت اعتماديات المشروع وأدوات التطوير من `pyproject.toml` و`uv.lock`. مش محتاجين تفعّلوا البيئة يدويًا؛ شغلوا أوامر المشروع بـ`uv run`:

```bash
uv run python main.py
uv run pytest
uv run ruff check
```

لما تتغير الاعتماديات في `pyproject.toml`، شغلوا `uv lock` لمراجعة/تحديث `uv.lock`، وبعدها `uv sync`.

---

## 0. مطابقة متطلبات الـ PDF (Checklist)

| المتطلب | الحد الأدنى | بيتحقق فين | المسؤول |
|---|---|---|---|
| Architecture | UI وlogic وdata في ملفات منفصلة | فولدرات `ui/` و`services/`+`models/` و`db/` | الكل |
| Database | 3+ جداول بـ PK وFK وconstraints | `db/schema.sql` | إياد |
| OOP | 3+ classes و custom exception | `Donor`, `BloodUnit`, `Request`, `ValidationError` + 3 services | أيمن وأنس ومعاذ |
| CRUD | Add, view, update/delete, search | Donors كاملة، وRequests (add/view/cancel) | إياد وإيتن وأيمن |
| Business rules | 2+ في الـ logic tier | R1–R6 في `services/` و`models/` | أيمن وأنس ومعاذ |
| Errors & feedback | try/except وInfo/Error | `ui/feedback.py` | أنور |
| Reporting | تقرير CSV | تصدير المخزون | إيتن وأنس |
| Testing | 3 console tests منها bad input | فولدر `tests/` | أيمن وأنس ومعاذ وإياد وإيتن |
| Delivery | Code وREADME و4 diagrams وdemo | القسم 13 | الكل |

**ملاحظة عن الرسائل:** الـ PDF مكتوب على Gradio (`gr.Error / gr.Warning / gr.Info`). إحنا بنستخدم tkinter، فالمقابل هو صناديق الرسائل `messagebox` بأنواعها الثلاثة: error وwarning وinfo. اكتبوا ده صراحةً في الـ README عشان المصحح يعرف.

---

## 1. الفريق والأدوار

| العضو | الطبقة | المسؤولية الأساسية |
|---|---|---|
| **إياد** | Data | الـ Schema، الاتصال بالـ DB، المتبرعين، إدخال الوحدات، الـ seed، الـ ERD |
| **إيتن** | Data | الطلبات، استعلامات المخزون والصلاحية، عملية الصرف، الـ CSV، الـ DFD |
| **أيمن** | Logic | الملفات المشتركة (`core/`)، `Donor`، `DonationService`، الدمج، الـ README، Activity diagram |
| **أنس** | Logic | `BloodUnit`، الـ barcode، `StockService`، Sequence diagram |
| **معاذ** | Logic | جدول التوافق، `Request`، `MatchingService`، Use Case diagram |
| **أنور** | UI | تطبيق tkinter بالتابات الثلاثة، عرض الرسائل، الـ mock services، فيديو الـ demo |

**القاعدة الذهبية:**
- الـ UI بيكلم الـ services بس.
- الـ services بتكلم الـ db بس.
- الـ db ما تعرفش أي حاجة عن الـ UI.
- يعني ممنوع تستخدم sqlite3 برا فولدر `db/`، وممنوع تستخدم tkinter برا فولدر `ui/`.

---

## 2. الاتفاقيات الموحدة (Conventions)

اتفقوا عليها يوم 1 ومحدش يغيرها:

- **أنواع الدم:** نص بالظبط بالشكل ده: O-, O+, A-, A+, B-, B+, AB-, AB+. القائمة دي موجودة مرة واحدة في `core/constants.py` والكل بياخد منها.
- **التواريخ:** بتتخزن في الـ DB كنص بصيغة `YYYY-MM-DD`. جوه الكود بنتعامل معاها كـ `date`. التحويل من نص لتاريخ عن طريق دالة واحدة مشتركة اسمها `parse_date`.
- **الوحدة الصالحة:** حالتها available وتاريخ انتهائها النهارده أو بعده.
- **الصلاحية:** تاريخ الانتهاء = تاريخ السحب + 35 يوم.
- **اللي بيرجع من الـ functions:** الـ repos والـ services بترجع dictionary أو list of dictionaries، مش tuples ولا صفوف sqlite.
- **الأخطاء:** أي مدخل غلط أو قاعدة اتكسرت = ارمي `ValidationError` بالرسالة المناسبة. نصوص الرسائل كلها من `core/messages.py` بس، محدش يكتب رسالة بإيده.
- **التاريخ في الـ services:** أي service method بتعتمد على النهارده بتاخد parameter اختياري اسمه `today`. لو مش متبعت تستخدم تاريخ النهارده. ده عشان الاختبارات تقدر تثبت التاريخ.
- **الكود والرسائل** بالإنجليزي، والكومنتات براحتكم.

---

## 3. هيكل المشروع (Project Structure)

كل ملف قصاده اسم المسؤول عنه. ملفات `__init__.py` فاضية وصاحب الفولدر بيعملها.

```
blood_bank/
├── main.py                      أنور    — نقطة التشغيل: يجهز الـ DB ويفتح النافذة
├── README.md                    أيمن    — (إياد وإيتن يكتبوا جزء الـ DB)
├── .gitignore                   أيمن    — يتجاهل ملف الـ DB والـ exports والـ __pycache__
│
| src/
│  ├── core/
│  │   ├── __init__.py              أيمن
│  │   ├── exceptions.py            أيمن    — ValidationError
│  │   ├── constants.py             أيمن    — الثوابت وأنواع الدم والمستشفيات و parse_date
│  │   └── messages.py              أيمن    — كل نصوص الرسائل
│  │
│  ├── db/
│  │   ├── __init__.py              إياد
│  │   ├── schema.sql               إياد    — الجداول الثلاثة
│  │   ├── connection.py            إياد    — فتح الاتصال وتجهيز الـ DB
│  │   ├── donors_repo.py           إياد    — كل عمليات جدول donors
│  │   ├── units_repo.py            إياد + إيتن  — إياد: الإدخال والقراءة / إيتن: المخزون والصلاحية
│  │   ├── requests_repo.py         إيتن    — كل عمليات جدول requests والصرف
│  │   ├── reports.py               إيتن    — تصدير CSV
│  │   └── seed.py                  إياد    — البيانات التجريبية
│  │
│  ├── models/
│  │   ├── __init__.py              أيمن
│  │   ├── donor.py                 أيمن    — class Donor
│  │   ├── blood_unit.py            أنس     — class BloodUnit
│  │   └── request.py               معاذ    — class Request
│  │
│  ├── services/
│  │   ├── __init__.py              أيمن
│  │   ├── donation_service.py      أيمن    — class DonationService
│  │   ├── stock_service.py         أنس     — class StockService
│  │   ├── matching_service.py      معاذ    — class MatchingService
│  │   └── compatibility.py         معاذ    — جدول التوافق بين الأنواع
│  │
│  └── ui/
│      ├── __init__.py              أنور
│      ├── app.py                   أنور    — النافذة الرئيسية والتابات
│      ├── feedback.py              أنور    — عرض الرسائل والتعامل مع الأخطاء
│      ├── donors_tab.py            أنور    — تاب Donors
│      ├── stock_tab.py             أنور    — تاب Stock
│      ├── requests_tab.py          أنور    — تاب Requests
│      └── mock_services.py         أنور    — services وهمية لحد ما الـ backend يخلص
│
├── tests/
│   ├── __init__.py              إياد
│   ├── helpers.py               إياد    — تجهيز DB مؤقتة لكل اختبار
│   ├── test_donor_rules.py      أيمن
│   ├── test_expiry.py           أنس
│   ├── test_matching.py         معاذ
│   └── test_db.py               إياد + إيتن
│
├── docs/
│   ├── erd.png                  إياد
│   ├── use_case.png             معاذ
│   ├── activity.png             أيمن
│   ├── sequence.png             أنس
│   └── dfd.png                  إيتن
│
└── exports/                     (فولدر فاضي، ملفات الـ CSV بتطلع فيه — إيتن تتأكد إنه بيتعمل لو مش موجود)
```

---

## 4. الملفات المشتركة `core/` (أيمن — يوم 2 بالكتير)

دي أول حاجة لازم تخلص لأن الكل بيعتمد عليها.

### `exceptions.py`

- فيه class واحد اسمه **ValidationError** بيورث من Exception.
- بيشيل رسالة الخطأ، واختياري اسم الحقل الغلط (عشان الـ UI لو حب يعلّم على الخانة).
- كل الفريق بيستخدمه، محدش يعمل exception تاني.

### `constants.py`

فيه كل الأرقام الثابتة عشان محدش يكتبها بإيده في الكود:

- قائمة أنواع الدم الـ 8.
- الحد الأدنى بين التبرعات: 90 يوم.
- مدة الصلاحية: 35 يوم.
- السن المسموح: من 18 لـ 65.
- أقل وزن: 50 كجم.
- حد المخزون المنخفض: 5 وحدات.
- مدة تحذير الصلاحية: 3 أيام.
- حالات الطلب: pending وfulfilled وcancelled.
- حالات الوحدة: available وissued وexpired.
- قائمة المستشفيات (مثلاً City Hosp. وNile Hosp. وUniversity Hosp.).
- قائمة الأدوار الثلاثة: Lab technician وHospital nurse وDonor coordinator.

وفيه دالتين مساعدتين:

- **parse_date:** تاخد تاريخ أو نص، وترجع تاريخ. لو الصيغة غلط ترمي ValidationError.
- **validate_blood_type:** تتأكد إن النوع من الـ 8، وإلا ترمي ValidationError.

### `messages.py`

كل نص بيظهر لليوزر مكتوب هنا مرة واحدة كثابت. الرسائل اللي عليها نجمة (*) لازم تتكتب **بنفس النص بالظبط** اللي في الـ PDF.

**رسائل الأخطاء (تظهر كـ error):**
- Donated less than 90 days ago (*) — قاعدة R1
- Donor not eligible (*) — قاعدة R4
- Barcode exists (*) — قاعدة R7
- {field} is required
- Invalid blood type
- Date must be YYYY-MM-DD
- Date cannot be in the future
- {field} must be a positive number
- Blood type does not match donor record
- Donor not found
- Request not found
- Request is not pending
- Donor has blood units and cannot be deleted
- Phone number already registered
- No compatible units available

**رسائل التحذير (تظهر كـ warning):**
- Critical stock: {blood_type} (*) — قاعدة R8
- {count} unit(s) expire in {days}d or less
- Issued {issued} of {needed} units. Request stays pending

**رسائل النجاح (تظهر كـ info):**
- Oldest unit issued (*) — قاعدة R5
- Marked urgent (*) — قاعدة R6
- Donation recorded: unit {barcode}, expires {expires}
- Donor registered (ID {donor_id})
- Request #{request_id} created
- Request #{request_id} fulfilled
- {count} expired unit(s) removed
- Stock exported to {path}
- Eligible: {days} days since last — ده النص اللي بيظهر في شاشة Donor check

---

## 5. قاعدة البيانات (Data Tier)

### 5.1 الجداول — `schema.sql` (إياد)

الـ PDF فيه الحقول الأساسية، وإحنا زودنا حقول محتاجينها للقواعد الإضافية.

**جدول donors:**
- **id** — PK بيزيد تلقائي.
- **name** — نص، مطلوب.
- **blood_type** — نص، مطلوب، ولازم يكون من الـ 8 أنواع (CHECK).
- **birth_date** — نص بصيغة التاريخ، مطلوب. *(زيادة عشان قاعدة السن R4)*
- **weight_kg** — رقم، مطلوب وأكبر من صفر. *(زيادة عشان قاعدة الوزن R4)*
- **phone** — نص، مطلوب ومش متكرر (UNIQUE).
- **last_donation** — تاريخ آخر تبرع، ممكن يكون فاضي لو ما اتبرعش قبل كده.

**جدول requests:**
- **id** — PK.
- **hospital** — نص، مطلوب.
- **blood_type** — نوع الدم المطلوب، من الـ 8 أنواع.
- **units** — عدد الوحدات المطلوبة، أكبر من صفر.
- **status** — pending أو fulfilled أو cancelled، والافتراضي pending.
- **urgent** — 0 أو 1، والافتراضي 0. *(زيادة عشان R6)*
- **created_at** — وقت إنشاء الطلب. *(زيادة عشان نرتب الطلبات بالأقدم)*

**جدول blood_units:**
- **id** — PK.
- **barcode** — نص، مطلوب ومش متكرر (UNIQUE). *(زيادة عشان R7)*
- **donor_id** — FK على donors. ممنوع تمسح متبرع ليه وحدات.
- **blood_type** — من الـ 8 أنواع.
- **collected** — تاريخ السحب.
- **expires** — تاريخ الانتهاء، ولازم يكون بعد تاريخ السحب (CHECK).
- **status** — available أو issued أو expired، والافتراضي available.
- **request_id** — FK على requests، فاضي لحد ما الوحدة تتصرف لطلب.

**العلاقات:**
- متبرع واحد ← وحدات كتير (1:N).
- طلب واحد ← وحدات كتير (1:N)، لأن الطلب الواحد بيتصرف له كذا وحدة وممكن على كذا مرة.

**الفهارس (Indexes):** فهرس على نوع الدم مع تاريخ الانتهاء، وفهرس على حالة الوحدة. بيسرّعوا استعلامات المخزون والمطابقة.

**قرار:** الوحدة المنتهية **مش بتتمسح**، بتتغير حالتها لـ expired. كده الـ FK ما يتكسرش والتاريخ محفوظ.

### 5.2 الاتصال — `connection.py` (إياد)

- **DB_PATH:** متغير فيه اسم ملف الـ DB، والافتراضي `blood_bank.db`.
- **set_db_path(path):** بتغير مسار الـ DB. الاختبارات بتستخدمها عشان تشتغل على DB مؤقتة.
- **get_connection():** بتفتح اتصال وترجعه. لازم كل مرة:
  - تخلي الصفوف ترجع بأسماء الأعمدة (row factory).
  - تفعّل الـ foreign keys، لأن SQLite بيقفلها افتراضياً **في كل اتصال جديد**، مش مرة واحدة وخلاص.
- **init_db():** بتقرا ملف `schema.sql` وتنفذه.
- **دوال تحويل:** دالة بتحول صف واحد لـ dictionary، ودالة بتحول قائمة صفوف لـ list of dictionaries.

**فكرة مهمة (الـ conn الاختياري):**
- كل دالة كتابة في الـ repos بتاخد parameter اختياري اسمه `conn`.
- لو حد بعتلها اتصال، تشتغل عليه ومتعملش commit (اللي ناداها هو اللي هيعمل commit في الآخر).
- لو محدش بعت، تفتح اتصال لنفسها وتعمل commit.
- ده اللي بيخلي الـ service تعمل كذا عملية في **transaction واحدة**: يا كلهم ينجحوا يا ولا واحد.

### 5.3 المتبرعين — `donors_repo.py` (إياد)

| الدالة | بتاخد | بترجع / بتعمل |
|---|---|---|
| add_donor | name, blood_type, birth_date, weight_kg, phone | الـ id الجديد. لو الموبايل متكرر ترمي ValidationError برسالة Phone number already registered |
| get_donor | donor_id | بيانات المتبرع أو None |
| list_donors | — | كل المتبرعين |
| search_donors | نص للبحث، ونوع دم اختياري | المتبرعين اللي اسمهم أو موبايلهم فيه النص |
| update_donor | donor_id، وphone أو weight_kg | تعدل الحقل المبعوت بس |
| update_last_donation | donor_id، التاريخ، conn اختياري | تحدث آخر تبرع |
| delete_donor | donor_id | تمسح. لو ليه وحدات ترمي ValidationError برسالة Donor has blood units... |
| eligible_donors | today | المتبرعين اللي ما اتبرعوش أو آخر تبرع لهم من 90 يوم أو أكتر |

> eligible_donors مطلوبة بالاسم في الـ roadmap. هي بتفلتر الـ 90 يوم بس، أما السن والوزن فبيتفحصوا في الـ logic.

### 5.4 الوحدات — `units_repo.py`

**جزء إياد (الإدخال والقراءة):**

| الدالة | بتاخد | بترجع / بتعمل |
|---|---|---|
| insert_unit | donor_id, blood_type, collected, expires, barcode, conn اختياري | الـ id الجديد. لو الـ barcode متكرر ترمي ValidationError برسالة Barcode exists |
| get_unit | unit_id | بيانات الوحدة أو None |
| get_unit_by_barcode | barcode | بيانات الوحدة أو None |
| next_unit_number | — | أكبر id موجود + 1 (أنس بيستخدمها لتوليد الـ barcode) |
| list_units | حالة اختيارية | الوحدات ومعاها اسم المتبرع (بـ JOIN مع donors) |

**جزء إيتن (المخزون والصلاحية):**

| الدالة | بتاخد | بترجع / بتعمل |
|---|---|---|
| stock_by_type | today | عدد الوحدات الصالحة لكل نوع، والـ 8 أنواع موجودين حتى لو العدد صفر |
| valid_units | blood_type, today | الوحدات الصالحة من النوع ده، مرتبة بتاريخ الانتهاء من الأقرب للأبعد (الأقدم الأول) |
| expiring_soon | عدد الأيام, today | الوحدات الصالحة اللي هتنتهي خلال المدة دي |
| mark_expired | today | تغير حالة الوحدات المتاحة المنتهية لـ expired وترجع عددهم |

### 5.5 الطلبات والصرف — `requests_repo.py` (إيتن)

| الدالة | بتاخد | بترجع / بتعمل |
|---|---|---|
| create_request | hospital, blood_type, units, urgent | الـ id الجديد، والحالة pending |
| get_request | request_id | بيانات الطلب **ومعاها عدد الوحدات اللي اتصرفت له لحد دلوقتي** (issued_count) أو None |
| list_requests | حالة اختيارية | الطلبات مرتبة: العاجل الأول، وبعدين الأقدم. وكل طلب معاه issued_count |
| issued_count | request_id | عدد الوحدات اللي اتصرفت للطلب ده |
| update_status | request_id, status, conn اختياري | تغير الحالة |
| cancel_request | request_id | تخلي الحالة cancelled (ده بديل الحذف) |
| mark_issued | unit_id, request_id, conn اختياري | تخلي الوحدة issued وتربطها بالطلب، **بشرط** إنها لسه available. لو مش متاحة ترجع False |
| issue_units | request_id, قائمة unit_ids | تصرف الوحدات دي للطلب (شرحها تحت) |

**إزاي issue_units بتشتغل (الصرف الجزئي):**

1. تفتح transaction واحدة.
2. لكل وحدة في القائمة تنادي mark_issued. أي وحدة اتصرفت في الوقت ده لحد تاني بتتخطى ومش بتوقف العملية.
3. تحسب issued_count الجديد للطلب.
4. لو issued_count وصل لعدد الوحدات المطلوبة، تغير الحالة لـ fulfilled. لو لسه أقل، الحالة تفضل pending.
5. تعمل commit. لو حصل أي error في النص، rollback كامل ومفيش حاجة تتغير.
6. ترجع عدد اللي اتصرف في المرة دي، والـ issued_count الكلي، والحالة الجديدة.

### 5.6 التقارير — `reports.py` (إيتن)

- **export_stock_csv(path, today):** تكتب ملف CSV فيه الأعمدة: barcode, blood_type, donor_name, collected, expires, days_left, status. ترجع المسار.
- استخدموا encoding اسمه `utf-8-sig` عشان الملف يفتح صح في Excel.
- لو فولدر exports مش موجود تعمله.
- **(Bonus)** export_requests_csv: نفس الفكرة للطلبات، ومعاها issued_count.

### 5.7 البيانات التجريبية — `seed.py` (إياد)

بيتشغل بـ `uv run python -m src.db.seed`، بيمسح الـ DB ويملاها من جديد. البيانات لازم تخدم الـ demo والاختبارات:

**8 متبرعين** بالـ 8 أنواع، منهم:
- **Karim M.** نوع O-، آخر تبرع من 97 يوم ← يظهر Eligible (زي شاشة الـ PDF).
- متبرع آخر تبرع له من 30 يوم ← يترفض بـ Donated less than 90 days ago.
- متبرع وزنه 48 كجم ← يترفض بـ Donor not eligible.
- متبرع ما اتبرعش خالص.

**حوالي 25 وحدة:**
- A+ كتير (حوالي 18)، وO- قليل (3) عشان يظهر Critical stock: O-.
- A- قليل (2) عشان نقدر نعمل demo للصرف الجزئي.
- وحدة هتنتهي بعد يومين (تحذير الصلاحية).
- وحدة منتهية (للاختبار ولزر Remove expired).

**3 طلبات:** واحد عاجل، وواحد عادي، وواحد fulfilled.

> الـ seed بيكتب مباشرة بالـ repos، مش بالـ services، لأنه محتاج يحط تواريخ قديمة ممكن القواعد ترفضها.

---

## 6. الكلاسات (Models)

### Donor — `models/donor.py` (أيمن)

**الحقول:** id, name, blood_type, birth_date, weight_kg, phone, last_donation (ممكن فاضي).

**الـ methods:**
- **from_dict / to_dict:** تحويل من وإلى dictionary (عشان الـ repos بترجع dicts).
- **age(on_date):** السن في التاريخ ده. خلي بالك: لو عيد ميلاده لسه ما جاش السنة دي، السن سنة أقل.
- **days_since_last_donation(on_date):** عدد الأيام من آخر تبرع، أو None لو ما اتبرعش.
- **ineligibility_reasons(on_date):** قائمة أسباب الرفض. فاضية لو مؤهل. فيها رسالة R1 لو أقل من 90 يوم، ورسالة R4 لو السن أو الوزن مش مظبوط.
- **is_eligible(on_date):** صح لو مفيش أسباب رفض.
- **validate_can_donate(on_date):** لو فيه أسباب رفض ترمي ValidationError بأول سبب. R1 بيتفحص الأول.
- **validate_fields (static):** تتأكد من بيانات التسجيل: الاسم مش فاضي، النوع صح، تاريخ الميلاد صح ومش في المستقبل، الوزن رقم موجب، الموبايل أرقام بس.

### BloodUnit — `models/blood_unit.py` (أنس)

**الحقول:** id, barcode, donor_id, blood_type, collected, expires, status, request_id.

**الـ methods:**
- **new (classmethod):** تعمل وحدة جديدة وتحسب expires = collected + 35 يوم (R2).
- **from_dict / to_dict.**
- **is_expired(today):** صح لو expires قبل النهارده.
- **days_left(today):** الأيام الباقية لحد الانتهاء.
- **is_expiring_soon(today, days):** صح لو الباقي 3 أيام أو أقل.
- **make_barcode (static):** تاخد رقم وترجع barcode بالشكل U-044 (الرقم 3 خانات).

### Request — `models/request.py` (معاذ)

**الحقول:** id, hospital, blood_type, units, urgent, status, created_at, issued_count.

**الـ methods:**
- **from_dict / to_dict.**
- **is_pending():** صح لو الحالة pending.
- **remaining():** عدد الوحدات الباقية = units − issued_count.
- **is_complete():** صح لو الباقي صفر.
- **validate_fields (static):** المستشفى مطلوب، النوع صح، عدد الوحدات رقم صحيح من 1 لـ 20.

---

## 7. الـ Services (Logic Tier) — دي اللي أنور بيستخدمها

**شكل الرد الموحد:** كل service method بترجع dictionary فيه:
- **ok:** صح.
- **message:** رسالة نجاح (الـ UI يعرضها كـ info).
- **warnings:** قائمة تحذيرات (الـ UI يعرض كل واحدة كـ warning).
- **data:** البيانات نفسها.

ولو فيه مشكلة، الـ method مش بترجع حاجة، بترمي ValidationError (الـ UI يعرضها كـ error).

### 7.1 DonationService — `donation_service.py` (أيمن)

بياخد StockService وهو بيتعمل، عشان يستخدمه في إنشاء الوحدة.

| الـ method | بتعمل إيه |
|---|---|
| register_donor | تتحقق بـ validate_fields وتضيف المتبرع. الرسالة: Donor registered |
| search_donors | تدور بالنص والنوع |
| get_donor | ترجع المتبرع أو ترمي Donor not found |
| update_donor | تعدل الموبايل أو الوزن بعد التحقق |
| delete_donor | تمسح المتبرع |
| check_eligibility | ترجع: بيانات المتبرع، وهل مؤهل، وعدد الأيام من آخر تبرع، وتاريخ آخر تبرع، وأسباب الرفض، ونص جاهز للعرض زي "Eligible: 97 days since last" |
| donate | تسجل تبرع (الخطوات تحت) |

**خطوات donate** (مطابقة للـ Activity والـ Sequence diagrams):

1. تتأكد من المدخلات: مفيش حاجة فاضية، النوع صح، التاريخ بالصيغة الصح ومش في المستقبل.
2. تجيب المتبرع. لو مش موجود: Donor not found.
3. تتأكد إن النوع المكتوب هو نفس نوع المتبرع المسجل، وإلا: Blood type does not match donor record.
4. تفحص الأهلية بـ validate_can_donate (R1 وR4).
5. تفتح transaction واحدة وجواها: StockService تعمل الوحدة، وdonors_repo تحدث آخر تبرع. لو واحدة فشلت التانية متتنفذش.
6. ترجع رسالة Donation recorded ومعاها بيانات الوحدة، ولو فيه نوع مخزونه قليل يتضاف كـ warning.

### 7.2 StockService — `stock_service.py` (أنس)

| الـ method | بتعمل إيه |
|---|---|
| create_unit | لو مفيش barcode مبعوت تولد واحد بـ next_unit_number وmake_barcode. تعمل BloodUnit.new وتحفظها بـ insert_unit (بتاخد conn اختياري) |
| get_board | ترجع كل اللي تاب Stock محتاجه (تحت) |
| low_stock_alerts | الأنواع اللي مخزونها أقل من 5 (R8) |
| expiry_warnings | الوحدات اللي هتنتهي خلال 3 أيام |
| remove_expired | تنادي mark_expired وترجع رسالة بالعدد |
| export_csv | تنادي export_stock_csv وترجع رسالة بالمسار |

**get_board بترجع في data:**
- **stock:** عدد كل نوع (للمربعات الملونة).
- **units:** قائمة الوحدات الصالحة، كل واحدة فيها barcode والنوع واسم المتبرع وتاريخ السحب وتاريخ الانتهاء والأيام الباقية.
- **low_stock:** قائمة الأنواع القليلة.
- **expiring:** الوحدات اللي قربت تنتهي.

وفي warnings: رسالة Critical stock لكل نوع قليل، ورسالة عن عدد الوحدات اللي هتنتهي.

### 7.3 جدول التوافق — `compatibility.py` (معاذ)

Dictionary المفتاح فيه نوع **المستلم** (المريض)، والقيمة قائمة الأنواع اللي ينفع ياخد منها:

- **O-** ← O- بس.
- **O+** ← O-, O+.
- **A-** ← O-, A-.
- **A+** ← O-, O+, A-, A+.
- **B-** ← O-, B-.
- **B+** ← O-, O+, B-, B+.
- **AB-** ← O-, A-, B-, AB-.
- **AB+** ← الـ 8 أنواع كلهم.

**ترتيب القائمة مهم:** النوع نفسه الأول، وبعدين البدائل، وO- **في الآخر دايماً** لأنه أندر نوع ومحتاجينه للطوارئ. مثلاً A+ يبقى: A+, A-, O+, O-.

ومعاه دالتين:
- **compatible_donor_types(recipient):** ترجع القائمة بالترتيب ده.
- **can_receive(recipient, donor):** صح أو غلط.

### 7.4 MatchingService — `matching_service.py` (معاذ)

| الـ method | بتعمل إيه |
|---|---|
| create_request | تتحقق وتعمل الطلب. الرسالة: Request created، ولو عاجل يتضاف Marked urgent (R6) |
| list_requests | الطلبات بالترتيب: العاجل الأول ثم الأقدم، وكل طلب معاه issued_count والباقي |
| find_matches | الوحدات المتوافقة الصالحة مرتبة (القاعدة تحت) |
| suggest | الوحدات المقترحة للطلب (تحت) |
| issue | الصرف (تحت) |
| cancel | تلغي الطلب. الوحدات اللي اتصرفت قبل كده بتفضل مصروفة |

**ترتيب المطابقة (find_matches):**

1. تمشي على الأنواع المتوافقة **بترتيب القائمة** في جدول التوافق: النوع نفسه، بعدين البدائل، وO- في الآخر.
2. لكل نوع تجيب الوحدات الصالحة بـ valid_units، ودي جاية مرتبة الأقدم الأول (FIFO — R5).
3. تشيل أي وحدة منتهية احتياطي (حتى لو الـ DB المفروض شالتها).
4. تحط القوائم ورا بعض بنفس الترتيب.

يعني النتيجة: كل وحدات النوع المطابق من الأقدم للأحدث، وبعدين البديل الأول من الأقدم للأحدث، وهكذا، وO- آخر حاجة. كده بنصرف الأقدم الأول وفي نفس الوقت بنوفّر O- للحالات اللي مفيش غيره.

**مثال:** طلب A- بـ 3 وحدات، والمتاح وحدتين A- (باقيلهم 6 و10 أيام) ووحدة O- (باقيلها يومين). الاقتراح: A- (6 أيام)، ثم A- (10 أيام)، ثم O- كبديل.

**suggest(request_id):**
- تجيب الطلب وتحسب الباقي (units − issued_count).
- تاخد من find_matches أول عدد = الباقي.
- ترجع في data: الطلب، والوحدات المقترحة، وهل كفاية ولا لأ، وملاحظات للعرض زي "O- is compatible" لكل نوع بديل ظهر في الاقتراح.
- لو مش كفاية تضيف warning إن المتاح أقل من المطلوب.

**issue(request_id) — الصرف الجزئي:**

1. الطلب لازم يكون موجود وحالته pending، وإلا: Request is not pending.
2. تحسب الباقي وتجيب الاقتراح.
3. لو مفيش ولا وحدة متاحة: ترمي No compatible units available، والطلب يفضل pending.
4. لو فيه وحدات (حتى لو أقل من الباقي): تبعتها لـ issue_units في requests_repo.
5. **لو الطلب كمل:** الحالة fulfilled، والرسالة Oldest unit issued ومعاها Request fulfilled.
6. **لو لسه ناقص:** الحالة تفضل pending، والرسالة Oldest unit issued، ومعاها warning بالشكل "Issued 2 of 3 units. Request stays pending".
7. بعد الصرف تضيف تحذيرات المخزون المنخفض من StockService (R8).

لما يدخل دم جديد، الممرضة تختار الطلب تاني وتدوس Issue، فيتصرف الباقي بس. وده بيتكرر لحد ما الطلب يبقى fulfilled.

---

## 8. قواعد العمل (Business Rules)

| ID | القاعدة | الطبقة | فين | الرسالة | النوع | المسؤول |
|---|---|---|---|---|---|---|
| R1 | 90 يوم بين التبرعات | Logic | Donor | Donated less than 90 days ago | Error | أيمن |
| R2 | الوحدة تنتهي بعد 35 يوم | Logic | BloodUnit | — | — | أنس |
| R3 | المطابقة بالتوافق | Logic | MatchingService | O- is compatible | Info | معاذ |
| R4 | السن 18–65 والوزن 50+ | Logic | Donor | Donor not eligible | Error | أيمن |
| R5 | الأقدم يتصرف الأول | Logic | MatchingService + valid_units | Oldest unit issued | Info | معاذ + إيتن |
| R6 | العاجل قبل العادي | Logic | list_requests | Marked urgent | Info | معاذ + إيتن |
| R7 | barcode فريد | Data | UNIQUE + insert_unit | Barcode exists | Error | إياد + أنس |
| R8 | أقل من 5 = تنبيه | UI | low_stock_alerts + تاب Stock | Critical stock: O- | Warning | أنس + أنور |

---

## 9. الواجهة (UI Tier — tkinter) — أنور

### 9.1 عرض الرسائل — `feedback.py`

- 3 دوال صغيرة: واحدة تعرض error، وواحدة warning، وواحدة info، بـ messagebox.
- دالة أساسية اسمها **run_action**، كل زرار في البرنامج بيعدي منها:
  1. تنادي الـ service method جوه try.
  2. لو حصل ValidationError ← تعرض الرسالة كـ error.
  3. لو حصل أي error تاني غير متوقع ← تعرض "Unexpected error" بدل ما البرنامج يقع.
  4. لو نجحت ← تعرض الـ message كـ info، وكل واحدة من الـ warnings كـ warning.
  5. لو فيه حاجة محتاجة تتعمل بعد النجاح (زي تحديث الجدول) تنفذها.

كده الـ try/except مكتوبة مرة واحدة بس، ومش هتتكرر في كل زرار.

### 9.2 النافذة الرئيسية — `app.py`

- **LifeLinkApp:** class بيورث من نافذة tkinter الرئيسية. العنوان LifeLink — Blood Bank Manager.
- بيعمل الـ 3 services مرة واحدة ويبعتهم للتابات.
- فيه متغير **USE_MOCKS**: لو صح يستخدم الـ services الوهمية، لو غلط يستخدم الحقيقية. التبديل في مكان واحد بس.
- **Notebook** (تابات) فيه 3 تابات: Donors وStock وRequests.
- **refresh_all:** بعد أي عملية بتغير المخزون (تبرع، صرف، شيل منتهي) كل التابات تتحدث.
- **(Bonus)** قائمة منسدلة للأدوار فوق: Donor coordinator يروح لتاب Donors، Lab technician لتاب Stock، Hospital nurse لتاب Requests.

### 9.3 تاب Donors — `donors_tab.py`

**أ. التسجيل (Register):**
- خانات: الاسم، النوع (قائمة منسدلة readonly فيها الـ 8 أنواع)، تاريخ الميلاد، الوزن، الموبايل.
- زرار **Register donor**.

**ب. البحث والقائمة:**
- خانة بحث وقائمة منسدلة لفلتر النوع وزرار **Search**.
- جدول (Treeview) بالأعمدة: ID, Name, Type, Last donation, Phone.
- زرار **Update phone** (يطلع نافذة صغيرة يكتب فيها الرقم الجديد).
- زرار **Delete donor** (يسأل "متأكد؟" الأول).

**ج. Donor check (زي شاشة الـ PDF):**
- لما يختار متبرع من الجدول، تتنادى check_eligibility.
- يظهر: الاسم، النوع، آخر تبرع، Eligible: Yes بالأخضر أو No بالأحمر، والسطر الجاهز أو سبب الرفض.
- خانة تاريخ التبرع (فيها تاريخ النهارده افتراضي)، وخانة barcode اختيارية.
- زرار **Record donation** ← بعده refresh_all.

> tkinter ما فيهوش date picker. استخدموا خانة نص عادية بصيغة YYYY-MM-DD، وحطوا فيها تاريخ النهارده كقيمة افتراضية.

### 9.4 تاب Stock — `stock_tab.py`

- **المربعات:** 8 مربعات (صفين × 4)، كل واحد فيه النوع والعدد. لو العدد أقل من 5 الخلفية حمرا ومكتوب low (R8).
- **جدول المخزون:** بالأعمدة Barcode, Type, Donor, Collected, Expires, Days left. الوحدات اللي باقيلها 3 أيام أو أقل بلون برتقالي فاتح (ده بديل "Dataframe with expiry warning" في الـ PDF).
- **سطر تحذيرات** تحت الجدول، زي: O- low · 3 expire in 3d.
- **الأزرار:**
  - **Refresh:** يحدث كل حاجة ويعرض التحذيرات.
  - **Add unit:** نافذة صغيرة فيها Donor ID والتاريخ والـ barcode، وبتستخدم donate (لأن أي وحدة لازم تيجي من تبرع).
  - **Remove expired.**
  - **Export CSV:** يطلع نافذة حفظ ملف، وبعدين export_csv.

### 9.5 تاب Requests — `requests_tab.py`

- **فورم الطلب:** قائمة المستشفيات، قائمة النوع، عداد عدد الوحدات (1 لـ 20)، مربع اختيار Urgent، وزرار **Create request**.
- **جدول الطلبات:** بالأعمدة ID, Hospital, Type, Needed, Issued, Status, Urgent. العاجل فوق وبلون أحمر فاتح. عمود Issued بيوضح الصرف الجزئي (مثلاً 2 من 3).
- **الاقتراحات:** لما يختار طلب، تتنادى suggest ويظهر جدول بالأعمدة Unit, Type, Expires (زي 6d)، وتحته الملاحظات زي O- is compatible، وسطر يقول هيتصرف كام من كام.
- زرار **Issue units** ← بعده refresh_all، وجدول الطلبات يتحدث (Issued يزيد، والحالة تتغير لو كمل).
- زرار **Cancel request**.

### 9.6 الـ services الوهمية — `mock_services.py`

- 3 classes بنفس أسماء الـ methods اللي في القسم 7 بالظبط، وبترجع نفس شكل الـ dictionary ببيانات ثابتة.
- خلي بعض الـ methods ترمي ValidationError عشان تجرب عرض الأخطاء.
- خلي issue الوهمية ترجع حالة صرف جزئي عشان تجرب شكل الـ warning وعمود Issued.

---

## 10. الاختبارات (Testing)

**التشغيل:** `uv run pytest`

**التجهيز (`helpers.py` — إياد):**
- دالة بتعمل ملف DB مؤقت، وتنادي set_db_path عليه، وتنادي init_db.
- كل اختبار بيبدأ بـ DB نضيفة ومش بيلمس الـ DB الحقيقية.
- التواريخ في الاختبارات **ثابتة** (بنبعت today)، عشان النتيجة ما تتغيرش حسب يوم التشغيل.

### الاختبارات الإلزامية الثلاثة (من الـ roadmap)

| # | الاختبار | الملف | المسؤول | المتوقع |
|---|---|---|---|---|
| T1 | متبرع بعد 30 يوم من آخر تبرع | test_donor_rules | أيمن | يترفض بـ Donated less than 90 days ago |
| T2 | وحدة منتهية | test_expiry | أنس | مش بتظهر في find_matches ولا في stock_by_type |
| T3 | O-negative | test_matching | معاذ | لكل نوع من الـ 8، وحدة O- بتطلع في المطابقة |

### اختبارات Bad input والحالات الخاصة

| # | الاختبار | المسؤول |
|---|---|---|
| B1 | نوع دم X+ ← Invalid blood type | أيمن |
| B2 | تاريخ بصيغة غلط زي 02/08/2026 ← Date must be YYYY-MM-DD | أيمن |
| B3 | متبرع عمره 17 أو وزنه 45 ← Donor not eligible | أيمن |
| B4 | طلب بعدد وحدات صفر أو مستشفى فاضي ← ValidationError | معاذ |
| B5 | barcode متكرر ← Barcode exists | أنس |
| B6 | وحدة بـ donor_id مش موجود ← تفشل (FK) | إياد |
| B7 | صرف وحدة متصرفة قبل كده ← بتتخطى ومش بتتصرف مرتين | إيتن |
| B8 | **صرف جزئي:** طلب 3 والمتاح 2 ← يتصرف 2 والحالة pending، وبعد إضافة وحدة وIssue تاني ← fulfilled | معاذ |
| B9 | **ترتيب المطابقة:** طلب A+ وفيه A+ وO- ← A+ يطلع قبل O- حتى لو O- أقدم | معاذ |
| B10 | طلب ومفيش ولا وحدة متوافقة ← No compatible units available والحالة pending | معاذ |

---

## 11. توزيع المهام بالتفصيل

### إياد (Data)

- **I1** — schema.sql (القسم 5.1). *Done:* الـ DB بتتعمل بدون أخطاء.
- **I2** — الـ constraints كلها، وتفعيل الـ foreign keys في كل اتصال. *Done:* B6 بينجح.
- **I3** — connection.py بكل دواله وفكرة الـ conn الاختياري. *Done:* الكل بيستخدمه.
- **I4** — donors_repo كامل (القسم 5.3). *Done:* متجرب من الـ console.
- **I5** — جزء الإدخال والقراءة في units_repo. *Done:* barcode متكرر بيترفض.
- **I6** — seed.py (القسم 5.7). *Done:* الـ demo شغال على البيانات دي.
- **I7** — helpers.py وB6.
- **I8** — رسم الـ ERD + شرح الجداول في الـ README.

### إيتن (Data)

- **E1** — requests_repo: الإنشاء والقراءة والترتيب (العاجل الأول) وتغيير الحالة والإلغاء.
- **E2** — issued_count، ورجوعه مع get_request وlist_requests.
- **E3** — stock_by_type بالـ 8 أنواع.
- **E4** — valid_units مرتبة الأقدم الأول (R5).
- **E5** — mark_issued وissue_units بالصرف الجزئي في transaction (القسم 5.5). *Done:* B7 بينجح.
- **E6** — expiring_soon وmark_expired.
- **E7** — reports.py (+ تقرير الطلبات اختياري). *Done:* الملف بيفتح صح في Excel.
- **E8** — رسم الـ DFD.

### أيمن (Logic + Integration)

- **A1** — فولدر core كامل (القسم 4). **يوم 2 بالكتير.**
- **A2** — class Donor.
- **A3** — R1. *Done:* T1 بينجح.
- **A4** — R4. *Done:* B3 بينجح.
- **A5** — DonationService: التسجيل والبحث والتعديل والحذف.
- **A6** — donate بالـ transaction. *Done:* مطابق للـ Sequence diagram.
- **A7** — check_eligibility. *Done:* شاشة Donor check بتعرض النتيجة.
- **A8** — T1 وB1 وB2 وB3.
- **A9** — الدمج: مراجعة الـ PRs وتشغيل البرنامج كامل.
- **A10** — Activity diagram + الـ README + ملف .gitignore وملفات init في core وmodels وservices.

### أنس (Logic)

- **N1** — class BloodUnit وحساب الصلاحية (R2).
- **N2** — توليد الـ barcode (R7). *Done:* مفيش تكرار.
- **N3** — create_unit (بيدعم الـ conn).
- **N4** — get_board.
- **N5** — low_stock_alerts (R8) وexpiry_warnings.
- **N6** — remove_expired وexport_csv.
- **N7** — T2 وB5.
- **N8** — Sequence diagram.

### معاذ (Logic)

- **M1** — جدول التوافق بالترتيب المتفق عليه (O- في الآخر). *Done:* متجرب على الـ 8 أنواع.
- **M2** — class Request (مع remaining وis_complete).
- **M3** — find_matches بالترتيب (القسم 7.4).
- **M4** — create_request وlist_requests والعاجل (R6).
- **M5** — suggest مع الملاحظات وحساب الباقي.
- **M6** — issue بالصرف الجزئي، وcancel.
- **M7** — T3 وB4 وB8 وB9 وB10.
- **M8** — Use Case diagram (الـ 3 users والـ 8 use cases والـ include).

### أنور (UI)

- **W1** — main.py وapp.py: النافذة والتابات الفاضية. *Done:* `uv run python main.py` بيفتح.
- **W2** — feedback.py وmock_services.py وملف init في ui.
- **W3** — تاب Donors كامل.
- **W4** — تاب Stock كامل.
- **W5** — تاب Requests كامل، مع عمود Issued وسطر "هيتصرف كام من كام".
- **W6** — كل رسالة بتظهر بالنوع الصح حسب جدول القسم 8.
- **W7** — التحويل من الـ mocks للـ services الحقيقية.
- **W8** — (Bonus) قائمة الأدوار.
- **W9** — الاختبار اليدوي لكل الشاشات + تسجيل الـ demo.

---

## 12. الجدول الزمني ونقاط الشغل المشترك

> الأيام تقديرية وتتعدل حسب الـ deadline.

### المرحلة 0 — الانطلاق (يوم 1، الكل)

- مراجعة الـ PDF والـ diagrams.
- الاتفاق على القسم 2 (Conventions) والقسم 7 (العقود). **محدش يبدأ قبلها.**
- أيمن يعمل الـ repo ويرفع الهيكل: الفولدرات والملفات فاضية.

### المرحلة 1 — الأساسات (يوم 2–3)

- **أيمن:** A1 يوم 2 لأن الكل محتاجه.
- **إياد:** I1, I2, I3. ويتأكد من الحقول مع: إيتن ومعاذ (requests وissued_count)، وأيمن (birth_date وweight_kg)، وأنس (barcode وstatus).
- **إيتن:** تراجع الـ schema وتبدأ E1.
- **أنس:** N1, N2. **معاذ:** M1, M2.
- **أنور:** W1, W2، ويتأكد مع الـ backend إن الـ mocks بترجع نفس الشكل.

🔒 **Schema Freeze آخر يوم 3.** بعدها أي تعديل لازم موافقة الـ Data والـ Logic كلهم.

### المرحلة 2 — البيانات والمنطق (يوم 4–7)

- **إياد:** I4 إلى I7. **إيتن:** E2 إلى E6.
- **أيمن:** A2 إلى A7. **أنس:** N3 إلى N6. **معاذ:** M3 إلى M6.
- **أنور:** W3, W4, W5 على الـ mocks.

**الشغل المشترك:**
- **أيمن + إياد** (يوم 4–5): donate والـ transaction مع donors_repo.
- **أنس + إياد** (يوم 4–5): insert_unit وcreate_unit والـ barcode.
- **معاذ + إيتن** (يوم 5–6): valid_units وissue_units والصرف الجزئي. **لازم يجربوا سيناريو B8 مع بعض في الـ console.**
- **أنس + معاذ** (يوم 6): التنبيهات بعد الصرف.
- **أنور + كل Logic** (يوم 6–7): أيمن لتاب Donors، أنس لتاب Stock، معاذ لتاب Requests.

### المرحلة 3 — التكامل (يوم 8–9، الكل)

- أنور: W7. أيمن: A9.
- جربوا الـ flows كاملة:
  1. تسجيل متبرع ← فحص الأهلية ← تسجيل تبرع ← الوحدة تظهر في Stock.
  2. طلب عاجل ← اقتراح ← صرف جزئي (pending) ← تبرع جديد ← صرف تاني ← fulfilled.
  3. شيل المنتهي ← تصدير CSV.
- أي bug يتسجل ويتوزع على صاحب الجزء.

### المرحلة 4 — الاختبار (يوم 10)

- كل واحد يكمل اختباراته (القسم 10).
- الكل يشغل الاختبارات على main ولازم كلها تعدي.
- أنور: اختبار يدوي لكل زرار ورسالة.

### المرحلة 5 — الإضافات والتسليم (يوم 11–12)

- تنبيه المخزون المنخفض (أنور + أنس) — متغطي أصلاً في W4.
- الـ diagrams في docs (كل واحد بتاعه).
- الـ README (أيمن + إياد وإيتن).
- الـ demo (أنور، والكل يراجع).
- مراجعة نهائية وتنضيف الكود (الكل).

---

## 13. التسليم (Delivery)

### الـ Diagrams

الـ PDF بيطلب 4، وإحنا هنسلم 5:

- **Use Case** — معاذ
- **Activity** — أيمن
- **Sequence** — أنس
- **Data Flow (DFD)** — إيتن
- **ERD** — إياد (زيادة)

ارسموها بـ draw.io، ولازم تطابق الكود: أسماء الجداول والـ functions والرسائل.

### محتويات الـ README

1. اسم المشروع والمشكلة والـ users الثلاثة.
2. المتطلبات: `uv` وPython 3.15+.
3. تجهيز البيئة: `uv sync`.
4. التشغيل: الأول `uv run python -m src.db.seed` وبعدين `uv run python main.py`.
5. الاختبارات: `uv run pytest`.
6. هيكل المشروع والـ 3 tiers.
7. الـ Schema والعلاقات (إياد وإيتن).
8. جدول القواعد R1–R8 والرسائل.
9. ملاحظة إن رسائل Gradio اتنفذت بـ messagebox.
10. شرح الصرف الجزئي وترتيب المطابقة.
11. الـ diagrams.
12. الفريق وتوزيع الشغل.

### سكريبت الـ Demo (دقيقتين)

1. **(0:00–0:15)** تاب Stock: المربعات، وCritical stock: O-، والوحدات اللي قربت تنتهي.
2. **(0:15–0:45)** تاب Donors: Karim M. ← Eligible ← Record donation ← رسالة نجاح. وبعدين متبرع من 30 يوم ← رسالة خطأ.
3. **(0:45–1:30)** تاب Requests: طلب A- عاجل بـ 3 وحدات ← Marked urgent ← الاقتراح (A- الأول وبعدين O- is compatible) ← Issue ← Oldest unit issued. ولو عايز توري الصرف الجزئي، اعمل طلب أكبر من المتاح ووري إنه Issued 2 of 3 وفضل pending.
4. **(1:30–1:50)** Remove expired وExport CSV وفتح الملف.
5. **(1:50–2:00)** تشغيل الاختبارات والكل بيعدي.

---

## 14. شغل الـ Git

- **الفرع الرئيسي:** main، محدش يرفع عليه مباشرة.
- **الفروع:** feature/ayman-donation, feature/anas-units, feature/moaz-matching, feature/ayad-schema, feature/eitan-requests, feature/anwar-ui.
- **Pull Request** لكل مهمة أو مجموعة صغيرة، وأيمن يراجع ويدمج.
- **المراجعة المتبادلة:** كل Logic بيراجع كود الـ Data اللي بيستخدمه، وإياد وإيتن بيراجعوا بعض، وأنور بيراجع أي تغيير في شكل الردود.
- **Commit messages:** تبدأ بكود المهمة، مثلاً: I4: add donors_repo CRUD.
- اسحب آخر تحديث من main كل يوم قبل ما تبدأ.
- **ممنوع رفع** ملف الـ DB أو فولدر exports.

---

## 15. المخاطر (Risks)

| الخطر | الحل |
|---|---|
| تغيير الـ schema بعد ما الكل بدأ | Schema Freeze يوم 3 |
| أنور مستني الـ backend | mocks من يوم 2 بنفس العقود |
| كل واحد بيرمي أخطاء بشكل مختلف | ValidationError وmessages.py من أيمن يوم 2 |
| رسائل مختلفة عن الـ PDF | الكل بيستخدم ثوابت messages.py |
| نسيان تفعيل الـ foreign keys | جوه get_connection واختبار B6 |
| وحدة تتصرف مرتين | mark_issued بتتأكد إنها available، واختبار B7 |
| حالة الطلب غلط بعد الصرف الجزئي | issue_units بتحسب issued_count جوه الـ transaction، واختبار B8 |
| استهلاك O- في طلبات ليها بديل | O- آخر الترتيب، واختبار B9 |
| اختبارات بتفشل حسب تاريخ النهارده | الـ services بتاخد today |
| تعارضات Git | فرع لكل واحد ودمج يومي صغير |
| شغل كتير على أنور | الردود جاهزة من الـ services، وrun_action بيوحد الرسائل، وكل Logic بيراجع تابه معاه |

---

## 16. Definition of Done النهائي

- [ ] على جهاز جديد: تثبيت `uv`، ثم `uv sync`، وبعدها البرنامج والاختبارات يشتغلوا بأوامر `uv run` من غير تثبيت يدوي للحزم.
- [ ] الـ 3 tiers منفصلين، ومفيش sqlite3 برا db ولا tkinter برا ui.
- [ ] 3 جداول بـ PK وFK وconstraints.
- [ ] 3+ classes وValidationError.
- [ ] Donors: إضافة وعرض وبحث وتعديل وحذف.
- [ ] R1–R8 متنفذين برسائل الـ PDF بالحرف.
- [ ] الصرف الجزئي شغال والطلب يفضل pending لحد ما يكمل.
- [ ] ترتيب المطابقة: النوع نفسه ← البدائل ← O-، وكل نوع الأقدم الأول.
- [ ] كل زرار بيعدي على run_action.
- [ ] تصدير CSV بيفتح في Excel.
- [ ] كل الاختبارات بتعدي.
- [ ] README و4 diagrams (+ ERD) وفيديو دقيقتين.
