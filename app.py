"""NeuroShield AI - stroke risk demo (final ML model + TabNet).

Both models were trained on 47 BRFSS-derived columns (one-hot + ordinal encodings, see
src/Preprocess.py). The form below asks the questions behind those columns and encodes the
answers exactly the way the training pipeline did."""
import glob
import pickle
import re
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

# --------------------------------------------------------------------------
# 1. CONFIG - model files and SHAP background data
# --------------------------------------------------------------------------
ROOT = Path(__file__).parent
SHAP_DIR = ROOT / "models" / "shap"
MODELS = {
    "Final ML model": dict(
        kind="sklearn",
        path=ROOT / "models" / "stroke_model_final.pkl",
        meta=ROOT / "models" / "stroke_model_metadata.pkl",
        prefer="histgradientboosting",
        bg=[str(SHAP_DIR / "**" / "*.csv"), str(ROOT / "dataset" / "processed" / "*.csv")],
    ),
    "TabNet": dict(
        kind="tabnet",
        path=ROOT / "models" / "tabnet_stroke_model.zip",
        meta=ROOT / "models" / "tabnet_metadata.pkl",
        prefer="tabnet",
        bg=[str(SHAP_DIR / "**" / "*.csv")],
    ),
}

# --------------------------------------------------------------------------
# 2. QUESTIONS + ENCODING (mirrors src/Preprocess.py)
# --------------------------------------------------------------------------
YES_NO = ["No", "Yes"]
# Ordinal encoders were fitted with these category orders, so code = position (Poor=0 ... Excellent=4).
GENERAL_HEALTH = ["Excellent", "Very good", "Good", "Fair", "Poor"]
GENERAL_HEALTH_CODE = {"Poor": 0, "Fair": 1, "Good": 2, "Very good": 3, "Excellent": 4}
EDUCATION = [
    "Never attended school or only kindergarten",
    "Grades 1 through 8 (Elementary)",
    "Grades 9 through 11 (Some high school)",
    "Grade 12 or GED (High school graduate)",
    "College 1 year to 3 years (Some college or technical school)",
    "College 4 years or more (College graduate)",
]
INCOME = [
    "Less than $10,000",
    "Less than $15,000 ($10,000 to < $15,000)",
    "Less than $20,000 ($15,000 to < $20,000)",
    "Less than $25,000 ($20,000 to < $25,000)",
    "Less than $35,000 ($25,000 to < $35,000)",
    "Less than $50,000 ($35,000 to < $50,000)",
    "Less than $75,000 ($50,000 to < $75,000)",
    "Less than $100,000 ($75,000 to < $100,000)",
    "Less than $150,000 ($100,000 to < $150,000)",
    "Less than $200,000 ($150,000 to < $200,000)",
    "$200,000 or more",
]
# Labels for columns whose values are not plain Yes/No in the data (second item = coded 1)
MI_CHD = ["Did not report having MI or CHD", "Reported having MI or CHD"]
ACTIVITY_30D = ["Had physical activity or exercise", "No physical activity or exercise in last 30 days"]
AEROBIC = ["Meet Aerobic Recommendations", "Did Not Meet Aerobic Recommendations"]  # first item = coded 1
OVER_300 = ["0-300 minutes (or vigorous equivalent minutes) of physical activity",
            "301+ minutes (or vigorous equivalent minutes) of physical activity"]

# One-hot groups: the model has one column per option, exactly one of which is 1.
# `start`/`anchor` locate the group inside the long model column names; `opts` maps the
# label shown in the form to the ending of the model column.
FAMILIES = {
    "diabetes": dict(
        title="Diabetes", start="ever_told_you_had_diabetes", anchor="use_response_code_4_",
        opts=[("No", "no"), ("Yes", "yes"),
              ("No, pre-diabetes or borderline diabetes", "no_pre_diabetes_or_borderline_diabetes"),
              ("Yes, but female told only during pregnancy", "yes_but_female_told_only_during_pregnancy")]),
    "prediab": dict(
        title="Prediabetes",
        start="has_a_doctor_or_other_health_professional_ever_told_you_that_you_had_prediabetes",
        anchor="when_you_were_pregnant_",
        opts=[("No", "no"), ("Yes", "yes"), ("Yes, during pregnancy", "yes_during_pregnancy")]),
    "kidney": dict(
        title="Kidney disease", start="not_including_kidney_stones", anchor="kidney_disease_",
        opts=[("No", "no"), ("Yes", "yes"), ("Don't know / Not sure", "don_t_know_not_sure")]),
    "smoking": dict(
        title="Smoking", start="four_level_smoker_status", anchor="non_smoker_",
        opts=[("Never smoked", "never_smoked"), ("Former smoker", "former_smoker"),
              ("Current smoker", "current_smoker")]),
    "employment": dict(
        title="Employment", start="are_you_currently_", anchor="are_you_currently_",
        opts=[("Employed for wages", "employed_for_wages"), ("Self-employed", "self_employed"),
              ("Out of work for less than 1 year", "out_of_work_for_less_than_1_year"),
              ("Out of work for 1 year or more", "out_of_work_for_1_year_or_more"),
              ("A homemaker", "a_homemaker"), ("A student", "a_student"), ("Retired", "retired"),
              ("Unable to work", "unable_to_work")]),
    "marital": dict(
        title="Marital status", start="are_you_marital_status_", anchor="are_you_marital_status_",
        opts=[("Married", "married"), ("Divorced", "divorced"), ("Widowed", "widowed"),
              ("Separated", "separated"), ("Never married", "never_married"),
              ("A member of an unmarried couple", "a_member_of_an_unmarried_couple")]),
}

# Single model columns, found by a unique piece of the column name ("^" = must start with it).
SINGLES = [
    ("^sex_of_respondent", "male"),
    ("told_they_have_high_blood_pressure", "hbp"),
    ("smoked_at_least_100_cigarettes", "smoked100"),
    ("reported_having_coronary_heart_disease_chd_or_myocardial_infarction", "mi_chd"),
    ("heart_attack", "attack"),
    ("angina_or_coronary_heart_disease", "angina"),
    ("cholesterol_is_high", "chol_high"),
    ("for_your_cholesterol", "chol_med"),
    ("^during_the_past_month_other_than_your_regular_job", "exercise"),
    ("no_physical_activity_or_exercise_in_last_30_days", "no_activity"),
    ("meet_aerobic_recommendations", "aerobic"),
    ("greater_than_300_minutes", "over300"),
    ("^would_you_say_that_in_general", "genhealth"),
    ("^what_is_the_highest_grade", "education"),
    ("^is_your_annual_household_income", "income"),
    ("^imputed_age_value", "age"),
    ("^body_mass_index", "bmi"),
    ("^minutes_of_physical_activity_per_week", "minutes"),
    ("^now_thinking_about_your_physical_health", "physdays"),
    ("^now_thinking_about_your_mental_health", "mentdays"),
]

# One question per model column, in the order of ordered_column_summary.json.
# `wide` fields use the full form width; the rest sit two per row. `help` is the original survey wording.
FIELDS = [
    dict(id='age', label='Age (80 means 80 or older)', kind='number', min=18, max=80, value=50, step=1,
         help='Imputed Age value collapsed above 80'),
    dict(id='sex', label='Sex', kind='choice', options=["Female", "Male"],
         help='Sex of Respondent'),
    dict(id='bmi', label='BMI', kind='number', min=12.0, max=80.0, value=25.0, step=0.1,
         help='Body Mass Index (BMI)'),
    dict(id='hbp', label='Told you have high blood pressure', kind='choice', options=YES_NO,
         help='Adults who have been told they have high blood pressure by a doctor, nurse, or other health professional'),
    dict(id='diabetes', label='Diabetes', kind='choice', options=[o for o, _ in FAMILIES["diabetes"]["opts"]], wide=True,
         help='(Ever told) (you had) diabetes? (If Yes - and respondent is female, ask Was this only when you were pregnant? If Respondent says pre-diabetes or borderline diabetes, use response code 4.)'),
    dict(id='smoked100', label='Smoked at least 100 cigarettes in your life', kind='choice', options=YES_NO,
         help='Have you smoked at least 100 cigarettes in your entire life? [Note: 5 packs = 100 cigarettes]'),
    dict(id='smoking', label='Smoker status', kind='choice', options=[o for o, _ in FAMILIES["smoking"]["opts"]], default='Never smoked',
         help='Four-level smoker status: Everyday smoker, Someday smoker, Former smoker, Non-smoker'),
    dict(id='mi_chd', label='Ever reported coronary heart disease (CHD) or heart attack (MI)', kind='choice', options=MI_CHD, wide=True, default='Did not report having MI or CHD',
         help='Respondents that have ever reported having coronary heart disease (CHD) or myocardial infarction (MI)'),
    dict(id='attack', label='Ever told you had a heart attack', kind='choice', options=YES_NO,
         help='(Ever told) you had a heart attack, also called a myocardial infarction?'),
    dict(id='angina', label='Ever told you had angina or coronary heart disease', kind='choice', options=YES_NO,
         help='(Ever told) (you had) angina or coronary heart disease?'),
    dict(id='chol_high', label='Told your cholesterol is high', kind='choice', options=YES_NO,
         help='Have you ever been told by a doctor, nurse or other health professional that your cholesterol is high?'),
    dict(id='chol_med', label='Taking medicine for cholesterol', kind='choice', options=YES_NO,
         help='Are you currently taking medicine prescribed by your doctor or other health professional for your cholesterol?'),
    dict(id='kidney', label='Kidney disease', kind='choice', options=[o for o, _ in FAMILIES["kidney"]["opts"]],
         help='Not including kidney stones, bladder infection or incontinence, were you ever told you had kidney disease?'),
    dict(id='prediab', label='Prediabetes or borderline diabetes', kind='choice', options=[o for o, _ in FAMILIES["prediab"]["opts"]],
         help="Has a doctor or other health professional ever told you that you had prediabetes or borderline diabetes? (If Yes - and respondent is female, ask: 'Was this only when you were pregnant?')"),
    dict(id='exercise', label='Exercised in the past month (outside regular job)', kind='choice', options=YES_NO, wide=True, default='Yes',
         help='During the past month, other than your regular job, did you participate in any physical activities or exercises such as running, calisthenics, golf, gardening, or walking for exercise?'),
    dict(id='activity30', label='Physical activity in the past 30 days', kind='choice', options=ACTIVITY_30D, wide=True, default='Had physical activity or exercise',
         help='Adults who reported doing physical activity or exercise during the past 30 days other than their regular job'),
    dict(id='aerobic', label='Physical activity index', kind='choice', options=AEROBIC, wide=True, default='Meet Aerobic Recommendations',
         help='Physical Activity Index'),
    dict(id='minutes', label='Minutes of physical activity per week (first activity)', kind='number', min=0, max=10000, value=150, step=10,
         help='Minutes of Physical Activity per week for First Activity'),
    dict(id='over300', label='Weekly activity above 300 minutes', kind='choice', options=OVER_300, wide=True, default='0-300 minutes (or vigorous equivalent minutes) of physical activity',
         help='Adults that participated in greater than 300 minutes (or vigorous equivalent minutes) of physical activity per week (2-levels).'),
    dict(id='genhealth', label='General health', kind='choice', options=GENERAL_HEALTH, default='Good',
         help='Would you say that in general your health is:'),
    dict(id='physdays', label='Days physical health was not good (last 30)', kind='number', min=0, max=30, value=0, step=1,
         help='Now thinking about your physical health, which includes physical illness and injury, for how many days during the past 30 days was your physical health not good?'),
    dict(id='mentdays', label='Days mental health was not good (last 30)', kind='number', min=0, max=30, value=0, step=1,
         help='Now thinking about your mental health, which includes stress, depression, and problems with emotions, for how many days during the past 30 days was your mental health not good?'),
    dict(id='education', label='Highest grade or year of school completed', kind='choice', options=EDUCATION, wide=True, default='Grade 12 or GED (High school graduate)',
         help='What is the highest grade or year of school you completed?'),
    dict(id='income', label='Annual household income from all sources', kind='choice', options=INCOME, wide=True, default='Less than $75,000 ($50,000 to < $75,000)',
         help='Is your annual household income from all sources: (If respondent refuses at any income level, code Refused.)'),
    dict(id='employment', label='Are you currently', kind='choice', options=[o for o, _ in FAMILIES["employment"]["opts"]], wide=True, default='Employed for wages',
         help='Are you currently?'),
    dict(id='marital', label='Marital status', kind='choice', options=[o for o, _ in FAMILIES["marital"]["opts"]], wide=True, default='Married',
         help='Are you: (marital status)'),
]

def token(col):
    """Which form answer a model column carries (None if the form has no matching question)."""
    for needle, tok in SINGLES:
        if (col.startswith(needle[1:]) if needle[0] == "^" else needle in col):
            return tok
    for fam, spec in FAMILIES.items():
        if col.startswith(spec["start"]):
            rem = col.rsplit(spec["anchor"], 1)[-1]
            if any(rem == r for _, r in spec["opts"]):
                return f"{fam}:{rem}"
    return None


def encode(a):
    """Form answers -> ({token: model value}, {token: (label, text shown with the SHAP driver)})."""
    v, shown = {}, {}

    def put(tok, value, label, text=None):
        v[tok] = value
        shown[tok] = (label, str(value) if text is None else text)

    def yn(x):
        return 1 if x == "Yes" else 0

    put("male", int(a["sex"] == "Male"), "Sex", a["sex"])
    put("hbp", yn(a["hbp"]), "High blood pressure", a["hbp"])
    put("smoked100", yn(a["smoked100"]), "Smoked 100+ cigarettes", a["smoked100"])
    put("mi_chd", int(a["mi_chd"] == MI_CHD[1]), "Heart attack or coronary heart disease", a["mi_chd"])
    put("attack", yn(a["attack"]), "Heart attack", a["attack"])
    put("angina", yn(a["angina"]), "Angina or coronary heart disease", a["angina"])
    put("chol_high", yn(a["chol_high"]), "High cholesterol", a["chol_high"])
    put("chol_med", yn(a["chol_med"]), "Cholesterol medicine", a["chol_med"])
    put("exercise", yn(a["exercise"]), "Exercised in past month", a["exercise"])
    put("no_activity", int(a["activity30"] == ACTIVITY_30D[1]), "Physical activity, past 30 days", a["activity30"])
    put("aerobic", int(a["aerobic"] == AEROBIC[0]), "Physical activity index", a["aerobic"])
    put("over300", int(a["over300"] == OVER_300[1]), "Weekly activity above 300 minutes", a["over300"])
    put("minutes", float(a["minutes"]), "Activity minutes per week", f"{a['minutes']:g}")
    put("genhealth", GENERAL_HEALTH_CODE[a["genhealth"]], "General health", a["genhealth"])
    put("education", EDUCATION.index(a["education"]), "Education", a["education"])
    put("income", INCOME.index(a["income"]), "Household income", a["income"])
    put("age", float(a["age"]), "Age", f"{a['age']:g}")
    put("bmi", float(a["bmi"]), "BMI", f"{a['bmi']:g}")
    put("physdays", float(a["physdays"]), "Poor physical health days", f"{a['physdays']:g}")
    put("mentdays", float(a["mentdays"]), "Poor mental health days", f"{a['mentdays']:g}")
    for fam, spec in FAMILIES.items():
        for label, rem in spec["opts"]:
            chosen = a[fam] == label
            put(f"{fam}:{rem}", int(chosen), f"{spec['title']}: {label}", "Yes" if chosen else "No")
    return v, shown


def conflicts(a):
    """Answers that contradict each other. The models still run; the person is told."""
    out = []
    if (a["attack"] == "Yes" or a["angina"] == "Yes") and a["mi_chd"] == MI_CHD[0]:
        out.append("A heart attack or angina answer is Yes, but the MI/CHD question says none was reported.")
    if a["smoked100"] == "No" and a["smoking"] != "Never smoked":
        out.append("Smoker status is former or current, but 100 cigarettes smoked is No.")
    if a["exercise"] == "No" and a["activity30"] == ACTIVITY_30D[0]:
        out.append("Exercise in the past month is No, but physical activity in 30 days says there was some.")
    if a["activity30"] == ACTIVITY_30D[1] and a["minutes"] > 0:
        out.append("No physical activity is selected, but weekly activity minutes are above 0.")
    if a["over300"] == OVER_300[1] and a["minutes"] < 150:
        out.append("Over 300 weekly minutes is selected, but the first activity is under 150 minutes.")
    return out


st.set_page_config(page_title="NeuroShield AI", page_icon="🧠", layout="wide")

# --------------------------------------------------------------------------
# 2. STYLE
# --------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Instrument+Sans:wght@400;500;600&display=swap');
:root{--ink:#16222E;--muted:#5E6C7A;--line:#D9E0E6;--teal:#0E6B73;--low:#2F7D5B;--mid:#B7791F;--high:#B42318;}
html,body,[class*="css"],.stApp{font-family:'Instrument Sans',system-ui,sans-serif;color:var(--ink);}
h1,h2,h3,.ns-title{font-family:'Bricolage Grotesque',system-ui,sans-serif;letter-spacing:-0.01em;}
#MainMenu,footer{visibility:hidden;}
.block-container{max-width:1120px;padding-top:2.5rem;}
.ns-title{font-size:2.2rem;font-weight:700;margin:0;}
.ns-sub{color:var(--muted);margin:.25rem 0 1.5rem;max-width:60ch;}
[data-testid="stForm"]{background:#fff;border:1px solid var(--line);border-radius:8px;padding:1.25rem;}
.ns-card{background:#fff;border:1px solid var(--line);border-radius:8px;padding:1.25rem;margin-bottom:1rem;}
.ns-empty{color:var(--muted);border:1px dashed var(--line);border-radius:8px;padding:2rem;}
.ns-line{font-weight:500;margin:0 0 1rem;}
.ns-model{color:var(--muted);font-size:.9rem;margin:0 0 .25rem;}
.ns-band{font-family:'Bricolage Grotesque',sans-serif;font-size:1.6rem;font-weight:700;margin:0;}
.ns-prob{color:var(--muted);margin:.15rem 0 1.25rem;}
.ns-track{position:relative;display:flex;height:10px;border-radius:5px;overflow:hidden;}
.ns-track>span{flex:1;}
.ns-mark{position:absolute;top:-5px;width:20px;height:20px;margin-left:-10px;border-radius:50%;background:#fff;border:3px solid var(--ink);}
.ns-scale{display:flex;justify-content:space-between;color:var(--muted);font-size:.8rem;margin-top:.6rem;}
.ns-h{font-family:'Bricolage Grotesque',sans-serif;font-size:1.1rem;font-weight:700;margin:0 0 .75rem;}
.ns-drv{margin-bottom:.9rem;}
.ns-drv-top{display:flex;justify-content:space-between;font-size:.95rem;}
.ns-bar{height:6px;background:#EEF2F5;border-radius:3px;margin:.35rem 0 .2rem;}
.ns-bar>i{display:block;height:100%;border-radius:3px;}
.ns-note{font-size:.85rem;color:var(--muted);}
.ns-sec{font-family:'Bricolage Grotesque',sans-serif;font-size:1rem;font-weight:700;color:var(--teal);margin:1.1rem 0 .4rem;}
.ns-fine{color:var(--muted);font-size:.85rem;margin-top:1rem;}
[data-testid="stStatusWidget"]{visibility:hidden;}
.ns-sk{border-radius:6px;background:linear-gradient(90deg,#E6EBF0 25%,#F3F6F8 40%,#E6EBF0 60%);background-size:300% 100%;animation:ns-shimmer 1.4s ease-in-out infinite;}
@keyframes ns-shimmer{0%{background-position:100% 0}100%{background-position:0 0}}
@media (prefers-reduced-motion:reduce){.ns-sk{animation:none;}}
.ns-sk-grid{display:grid;gap:1rem;}
</style>
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# 3. MODEL + SHAP LOADING
# --------------------------------------------------------------------------
def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def read_pickle(path):
    try:
        return joblib.load(path)
    except Exception:
        with open(path, "rb") as f:
            return pickle.load(f)


def make_prep(scaler):
    """Applies the model's scaler (if metadata has one) so inputs match training."""
    if scaler is None:
        return lambda df: df

    def prep(df):
        try:
            arr = scaler.transform(df)
        except Exception:
            arr = scaler.transform(df.values)
        return pd.DataFrame(arr, columns=df.columns)

    return prep


@st.cache_resource(show_spinner=False)
def load_bundle(name):
    cfg = MODELS[name]
    meta = read_pickle(cfg["meta"]) if cfg["meta"].exists() else {}
    meta = meta if isinstance(meta, dict) else {}

    if cfg["kind"] == "tabnet":
        from pytorch_tabnet.tab_model import TabNetClassifier

        model = TabNetClassifier()
        model.load_model(str(cfg["path"]))

        def predict(df):
            return model.predict_proba(df.to_numpy(dtype="float32"))[:, 1]
    else:
        model = read_pickle(cfg["path"])
        if isinstance(model, dict):  # {"model":..., "features":...} style saves
            meta = {**model, **meta}
            model = model.get("model") or model.get("pipeline") or model.get("clf")

        def predict(df):
            return model.predict_proba(df)[:, 1]

    cols = None
    for k in ("features", "feature_names", "feature_columns", "columns"):
        if meta.get(k) is not None and len(meta[k]):
            cols = list(meta[k])
            break
    if cols is None and hasattr(model, "feature_names_in_"):
        cols = list(model.feature_names_in_)
    if cols is None:
        raise ValueError("no feature list found in the model or its metadata file")
    if cfg["kind"] == "tabnet" and len(cols) != model.input_dim:
        raise ValueError(
            f"metadata lists {len(cols)} features but TabNet was trained on {model.input_dim}. "
            "Add the exact training feature list to the TabNet metadata."
        )

    t = meta.get("threshold", 0.5)
    thr = float(t) if isinstance(t, (int, float)) else 0.5
    return dict(kind=cfg["kind"], model=model, columns=cols, predict=predict,
                prep=make_prep(meta.get("scaler") or meta.get("preprocessor")),
                thr=min(max(thr, 0.05), 0.95), cfg=cfg)


def load_background(patterns, columns, prefer=""):
    """Find a CSV (model-ready feature data) that has every column the model expects.

    Returns (DataFrame or None, list of notes about files that were skipped)."""
    notes, seen = [], set()
    for pattern in patterns:
        files = sorted(glob.glob(pattern, recursive=True),
                       key=lambda f: (prefer not in f.lower(), f.lower()))
        for fp in files:
            if fp in seen:
                continue
            seen.add(fp)
            name = Path(fp).name
            try:
                df = pd.read_csv(fp, nrows=5000)
            except Exception as e:
                notes.append(f"{name}: unreadable ({e})")
                continue
            df = df.rename(columns={c: next((m for m in columns if norm(m) == norm(c)), c)
                                    for c in df.columns})
            missing = [c for c in columns if c not in df.columns]
            if missing:
                notes.append(f"{name}: missing {', '.join(missing[:4])}"
                             + (" ..." if len(missing) > 4 else ""))
                continue
            df = df[columns].apply(pd.to_numeric, errors="coerce").dropna()
            if df.empty:
                notes.append(f"{name}: no usable numeric rows")
                continue
            return df.sample(min(100, len(df)), random_state=0), notes
    if not seen:
        notes.append("no CSV files found in " + ", ".join(Path(p).parent.as_posix() for p in patterns))
    return None, notes


@st.cache_resource(show_spinner=False)
def load_explainer(name):
    """Returns (explainer or None, note explaining why there is none)."""
    import shap

    b = load_bundle(name)
    if b["kind"] == "sklearn":
        try:
            return shap.TreeExplainer(b["model"]), ""
        except Exception:
            pass
    bg, notes = load_background(b["cfg"]["bg"], b["columns"], b["cfg"].get("prefer", ""))
    if bg is None:
        return None, "; ".join(notes) or "no background data found"
    cols = b["columns"]
    ex = shap.Explainer(lambda d: b["predict"](pd.DataFrame(d, columns=cols)),
                        shap.maskers.Independent(bg, max_samples=100))
    return ex, ""


def explain(explainer, X):
    sv = explainer(X)
    if sv.values.ndim == 3:
        sv = sv[:, :, 1]
    return sv[0]

# --------------------------------------------------------------------------
# 4. HELPERS
# --------------------------------------------------------------------------
def build_row(values, columns):
    toks = {c: token(c) for c in columns}
    missing = [c for c, t in toks.items() if t is None or t not in values]
    if missing:  # never fill unknown inputs with 0 silently
        raise ValueError("the form has no question for model input: " + ", ".join(m[:60] for m in missing[:3]))
    return pd.DataFrame([{c: values[t] for c, t in toks.items()}], columns=columns)


def labelled(sv, shown):
    """Copy of an explanation with readable feature names for the waterfall plot."""
    import shap

    names = [shown.get(token(n), (n[:40], ""))[0] for n in sv.feature_names]
    return shap.Explanation(values=sv.values, base_values=sv.base_values, data=sv.data, feature_names=names)


def band(p, thr):
    if p >= thr:
        return "High risk", "var(--high)"
    if p >= thr / 2:
        return "Moderate risk", "var(--mid)"
    return "Lower risk", "var(--low)"


def meter(p, thr):
    lo, hi = thr / 2, thr
    if p < lo:
        pos = p / lo * 33.33
    elif p < hi:
        pos = 33.33 + (p - lo) / (hi - lo) * 33.33
    else:
        pos = 66.67 + min((p - hi) / max(1 - hi, 1e-9), 1) * 33.33
    pos = min(max(pos, 2), 98)
    return (
        '<div class="ns-track">'
        '<span style="background:#CFE6DA"></span><span style="background:#F1DDB5"></span>'
        '<span style="background:#EBC4BF"></span>'
        f'<i class="ns-mark" style="left:{pos:.1f}%"></i></div>'
        '<div class="ns-scale"><span>Lower</span><span>Moderate</span><span>High</span></div>'
    )


def skeleton(n_models, n_drivers=5):
    """Placeholder shaped like the real results, shown while models and SHAP run."""
    def sk(w, h="0.9rem", mb="0.6rem", extra=""):
        return f'<div class="ns-sk" style="width:{w};height:{h};margin-bottom:{mb};{extra}"></div>'

    cards = "".join(
        '<div class="ns-card" style="margin-bottom:0">'
        + sk("40%") + sk("65%", "1.6rem") + sk("45%", mb="1.25rem")
        + sk("100%", "10px", "0.6rem", "border-radius:5px")
        + '<div style="display:flex;justify-content:space-between">'
        + sk("14%", "0.7rem", "0") * 3 + "</div></div>"
        for _ in range(n_models)
    )
    rows = "".join(
        sk("100%", "0.9rem", "0.4rem") + sk(f"{90 - i * 12}%", "6px", "0.2rem")
        + sk("30%", "0.7rem", "0.9rem")
        for i in range(n_drivers)
    )
    return (
        '<div aria-busy="true" aria-label="Calculating risk estimates">'
        '<div class="ns-sk" style="width:55%;height:1.1rem;margin:0 0 1rem"></div>'
        f'<div class="ns-sk-grid" style="grid-template-columns:repeat({n_models},1fr);'
        f'margin-bottom:1rem">{cards}</div>'
        f'<div class="ns-card">{sk("50%", "1.1rem", "0.9rem")}{rows}</div></div>'
    )


def drivers(sv, shown, n=5):
    order = sorted(range(len(sv.values)), key=lambda i: -abs(sv.values[i]))[:n]
    top = max(abs(sv.values[i]) for i in order) or 1
    out = []
    for i in order:
        name = sv.feature_names[i]
        up = sv.values[i] > 0
        color = "var(--high)" if up else "var(--teal)"
        label, val = shown.get(token(name), (name[:60], ""))
        out.append(
            '<div class="ns-drv"><div class="ns-drv-top">'
            f"<span>{label}</span><span>{val}</span></div>"
            f'<div class="ns-bar"><i style="width:{abs(sv.values[i]) / top * 100:.0f}%;'
            f'background:{color}"></i></div>'
            f'<div class="ns-note">{"Raises" if up else "Lowers"} the estimate</div></div>'
        )
    return "".join(out)

# --------------------------------------------------------------------------
# 5. APP
# --------------------------------------------------------------------------
st.markdown('<p class="ns-title">NeuroShield AI</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="ns-sub">Enter health details to compare stroke risk estimates from two models '
    "and see which factors pushed each one up or down.</p>",
    unsafe_allow_html=True,
)

left, right = st.columns([5, 6], gap="large")

with left:
    with st.form("inputs"):
        answers = {}

        def ask(f, where):
            with where:
                if f["kind"] == "number":
                    answers[f["id"]] = st.number_input(f["label"], f["min"], f["max"], f["value"], f["step"],
                                                       help=f.get("help"))
                else:
                    opts = f["options"]
                    answers[f["id"]] = st.selectbox(f["label"], opts, help=f.get("help"),
                                                    index=opts.index(f.get("default", opts[0])))

        pending = []

        def flush():
            for k in range(0, len(pending), 2):
                cols = st.columns(2)
                for f, c in zip(pending[k:k + 2], cols):
                    ask(f, c)
            pending.clear()

        for f in FIELDS:
            if f.get("wide"):
                flush()
                ask(f, st.container())
            else:
                pending.append(f)
        flush()
        submitted = st.form_submit_button("Check risk", type="primary", use_container_width=True)

with right:
    slot = st.empty()

if submitted:
    slot.markdown(skeleton(len(MODELS)), unsafe_allow_html=True)
    values, shown = encode(answers)
    st.session_state["notes"] = conflicts(answers)
    results = {}
    for name in MODELS:
        try:
            b = load_bundle(name)
            Xm = b["prep"](build_row(values, b["columns"]))
            r = dict(p=float(b["predict"](Xm)[0]), thr=b["thr"], shown=shown)
        except Exception as e:
            results[name] = dict(error=str(e))
            continue
        try:
            ex, why = load_explainer(name)
            if ex is not None:
                r["sv"] = explain(ex, Xm)
            else:
                r["shap_error"] = why
        except Exception as e:
            r["shap_error"] = str(e)
        results[name] = r
    st.session_state["results"] = results

with slot.container():
    results = st.session_state.get("results")
    if not results:
        st.markdown(
            '<div class="ns-empty">Fill in the form and select <b>Check risk</b>. '
            "Both models' estimates and their main drivers will appear here.</div>",
            unsafe_allow_html=True,
        )
    else:
        for note in st.session_state.get("notes", []):
            st.info(note)
        ok = {n: r for n, r in results.items() if "p" in r}
        for n, r in results.items():
            if "error" in r:
                st.warning(f"{n} couldn't run: {r['error']}")
        if ok:
            labels = {n: band(r["p"], r["thr"]) for n, r in ok.items()}
            if len(ok) > 1:
                same = len({lab for lab, _ in labels.values()}) == 1
                first = next(iter(labels.values()))[0].lower()
                msg = (f"Both models agree: {first}." if same else
                       "The models disagree: " + ", ".join(f"{n} says {l[0].lower()}"
                                                           for n, l in labels.items()) + ".")
                st.markdown(f'<p class="ns-line">{msg}</p>', unsafe_allow_html=True)
            for col, (n, r) in zip(st.columns(len(ok)), ok.items()):
                lab, color = labels[n]
                col.markdown(
                    f'<div class="ns-card"><p class="ns-model">{n}</p>'
                    f'<p class="ns-band" style="color:{color}">{lab}</p>'
                    f'<p class="ns-prob">{r["p"] * 100:.1f}% estimated</p>'
                    f'{meter(r["p"], r["thr"])}</div>',
                    unsafe_allow_html=True,
                )

            pick = st.radio("Explain with", list(ok), horizontal=True) if len(ok) > 1 else next(iter(ok))
            r = ok[pick]
            if "sv" in r:
                st.markdown(
                    f'<div class="ns-card"><p class="ns-h">What drove the {pick} estimate</p>'
                    f"{drivers(r['sv'], r['shown'])}</div>",
                    unsafe_allow_html=True,
                )
                with st.expander("Full SHAP breakdown"):
                    import matplotlib.pyplot as plt
                    import shap

                    shap.plots.waterfall(labelled(r["sv"], r["shown"]), max_display=10, show=False)
                    st.pyplot(plt.gcf(), clear_figure=True)
            else:
                why = r.get("shap_error", "no background data found for this model")
                st.info(f"Explanations aren't available for {pick}: {why}. "
                        "Add its model-ready CSV to the folder set in MODELS and reload.")
            st.markdown(
                '<p class="ns-fine">This demo estimates risk from the details entered. It is not '
                "a diagnosis. The models learned from survey answers about past strokes (BRFSS), so an estimate "
                "shows how closely someone resembles people who reported a stroke, not a forecast. "
                "For health concerns, talk to a clinician.</p>",
                unsafe_allow_html=True,
            )