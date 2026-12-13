# Robot Reliability Index (v0.2)

**A public, structured dataset of how robots fail and injure people, built from official government records.**

Robots are being financed, insured, regulated and resold at scale, yet there is no public failure-mode database for them: no NHTSA-style incident registry, no actuarial failure tables, no independent reliability benchmark. The AI Incident Database collects news clippings; OSHA's injury coding flags one robot injury where reading the reports finds 81; NIOSH has stated in writing that no classification exists. This project starts one.

## What's in v0.2

| Dataset | Source | Records | What it covers |
|---|---|---|---|
| `data/rri_osha_sir_v0.1.csv` | OSHA Severe Injury Reports, 2015–2025 | 118 robot-related severe injuries (81 robot-caused), **labelled by hand** | Workplace robot injuries, US federal-OSHA states |
| `data/rri_fda_maude_nay_v0.2.csv` | FDA MAUDE via openFDA, product code NAY | 146,892 surgical-robot adverse-event reports, classified by rules | Surgical robot device problems, 2000–2026 |

Every row carries the original government record ID, so every claim can be traced to its source.

## Headline findings

**Workplace injuries (OSHA, hand-labelled)**
- 55 of 81 robot-caused severe injuries happened during non-routine work: maintenance, clearing a jam, setup, cleaning or training.
- 42 of 81 involved the robot moving while a person was in its path (unexpected start, not locked out, co-worker started it).
- Only 4 of 81 were attributed to the robot or its safety hardware malfunctioning. Injury data is a safety story, not a reliability story.
- OSHA's own coding marks 1 of 106,827 reports as robot-related.

**Surgical robots (FDA, 138,598 device-problem reports)**
- 81% of reports concern the instruments (EndoWrist forceps, scissors, needle drivers), not the robot. 70% of instrument reports are wear or breakage; 10% are a part detaching or falling off.
- 2,560 reports state the instrument's remaining life at failure: median 5 uses left. Where rated life is stated (n=135), the median failure came at 60% of rated life.
- 8,077 reports name the part a field engineer replaced: electrosurgical generator (2,166), robot arm (2,090), surgeon hand controller (663), set-up joint (325).
- The 4× jump in reports in 2025 is manufacturer filings only (11,481 → 47,030); hospital and voluntary reports fell. Report counts track reporting practice, not failure rates.
- **Provisional:** what fails inside the robot itself (motors 34%, power & electrosurgical 27%, optics 22%, controllers 11%, sensors 3%). Independent checking agreed on only 19 of 30 of these labels. See METHODS.md.

![OSHA](figures/osha_robot_injuries_v0.1.png)
![FDA](figures/fda_surgical_robot_failures_v0.2.png)
![FDA narratives](figures/fda_surgical_robot_narrative_findings_v0.2.png)

## What this data cannot tell you

- **Counts are not failure rates.** Neither source publishes how many robots or procedures were at risk.
- **FDA reports are unvalidated allegations**, as the FDA itself states.
- **Product code NAY is 99.9% one manufacturer** (Intuitive Surgical). Other surgical robots are filed under other codes and are not yet included.
- **OSHA covers only federal-OSHA states and only severe injuries.**
- The FDA labels are rule-based. Their accuracy was checked blind against a second AI model; instrument-level labels are reliable, robot-internals labels are not yet. Full numbers, every correction made, and the two comparison files are in [METHODS.md](METHODS.md).

## Reproduce it

```
# 1. OSHA: download the SIR dataset zip from osha.gov/severe-injury-reports into raw/
python build_osha_sir.py raw/<SIR file>.csv      # keyword filter
python merge_osha_sir.py                          # apply labels_osha_sir_manual.csv

# 2. FDA: needs a free openFDA API key (open.fda.gov/apis/authentication)
$env:OPENFDA_API_KEY = "..."                      # PowerShell, this window only
powershell -ExecutionPolicy Bypass -File .\get_maude_nay.ps1
python process_maude.py                           # classify
python make_figures.py v0.2
```

## Files

- `SCHEMA.md` – field definitions. `METHODS.md` – classification, validation, corrections, limitations.
- `labels_osha_sir_manual.csv` – the hand labels. `review_*.csv`, `review2_*.csv` – blind cross-check inputs and results.
- `figures/` – charts. `figures/superseded/` – v0.1 charts kept for the record.

## Roadmap

- v0.3: AI-model reading of the ~27,000 robot-system reports, with rules as second opinion, to make the robot-internals finding solid.
- Add NIOSH FACE, CPSC recalls (consumer robots), NHTSA SGO (robotaxis), other FDA product codes (non-Intuitive surgical robots), and published MTBF studies.
- Reliability claims vs observed: manufacturer MTBF claims next to field data.

## Licence and citation

Data: CC BY 4.0. Code: MIT. Underlying records are US government public-domain data (OSHA, FDA). See `CITATION.cff`.
