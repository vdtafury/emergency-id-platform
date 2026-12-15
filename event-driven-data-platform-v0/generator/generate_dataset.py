#!/usr/bin/env python3
# مولد البيانات الاصطناعية للمشروع
# تشغيل: python generate_dataset.py --n 300 --seed 42 --out ../dataset_v0 --version v0
# الرقم القومي بكود محافظة 99 عشان مايطابقش حد حقيقي
import argparse, csv, hashlib, json, os, random, uuid
from collections import Counter
from datetime import date, datetime, timedelta, timezone

GENERATOR_VERSION = "0.1.0"
NOW = datetime(2026, 11, 16, 10, 0, 0, tzinfo=timezone.utc)  # تاريخ ثابت
SYNTH_GOV = "99"

# reference data
MALE = [("محمد", "Mohamed"), ("أحمد", "Ahmed"), ("محمود", "Mahmoud"), ("مصطفى", "Mostafa"),
        ("علي", "Ali"), ("حسن", "Hassan"), ("حسين", "Hussein"), ("إبراهيم", "Ibrahim"),
        ("عمر", "Omar"), ("خالد", "Khaled"), ("يوسف", "Youssef"), ("طارق", "Tarek"),
        ("هشام", "Hisham"), ("كريم", "Karim"), ("عبد الرحمن", "Abdelrahman"), ("سعيد", "Saeed"),
        ("ياسر", "Yasser"), ("وليد", "Walid"), ("أيمن", "Ayman"), ("شريف", "Sherif")]
FEMALE = [("فاطمة", "Fatma"), ("مريم", "Mariam"), ("سارة", "Sara"), ("نور", "Nour"),
          ("هدى", "Hoda"), ("منى", "Mona"), ("آية", "Aya"), ("دعاء", "Doaa"),
          ("رنا", "Rana"), ("سلمى", "Salma"), ("إيمان", "Eman"), ("نهى", "Noha"),
          ("ياسمين", "Yasmin"), ("أميرة", "Amira"), ("هالة", "Hala"), ("ندى", "Nada")]
FAMILY = [("السيد", "ElSayed"), ("عبد الله", "Abdallah"), ("الشافعي", "ElShafei"), ("النجار", "ElNaggar"),
          ("حجازي", "Hegazy"), ("البنا", "ElBanna"), ("منصور", "Mansour"), ("فهمي", "Fahmy"),
          ("زكي", "Zaki"), ("عبد العال", "AbdElAal"), ("الجمال", "ElGamal"), ("صبري", "Sabry"),
          ("رمضان", "Ramadan"), ("شحاتة", "Shehata"), ("الدسوقي", "ElDesouky"), ("غنيم", "Ghoneim")]
GOV_CODES = ["01", "02", "03", "04", "11", "12", "13", "14", "15", "16", "21", "22", "23", "31", "33"]

BLOOD = ["O+", "A+", "B+", "AB+", "O-", "A-", "B-", "AB-"]
BLOOD_W = [0.52, 0.24, 0.16, 0.04, 0.015, 0.012, 0.008, 0.005]

# اسم الدواء، الفئة، الأسماء المكتوبة
DRUGS = {
    "Ibuprofen":      dict(cls="NSAID", v=["Brufen 400", "بروفين ٤٠٠", "Ibuprofen 400mg", "BRUFEN400", "بروفين 400 مجم"]),
    "Paracetamol":    dict(cls="ANALGESIC", v=["Panadol Extra", "بنادول اكسترا ٥٠٠", "Paracetamol 500 mg", "Cetal 500", "بانادول اكسترا"]),
    "Amoxicillin":    dict(cls="PENICILLIN", v=["Amoxil 500", "اموكسيل ٥٠٠", "Amoxicillin 500mg", "أموكسيسيلين 500"]),
    "Amoxicillin/Clavulanate": dict(cls="PENICILLIN", v=["Augmentin 1g", "اوجمنتين ١ جم", "Hibiotic 1g", "اوجمنتين 625"]),
    "Metformin":      dict(cls="ANTIDIABETIC", v=["Glucophage 500", "جلوكوفاج ٥٠٠", "Cidophage 500", "Metformin 850mg"]),
    "Amlodipine":     dict(cls="CCB", v=["Norvasc 5", "نورفاسك ٥", "Amlodipine 5mg", "Amlor 5"]),
    "Salbutamol":     dict(cls="BRONCHODILATOR", v=["Ventolin inhaler", "فنتولين بخاخ", "Salbutamol 100mcg"]),
    "Diclofenac":     dict(cls="NSAID", v=["Voltaren 50", "فولتارين ٥٠", "Cataflam 50", "كاتافلام 50"]),
    "Atorvastatin":   dict(cls="STATIN", v=["Lipitor 20", "ليبيتور ٢٠", "Atorvastatin 20mg", "Tarden 20"]),
    "Levothyroxine":  dict(cls="THYROID", v=["Eltroxin 100", "الاتروكسين ١٠٠", "Levothyroxine 100mcg"]),
    "Aspirin":        dict(cls="NSAID", v=["Aspirin 81", "اسبرين ٨١", "Aspocid 75", "Aspirin Protect 100"]),
    "Sulfamethoxazole/Trimethoprim": dict(cls="SULFA", v=["Septrin", "سبترين", "Bactrim DS", "Sutrim"]),
    "Warfarin":       dict(cls="ANTICOAGULANT", v=["Marevan 5", "ماريفان ٥", "Warfarin 5mg"]),
    "Omeprazole":     dict(cls="PPI", v=["Losec 20", "لوسيك ٢٠", "Omeprazole 20mg", "Gastrazole 20"]),
}
ACUTE = ["Ibuprofen", "Paracetamol", "Amoxicillin", "Amoxicillin/Clavulanate", "Diclofenac", "Aspirin",
         "Sulfamethoxazole/Trimethoprim", "Omeprazole"]
DOSES = ["قرص ٣ مرات يوميا", "1 tab bid", "1 tablet daily", "قرص مرة يوميا", "2 puffs prn", "قرص كل ١٢ ساعة", None]

# المادة -> (الفئة، الأدوية المتعارضة)
ALLERGENS = {
    "Penicillin": ("PENICILLIN", {"Amoxicillin", "Amoxicillin/Clavulanate"}),
    "Sulfa drugs": ("SULFA", {"Sulfamethoxazole/Trimethoprim"}),
    "NSAIDs": ("NSAID", {"Ibuprofen", "Diclofenac", "Aspirin"}),
    "Aspirin": ("NSAID", {"Aspirin"}),
    "Peanuts": ("FOOD", set()),
    "Shellfish": ("FOOD", set()),
    "Eggs": ("FOOD", set()),
    "Latex": ("LATEX", set()),
}
ALLERGEN_W = [0.26, 0.09, 0.10, 0.05, 0.18, 0.12, 0.08, 0.12]
REACTIONS = ["Rash", "Anaphylaxis", "Urticaria", "Swelling", "Breathing difficulty", "Vomiting", None]

# icd10، الاسم، أقل سن، الاحتمال، حرج؟، دواء المداومة
CONDITIONS = [
    ("E11", "Type 2 Diabetes Mellitus", 30, 0.12, True, "Metformin"),
    ("I10", "Essential Hypertension", 35, 0.15, True, "Amlodipine"),
    ("J45", "Asthma", 3, 0.07, True, "Salbutamol"),
    ("E78", "Hyperlipidemia", 35, 0.08, False, "Atorvastatin"),
    ("E03", "Hypothyroidism", 20, 0.04, False, "Levothyroxine"),
    ("I48", "Atrial Fibrillation", 55, 0.04, True, "Warfarin"),
    ("K21", "GERD", 18, 0.06, False, "Omeprazole"),
    ("G40", "Epilepsy", 5, 0.01, True, None),
    ("N18", "Chronic Kidney Disease", 45, 0.02, True, None),
]
AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


# helpers
def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rand_dt(rng, start, end):
    secs = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randint(0, max(secs, 1)))


def write_csv(path, rows, fields):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fields})


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def vary_name_ar(rng, name):
    parts = name.split()
    for _ in range(10):
        p = list(parts)
        op = rng.choice(["drop_mid", "ya", "ta", "alef", "swap"])
        s = " ".join(p)
        if op == "drop_mid" and len(p) > 3:
            p.pop(2); s = " ".join(p)
        elif op == "ya":
            s = s.replace("ى", "ي") if "ى" in s else s.replace("ي", "ى", 1)
        elif op == "ta":
            s = s.replace("ة", "ه") if "ة" in s else s
        elif op == "alef":
            s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
        elif op == "swap" and len(p) >= 3:
            p[1], p[2] = p[2], p[1]; s = " ".join(p)
        if s != name:
            return s
    return name + " ."


def vary_name_en(rng, name):
    for a, b in [("Mohamed", "Mohammed"), ("Ahmed", "Ahmad"), ("Hussein", "Hossein"), ("Mahmoud", "Mahmod"),
                 ("Youssef", "Yousef"), ("Mostafa", "Mustafa"), ("Khaled", "Khalid")]:
        if a in name:
            return name.replace(a, b, 1)
    return name.replace("a", "aa", 1) if "a" in name else name + "h"


# main generator
def generate(n, seed, version):
    rng = random.Random(seed)
    issues, events = [], []
    issue_seq = [0]

    def add_issue(itype, inst, table, rec, cref, expected, related=None, details=None):
        issue_seq[0] += 1
        issues.append(dict(issue_id=f"ISS-{issue_seq[0]:05d}", issue_type=itype, institution=inst, table=table,
                           record_id=rec, citizen_ref=cref, related_record_id=related,
                           expected_behavior=expected, details=details))

    def add_event(etype, inst, rec_id, ver, occurred, cref, payload, vstatus="VERIFIED"):
        ev = dict(event_id=str(uuid.UUID(int=rng.getrandbits(128), version=4)), event_type=etype, schema_version=1,
                  citizen_ref=cref, source_institution_id=inst, source_record_id=rec_id, record_version=ver,
                  occurred_at=iso(occurred), verification_status=vstatus, payload=payload)
        events.append(ev)
        return ev

    # civil registry
    civil, citizens_ctx = [], []
    used_nids = set()
    for i in range(1, n + 1):
        gender = rng.choice(["M", "F"])
        lo, hi = rng.choices([(1, 17), (18, 39), (40, 64), (65, 90)], weights=[0.25, 0.35, 0.28, 0.12])[0]
        age = rng.randint(lo, hi)
        dob = NOW.date() - timedelta(days=age * 365 + rng.randint(0, 364))
        fn = rng.choice(MALE if gender == "M" else FEMALE)
        fa, gr, fam = rng.choice(MALE), rng.choice(MALE), rng.choice(FAMILY)
        name_ar = f"{fn[0]} {fa[0]} {gr[0]} {fam[0]}"
        name_en = f"{fn[1]} {fa[1]} {gr[1]} {fam[1]}"
        while True:
            gdigit = rng.choice([1, 3, 5, 7, 9] if gender == "M" else [0, 2, 4, 6, 8])
            nid = f"{2 if dob.year < 2000 else 3}{dob:%y%m%d}{SYNTH_GOV}{rng.randint(0, 999):03d}{gdigit}{rng.randint(0, 9)}"
            if nid not in used_nids:
                used_nids.add(nid); break
        cref = "cz_" + hashlib.sha256(f"{seed}:{nid}".encode()).hexdigest()[:12]
        upd = rand_dt(rng, NOW - timedelta(days=5 * 365), NOW - timedelta(days=30))
        civil_id = f"CIV-{i:06d}"
        row = dict(civil_id=civil_id, national_id=nid, full_name_ar=name_ar, full_name_en=name_en,
                   date_of_birth=dob.isoformat(), gender=gender, governorate_code=rng.choice(GOV_CODES),
                   civil_status="ACTIVE", is_synthetic="true", updated_at=iso(upd), version=1)
        civil.append(row)
        ctx = dict(cref=cref, nid=nid, dob=dob, age=age, gender=gender, name_ar=name_ar, name_en=name_en,
                   allergies=[], conds=[])
        citizens_ctx.append(ctx)

    # تواريخ ميلاد في المستقبل
    for ctx, row in rng.sample(list(zip(citizens_ctx, civil)), max(1, n // 100)):
        fut = NOW.date() + timedelta(days=rng.randint(30, 900))
        row["date_of_birth"] = fut.isoformat()
        add_issue("IMPOSSIBLE_DATE", "civil-registry", "citizens", row["civil_id"], ctx["cref"],
                  "WARN_AND_LOG (Validity rule)", details=f"date_of_birth in future: {fut}")
    # أحداث السجل المدني
    for ctx, row in zip(citizens_ctx, civil):
        add_event("IdentityRegistered", "civil-registry", row["civil_id"], 1, datetime.fromisoformat(row["updated_at"].replace("Z", "+00:00")),
                  ctx["cref"], dict(full_name_ar=row["full_name_ar"], full_name_en=row["full_name_en"],
                                    date_of_birth=row["date_of_birth"], gender=row["gender"],
                                    governorate_code=row["governorate_code"], civil_status="ACTIVE"))

    # hospital
    h_pat, h_alg, h_con = [], [], []
    hp = ha = hc = 0
    hosp_ctx = []
    for ctx in citizens_ctx:
        if rng.random() > 0.70:
            continue
        hp += 1
        pt_id = f"HP-{hp:06d}"
        reg = rand_dt(rng, NOW - timedelta(days=6 * 365), NOW - timedelta(days=60))
        blood = rng.choices(BLOOD, weights=BLOOD_W)[0]
        upd = reg + timedelta(days=rng.randint(0, 40))
        row = dict(pt_id=pt_id, nid=ctx["nid"], pt_name_ar=ctx["name_ar"], pt_name_en=ctx["name_en"],
                   birth_dt=ctx["dob"].isoformat(), sex=ctx["gender"], abo_rh=blood, reg_date=reg.date().isoformat(),
                   updated_ts=iso(upd), rec_version=1)
        h_pat.append(row)
        hctx = dict(ctx=ctx, row=row, pt_id=pt_id)
        hosp_ctx.append(hctx)
        ctx["hospital_pt"] = pt_id

    # فصيلة دم ناقصة
    for hctx in rng.sample(hosp_ctx, max(1, len(hosp_ctx) // 30)):
        hctx["row"]["abo_rh"] = None
        add_issue("MISSING_BLOOD_TYPE", "hospital-a", "patients", hctx["pt_id"], hctx["ctx"]["cref"],
                  "Completeness rule: emit blood_type=UNKNOWN and flag profile incomplete")
    for hctx in hosp_ctx:
        r = hctx["row"]
        add_event("BloodTypeRecorded", "hospital-a", r["pt_id"], 1, datetime.fromisoformat(r["updated_ts"].replace("Z", "+00:00")),
                  hctx["ctx"]["cref"], dict(blood_type=r["abo_rh"] or "UNKNOWN"))

    # الحساسية
    sev_name = {1: "LOW", 2: "MODERATE", 3: "HIGH"}
    allergy_versions = {}  # عشان نبدل ترتيب الإصدارات بعدين
    for hctx in hosp_ctx:
        ctx = hctx["ctx"]
        if rng.random() > 0.12:
            continue
        names = rng.sample(list(ALLERGENS), k=1 if rng.random() < 0.8 else 2)
        for allergen in names:
            ha += 1
            alg_id = f"HA-{ha:06d}"
            ver = rng.choices([1, 2, 3], weights=[0.6, 0.3, 0.1])[0]
            noted = max(ctx["dob"], (NOW - timedelta(days=rng.randint(90, 5 * 365))).date())
            final_sev = rng.choices([1, 2, 3], weights=[0.25, 0.40, 0.35])[0]
            status = rng.choices(["ACTIVE", "RESOLVED"], weights=[0.93, 0.07])[0]
            t0 = datetime.combine(noted, datetime.min.time(), tzinfo=timezone.utc) + timedelta(hours=rng.randint(6, 20))
            times = sorted(rand_dt(rng, t0, NOW - timedelta(days=20)) for _ in range(ver))
            times[0] = t0
            row = dict(alg_id=alg_id, pt_id=hctx["pt_id"], substance=allergen, sev_code=final_sev,
                       reaction_txt=rng.choice(REACTIONS), status_cd=status[0], noted_on=noted.isoformat(),
                       updated_ts=iso(times[-1]), rec_version=ver)
            h_alg.append(row)
            ctx["allergies"].append(dict(alg_id=alg_id, allergen=allergen, status=status, row=row, times=times,
                                         ver=ver, final_sev=final_sev))
    # حساسية قديمة
    v1_alg = [r for r in h_alg if r['rec_version'] == 1]
    stale_pick = rng.sample(v1_alg, min(len(v1_alg), max(3, len(h_alg) // 10))) if v1_alg else []
    stale_ids = set()
    for row in stale_pick:
        if row["rec_version"] != 1:
            continue
        ctx = next(c for c in citizens_ctx if any(x["alg_id"] == row["alg_id"] for x in c["allergies"]))
        old = datetime(rng.randint(2019, 2021), rng.randint(1, 12), rng.randint(1, 28), 9, 0, tzinfo=timezone.utc)
        if old.date() < ctx["dob"]:
            continue
        row["updated_ts"] = iso(old)
        row["noted_on"] = old.date().isoformat()
        stale_ids.add(row["alg_id"])
    # أحداث الحساسية
    for ctx in citizens_ctx:
        for a in ctx["allergies"]:
            row = a["row"]
            cls = ALLERGENS[a["allergen"]][0]
            if row["alg_id"] in stale_ids:
                a["times"] = [datetime.fromisoformat(row["updated_ts"].replace("Z", "+00:00"))]
            sevs = [min(a["final_sev"], rng.randint(1, 3)) for _ in range(a["ver"])]
            sevs[-1] = a["final_sev"]
            evs = []
            for k in range(a["ver"]):
                st = a["status"] if k == a["ver"] - 1 else "ACTIVE"
                vs = "UNVERIFIED" if (k == 0 and rng.random() < 0.10) else "VERIFIED"
                evs.append(add_event("AllergyUpdated", "hospital-a", row["alg_id"], k + 1, a["times"][k], ctx["cref"],
                                     dict(allergen=a["allergen"], allergen_class=cls, severity=sev_name[sevs[k]],
                                          reaction=row["reaction_txt"], status=st, recorded_date=row["noted_on"]), vs))
            allergy_versions[row["alg_id"]] = evs
    for aid in sorted(stale_ids):
        crow = next(r for r in h_alg if r["alg_id"] == aid)
        cref = next(c["cref"] for c in citizens_ctx for a in c["allergies"] if a["alg_id"] == aid)
        add_issue("STALE_ALLERGY", "hospital-a", "allergies", aid, cref,
                  "Freshness rule: profile section flagged STALE", details=f"last update {crow['updated_ts']}")
    # تاريخ حساسية قبل الميلاد
    if h_alg:
        for row in rng.sample(h_alg, max(1, len(h_alg) // 40)):
            ctx = next(c for c in citizens_ctx if any(a["alg_id"] == row["alg_id"] for a in c["allergies"]))
            bad = ctx["dob"] - timedelta(days=rng.randint(30, 3000))
            row["noted_on"] = bad.isoformat()
            for ev in allergy_versions[row["alg_id"]]:
                ev["payload"]["recorded_date"] = bad.isoformat()
            add_issue("IMPOSSIBLE_DATE", "hospital-a", "allergies", row["alg_id"], ctx["cref"],
                      "WARN_AND_LOG (Validity rule)", details="allergy recorded before date of birth")

    # الأمراض
    for hctx in hosp_ctx:
        ctx = hctx["ctx"]
        for icd, name, min_age, prob, crit, drug in CONDITIONS:
            if ctx["age"] >= min_age and rng.random() < prob:
                hc += 1
                cid = f"HC-{hc:06d}"
                onset = max(ctx["dob"], (NOW - timedelta(days=rng.randint(100, 8 * 365))).date())
                upd = rand_dt(rng, datetime.combine(onset, datetime.min.time(), tzinfo=timezone.utc), NOW - timedelta(days=10))
                row = dict(cond_id=cid, pt_id=hctx["pt_id"], icd10=icd, cond_name=name, onset_dt=onset.isoformat(),
                           status_cd="A", is_critical=str(crit).lower(), updated_ts=iso(upd), rec_version=1)
                h_con.append(row)
                ctx["conds"].append(dict(icd=icd, drug=drug))
                add_event("ConditionUpdated", "hospital-a", cid, 1, upd, ctx["cref"],
                          dict(icd10_code=icd, condition_name=name, status="ACTIVE", onset_date=onset.isoformat(),
                               is_critical=crit))

    # مرضى مكررين باسم مختلف شوية
    dup_pool = rng.sample(hosp_ctx, max(2, len(hosp_ctx) // 33))
    for hctx in dup_pool:
        ctx, orig = hctx["ctx"], hctx["row"]
        hp += 1
        pt_id = f"HP-{hp:06d}"
        keep_nid = rng.random() < 0.4
        reg = datetime.fromisoformat(orig["updated_ts"].replace("Z", "+00:00")) + timedelta(days=rng.randint(30, 400))
        reg = min(reg, NOW - timedelta(days=5))
        blood = orig["abo_rh"] if rng.random() < 0.8 else None
        row = dict(pt_id=pt_id, nid=ctx["nid"] if keep_nid else None, pt_name_ar=vary_name_ar(rng, ctx["name_ar"]),
                   pt_name_en=vary_name_en(rng, ctx["name_en"]), birth_dt=ctx["dob"].isoformat(), sex=ctx["gender"],
                   abo_rh=blood, reg_date=reg.date().isoformat(), updated_ts=iso(reg), rec_version=1)
        h_pat.append(row)
        dref = ctx["cref"] if keep_nid else "cz_" + hashlib.sha256(f"{seed}:dup:{pt_id}".encode()).hexdigest()[:12]
        add_event("BloodTypeRecorded", "hospital-a", pt_id, 1, reg, dref, dict(blood_type=blood or "UNKNOWN"))
        add_issue("DUPLICATE_RECORD", "hospital-a", "patients", pt_id, ctx["cref"],
                  "AI suggests merge candidate (never auto-merge); human review",
                  related=orig["pt_id"], details=("national_id kept" if keep_nid else "national_id missing") + "; name varied")

    # pharmacy
    pharm, rx = [], 0
    branches = ["PH-CAIRO-01", "PH-CAIRO-02", "PH-GIZA-01", "PH-ALEX-01"]
    ctx_by_cref = {c["cref"]: c for c in citizens_ctx}
    drug_truth = []

    def disp(ctx, ing, when, injected_conflict=False):
        nonlocal rx
        rx += 1
        rid = f"RX-{rx:07d}"
        raw = rng.choice(DRUGS[ing]["v"])
        row = dict(rx_line_id=rid, nat_no=ctx["nid"], drug_text=raw,
                   active_ing=ing if rng.random() < 0.3 else None, dose_text=rng.choice(DOSES),
                   qty=rng.choice([1, 2, 3, 4, 6]), dispensed_at=iso(when), pharmacy_branch=rng.choice(branches),
                   rec_version=1)
        pharm.append(row)
        drug_truth.append(dict(rx_line_id=rid, drug_text=raw, true_active_ingredient=ing, drug_class=DRUGS[ing]["cls"]))
        add_event("MedicationDispensed", "pharmacy-a", rid, 1, when, ctx["cref"],
                  dict(drug_name_raw=raw, active_ingredient=row["active_ing"], dose_text=row["dose_text"],
                       quantity=row["qty"], dispensed_at=iso(when), pharmacy_branch=row["pharmacy_branch"]))
        return rid

    for ctx in citizens_ctx:
        if rng.random() > 0.60:
            continue
        banned = set()
        for a in ctx["allergies"]:
            if a["status"] == "ACTIVE":
                banned |= ALLERGENS[a["allergen"]][1]
        picks = []
        for c in ctx["conds"]:
            if c["drug"] and rng.random() < 0.7:
                picks += [c["drug"]] * rng.randint(1, 3)
        if rng.random() < 0.35:
            picks += rng.sample(ACUTE, k=rng.randint(1, 2))
        for ing in picks:
            if ing in banned:
                continue
            when = rand_dt(rng, NOW - timedelta(days=240), NOW - timedelta(hours=6))
            disp(ctx, ing, when)

    # تعارض حساسية مع صرف
    cands = [c for c in citizens_ctx for a in c["allergies"]
             if a["status"] == "ACTIVE" and ALLERGENS[a["allergen"]][1] and a["alg_id"] not in stale_ids]
    for ctx in rng.sample(cands, min(len(cands), max(2, n // 60))):
        a = next(x for x in ctx["allergies"] if x["status"] == "ACTIVE" and ALLERGENS[x["allergen"]][1])
        ing = rng.choice(sorted(ALLERGENS[a["allergen"]][1]))
        when = rand_dt(rng, a["times"][-1] + timedelta(days=1), NOW - timedelta(hours=2)) if a["times"][-1] < NOW - timedelta(days=3) else NOW - timedelta(days=1)
        rid = disp(ctx, ing, when, True)
        add_issue("ALLERGY_DISPENSING_CONFLICT", "pharmacy-a", "dispensing", rid, ctx["cref"],
                  "Cross-source consistency rule: ALERT + human review (no auto-fix)",
                  related=a["alg_id"], details=f"allergy={a['allergen']} dispensed={ing}")
    # صرف في المستقبل
    if pharm:
        for row in rng.sample(pharm, max(1, len(pharm) // 150)):
            fut = NOW + timedelta(days=rng.randint(5, 200))
            row["dispensed_at"] = iso(fut)
            ev = next(e for e in events if e["source_record_id"] == row["rx_line_id"])
            ev["payload"]["dispensed_at"] = iso(fut)
            ev["occurred_at"] = iso(fut)
            cref = next(c["cref"] for c in citizens_ctx if c["nid"] == row["nat_no"])
            add_issue("IMPOSSIBLE_DATE", "pharmacy-a", "dispensing", row["rx_line_id"], cref,
                      "WARN_AND_LOG (Validity rule)", details="dispensed_at in the future")

    # insurance
    ins, mi = [], 0
    for ctx in citizens_ctx:
        if rng.random() > 0.85:
            continue
        mi += 1
        mid = f"INS-{mi:06d}"
        plan = rng.choices(["BASIC", "PLUS", "PREMIUM"], weights=[0.6, 0.3, 0.1])[0]
        vf = (NOW - timedelta(days=rng.randint(200, 1400))).date()
        vt = vf + timedelta(days=365 * rng.choice([1, 2, 3]))
        status = "ACTIVE" if vt >= NOW.date() else "EXPIRED"
        t1 = datetime.combine(vf, datetime.min.time(), tzinfo=timezone.utc) + timedelta(hours=9)
        ver = 1
        row = dict(member_no=mid, national_id=ctx["nid"], plan_code=plan, plan_status=status,
                   coverage_from=vf.isoformat(), coverage_to=vt.isoformat(), updated_at=iso(t1), version=1)
        add_event("CoverageUpdated", "insurance-a", mid, 1, t1, ctx["cref"],
                  dict(plan_code=plan, coverage_status="ACTIVE", valid_from=vf.isoformat(), valid_to=vt.isoformat()))
        if rng.random() < 0.15:  # إيقاف لاحق
            t2 = rand_dt(rng, t1 + timedelta(days=30), NOW - timedelta(days=2))
            row.update(plan_status="SUSPENDED", updated_at=iso(t2), version=2)
            add_event("CoverageUpdated", "insurance-a", mid, 2, t2, ctx["cref"],
                      dict(plan_code=plan, coverage_status="SUSPENDED", valid_from=vf.isoformat(), valid_to=vt.isoformat()))
        elif status == "EXPIRED":
            row.update(updated_at=iso(datetime.combine(vt, datetime.min.time(), tzinfo=timezone.utc)), version=2)
            add_event("CoverageUpdated", "insurance-a", mid, 2, datetime.combine(vt, datetime.min.time(), tzinfo=timezone.utc) + timedelta(hours=1), ctx["cref"],
                      dict(plan_code=plan, coverage_status="EXPIRED", valid_from=vf.isoformat(), valid_to=vt.isoformat()))
            row["updated_at"] = iso(datetime.combine(vt, datetime.min.time(), tzinfo=timezone.utc) + timedelta(hours=1))
        ins.append(row)
        ctx["ins_row"] = row
    if ins:
        for row in rng.sample(ins, max(1, len(ins) // 100)):
            bad_to = datetime.fromisoformat(row["coverage_from"]).date() - timedelta(days=rng.randint(10, 400))
            row["coverage_to"] = bad_to.isoformat()
            for ev in events:
                if ev["source_record_id"] == row["member_no"]:
                    ev["payload"]["valid_to"] = bad_to.isoformat()
            cref = next(c["cref"] for c in citizens_ctx if c["nid"] == row["national_id"])
            add_issue("IMPOSSIBLE_DATE", "insurance-a", "members", row["member_no"], cref,
                      "WARN_AND_LOG (Validity rule)", details="coverage_to before coverage_from")

    # ترتيب الوصول
    events.sort(key=lambda e: (e["occurred_at"], e["event_id"]))
    # الإصدار الأحدث يوصل قبل القديم
    multi = [aid for aid, evs in allergy_versions.items() if len(evs) >= 2]
    for aid in rng.sample(multi, min(len(multi), max(2, n // 40))):
        evs = allergy_versions[aid]
        late = evs[0]                       # v1 متأخر
        events.remove(late)
        last_idx = events.index(evs[-1])
        events.insert(min(last_idx + 1 + rng.randint(0, 5), len(events)), late)
        cref = late["citizen_ref"]
        add_issue("STALE_VERSION_EVENT", late["source_institution_id"], "events", late["event_id"], cref,
                  "Consumer rejects: log STALE_EVENT_REJECTED, profile keeps newer version",
                  related=evs[-1]["event_id"], details=f"v{late['record_version']} arrives after v{evs[-1]['record_version']}")
    # أحداث متكررة
    n_dup = max(3, len(events) // 100)
    for ev in rng.sample(events, n_dup):
        pos = events.index(ev) + rng.randint(1, 40)
        events.insert(min(pos, len(events)), dict(ev))
        add_issue("DUPLICATE_EVENT", ev["source_institution_id"], "events", ev["event_id"], ev["citizen_ref"],
                  "Consumer ignores & Acks (events_processed hit): single effect", details="same event_id delivered twice")
    # أحداث بسكيما غلط
    bad_kinds = ["missing_citizen_ref", "bad_blood", "bad_severity", "no_schema_version", "bad_timestamp"]
    n_bad = max(5, len(events) // 120)
    for k in range(n_bad):
        kind = bad_kinds[k % len(bad_kinds)]
        if kind == "bad_blood":
            base = next(e for e in rng.sample(events, len(events)) if e["event_type"] == "BloodTypeRecorded")
        elif kind == "bad_severity":
            base = next(e for e in rng.sample(events, len(events)) if e["event_type"] == "AllergyUpdated")
        else:
            base = rng.choice(events)
        bad = json.loads(json.dumps(base))
        bad["event_id"] = str(uuid.UUID(int=rng.getrandbits(128), version=4))
        bad["source_record_id"] = "bad-" + bad["source_record_id"]
        if kind == "missing_citizen_ref": bad.pop("citizen_ref")
        elif kind == "bad_blood": bad["payload"]["blood_type"] = "Z+"
        elif kind == "bad_severity": bad["payload"]["severity"] = "EXTREME"
        elif kind == "no_schema_version": bad.pop("schema_version")
        elif kind == "bad_timestamp": bad["occurred_at"] = "16/11/2026 09:45"
        events.insert(rng.randint(0, len(events)), bad)
        add_issue("BAD_SCHEMA_EVENT", bad["source_institution_id"], "events", bad["event_id"], bad.get("citizen_ref"),
                  "Reject at validation → platform.events.dlq with alert", details=kind)

    # ربط المواطن بالمعرفات
    cindex = [dict(citizen_ref=c["cref"], national_id=c["nid"], civil_id=civil[i]["civil_id"],
                   hospital_patient_id=c.get("hospital_pt"), is_synthetic="true")
              for i, c in enumerate(citizens_ctx)]

    tables = dict(civil=civil, h_pat=h_pat, h_alg=h_alg, h_con=h_con, pharm=pharm, ins=ins, events=events,
                  issues=issues, drug_truth=drug_truth, cindex=cindex)
    return tables


# output
def write_all(t, out, seed, n, version):
    os.makedirs(out, exist_ok=True)
    F = {
        "civil_registry/citizens.csv": (t["civil"], ["civil_id", "national_id", "full_name_ar", "full_name_en", "date_of_birth", "gender", "governorate_code", "civil_status", "is_synthetic", "updated_at", "version"]),
        "hospital/patients.csv": (t["h_pat"], ["pt_id", "nid", "pt_name_ar", "pt_name_en", "birth_dt", "sex", "abo_rh", "reg_date", "updated_ts", "rec_version"]),
        "hospital/allergies.csv": (t["h_alg"], ["alg_id", "pt_id", "substance", "sev_code", "reaction_txt", "status_cd", "noted_on", "updated_ts", "rec_version"]),
        "hospital/conditions.csv": (t["h_con"], ["cond_id", "pt_id", "icd10", "cond_name", "onset_dt", "status_cd", "is_critical", "updated_ts", "rec_version"]),
        "pharmacy/dispensing.csv": (t["pharm"], ["rx_line_id", "nat_no", "drug_text", "active_ing", "dose_text", "qty", "dispensed_at", "pharmacy_branch", "rec_version"]),
        "insurance/members.csv": (t["ins"], ["member_no", "national_id", "plan_code", "plan_status", "coverage_from", "coverage_to", "updated_at", "version"]),
        "ground_truth/injected_issues.csv": (t["issues"], ["issue_id", "issue_type", "institution", "table", "record_id", "citizen_ref", "related_record_id", "expected_behavior", "details"]),
        "ground_truth/drug_normalization.csv": (t["drug_truth"], ["rx_line_id", "drug_text", "true_active_ingredient", "drug_class"]),
        "ground_truth/citizen_index.csv": (t["cindex"], ["citizen_ref", "national_id", "civil_id", "hospital_patient_id", "is_synthetic"]),
    }
    for rel, (rows, fields) in F.items():
        write_csv(os.path.join(out, rel), rows, fields)
    ep = os.path.join(out, "events", "events_arrival_order.jsonl")
    os.makedirs(os.path.dirname(ep), exist_ok=True)
    with open(ep, "w", encoding="utf-8") as f:
        for e in t["events"]:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    counts = {k: len(v) for k, v in t.items()}
    issue_counts = dict(Counter(i["issue_type"] for i in t["issues"]))
    ev_types = dict(Counter(e["event_type"] for e in t["events"]))
    files = {}
    for root, _, fs in os.walk(out):
        for fn in sorted(fs):
            p = os.path.join(root, fn)
            if fn in ("MANIFEST.json",):
                continue
            files[os.path.relpath(p, out)] = sha256(p)
    manifest = dict(dataset_version=version, generator_version=GENERATOR_VERSION, seed=seed, n_citizens=n,
                    reference_now=iso(NOW), synthetic=True, row_counts=counts, injected_issue_counts=issue_counts,
                    event_type_counts=ev_types, sha256=dict(sorted(files.items())))
    with open(os.path.join(out, "MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return manifest


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="../dataset_v0")
    ap.add_argument("--version", default="v0")
    a = ap.parse_args()
    tables = generate(a.n, a.seed, a.version)
    m = write_all(tables, a.out, a.seed, a.n, a.version)
    print(json.dumps({k: m[k] for k in ("dataset_version", "seed", "n_citizens", "row_counts", "injected_issue_counts", "event_type_counts")},
                     ensure_ascii=False, indent=2))
