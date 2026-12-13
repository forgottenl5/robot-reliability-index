"""Draw all FDA figures from the current dataset version. Usage: python make_figures.py v0.2"""
import sys, re, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
V=sys.argv[1] if len(sys.argv)>1 else "v0.2"
d=pd.read_csv(f"data/rri_fda_maude_nay_{V}.csv",low_memory=False)
f=d[d.report_basis=="device_problem_alleged"]; ins=f[f.component=="instrument"]; sysm=f[f.component!="instrument"]
compmap={"instrument":"Instruments (EndoWrist etc.)","patient_cart_arm":"Patient cart / robot arms","system_unspecified":"System (part not stated)","energy_generator":"Energy generator","vision_camera":"Vision / camera","drape_accessory":"Drapes & accessories","surgeon_console":"Surgeon console","unknown":"Not identifiable"}
modemap={"material_wear_breakage":"Wear / breakage","detachment_falling":"Part detached / fell off","mechanical_function":"Sticking / won't open-close","energy_electrical":"Arcing / smoke / energy","unintended_motion":"Unintended motion","no_output_inoperable":"No output / inoperable","unknown":"Not stated"}
submap={"actuator_drive":"Motors / drives / joints","controller_software":"Controllers / software","power_electrical":"Power & electrosurgical","vision_optics":"Vision & optics","sensor_perception":"Sensors (encoders)","structure":"Structure"}
c=f.component.map(compmap).value_counts().sort_values()
m=(ins.failure_mode.map(modemap).value_counts()/len(ins)*100).dropna().head(6).sort_values()
s2=sysm[sysm.subsystem.isin(submap)]; s=(s2.subsystem.map(submap).value_counts(normalize=True)*100).sort_values()
fig,ax=plt.subplots(1,3,figsize=(17,5.8),gridspec_kw={"wspace":0.75})
ax[0].barh(c.index,c.values,color=["#c0392b" if "Instruments" in i else "#34495e" for i in c.index]); ax[0].set_title("1. Which part the report is about",loc="left",weight="bold"); ax[0].set_xlabel("Reports")
ax[0].xaxis.set_major_formatter(FuncFormatter(lambda x,_: f"{int(x/1000)}k")); ax[0].set_xlim(0,c.max()*1.25)
for p in ax[0].patches: ax[0].text(p.get_width()+800,p.get_y()+p.get_height()/2,f"{int(p.get_width()):,}",va="center",fontsize=8)
ax[1].barh(m.index,m.values,color="#c0392b"); ax[1].set_title(f"2. How instruments fail\n(n={len(ins):,})",loc="left",weight="bold"); ax[1].set_xlabel("% of instrument reports"); ax[1].set_xlim(0,88)
for p in ax[1].patches: ax[1].text(p.get_width()+1,p.get_y()+p.get_height()/2,f"{p.get_width():.0f}%",va="center",fontsize=8)
ax[2].barh(s.index,s.values,color="#95a5a6",hatch="//",edgecolor="white"); ax[2].set_title("3. Inside the robot (PROVISIONAL)\nlabels agreed on only 19/30 checked",loc="left",weight="bold",color="#7f8c8d"); ax[2].set_xlabel(f"% of {len(s2):,} robot-system reports"); ax[2].set_xlim(0,45)
for p in ax[2].patches: ax[2].text(p.get_width()+0.5,p.get_y()+p.get_height()/2,f"{p.get_width():.0f}%",va="center",fontsize=8,color="#555")
for a in ax: a.spines[["top","right"]].set_visible(False); a.tick_params(labelsize=9)
fig.suptitle(f"Where surgical robots fail: {len(f):,} FDA device-problem reports, 2000–2026",x=0.01,ha="left",fontsize=13,weight="bold")
fig.text(0.01,0.01,"Source: FDA MAUDE via openFDA, product code NAY (99.9% Intuitive da Vinci). Excluded: legal claims, no-fault-found, and complication reports where FDA coded no device problem.\n"
 f"Rule-based labels ({V}); fresh blind cross-check with a second AI model: instrument labels 10/10, robot-system subsystem 19/30. Counts are reports, not failure rates. Robot Reliability Index {V}",fontsize=8,color="#555")
plt.subplots_adjust(left=0.13,right=0.97,top=0.80,bottom=0.17); plt.savefig(f"figures/fda_surgical_robot_failures_{V}.png",dpi=150); plt.close()
# ---- narrative findings
T=(f.narrative_event.fillna("")+" || "+f.narrative_manufacturer.fillna("")).str.upper()
rs=pd.crosstab(f.year,f.report_source).loc[2015:2026]
pat=re.compile(r"(\d{1,3})\s*(?:/|OUT OF|OUT)\s*(\d{1,3})\s*(?:USES?|LI(?:VE|FE)S?)|(?<![/\d])\b(\d{1,3})\s+(?:USES?|LI(?:VE|FE)S?)\s+(?:REMAINING|LEFT)")
rem=[]
for t in T[f.component=="instrument"]:
    mm=pat.search(t)
    if not mm: continue
    if mm.group(1):
        r,tt=int(mm.group(1)),int(mm.group(2))
        if r<=tt: rem.append(r)
    elif int(mm.group(3))<=50: rem.append(int(mm.group(3)))
rem=pd.Series(rem)
parts=T[f.component!="instrument"].str.extract(r"(?:FSE|ENGINEER) (?:ALSO )?REPLACED (?:THE )?([A-Z0-9 \-/()]{3,60}?)(?: TO | AND |\.|,| DUE| ON )")[0].dropna()
def norm(p):
    for pat_,lab in [(r"UNIVERSAL SURGICAL MANIPULATOR|\bUSM\b|PATIENT SIDE MANIPULATOR|\bPSM\b","Robot arm (USM/PSM)"),(r"ELECTRO ?SURGICAL|\bIESU\b|ERBE|E-?100|GENERATOR","Electrosurgical generator"),
      (r"MASTER TOOL MANIPULATOR|\bMTM\b","Surgeon hand controller (MTM)"),(r"ENDOSCOPE CONTROLLER|\bEC\b","Endoscope controller"),(r"ILLUMINATOR|LIGHT SOURCE","Illuminator"),
      (r"COMMON COMPUTE|CORE|COMPUTE","Compute controller"),(r"VIDEO PROCESSOR|\bVP\b","Video processor"),(r"SET-?UP JOINT|\bSUJ\b|\bDSUJ\b","Set-up joint"),(r"CABLE","Cable"),(r"ENDOSCOPE|CAMERA","Endoscope / camera"),
      (r"PERSONALITY MODULE|\bPM\b","Personality module"),(r"TOUCH ?SCREEN|MONITOR|DISPLAY","Display / touchscreen")]:
        if re.search(pat_,p): return lab
    return "Other"
pc=parts.map(norm).value_counts().drop("Other",errors="ignore").head(9).sort_values()
fig,ax=plt.subplots(1,3,figsize=(17,5.8),gridspec_kw={"wspace":0.6})
ax[0].plot(rs.index,rs.get("Manufacturer report",0),marker="o",color="#c0392b",label="Manufacturer reports")
ax[0].plot(rs.index,rs.get("User Facility report",0)+rs.get("Voluntary report",0),marker="o",color="#2980b9",label="Hospital + voluntary reports")
ax[0].set_yscale("log"); ax[0].legend(fontsize=8,frameon=False); ax[0].set_title("A. The 2025 jump is manufacturer filings only",loc="left",weight="bold"); ax[0].set_ylabel("Reports per year (log scale)")
v=rem.clip(upper=15).value_counts().sort_index()
ax[1].bar(v.index,v.values,color="#c0392b"); ax[1].set_title(f"B. Uses left when an instrument failed\n(n={len(rem):,} reports stating it; median {rem.median():.0f})",loc="left",weight="bold"); ax[1].set_xlabel("Uses remaining on the instrument (15 = 15+)"); ax[1].set_ylabel("Reports")
ax[2].barh(pc.index,pc.values,color="#34495e"); ax[2].set_title(f"C. Parts field engineers replaced\n(n={parts.size:,} reports naming a part)",loc="left",weight="bold"); ax[2].set_xlabel("Reports")
for p in ax[2].patches: ax[2].text(p.get_width()+15,p.get_y()+p.get_height()/2,f"{int(p.get_width()):,}",va="center",fontsize=8)
for a in ax: a.spines[["top","right"]].set_visible(False); a.tick_params(labelsize=9)
fig.suptitle("Surgical robots: what the narratives reveal",x=0.01,ha="left",fontsize=13,weight="bold")
fig.text(0.01,0.01,f"Source: FDA MAUDE via openFDA, product code NAY, device-problem reports. B and C extracted from report text by pattern matching and spot-checked by hand.\nRobot Reliability Index {V}",fontsize=8,color="#555")
plt.subplots_adjust(left=0.05,right=0.97,top=0.80,bottom=0.17); plt.savefig(f"figures/fda_surgical_robot_narrative_findings_{V}.png",dpi=150)
print("device-problem",len(f),"| instrument",len(ins),"| modes:",m.round(0).to_dict(),"| uses n",len(rem),"median",rem.median(),"| parts n",parts.size)
