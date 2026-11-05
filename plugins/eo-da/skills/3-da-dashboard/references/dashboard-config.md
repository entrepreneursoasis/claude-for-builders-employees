# ملف إعداد اللوحة · dashboard-config.json
Claude بيكتبه من الموجز، والسكربت `build_dashboard.py` بيبني منه اللوحة. كل المفاتيح نصوص عادية، وبتقدر تعدّلها بإيدك.

| المفتاح | شو هو | مثال |
|---|---|---|
| `title` `reader` `decision` `period` `updated` `currency` | الرأس | `"currency": "AED"` |
| `assumptions` | افتراضات بسطر | `["المرتجعات محسوبة بالسالب"]` |
| `fact.sheet` | ورقة الحقائق (صف لكل عملية) | `"Work Orders"` |
| `fact.date` | عمود التاريخ (الشهر = أول ٧ حروف) | `"Order Date"` |
| `fact.value` | قيمة الصف: عمود جاهز `{"column": "Revenue"}`، أو ضرب أعمدة مع خصم | `{"multiply": ["Quantity", "Unit Price (AED)"], "discount_pct": "Discount %"}` |
| `fact.order_id` | للعدّ بدون تكرار ومتوسط الطلب (لازم لمؤشرات `distinct` و `avg_per`) | `"Work Order ID"` |
| `fact.units` | عمود الوحدات (لازم لمؤشر `units`) | `"Quantity"` |
| `fact.from` | ابدأ من شهر (للملفات الكبيرة) | `"2025-01"` |
| `filters` | ٣ كحد أقصى. من نفس الورقة، أو من ورقة ثانية بمفتاح | `{"column": "Category", "label": "الفئة", "from_sheet": "Services", "key": "Service Code"}` |
| `kpis` | ٤ كحد أقصى. `type`: `sum` · `distinct` · `avg_per` (بدون الإلغاءات والمرتجعات، زي التحليل) · `units` | `{"label": "صافي الإيراد", "type": "sum", "source": "Work Orders"}` |
| `sections` | سؤال لكل قسم. `chart`: `trend` · `bar:<label الفلتر>` · `share:<label الفلتر>` | `{"question": "أي قناة كبرت؟", "chart": "share:القناة", "insight": "ركّز على..."}` |
| `tables` | جداول ثابتة من أجوبة التحليل (ما بتتغير مع الفلاتر) | `{"question": "...", "columns": [...], "rows": [[...]], "insight": "...", "source": "..."}` |
| `alerts` | ٣ كحد أقصى، من التحليل | `{"text": "...", "action": "..."}` |
| `gaps` | شو ما بتقدر البيانات تجاوبه | `["هامش الربح: ما في تكلفة توصيل"]` |
| `colors` | ألوان الهوية (اختياري) | `{"primary": "#4A1E3F", "alert": "#C0392B"}` |

جودة البيانات بتنقرا لحالها من `cleaning-log.md` بمجلد البيانات النظيفة.
مثال للشكل (أعمدة ملف التدريب إتقان للهندسة والمقاولات، والنصوص بين [ ] بتتبدّل من موجزك وأجوبتك): `example-config.json` بنفس المجلد.
الخصم مكتوب 10 يعني 10%؟ `discount_pct`. مكتوب 0.1؟ `discount_fraction`.
