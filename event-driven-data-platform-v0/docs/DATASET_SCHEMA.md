# سكيما البيانات الاصطناعية — Dataset Schema (v0)

> كل البيانات اصطناعية. الرقم القومي المولَّد = 14 رقم بكود محافظة **99** (غير موجود في مصر) فلا يطابق أي شخص حقيقي.
> كل مؤسسة لها **أسماء أعمدة مختلفة عمدًا** — الـ Adapter هو اللي يحوّلها للشكل الموحد (عقد الأحداث).

## 1) السجل المدني — `civil_registry/citizens.csv`  (source_institution_id = `civil-registry`)
| العمود | النوع | ملاحظة |
|---|---|---|
| civil_id | PK `CIV-000001` | source_record_id |
| national_id | char(14) | اصطناعي، فريد |
| full_name_ar / full_name_en | text | |
| date_of_birth | date | |
| gender | M/F | |
| governorate_code | char(2) | |
| civil_status | ACTIVE/DECEASED | |
| is_synthetic | `true` | علامة صريحة |
| updated_at / version | ISO-8601 UTC / int | |

## 2) المستشفى — `hospital/*.csv`  (`hospital-a`)
**patients.csv**: `pt_id` (PK `HP-`), `nid`, `pt_name_ar`, `pt_name_en`, `birth_dt`, `sex`, `abo_rh` (فصيلة الدم — قد تكون فارغة), `reg_date`, `updated_ts`, `rec_version`
**allergies.csv**: `alg_id` (`HA-`), `pt_id` FK, `substance`, `sev_code` (**1=LOW 2=MODERATE 3=HIGH**), `reaction_txt`, `status_cd` (**A=ACTIVE R=RESOLVED**), `noted_on`, `updated_ts`, `rec_version` (1–3)
**conditions.csv**: `cond_id` (`HC-`), `pt_id` FK, `icd10`, `cond_name`, `onset_dt`, `status_cd`, `is_critical`, `updated_ts`, `rec_version`

## 3) الصيدلية — `pharmacy/dispensing.csv`  (`pharmacy-a`)
`rx_line_id` (PK `RX-`), `nat_no` (الرقم القومي), `drug_text` (الاسم **كما كُتب**: تجاري/عربي/علمي/أرقام عربية), `active_ing` (**فارغ غالبًا** ~70%), `dose_text`, `qty`, `dispensed_at`, `pharmacy_branch`, `rec_version`

## 4) التأمين — `insurance/members.csv`  (`insurance-a`)
`member_no` (PK `INS-`), `national_id`, `plan_code` (BASIC/PLUS/PREMIUM), `plan_status` (ACTIVE/EXPIRED/SUSPENDED), `coverage_from`, `coverage_to`, `updated_at`, `version` (1–2)

## 5) الأحداث — `events/events_arrival_order.jsonl`
سطر = حدث بشكل `schemas/event_envelope.v1.json`. **ترتيب الأسطر = ترتيب الوصول للوسيط** (فيه تكرار وتأخير وأحداث تالفة عمدًا).
| event_type | المصدر | يتولد من |
|---|---|---|
| IdentityRegistered | civil-registry | citizens |
| BloodTypeRecorded | hospital-a | patients (`UNKNOWN` لو فارغة) |
| AllergyUpdated | hospital-a | allergies (حدث لكل إصدار) |
| ConditionUpdated | hospital-a | conditions |
| MedicationDispensed | pharmacy-a | dispensing |
| CoverageUpdated | insurance-a | members (حدث لكل إصدار) |

## 6) Ground Truth — `ground_truth/`
- `injected_issues.csv`: كل عيب مدسوس: `issue_type`, السجل، `expected_behavior` (السلوك الصحيح للنظام).
- `drug_normalization.csv`: لكل سطر صرف → المادة الفعالة الصحيحة (لـ NLP/ML).
- `citizen_index.csv`: `citizen_ref` ↔ الرقم القومي ↔ المعرفات المحلية (**للاختبار فقط، لا يدخل أي لوحة BI**).

## التحويل: Adapter → الشكل الموحد
| المؤسسة | الحقل المحلي | الموحد |
|---|---|---|
| hospital | `sev_code` 1/2/3 | `severity` LOW/MODERATE/HIGH |
| hospital | `status_cd` A/R | `status` ACTIVE/RESOLVED |
| hospital | `abo_rh` فارغ | `blood_type` = `UNKNOWN` |
| hospital | `nid` / pharmacy `nat_no` / insurance `national_id` | `citizen_ref` (عبر Identity DB) |
| pharmacy | `drug_text` | `drug_name_raw` (بدون تطبيع) |
