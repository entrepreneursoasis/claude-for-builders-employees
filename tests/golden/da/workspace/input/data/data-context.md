# Data Context: noor-beauty-data.xlsx

مرجع البيانات الأساسي لكل تحليلات Noor Beauty. أي تحليل لاحق يعتمد على هذا الملف للتعريفات، العلاقات بين الأوراق، وقواعد التنظيف الإلزامية.

**الملف:** `noor-beauty-data.xlsx` (5 أوراق)
**النشاط:** علامة تجميل (beauty brand) تبيع في الخليج عبر قنوات digital وretail
**الفترة الزمنية الرئيسية:** يناير 2025 حتى مايو 2026 (17 شهر)
**العملة:** درهم إماراتي (AED) في كل الأوراق

---

## 1. ورقة Products (24 صف)

كتالوج المنتجات. صف واحد لكل منتج. هذا هو المرجع الرئيسي (dimension table) لكل ما يتعلق بالمنتجات.

| العمود | النوع | المعنى |
|---|---|---|
| `SKU` | text | المعرّف الفريد للمنتج (primary key). الصيغة: بادئة الفئة + رقم، مثل `SK-001` |
| `Product Name` | text | اسم المنتج التجاري |
| `Category` | text | الفئة: Skincare (6)، Haircare (4)، Makeup (5)، Fragrance (5)، Body Care (4) |
| `Unit Cost (AED)` | number | تكلفة الوحدة. يُستخدم لحساب هامش الربح |
| `Unit Price (AED)` | number | سعر البيع الرسمي (list price) قبل الخصم |
| `Launch Date` | date | تاريخ إطلاق المنتج. من 2024-06-01 إلى 2025-05-01 |

بادئات SKU حسب الفئة: `SK` = Skincare، `HC` = Haircare، `MK` = Makeup، `FR` = Fragrance، `BC` = Body Care.

ملاحظة: 6 منتجات أُطلقت بعد بداية فترة المبيعات (مثل SK-005 في فبراير 2025 وFR-005 في مايو 2025). عند تحليل أداء منتج، احسب من تاريخ إطلاقه وليس من بداية الفترة، وإلا ستظلم المنتجات الجديدة.

## 2. ورقة Sales (7,954 صف)

سجل المعاملات (fact table). صف واحد لكل سطر طلب. هذه الورقة الأساسية لأي تحليل إيرادات.

| العمود | النوع | المعنى |
|---|---|---|
| `Order ID` | text | معرّف الطلب بصيغة `ORD-xxxxx`. **ليس فريداً** (انظر قواعد التنظيف) |
| `Order Date` | date | تاريخ الطلب. من 2025-01-01 إلى 2026-05-31 |
| `SKU` | text | foreign key إلى Products |
| `Channel` | text | قناة البيع: Instagram، TikTok Shop، Website، Noon، Amazon.ae، Retail Store. **التهجئة غير موحّدة** (انظر قواعد التنظيف) |
| `City` | text | مدينة العميل: Dubai، Abu Dhabi، Sharjah، Riyadh، Jeddah، Dammam، Doha، Kuwait City. فيها 60 قيمة فارغة |
| `Customer ID` | text | foreign key إلى Customers (تغطية كاملة 100%) |
| `Quantity` | number | الكمية من 1 إلى 3. **القيم السالبة (-1) = مرتجعات** (8 صفوف) |
| `Unit Price (AED)` | number | سعر البيع الفعلي وقت الطلب. **6 صفوف فيها سعر = 0** (أخطاء إدخال، السعر الصحيح في Products) |
| `Discount %` | number | نسبة الخصم: 0، 5، 10، 15، أو 20 |

**معادلة الإيراد اللي نشتغل فيها:**
`Revenue = Quantity × Unit Price (AED) × (1 − Discount % / 100)`

**معادلة هامش الربح:** `Margin = Revenue − (Quantity × Unit Cost)` حيث Unit Cost من Products عبر SKU.

## 3. ورقة Customers (900 صف)

سجل العملاء. صف واحد لكل عميل. كل Customer ID في Sales موجود هنا، بلا استثناء.

| العمود | النوع | المعنى |
|---|---|---|
| `Customer ID` | text | المعرّف الفريد (primary key). الصيغة `Cxxxx` من C1000 |
| `Signup Date` | date | تاريخ التسجيل. من 2025-01-01 إلى 2026-03-29 |
| `City` | text | مدينة العميل (نفس قائمة المدن الثماني، بدون فراغات) |
| `Age Group` | text | الفئة العمرية: 18-24، 25-34، 35-44، 45+ |
| `Acquisition Channel` | text | قناة اكتساب العميل (نفس قنوات البيع الست، تهجئة نظيفة هنا) |

ملاحظة: `City` هنا أنظف من `City` في Sales. عند الحاجة لمدينة موثوقة، اعتمد Customers عبر join على Customer ID.

## 4. ورقة Marketing Spend (85 صف)

الإنفاق التسويقي الشهري لكل قناة. صف واحد لكل (شهر × قناة): 17 شهر × 5 قنوات.

| العمود | النوع | المعنى |
|---|---|---|
| `Month` | text | الشهر بصيغة `YYYY-MM`. من 2025-01 إلى 2026-05 |
| `Channel` | text | القنوات الرقمية الخمس فقط: Instagram، TikTok Shop، Website، Noon، Amazon.ae |
| `Spend (AED)` | number | الإنفاق الإعلاني الشهري |
| `Impressions` | number | عدد مرات الظهور |
| `Clicks` | number | عدد النقرات |

**تنبيه مهم:** Retail Store غير موجودة هنا. أي حساب ROAS أو CAC على مستوى القنوات يجب أن يستثني مبيعات Retail Store، وإلا ستنسب إيرادات بلا إنفاق مقابل.

**مقاييس جاهزة:** CTR = Clicks / Impressions، CPC = Spend / Clicks، ROAS الشهري = إيراد القناة في الشهر / إنفاقها.

## 5. ورقة Inventory (24 صف)

لقطة مخزون حالية (snapshot، ليست تاريخية). صف واحد لكل SKU، تغطي كل الكتالوج.

| العمود | النوع | المعنى |
|---|---|---|
| `SKU` | text | foreign key إلى Products (تطابق كامل 1:1) |
| `Current Stock` | number | المخزون الحالي بالوحدات |
| `Reorder Level` | number | حد إعادة الطلب |
| `Avg Monthly Units Sold` | number | متوسط المبيعات الشهرية بالوحدات |

**مقاييس جاهزة:** أشهر التغطية = Current Stock / Avg Monthly Units Sold. المنتج تحت الخطر إذا Current Stock أقل من Reorder Level (مثل SK-001 وHC-004 وMK-005).

---

## العلاقات بين الأوراق (Entity Relationships)

```
Products (SKU) ──1:N──> Sales (SKU)
Customers (Customer ID) ──1:N──> Sales (Customer ID)
Products (SKU) ──1:1──> Inventory (SKU)
Marketing Spend (Month + Channel) ──N:N──> Sales (شهر Order Date + Channel)
```

- Sales هي fact table المركزية، والباقي dimensions حولها.
- ربط Marketing بـ Sales يتم على مستوى (شهر، قناة) بعد توحيد تهجئة Channel وتحويل Order Date إلى `YYYY-MM`.
- `Acquisition Channel` في Customers تصلح لتحليل قيمة العميل حسب مصدر الاكتساب (CLV by acquisition source)، وهي غير `Channel` في Sales (قناة الشراء قد تختلف عن قناة الاكتساب).

## قواعد التنظيف الإلزامية (طبّقها قبل أي تحليل)

1. **توحيد تهجئة Channel في Sales:** 45 صف فيها تهجئة مختلفة (`instagram `، `NOON`، `Tiktok shop`، `retail store`، `amazon.ae`، `website`). وحّدها: trim ثم mapping إلى الأسماء القياسية الست. بدون هذا، أي group by على القناة يعطي 12 قناة بدل 6.
2. **المرتجعات:** 8 صفوف بكمية -1. أبقها في حسابات صافي الإيراد (net revenue)، واستثنها من عدّ الطلبات ومعدلات التحويل.
3. **أسعار صفرية:** 6 صفوف في Sales بسعر 0. صحّحها بسعر القائمة من Products عبر SKU، أو استثنها وأشر لذلك.
4. **المدن الفارغة:** 60 صف في Sales بدون City. للتحليل الجغرافي: اجلب المدينة من Customers عبر Customer ID، وما تبقى فارغاً ضعه في فئة Unknown.
5. **Order ID المكرر:** 35 طلباً مكرراً بالكامل (70 صفاً متطابقاً). هذه duplicates إدخال وليست طلبات متعددة الأسطر، فاحذف التكرار (`drop_duplicates`) قبل حساب الإيراد، وإلا تتضخم الأرقام.

## أخطاء شائعة يجب تجنبها

- حساب ROAS شامل Retail Store: القناة بلا إنفاق تسويقي مسجّل.
- مقارنة منتجات أُطلقت في تواريخ مختلفة على نفس الفترة دون تطبيع (normalize) من تاريخ الإطلاق.
- استخدام `Unit Price` من Products بدل سعر البيع الفعلي في Sales: الفرق الحقيقي يظهر في الصفوف الصفرية فقط، لكن الخصم يُحتسب دائماً من سعر Sales.
- الخلط بين `Acquisition Channel` (مصدر العميل) و`Channel` (قناة الطلب).
- نسيان أن Inventory لقطة حالية: لا تصلح لتحليل تاريخ المخزون.

## أرقام مرجعية للتحقق (Sanity Checks)

- إجمالي الصفوف في Sales: 7,954 (قبل حذف التكرارات) / 7,919 بعد الحذف.
- الإيراد الإجمالي الخام (قبل التنظيف، شامل المرتجعات والأسعار الصفرية): ~859,860 AED.
- عدد العملاء: 900، كلهم نشطون في Sales.
- عدد المنتجات: 24، كلها ظهرت في Sales وكلها في Inventory.
