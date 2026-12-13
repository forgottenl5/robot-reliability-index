# Robot Reliability Index — Schema v0.1

One row = one documented robot-involved event (failure, incident, or injury).

| field | type | description |
|---|---|---|
| rri_id | str | Stable ID: `<source>-<source_record_id>` |
| source | enum | osha_sir, osha_imis, niosh_face, fda_maude, cpsc, nhtsa_sgo, aiid, literature, sim |
| source_record_id | str | ID in the original dataset |
| source_url | str | Link to the original record or dataset |
| event_date | date | YYYY-MM-DD |
| country / region | str | Country, plus state if available |
| industry_naics | str | NAICS code (workplace sources) |
| robot_class | enum | industrial_arm, cobot, gantry, palletizer, welding_cell, mobile_agv_amr, surgical, consumer, humanoid, autonomous_vehicle, other, unknown |
| robot_make_model | str | If stated (usually missing in OSHA) |
| task_phase | enum | normal_operation, maintenance_repair, setup_teach_programming, clearing_jam_fault, cleaning, testing, unknown |
| event_type | enum | caught_in_between, struck_by, unexpected_motion, collision, fall_tipover, fire_electrical, software_logic, other, unknown |
| subsystem | enum | actuator_drive, gearbox_joint, sensor_perception, controller_software, end_effector_tooling, safety_system, power_electrical, structure, unknown |
| root_cause_category | enum | robot_malfunction, safeguarding_failure, lockout_tagout_bypass, human_entered_envelope, programming_error, design, unknown |
| severity | enum | fatality, amputation, hospitalization, injury, property_damage, near_miss, downtime_only |
| n_injured / n_killed | int | Counts |
| narrative_summary | str | Short neutral summary (source narrative kept in raw file only) |
| classification_method | enum | rules_v0, manual, llm_assisted |
| needs_review | bool | True when rules were uncertain |

Privacy: employer names, street addresses, coordinates and any personal names are dropped from the published dataset.
