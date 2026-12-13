"""Classify FDA MAUDE surgical-robot reports (product code NAY) into the RRI schema.
Deterministic rules (v0.1); accuracy checked against a hand-labelled random sample."""
import json, glob, re, sys
import pandas as pd

def load():
    rows, seen = [], set()
    for f in sorted(glob.glob("raw/maude/nay_*.jsonl")):
        for line in open(f, encoding="utf-8-sig"):
            line=line.strip()
            if not line: continue
            e=json.loads(line)
            if e["report_number"] in seen: continue      # reruns can duplicate a month
            seen.add(e["report_number"]); rows.append(e)
    return rows

def L(x): return x if isinstance(x,list) else ([] if x is None else [x])

# ---- component: what part of the robot system the report is about
INSTR = r"endowrist|forceps|scissors|needle driver|grasper|dissector|retractor|clip applier|stapler|sureform|vessel sealer|synchroseal|suction|irrigator|tenaculum|cautery|hook|spatula|instrument"
SYSTEM_PART_TEXT = {   # for narrative text: passing mentions of the console must not win
 "energy_generator": r"\biesu\b|integrated electro ?surgical|electrosurgical (unit|generator)|\berbe\b|e-?100|energy generator",
 "drape_accessory":  r"\bdrape|sterile adapter|cannula|trocar|obturator",
 "patient_cart_arm": r"patient (side )?cart|patient-side|\bpsc\b|\bpsm\b|\busm\b|universal surgical manipulator|manipulator(?! \(mtm\))|\becm\b|set-?up joint|cart drive",
 "vision_camera":    r"endoscope|camera|vision (cart|tower|system)|\bccu\b|video|illuminat|light source|monitor|image (loss|lost|freez)|went black",
 "surgeon_console":  r"master tool manipulator|\bmtm\b|stereo viewer|\bhrsv\b|ergonomic",
}
SYSTEM_PART = {   # for the replaced part: order matters, most specific first, generic "arm" last
 "surgeon_console":  r"master tool manipulator|\bmtm\b|surgeon('s)? (side )?console|\bssc\b|stereo viewer|\bhrsv\b|motor module",
 "energy_generator": r"\biesu\b|integrated electro ?surgical|electrosurgical (unit|generator)|\berbe\b|e-?100|energy generator|\besu\b",
 "drape_accessory":  r"\bdrape|sterile adapter|cannula|trocar|obturator",
 "vision_camera":    r"endoscope|camera|vision (cart|tower|system)|\bccu\b|video|illuminat|light source|monitor|image (loss|lost|freez)|went black",
 "patient_cart_arm": r"patient (side )?cart|patient-side|\bpsc\b|\bpsm\b|\busm\b|universal surgical manipulator|manipulator|\becm\b|set-?up joint|\barm\b|boom|cart drive",
}
# ---- subsystem, in priority order (v0.2)
SUBSYS = [
 ("sensor_perception",   r"encoder|potentiometer|\bpot\b|hall effect|force sensor|position sensor"),
 ("controller_software", r"printed circuit|\bpca\b|\bpcb\b|\bboard\b|processor(?! \(vp\))|\blvds\b|communication|compute controller|axes controller|personality module|software|firmware"),
 ("vision_optics",       r"video processor|endoscope|camera|illuminat|light (source|guide)|optic|lens|monitor|image|video"),
 ("power_electrical",    r"\biesu\b|electro ?surgical|generator|e-?100|\berbe\b|power supply|battery|connector|wiring|fuse|cable harness|fiber cable|power (loss|lost|failure)"),
 ("actuator_drive",      r"motor|brake|\busm\b|universal surgical manipulator|manipulator|set-?up joint|\bdsuj\b|\bsuj\b|cart drive|drive (train|unit|disk|disc)|gear|clutch|servo|joint"),
 ("end_effector_tooling",r"jaw|tip|wrist|blade|cable (fray|broke|break|snap)|insulation|grip|tine|pulley|teflon pad|clamp arm|clevis"),
 ("structure",           r"housing|cover|crack|fracture of the (arm|cart)|weld"),
]
# ---- failure mode, in strict priority order (v0.2): first match wins, so categories cannot overlap
MODE = [
 ("unintended_motion",      r"unintended (system )?motion|unintended movement|uncontrolled|self-activation|uncommanded|jump(ed|ing)?\b|lurch|moved (on its own|unexpectedly|without)|opposite direction|did not stop|sudden(ly)? mov|drift(ed|ing)|strange movement|jerky|erratic|non-intuitive motion"),
 ("energy_electrical",      r"melt|smok|arcing|\barc(ed)?\b|spark|burn|thermal decomposition|overheat|energy output|failure to deliver energy|power problem|(monopolar|bipolar|cautery|coag\w*)( function)?( was| were)? (not|did not|failed|intermittent|low)|no (energy|cautery|coag)|not (cauteriz|coagulat)|generator (error|fault)|error[- ]m-?\d|\bc-\d\d\b"),
 ("detachment_falling",     r"detach|fell (off|into|out|in)|falling|dislodg|came (off|loose|apart)|missing (piece|fragment|part)|separated from"),
 ("material_wear_breakage", r"failure to bond|loss of bond|peel|delaminat|broken|broke|split|cut or torn|fray|fragment|break|separation|twisted|bent|protrusion|extrusion|integrity|crack|shear|damage"),
 ("mechanical_function",    r"human-device interface|mechanical problem|difficult to|sticking|stuck|resistance|failure to (cut|align|grip|close|open|fire)|entrapment|positioning|jam|locked|could not (be )?mov|would not move|engag"),
 ("no_output_inoperable",   r"no device output|inoperable|output problem|failure to power|does not turn on|not working|could not activate|not recogni[sz]|would not power|no power"),
 ("software_display",       r"connection error|visual prompts|message|display|error|fault|software|computer|communication|reboot"),
 ("no_device_problem",      r"no apparent adverse|without identified device|insufficient|not available|no known device"),
]
def first(rules, text):
    for lab, pat in rules:
        if re.search(pat, text, re.I): return lab
    return "unknown"

def classify(e):
    dev = L(e.get("device"))
    devtext = " ".join(f"{d.get('brand_name','')} {d.get('generic_name','')} {d.get('model_number','')}" for d in dev)
    texts = {t.get("type",""): t.get("text","") or "" for t in L(e.get("mdr_text"))}
    event_txt = " ".join(v for k,v in texts.items() if "Description" in k)
    mfr_txt = " ".join(v for k,v in texts.items() if "Manufacturer" in k)
    alltxt = f"{event_txt} {mfr_txt}"
    probs = [p for p in L(e.get("product_problems")) if p]
    probtxt = " | ".join(probs)
    # component: decided from BRAND name (generic names say "instrument control system" for the robot itself)
    brand = " ".join(str(d.get("brand_name") or "") for d in dev)
    if re.search(r"tip cover|accessory|drape|cannula|trocar|obturator|sterile adapter|seal\b", brand, re.I): comp = "drape_accessory"
    elif re.search(r"endowrist|sureform|stapler|vessel sealer|synchroseal|forceps|scissors|needle driver|grasper|dissector|retractor|clip applier|suction|irrigator|tenaculum|cautery|hook|spatula|instrument", brand, re.I): comp = "instrument"
    elif re.search(r"da ?vinci energy|e-?100|generator|\besu\b", brand, re.I): comp = "energy_generator"
    elif re.search(r"system|da ?vinci|xi\b|\bsi\b|\bsp\b|surgical|ion\b", brand, re.I):
        comp = "system_unspecified"
        for lab,pat in SYSTEM_PART_TEXT.items():
            if re.search(pat, event_txt[:600] + " " + mfr_txt[:600], re.I): comp = lab; break
    else: comp = "unknown"
    # failure mode: coded problems first (exclude generic 'Device Issue'), then narrative
    specific = [p for p in probs if p.lower() not in ("device issue","adverse event without identified device or use problem")]
    mode_src = " | ".join(specific) + " || " + event_txt + (" || " + mfr_txt[:600] if len(event_txt) < 60 else "")
    NEG = r"[^.|]*\b(nothing|no (fragments?|pieces?|parts?|components?|missing)|not? (reportedly )?(fall|fell|missing)|there (was|were) no|did not (fall|break|detach)|without (any )?(fragment|piece))\b[^.|]*"
    mode_src = re.sub(NEG, " ", mode_src, flags=re.I)
    mode = first(MODE, mode_src)
    # component from the part the field engineer replaced, when stated (most reliable signal)
    rep = re.search(r"replac(?:ed|ing) (?:the )?([a-z0-9 \-/()]{3,60}?)(?: to | and |\.|,| due| on |$)", mfr_txt, re.I)
    if rep and comp in ("system_unspecified","patient_cart_arm","vision_camera","unknown"):
        for lab,pat in SYSTEM_PART.items():
            if re.search(pat, rep.group(1), re.I): comp = lab; break
    # subsystem: replaced part first, then manufacturer text, then event text
    subsys = first(SUBSYS, rep.group(1)) if rep else "unknown"
    if subsys == "unknown": subsys = first(SUBSYS, mfr_txt)
    if subsys == "unknown": subsys = first(SUBSYS, event_txt)
    # component-level defaults (defined in the labelling guide)
    if comp == "instrument": subsys = "end_effector_tooling"
    if comp == "energy_generator" and subsys in ("unknown","controller_software","actuator_drive"): subsys = "power_electrical"
    if comp == "vision_camera" and subsys in ("unknown","controller_software"): subsys = "vision_optics"
    if comp == "energy_generator" and mode in ("no_output_inoperable","software_display","unknown"): mode = "energy_electrical"
    # (a) reports with no device malfunction found or alleged (legal claims, use error, couldn't reproduce)
    NOFAULT = r"does not contain any allegation of a malfunction|did not experience any (system )?faults|no (system )?(faults|malfunction)s? (were |was )?(found|observed|identified)|operating within specification|could not (reproduce|replicate|duplicate)|no anomalies"
    LEGAL = r"legal (complaint|mediation|claim)|lawsuit|litigation|attorney"
    report_basis = "device_problem_alleged"
    if re.search(LEGAL, event_txt, re.I): report_basis = "legal_claim"
    if re.search(NOFAULT, mfr_txt, re.I):
        report_basis = "no_fault_found" if report_basis != "legal_claim" else "legal_claim"
    if report_basis != "device_problem_alleged" and not re.search(r"\b(replaced|confirmed the (reported|alleged) complaint|found (to be )?(broken|damaged|frayed|defective))\b", mfr_txt, re.I):
        subsys = "none_identified"
        if mode in ("unknown","no_output_inoperable","software_display"): mode = "no_device_problem"
    # (a2) FDA coded no device problem at all (complication reports): don't infer a component from incidental words
    if probs and all(re.match(r"adverse event without identified device or use problem|insufficient (device problem )?information|no apparent adverse event|appropriate device problem term/code not available|device issue$", p, re.I) for p in probs) and report_basis=="device_problem_alleged":
        report_basis = "adverse_event_no_device_problem"; comp = "system_unspecified"; subsys = "none_identified"; mode = "no_device_problem"
    # (b) robot arm moving on its own
    if mode == "unintended_motion" and re.search(r"(manipulator|\bpsm\b|\busm\b|\becm\b|\barm\b)[^.]{0,40}(jump|lurch|mov|drift|did not stop|jerk)", event_txt, re.I):
        comp = "patient_cart_arm"
    # (d) brand missing/'NONE' or third-party: read component from the event text
    if comp in ("unknown","system_unspecified") and report_basis=="device_problem_alleged":
        if re.search(r"harmonic|monopolar curved scissors|\bmcs\b|synchroseal|vessel sealer|stapler|sureform|forceps|needle driver|scissors|grasper|clip applier", event_txt[:400]+" "+mfr_txt[:300], re.I) \
           and not re.search(r"replaced (the )?(iesu|usm|psm|manipulator|set-?up joint|console)|error code|non-recoverable", mfr_txt+" "+event_txt[:300], re.I):
            comp = "instrument"
        elif re.search(r"\bdrape|sterile adapter", event_txt[:400], re.I): comp = "drape_accessory"
        elif re.search(r"monitor|vision (tower|cart)|endoscope|camera|image|screen (went|flicker)", event_txt[:400], re.I): comp = "vision_camera"
    # (c) system-branded report that is really about an instrument
    if comp in ("system_unspecified","unknown") and re.search(r"needle driver|forceps|scissors|grasper|dissector|endowrist|instrument (cable|tip|jaw|wrist)", event_txt[:300], re.I) \
       and not re.search(r"manipulator|\bpsm\b|\becm\b|console|camera|vision|error code|fault", event_txt[:300], re.I):
        comp = "instrument"
        if subsys in ("unknown","controller_software","structure"): subsys = "end_effector_tooling"
    pp = " | ".join(p for p in L(e.get("patient_problems")) if p)
    d = pd.to_datetime(e.get("date_received"), format="%Y%m%d", errors="coerce")
    return {
      "rri_id": f"fda_maude-{e['report_number']}", "source":"fda_maude", "source_record_id": e["report_number"],
      "source_url": f"https://api.fda.gov/device/event.json?search=report_number:%22{e['report_number']}%22",
      "date_received": d.strftime("%Y-%m-%d") if pd.notna(d) else "", "year": d.year if pd.notna(d) else None,
      "date_of_event": e.get("date_of_event") or "",
      "robot_class":"surgical", "manufacturer": (dev[0].get("manufacturer") if dev else "") or "",
      "brand_name": (dev[0].get("brand_name") if dev else "") or "", "model_number": (dev[0].get("model_number") if dev else "") or "",
      "component": comp, "subsystem": subsys, "failure_mode": mode, "report_basis": report_basis,
      "event_type": e.get("event_type") or "", "report_source": e.get("report_source_code") or "",
      "fda_product_problems": probtxt, "patient_problems": pp,
      "converted_to_open": bool(re.search(r"convert(ed)? to (an )?(open|laparoscop|traditional|conventional)|conversion to (open|laparoscop)", alltxt, re.I)),
      "fragment_in_patient": bool(re.search(r"fragment|piece", alltxt, re.I) and re.search(r"fell into|into the patient|in the patient|retained|not (been )?(retrieved|recovered|found)|x-?ray", alltxt, re.I)),
      "procedure_delayed": bool(re.search(r"delay", alltxt, re.I)),
      "remedial_action": " | ".join(L(e.get("remedial_action"))),
      "classification_method":"rules_v0.2",
      "narrative_event": " ".join(event_txt.split())[:2000],
      "narrative_manufacturer": " ".join(mfr_txt.split())[:2000],
    }

if __name__ == "__main__":
    from multiprocessing import Pool
    rows = load()
    with Pool() as pool: out = pool.map(classify, rows, chunksize=2000)
    df = pd.DataFrame(out)
    df.to_csv("data/rri_fda_maude_nay_v0.2.csv", index=False)
    print(f"reports: {len(df):,}  years: {df.year.min()}-{df.year.max()}")
    for f in ["event_type","report_basis","component","failure_mode","subsystem"]:
        print(f"\n-- {f}\n{df[f].value_counts().to_string()}")
    print(f"\nconverted_to_open: {df.converted_to_open.sum():,} | fragment_in_patient: {df.fragment_in_patient.sum():,} | delayed: {df.procedure_delayed.sum():,}")
