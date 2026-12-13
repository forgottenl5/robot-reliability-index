---
license: cc-by-4.0
language: [en]
pretty_name: Robot Reliability Index
tags: [robotics, reliability, failure-modes, safety, osha, fda, maude, surgical-robots]
size_categories: [100K<n<1M]
task_categories: [text-classification, tabular-classification]
---

# Robot Reliability Index (v0.2)

A structured dataset of how robots fail and injure people, built from official US government records.

- **`rri_osha_sir_v0.1.csv`** – 118 robot-related severe workplace injuries (81 robot-caused) from OSHA Severe Injury Reports, 2015–2025. Every row labelled by hand: robot class, task phase, event type, hazard mechanism, severity.
- **`rri_fda_maude_nay_v0.2.csv`** – 146,892 FDA MAUDE adverse-event reports for surgical robots (product code NAY, 99.9% Intuitive da Vinci), 2000–2026. Fields: component, subsystem, failure mode, report basis, FDA-coded problems, patient problems, event and manufacturer narratives.

Every row carries the original government record ID.

## Use it for
Where and how robots fail, what task people were doing when hurt, instrument wear patterns (remaining-life at failure), which parts get field-replaced, how reporting practice distorts raw counts.

## Do not use it for
Failure *rates* (no denominators are published), medical decisions (FDA states the data is unvalidated), or comparing manufacturers (effectively one manufacturer in NAY).

## Label quality
OSHA: manual. FDA: rule-based (`process_maude.py`), checked blind against a second AI model on two samples. Instrument-level labels reliable (10/10 component and subsystem on a fresh holdout); robot-internals subsystem labels provisional (19/30). Every correction made during development is recorded in METHODS.md in the repository.

Sources: OSHA Severe Injury Reports (osha.gov/severe-injury-reports); FDA MAUDE via openFDA (open.fda.gov). US government public-domain data; classification CC BY 4.0.
