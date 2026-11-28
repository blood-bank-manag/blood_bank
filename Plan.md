# خطة مشروع Blood Bank Manager (LifeLink)

## 1. الفريق والأدوار

| العضو | الدور | المسؤولية الأساسية |
|---|---|---|
| **أيمن** | Backend | الـ Donor وقواعد الأهلية، وخدمة التبرع (`DonationService`)، وتجميع الشغل (Integration) |
| **أنس** | Backend | الـ BloodUnit والصلاحية (35 يوم)، والـ barcode، وتنبيه المخزون المنخفض |
| **معاذ** | Backend | الـ Request والـ `MatchingService` (التوافق، FIFO، الطلبات العاجلة) |
| **إياد** | Database | تصميم الـ Schema، وجدولي `Donors` و`Blood_Units`، والـ Seed data |
| **إيتن** | Database | جدول `Requests`، واستعلامات المخزون، و`mark_issued`، والـ CSV export |
| **أنور** | Frontend | واجهة Gradio بالتابات الثلاثة وربطها بالـ services |

> المشروع مقسم لـ 3 طبقات: **Data tier** (إياد وإيتن)، **Logic tier** (أيمن وأنس ومعاذ)، **UI tier** (أنور).

---

## 2. هيكل المشروع (Project Structure)

```
blood_bank/
├── app.py                  # نقطة التشغيل (أنور)
├── db/
│   ├── schema.sql          # إياد
│   ├── connection.py       # إياد
│   ├── donors_repo.py      # إياد
│   ├── units_repo.py       # إياد + إيتن
│   ├── requests_repo.py    # إيتن
│   └── seed.py             # إياد
├── models/
│   ├── donor.py            # أيمن
│   ├── blood_unit.py       # أنس
│   ├── request.py          # معاذ
│   └── exceptions.py       # أيمن (ValidationError)
├── services/
│   ├── donation_service.py # أيمن
│   ├── stock_service.py    # أنس
│   ├── matching_service.py # معاذ
│   └── compatibility.py    # معاذ (الـ dict)
├── ui/
│   ├── donors_tab.py       # أنور
│   ├── stock_tab.py        # أنور
│   └── requests_tab.py     # أنور
├── tests/
│   ├── test_donor_rules.py     # أيمن
│   ├── test_expiry.py          # أنس
│   └── test_matching.py        # معاذ
└── README.md               # الكل
```

---

## 3. توزيع المهام بالتفصيل

### إياد (Database)

| # | المهمة | التفاصيل | Done when |
|---|---|---|---|
| I1 | تصميم الـ Schema | جداول `donors`, `blood_units`, `requests` حسب الـ ERD | `schema.sql` شغال بدون أخطاء |
| I2 | الـ Constraints | PK وFK (`donor_id`, `request_id`)، و`barcode UNIQUE` (R7)، و`PRAGMA foreign_keys = ON` | إدخال بـ FK غلط بيفشل |
| I3 | `connection.py` | دالة `get_connection()` وتهيئة الـ DB | الكل بيستخدم نفس الدالة |
| I4 | `donors_repo.py` | `add_donor()`, `get_donor(id)`, `update_last_donation(id, date)`, `eligible_donors()` | CRUD متجرب من الـ console |
| I5 | `units_repo.py` (الإدخال) | `insert_unit(...)`, `get_unit(id)` | الوحدة بتتسجل مع الـ donor_id |
| I6 | `seed.py` | 8 donors بأنواع دم مختلفة، وكام وحدة بتواريخ مختلفة (واحدة قربت تنتهي وواحدة منتهية) | `python seed.py` بيملا الـ DB |

### إيتن (Database)

| # | المهمة | التفاصيل | Done when |
|---|---|---|---|
| E1 | `requests_repo.py` | `create_request(...)`, `get_request(id)`, `update_status(id, status)`, `list_requests()` | CRUD متجرب |
| E2 | `stock_by_type()` | عدد الوحدات المتاحة لكل نوع (`request_id IS NULL` وغير منتهية) | بترجع dict زي `{"O-": 3, "A+": 18}` |
| E3 | `valid_units(type)` | الوحدات الصالحة (`expires >= today`) مرتبة بالأقدم أولاً (R5) | الترتيب صح |
| E4 | `mark_issued(unit_id, request_id)` | تحدّث `request_id` في **transaction** | لو فشل الـ commit مفيش تغيير نصف |
| E5 | `expiring_soon(days)` | الوحدات اللي هتنتهي خلال X يوم (للتحذير في الـ UI) | بترجع الوحدات الصح |
| E6 | CSV export | `export_stock_csv()` | الملف بيتفتح في Excel |
| E7 | `delete_expired()` | حذف أو تعليم الوحدات المنتهية | الوحدات المنتهية مش بتظهر |

### أيمن (Backend)

| # | المهمة | التفاصيل | Done when |
|---|---|---|---|
| A1 | `exceptions.py` | `ValidationError` موحد للكل | الكل بيستخدمه |
| A2 | كلاس `Donor` | الحقول وطريقة `age()` | الكلاس شغال |
| A3 | قاعدة 90 يوم (R1) | `days_since_last_donation()`، ويرمي `ValidationError("Donated less than 90 days ago")` | اختبار: متبرع بعد 30 يوم بيترفض |
| A4 | قاعدة السن والوزن (R4) | 18-65 سنة و50 كجم أو أكتر، ويرمي `"Donor not eligible"` | شغال |
| A5 | `DonationService.donate(donor_id, blood_type, date)` | يتحقق من المدخلات، ويقرأ الـ donor، ويفحص الأهلية، وينده على `StockService.create_unit`، ويحدّث `last_donation` | يطابق الـ Sequence Diagram |
| A6 | `check_eligibility(donor_id)` | ترجع `(eligible, days_since_last)` لشاشة Donor check | الـ UI بيعرض النتيجة |
| A7 | الـ Integration | يدمج الـ branches ويحل التعارضات ويشغل الـ app كاملة | الـ app كلها شغالة |

### أنس (Backend)

| # | المهمة | التفاصيل | Done when |
|---|---|---|---|
| N1 | كلاس `BloodUnit` | الحقول، و`expires = collected + 35 يوم` (R2) | الحساب صح |
| N2 | توليد الـ barcode | دالة بتولد barcode فريد (مثلاً `U-044`) (R7) | مفيش تكرار |
| N3 | `StockService.create_unit(donor, type, date)` | تنشئ `BloodUnit` وتحفظها عن طريق `units_repo` | الوحدة بتتسجل |
| N4 | `remove_expired()` | تستدعي `delete_expired` من إيتن | مفيش وحدة منتهية في المخزون |
| N5 | `low_stock_alerts(threshold=5)` | ترجع الأنواع اللي مخزونها أقل من 5 (R8)، وتحتفظ بالرسالة `"Critical stock: O-"` | بترجع قايمة الأنواع |
| N6 | `expiry_warnings()` | الوحدات اللي هتنتهي خلال 3 أيام | بترجع قايمة |
| N7 | اختبار الصلاحية | وحدة منتهية ما تتحسبش في المخزون | الاختبار بينجح |

### معاذ (Backend)

| # | المهمة | التفاصيل | Done when |
|---|---|---|---|
| M1 | `compatibility.py` | dict التوافق الكامل لـ 8 أنواع (O- يدي أي نوع، AB+ ياخد من أي نوع) | متجرب على كل الأنواع |
| M2 | كلاس `Request` | الحقول: hospital, type, units, status, urgent | شغال |
| M3 | `MatchingService.find_matches(request)` | يجيب الوحدات الصالحة المتوافقة، ويشيل المنتهية، ويرتبها FIFO (R5) | بترجع الوحدات بالترتيب الصح |
| M4 | الأولوية للعاجل (R6) | `list_requests` ترتب العاجل الأول، والرسالة `"Marked urgent"` | العاجل بيتخدم قبل العادي |
| M5 | `issue_units(request_id)` | تنده على `mark_issued` لكل وحدة، وتحدّث حالة الطلب، وتصدر `"Oldest unit issued"` | الطلب بيتقفل |
| M6 | حالة النقص | لو الوحدات ما كفتش يفضل الطلب `pending` | الرسالة صح |
| M7 | اختبار التوافق | O-negative يغطي أي طلب | الاختبار بينجح |

### أنور (Frontend)

| # | المهمة | التفاصيل | Done when |
|---|---|---|---|
| W1 | هيكل الـ app | `gr.Blocks` وتلات تابات: Donors, Stock, Requests | الـ app بتفتح في المتصفح |
| W2 | Mock services | دوال وهمية بترجع بيانات ثابتة عشان يشتغل من غير ما يستنى الـ backend | الشاشات بتشتغل بـ mock data |
| W3 | تاب Donors | فورم التسجيل، وشاشة Donor check (آخر تبرع، Eligible/Not، زر Record donation) | يطابق التصميم |
| W4 | تاب Stock | `gr.Dataframe` للمخزون، وتحذير الصلاحية، وتنبيه المخزون المنخفض، وزر Add unit | التنبيهات بتظهر |
| W5 | تاب Requests | اختيار المستشفى والنوع، وجدول الوحدات المقترحة، وزر Issue units | يطابق التصميم |
| W6 | عرض الرسائل | ربط `ValidationError` بـ `gr.Error`، والتحذيرات بـ `gr.Warning`، والنجاح بـ `gr.Info` | كل رسالة بتظهر بالنوع الصح |
| W7 | استبدال الـ mock | ربط الشاشات بالـ services الحقيقية | الـ flow كامل شغال |
| W8 | CSV export و(اختياري) Role dropdown | زر تحميل CSV، وتبديل الأدوار | الزر شغال |

---

## 4. العقود بين الأعضاء (Interfaces)

لازم الكل يتفق عليها **قبل ما يبدأ أي حد**:

```python
# db (إياد + إيتن)  ->  يستخدمها أيمن وأنس ومعاذ
add_donor(name, blood_type, birth_date, weight_kg, phone) -> int
get_donor(donor_id) -> dict
update_last_donation(donor_id, date) -> None
insert_unit(donor_id, blood_type, collected, expires, barcode) -> int
stock_by_type() -> dict[str, int]
valid_units(blood_type) -> list[dict]        # الأقدم أولاً
mark_issued(unit_id, request_id) -> None
create_request(hospital, blood_type, units, urgent) -> int

# services (أيمن وأنس ومعاذ)  ->  يستخدمها أنور
DonationService.donate(donor_id, blood_type, date) -> dict   # يرمي ValidationError
DonationService.check_eligibility(donor_id) -> dict
StockService.get_board() -> dict          # المخزون والتنبيهات والتحذيرات
MatchingService.suggest(request_id) -> list[dict]
MatchingService.issue(request_id) -> dict
```

**قاعدة مهمة:** الـ UI ما يكلمش الـ DB مباشرة أبداً، ولا الـ DB تعرف أي حاجة عن الـ UI. كل شيء يمر على الـ services.

---

## 5. الجدول الزمني ونقاط الشغل المشترك

> الأيام تقديرية وتتعدل حسب الـ deadline.

### المرحلة 0: الانطلاق (اليوم 1، الكل مع بعض)

**الكل (6 أفراد)**، اجتماع واحد:

- يراجعوا الـ ERD والـ workflows.
- يتفقوا على الـ Interfaces في القسم 4 ويكتبوها في `README`.
- يتفقوا على هيكل المشروع وقواعد الـ Git.
- أيمن يعمل الـ repo ويرفع الهيكل الفاضي.

### المرحلة 1: التصميم والبيانات (اليوم 2-3)

| بيشتغلوا | الشغل | بيحتاجوا يتكلموا مع بعض |
|---|---|---|
| إياد | I1, I2, I3 | **مع إيتن**: يتأكدوا من الـ schema قبل ما يتجمد |
| إيتن | يراجع الـ schema، ويبدأ E1 | **مع معاذ**: شكل جدول `requests` وعمود `urgent` |
| أيمن | A1, A2 | **مع إياد**: حقول `donors` (`birth_date`, `weight_kg`) |
| أنس | N1, N2 | **مع إياد**: حقول `blood_units` (`barcode`, `expires`) |
| معاذ | M1, M2 | **مع إيتن**: الطلبات والحالات (`pending/fulfilled`) |
| أنور | W1, W2 | **مع أيمن وأنس ومعاذ**: شكل البيانات اللي هترجع (الـ dicts) عشان الـ mocks تطابقها |

🔒 **Schema Freeze في آخر اليوم 3:** بعدها أي تعديل على الـ schema لازم يتفق عليه كل الـ backend والـ database.

### المرحلة 2: طبقة البيانات والمنطق (اليوم 4-7)

| بيشتغلوا | الشغل |
|---|---|
| إياد | I4, I5, I6 |
| إيتن | E1 إلى E5 |
| أيمن | A3, A4, A5, A6 |
| أنس | N3 إلى N6 |
| معاذ | M3 إلى M6 |
| أنور | W3, W4, W5 على الـ mocks |

**الشغل المشترك:**

- **أيمن + إياد** (اليوم 4-5): `donors_repo` و`DonationService.donate`.
- **أنس + إياد** (اليوم 4-5): `insert_unit` و`create_unit`.
- **معاذ + إيتن** (اليوم 5-6): `valid_units` و`mark_issued` و`MatchingService`. لازم يتجربوا مع بعض في الـ console.
- **أنس + معاذ** (اليوم 6): `low_stock_alerts` و`issue_units`، عشان تنبيه المخزون بيتحسب بعد الصرف.
- **أنور + كل Backend** (اليوم 6-7): كل واحد يراجع مع أنور الـ service بتاعه والـ messages. أيمن للتاب Donors، أنس للـ Stock، معاذ للـ Requests.

### المرحلة 3: التكامل (اليوم 8-9)

**الكل مع بعض:**

- أنور يستبدل الـ mocks بالـ services الحقيقية (W7).
- أيمن يدمج الـ branches (A7).
- يجربوا الـ flows الاتنين كاملين: Record donation، وCreate request ثم Issue.
- أي bug يتسجل ويتوزع على صاحب الجزء.

### المرحلة 4: الاختبار (اليوم 10)

| المهمة | المسؤول |
|---|---|
| متبرع بعد 30 يوم بيترفض | أيمن |
| وحدة منتهية ما بتتطابقش أبداً | أنس |
| O-negative بيغطي أي طلب | معاذ |
| اختبارات الـ DB (FK, barcode unique, transaction) | إياد وإيتن |
| اختبار الـ UI يدوي لكل الشاشات والرسائل | أنور |

**الكل:** يشغلوا كل الاختبارات مع بعض على الـ main.

### المرحلة 5: الإضافات والتسليم (اليوم 11-12)

| المهمة | المسؤول |
|---|---|
| تنبيه المخزون المنخفض في الـ UI + CSV export | أنور وإيتن |
| `README` (تنصيب وتشغيل) | أيمن |
| شرح الـ DB والـ schema في الـ README | إياد وإيتن |
| Demo من دقيقتين (فيديو) | أنور، والكل يراجع |
| مراجعة نهائية وتنضيف الكود | الكل |

---

## 6. شغل الـ Git

- **الفرع الرئيسي:** `main`، محدش يرفع عليه مباشرة.
- **كل واحد له فرع:** `feature/ayman-donation`, `feature/anas-units`, `feature/moaz-matching`, `feature/ayad-schema`, `feature/eitan-requests`, `feature/anwar-ui`.
- **Pull Request** لكل مهمة، وأيمن يراجع ويدمج.
- **المراجعة المتبادلة:** كل Backend بيراجع كود الـ DB اللي بيستخدمه، وإياد وإيتن بيراجعوا بعض.
- **Commit messages:** بتبدأ باسم المهمة، زي `I4: add donors_repo CRUD`.

---

## 7. جدول المخاطر (Risks)

| الخطر | الحل |
|---|---|
| تغيير الـ schema بعد ما الكل بدأ | Schema Freeze في اليوم 3 |
| أنور مستني الـ backend | يشتغل على mocks من اليوم 2 |
| كل Backend بيرمي أخطاء بشكل مختلف | `ValidationError` موحد من أيمن في اليوم 2 |
| تعارضات Git | فرع لكل واحد، ودمج يومي صغير |
| أنواع الدم والتواريخ بصيغ مختلفة | الاتفاق من البداية: `"O-"` نص، والتواريخ `YYYY-MM-DD` |
