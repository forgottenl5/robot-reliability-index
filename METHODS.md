# Robot Reliability Index v0.1: Methods and limitations

## Sources in v0.1
| Dataset | Source | Records | Covers |
|---|---|---|---|
| rri_osha_sir_v0.1.csv | OSHA Severe Injury Reports, Jan 2015 to Dec 2025 | 118 robot-mentioning reports (81 robot-caused) | Workplace robot injuries, US federal-OSHA states |
| rri_fda_maude_nay_v0.2.csv | FDA MAUDE via openFDA, product code NAY | 146,892 reports (138,598 alleging a device problem) | Surgical robot device problems, 2000 to Nov 2026 |

## Classification
- **OSHA**: every narrative read and labelled by hand (`labels_osha_sir_manual.csv`). 6 rows flagged `needs_review`.
- **FDA**: deterministic keyword rules (`process_maude.py`, v0.2) over FDA-coded problem terms and the event and manufacturer narratives.
  - **Validation history, in order:**
    1. A self-graded check by the author of the rules claimed "90% accuracy". **Withdrawn**: the rules' author grading its own output is not a check.
    2. **Blind check 1** (v0.1 rules): Gemini labelled 50 reports (20 held-out + 30 development, shuffled, no labels shown). Component 43/50 (Cohen's kappa 0.82); subsystem 34/50 (0.61); failure mode 32/50 (0.56). On robot-system reports only: subsystem 19/35, failure mode 21/35. Instrument reports agreed well (component 14/15, subsystem 15/15).
    3. v0.2 rules: component taken from the part the field engineer replaced where stated; subsystem priority order; mutually exclusive failure modes with a fixed priority; negated statements ignored. The same written definitions were given to the second model.
    4. **Blind check 2** (v0.2 rules, fresh sample of 40 never used in tuning: 30 robot-system + 10 instrument). Instrument: component 10/10, subsystem 10/10, failure mode 8/10. Robot-system: component 21/30 (kappa 0.64), subsystem 19/30 (0.57), failure mode 19/30 (0.54). The same 40 under v0.1 rules: subsystem 10/27 and failure mode 14/27 on Gemini's robot-system set, so v0.2 is a real improvement, but not enough.
  - **Conclusion:** instrument-level labels (81% of the data) are reliable. Robot-system subsystem and failure-mode labels are **provisional** and are marked so in every figure. Keyword rules have plateaued on these narratives; v0.3 will use model reading with rules as a second opinion.
  - Caveat: because both labellers used the same written definitions, part of the agreement reflects the definitions, not independent reading. The second check is still blind to the labels.
  - Files: `review_blind_50.csv`, `review_gemini_50.csv`, `data/review_key_claude.csv`, `data/review_comparison.csv` (check 1); `review2_blind_40.csv`, `review2_gemini_40.csv`, `data/review2_key_claude.csv`, `data/review2_comparison.csv` (check 2).
  - Audit correction: an earlier draft inferred components for complication reports from incidental words ("camera", "video") and showed 221 deaths under "vision/camera". These reports are now separated using the FDA's own code "Adverse Event Without Identified Device or Use Problem" (6,843 reports, including 676 of the 806 death reports).
  - `converted_to_open`, `fragment_in_patient` and `procedure_delayed` are keyword flags and were **not** validated; treat them as indicative only.
  - `report_basis` separates device-problem reports (138,598) from complication reports with no device problem (6,843), no-fault-found (1,132) and legal claims (319).

## Note on v0.1 to v0.2 shifts
Under v0.2, instrument wear/breakage falls from 74% to 70% and "part detached / fell off" rises from 6% to 10%. This is a rule change, not a data change: v0.2 gives detachment priority over breakage when both are described, and ignores negated statements ("nothing fell into the patient").

## Findings drawn from report text (pattern-matched, spot-checked by hand)
- **Reporting practice:** the 2025 jump in reports is entirely manufacturer filings (11,481 in 2024, 47,030 in 2025). Hospital reports (449 to 310) and voluntary reports (230 to 145) fell. A short templated narrative appears in 23% of 2025 reports.
- **Uses remaining at failure:** 2,560 instrument reports state how many uses were left, taken from system logs (median 5). Where the rated life is also stated (n=135; rated lives of 10, 14, 15 or 18), the median failure came at 60% of rated life. Only some reports state this, so treat it as a sample, not the whole picture.
- **Field-replaced parts:** 8,077 robot-system reports name the part a field engineer replaced. Most common: electrosurgical generator (2,166), robot arm (2,090), surgeon hand controller (663), set-up joint (325).
- **Failure location in instruments:** grip cable is the most named location. Many of these mentions come from one stock lab sentence ("found to have a damaged grip cable"), so the count partly reflects that wording.
- **Manufacturer lab confirmation:** 54% of instrument reports state the failure was confirmed by failure analysis; 26% say the instrument was not returned.

## Limitations
- **Counts are not failure rates.** Neither source publishes how many robots or procedures were at risk.
- **FDA report volume follows reporting practice.** Report counts jump in 2013–14 and 2025–26. These jumps almost certainly reflect changes in how and what was reported, not robots suddenly failing more. Do not read year-over-year counts as reliability trends until those reporting changes are documented.
- **The FDA labels its data unvalidated.** Reports are allegations from manufacturers, hospitals and users.
- **Product code NAY is essentially one manufacturer** (Intuitive Surgical, more than 99.9%). Other surgical robots are filed under other product codes and are not yet included.
- **OSHA covers only states under federal OSHA, and only severe injuries.** OSHA's own injury coding flags 1 of 106,827 reports as robot-related, so keyword search plus manual review was required.

## Privacy
- Employer names, addresses and coordinates are dropped from the OSHA dataset.
- FDA narratives are published by the FDA with patient and reporter identities redacted ("(b)(6)").
- No personal information about the dataset's author appears in any file.
