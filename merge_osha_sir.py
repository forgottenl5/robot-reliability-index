"""Merge manual labels into OSHA SIR robot rows, fix severity, write publishable v0.1 dataset."""
import pandas as pd
raw = pd.read_csv("raw/January2015toDecember2025/January2015toDecember2025.csv", dtype=str, encoding="latin-1", low_memory=False)
w = pd.read_csv("data/osha_sir_robot_working.csv", dtype=str); w["k"] = range(len(w))
lab = pd.read_csv("labels_osha_sir_manual.csv", dtype=str); lab["k"]=lab["k"].astype(int)
w = w[["k","source_record_id","narrative_raw"]].merge(lab, on="k")
r = raw.set_index("ID")
def num(x):
    try: return float(x)
    except: return 0.0
rows=[]
for _,x in w.iterrows():
    s = r.loc[x.source_record_id]
    amp, eye, hosp = num(s["Amputation"]), num(s["Loss of Eye"]), num(s["Hospitalized"])
    sev = "amputation" if amp>0 else ("loss_of_eye" if eye>0 else "hospitalization")
    d = pd.to_datetime(s["EventDate"], errors="coerce")
    rows.append({
      "rri_id": f"osha_sir-{x.source_record_id}", "source":"osha_sir", "source_record_id":x.source_record_id,
      "source_url":"https://www.osha.gov/severe-injury-reports",
      "event_date": d.strftime("%Y-%m-%d") if pd.notna(d) else "", "year": d.year if pd.notna(d) else "",
      "country":"US", "region": s["State"], "industry_naics": s["Primary NAICS"],
      "robot_involvement": x.involvement, "robot_class": x.robot_class, "task_phase": x.task_phase,
      "event_type": x.event_type, "hazard_mechanism": x.hazard_mechanism, "subsystem": x.subsystem,
      "severity": sev, "n_hospitalized": int(hosp), "n_amputations": int(amp),
      "oiics_nature": s["NatureTitle"], "oiics_body_part": s["Part of Body Title"],
      "oiics_event": s["EventTitle"], "oiics_source": s["SourceTitle"],
      "narrative": " ".join(str(x.narrative_raw).split()),   # public-domain OSHA text, already PII-cleaned by OSHA
      "classification_method":"manual", "needs_review": bool(int(x.needs_review)),
    })
d = pd.DataFrame(rows)
d.to_csv("data/rri_osha_sir_v0.1.csv", index=False)
c = d[d.robot_involvement=="caused"]
print(f"rows {len(d)} | caused {len(c)} | adjacent {(d.robot_involvement=='adjacent').sum()} | not_robot {(d.robot_involvement=='not_robot').sum()} | unclear {(d.robot_involvement=='unclear').sum()}")
for f in ["severity","robot_class","task_phase","hazard_mechanism","event_type","subsystem"]:
    print(f"\n-- {f} (robot-caused, n={len(c)})"); print(c[f].value_counts().to_string())
print("\n-- caused by year"); print(c.year.value_counts().sort_index().to_string())
print("\n-- class x task (caused)"); print(pd.crosstab(c.robot_class, c.task_phase).to_string())
print("\n-- body part top (caused)"); print(c.oiics_body_part.value_counts().head(6).to_string())
