# Data Context · itqan-projects-data.xlsx

مرجع البيانات الأساسي لكل تحليلات إتقان للهندسة والمقاولات (شركة افتراضية للتدريب). أي تحليل لاحق يعتمد على هذا الملف للتعريفات، العلاقات بين الأوراق، وقواعد التنظيف الإلزامية.

**الملف:** `itqan-projects-data.xlsx` (5 أوراق)
**النشاط:** شركة هندسة ومقاولات (تصميم، إشراف، أعمال كهروميكانيكية، أعمال مدنية، صيانة) مقرها دبي ومشاريعها بالإمارات والسعودية
**الفترة الزمنية الرئيسية:** يناير 2025 حتى مايو 2026 (17 شهر)
**العملة:** درهم إماراتي (AED) في كل الأوراق

---

## 1. ورقة Services (24 صف)

كتالوج الخدمات. صف واحد لكل خدمة. هذا هو المرجع الرئيسي (dimension table) لكل ما يتعلق بالخدمات.

| العمود | النوع | المعنى |
|---|---|---|
| `Service Code` | text | المعرّف الفريد للخدمة (primary key). الصيغة: بادئة الفئة + رقم، مثل `SV-001` |
| `Service Name` | text | اسم الخدمة |
| `Category` | text | الفئة: Supervision (6)، Design (4)، MEP Works (5)، Civil Works (5)، Maintenance (4) |
| `Unit Cost (AED)` | number | تكلفة الوحدة (ساعات مهندسين ومواد). يُستخدم لحساب هامش الربح |
| `Unit Price (AED)` | number | سعر الوحدة الرسمي قبل الخصم |
| `Introduced Date` | date | تاريخ إضافة الخدمة للكتالوج. من 2024-06-01 إلى 2025-05-01 |

بادئات الأكواد حسب الفئة: `SV` = Supervision، `DS` = Design، `MP` = MEP Works، `CV` = Civil Works، `MT` = Maintenance.

الوحدة تختلف حسب الخدمة: شهر إشراف، حزمة تصميم، كتلة أعمال، طابق، كيلومتر طريق، عقد سنوي. `Quantity` في Work Orders هي عدد هذه الوحدات.

ملاحظة: 5 خدمات أُضيفت بعد بداية فترة البيانات (مثل SV-005 في فبراير 2025 وCV-005 في مايو 2025). عند تحليل أداء خدمة، احسب من تاريخ إضافتها وليس من بداية الفترة.

## 2. ورقة Work Orders (7,954 صف)

سجل أوامر العمل والفوترة (fact table). صف واحد لكل سطر أمر عمل. هذه الورقة الأساسية لأي تحليل إيرادات.

| العمود | النوع | المعنى |
|---|---|---|
| `Work Order ID` | text | معرّف أمر العمل بصيغة `WO-xxxxx`. **ليس فريداً** (انظر قواعد التنظيف) |
| `Order Date` | date | تاريخ أمر العمل. من 2025-01-01 إلى 2026-05-31 |
| `Service Code` | text | foreign key إلى Services |
| `Channel` | text | قناة وصول العمل: LinkedIn، Tender Portal، Website، Referral، Exhibition، Direct Sales. **التهجئة غير موحّدة** (انظر قواعد التنظيف) |
| `City` | text | مدينة المشروع: Dubai، Abu Dhabi، Sharjah، Riyadh، Jeddah، Dammam، Doha، Kuwait City. فيها 60 قيمة فارغة |
| `Client ID` | text | foreign key إلى Clients (تغطية كاملة 100%) |
| `Quantity` | number | عدد الوحدات من 1 إلى 3. **القيم السالبة (-1) = إلغاء أو اعتماد مرتجع** (8 صفوف) |
| `Unit Price (AED)` | number | سعر الوحدة الفعلي وقت التعاقد. **6 صفوف فيها سعر = 0** (أخطاء إدخال، السعر الصحيح في Services) |
| `Discount %` | number | نسبة الخصم: 0، 5، 10، 15، أو 20 |

**معادلة الإيراد:** `Revenue = Quantity × Unit Price (AED) × (1 − Discount % / 100)`
**معادلة هامش الربح:** `Margin = Revenue − (Quantity × Unit Cost)` حيث Unit Cost من Services عبر Service Code.

## 3. ورقة Clients (900 صف)

سجل العملاء. صف واحد لكل عميل. كل Client ID في Work Orders موجود هنا.

| العمود | النوع | المعنى |
|---|---|---|
| `Client ID` | text | المعرّف الفريد (primary key). الصيغة `CLxxxx` من CL1000 |
| `Signup Date` | date | تاريخ أول تعاقد. من 2025-01-01 إلى 2026-03-29 |
| `City` | text | مدينة العميل (نفس قائمة المدن الثماني، بدون فراغات) |
| `Client Size` | text | حجم العميل: Small، Medium، Large، Mega |
| `Acquisition Channel` | text | قناة اكتساب العميل (نفس القنوات الست، تهجئة نظيفة هنا) |

ملاحظة: `City` هنا أنظف من `City` في Work Orders. عند الحاجة لمدينة موثوقة، اعتمد Clients عبر join على Client ID.

## 4. ورقة BD Spend (85 صف)

إنفاق تطوير الأعمال الشهري لكل قناة (إعلانات LinkedIn، رسوم منصات العطاءات، المعارض، الموقع، برنامج الإحالة). صف واحد لكل (شهر × قناة): 17 شهر × 5 قنوات.

| العمود | النوع | المعنى |
|---|---|---|
| `Month` | text | الشهر بصيغة `YYYY-MM`. من 2025-01 إلى 2026-05 |
| `Channel` | text | القنوات الخمس اللي لها إنفاق: LinkedIn، Tender Portal، Website، Referral، Exhibition |
| `Spend (AED)` | number | الإنفاق الشهري |
| `Impressions` | number | مرات الظهور أو العرض (للعطاءات: مرات عرض المناقصة) |
| `Clicks` | number | التفاعل أو الاستفسارات |

**تنبيه مهم:** Direct Sales غير موجودة هنا. أي حساب عائد على الإنفاق على مستوى القنوات يجب أن يستثني أعمال Direct Sales، وإلا ستنسب إيرادات بلا إنفاق مقابل.

**مقاييس جاهزة:** CTR = Clicks / Impressions، تكلفة الاستفسار = Spend / Clicks، العائد الشهري على الإنفاق = إيراد القناة في الشهر / إنفاقها.

## 5. ورقة Capacity (24 صف)

لقطة سعة حالية (snapshot، ليست تاريخية). صف واحد لكل خدمة، تغطي كل الكتالوج.

| العمود | النوع | المعنى |
|---|---|---|
| `Service Code` | text | foreign key إلى Services (تطابق كامل 1:1) |
| `Available Hours` | number | ساعات المهندسين المتاحة هذا الشهر للخدمة |
| `Required Hours` | number | الساعات المطلوبة لتغطية الأعمال المتعاقد عليها |
| `Avg Monthly Hours Billed` | number | متوسط الساعات المفوترة شهرياً |

**مقاييس جاهزة:** أيام التغطية = 30 × Available Hours / Avg Monthly Hours Billed. الخدمة تحت الخطر إذا Available Hours أقل من Required Hours (مثل SV-001 وDS-004 وMP-005).

---

## العلاقات بين الأوراق

```
Services (Service Code) ──1:N──> Work Orders (Service Code)
Clients (Client ID) ──1:N──> Work Orders (Client ID)
Services (Service Code) ──1:1──> Capacity (Service Code)
BD Spend (Month + Channel) ──N:N──> Work Orders (شهر Order Date + Channel)
```

- Work Orders هي fact table المركزية، والباقي dimensions حولها.
- ربط BD Spend بـ Work Orders يتم على مستوى (شهر، قناة) بعد توحيد تهجئة Channel وتحويل Order Date إلى `YYYY-MM`.
- `Acquisition Channel` في Clients تصلح لتحليل قيمة العميل حسب مصدر الاكتساب، وهي غير `Channel` في Work Orders (قناة الأمر قد تختلف عن قناة الاكتساب).

## قواعد التنظيف الإلزامية (طبّقها قبل أي تحليل)

1. **توحيد تهجئة Channel في Work Orders:** 45 صف فيها تهجئة مختلفة (`linkedin `، `REFERRAL`، `Tender portal`، `direct sales`، `exhibition`، `website`). وحّدها: trim ثم mapping إلى الأسماء القياسية الست. بدون هذا، أي group by على القناة يعطي 12 قناة بدل 6.
2. **الإلغاءات:** 8 صفوف بكمية -1. أبقها في حسابات صافي الإيراد، واستثنها من عدّ أوامر العمل.
3. **أسعار صفرية:** 6 صفوف بسعر 0. صحّحها بسعر القائمة من Services عبر Service Code، أو استثنها وأشر لذلك.
4. **المدن الفارغة:** 60 صف بدون City. للتحليل الجغرافي: اجلب المدينة من Clients عبر Client ID، وما تبقى فارغاً ضعه في فئة Unknown.
5. **Work Order ID المكرر:** 35 أمر عمل مكرر بالكامل (70 صفاً متطابقاً). هذه duplicates إدخال وليست أوامر متعددة الأسطر، فاحذف التكرار قبل حساب الإيراد.

## أخطاء شائعة يجب تجنبها

- حساب العائد على الإنفاق شامل Direct Sales: القناة بلا إنفاق مسجّل.
- مقارنة خدمات أُضيفت في تواريخ مختلفة على نفس الفترة دون تطبيع من تاريخ الإضافة.
- استخدام `Unit Price` من Services بدل السعر الفعلي في Work Orders: الفرق يظهر في الصفوف الصفرية فقط، لكن الخصم يُحتسب دائماً من سعر Work Orders.
- الخلط بين `Acquisition Channel` (مصدر العميل) و`Channel` (قناة الأمر).
- نسيان أن Capacity لقطة حالية: لا تصلح لتحليل تاريخ السعة.

## أرقام مرجعية للتحقق

- إجمالي الصفوف في Work Orders: 7,954 (قبل حذف التكرارات) / 7,919 بعد الحذف.
- صافي الإيراد بعد التنظيف: ~85.68 مليون AED.
- عدد العملاء: 900، كلهم نشطون في Work Orders.
- عدد الخدمات: 24، كلها ظهرت في Work Orders وكلها في Capacity.
- أعلى خدمة إيراداً: SV-001 Site Supervision Month (~14.6 مليون AED)، وسعتها تكفي 15 يوماً فقط.
- حصة Tender Portal من الإيراد: 9.2% في أول 3 أشهر، 29.7% في آخر 3 أشهر.
