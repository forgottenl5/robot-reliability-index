"""Filter OSHA Severe Injury Reports to robot-involved events and map to RRI schema v0.1.
Usage: python build_osha_sir.py raw/<SIR file>.csv|.zip
"""
import sys, re, zipfile, io, csv
import pandas as pd

ROBOT = re.compile(r"\brobot(?:s|ic|ics)?\b|\bcobot|\bAGV\b|\bAMR\b|automated guided vehicle|autonomous mobile", re.I)
EXCLUDE = re.compile(r"robotic (vacuum|lawn)", re.I)  # consumer items used at work; kept but flagged

RULES = {
 "robot_class": [
  ("cobot", r"\bcobot|collaborative robot"),
  ("mobile_agv_amr", r"\bAGV\b|\bAMR\b|automated guided|autonomous mobile|mobile robot|robotic (cart|tugger|forklift)"),
  ("gantry", r"gantry"),
  ("palletizer", r"palleti[sz]"),
  ("welding_cell", r"weld"),
  ("industrial_arm", r"robot(ic)? arm|robotic|robot\b"),
 ],
 "task_phase": [
  ("clearing_jam_fault", r"jam|stuck|fault|clear(ing)? (a|the)|dislodg"),
  ("maintenance_repair", r"maint|repair|replac|troubleshoot|fix"),
  ("setup_teach_programming", r"teach|program|set ?up|calibrat|adjust"),
  ("cleaning", r"clean|wip(e|ing)"),
  ("testing", r"test"),
  ("normal_operation", r"operat|load|unload|feed|working (at|on|near)"),
 ],
 "event_type": [
  ("caught_in_between", r"caught|pinn|crush|between|pinch"),
  ("unexpected_motion", r"unexpected|suddenly|started (up|moving)|activated|cycled|moved"),
  ("struck_by", r"struck|hit|swung|knock"),
  ("collision", r"collid|ran into|ran over"),
  ("fire_electrical", r"shock|electric|fire|burn|arc"),
 ],
 "root_cause_category": [
  ("lockout_tagout_bypass", r"lock ?out|tag ?out|LOTO|not locked|de-?energi"),
  ("safeguarding_failure", r"interlock|light curtain|guard|bypass|fence|gate"),
  ("human_entered_envelope", r"entered|reached (in|into)|stepped (in|into)|inside the (cell|cage|envelope)"),
  ("robot_malfunction", r"malfunction|fail(ed|ure)|defect|error"),
  ("programming_error", r"program(ming)? error|wrong program"),
 ],
}

def classify(text, field):
    for label, pat in RULES[field]:
        if re.search(pat, text, re.I):
            return label
    return "unknown"

def load(path):
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path)
        name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        raw = z.read(name)
    else:
        raw = open(path, "rb").read()
    for enc in ("utf-8", "latin-1"):
        try:
            return pd.read_csv(io.BytesIO(raw), dtype=str, encoding=enc, low_memory=False)
        except UnicodeDecodeError:
            continue

def main(path):
    df = load(path)
    df.columns = [c.strip() for c in df.columns]
    narr_col = next(c for c in df.columns if "narrative" in c.lower())
    hits = df[df[narr_col].fillna("").str.contains(ROBOT)]
    out = []
    for _, r in hits.iterrows():
        t = r[narr_col] or ""
        amp = str(r.get("Amputation", "0")).strip() not in ("", "0", "nan")
        hosp = str(r.get("Hospitalized", "0")).strip() not in ("", "0", "nan")
        row = {
          "rri_id": f"osha_sir-{r.get('ID')}",
          "source": "osha_sir",
          "source_record_id": r.get("ID"),
          "source_url": "https://www.osha.gov/severe-injury-reports",
          "event_date": pd.to_datetime(r.get("EventDate"), errors="coerce").strftime("%Y-%m-%d") if pd.notna(pd.to_datetime(r.get("EventDate"), errors="coerce")) else "",
          "country": "US", "region": r.get("State", ""),
          "industry_naics": r.get("Primary NAICS", ""),
          "robot_make_model": "",
          "severity": "amputation" if amp else ("hospitalization" if hosp else "injury"),
          "n_injured": 1, "n_killed": 0,
          "nature": r.get("NatureTitle", ""), "body_part": r.get("Part of Body Title", ""),
          "oiics_event": r.get("EventTitle", ""), "oiics_source": r.get("SourceTitle", ""),
          "classification_method": "rules_v0",
        }
        for f in RULES:
            row[f] = classify(t, f)
        row["subsystem"] = "unknown"
        row["needs_review"] = bool(EXCLUDE.search(t)) or "unknown" in (row["robot_class"], row["event_type"], row["root_cause_category"])
        row["narrative_raw"] = t  # kept in working file; drop before publishing
        out.append(row)
    res = pd.DataFrame(out)
    res.to_csv("data/osha_sir_robot_working.csv", index=False)
    res.drop(columns=["narrative_raw"]).to_csv("data/osha_sir_robot_v0.csv", index=False)
    print(f"total SIR rows: {len(df):,} | robot-involved: {len(res)}")
    if len(res):
        for f in ["robot_class","task_phase","event_type","root_cause_category","severity"]:
            print(f"\n{f}:\n{res[f].value_counts().to_string()}")
        print(f"\nneeds_review: {res.needs_review.sum()}")

if __name__ == "__main__":
    main(sys.argv[1])
