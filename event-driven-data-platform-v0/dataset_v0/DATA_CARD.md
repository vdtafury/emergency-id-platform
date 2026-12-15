# Data Card - v0

- عدد المواطنين: 300
- seed: 42 (نفس الـ seed بيطلّع نفس الملفات)
- كل البيانات اصطناعية، والرقم القومي بكود محافظة 99 فمش بيطابق أي شخص حقيقي

## الأعداد
- سجل مدني: 300
- مستشفى: مرضى 234 / حساسية 37 / أمراض 83
- صيدلية: 188 سطر صرف
- تأمين: 263
- أحداث: 1323 -> {"AllergyUpdated": 59, "ConditionUpdated": 83, "BloodTypeRecorded": 242, "CoverageUpdated": 446, "IdentityRegistered": 302, "MedicationDispensed": 191}

## التوزيعات
- الأعمار: 1-17 (25%) / 18-39 (35%) / 40-64 (28%) / 65-90 (12%)
- فصائل الدم: O+ حوالي 52% و A+ 24% و B+ 16% و AB+ 4% والباقي سالب
- حساسية: حوالي 12% من مرضى المستشفى
- مستشفى 70% / صيدلية 60% / تأمين 85% من المواطنين

## العيوب المدسوسة
- IMPOSSIBLE_DATE: 7
- MISSING_BLOOD_TYPE: 7
- STALE_ALLERGY: 2
- DUPLICATE_RECORD: 6
- ALLERGY_DISPENSING_CONFLICT: 5
- STALE_VERSION_EVENT: 7
- DUPLICATE_EVENT: 13
- BAD_SCHEMA_EVENT: 10

التفاصيل والسلوك المتوقع لكل عيب في `ground_truth/injected_issues.csv`.

## ملاحظات
- مستشفى واحدة بس في v0
- العينة صغيرة فبعض العيوب أعدادها قليلة
- مفيش نصوص حرة لسه

## التحقق
python generator/validate_dataset.py dataset_v0 schemas/event_envelope.v1.json
