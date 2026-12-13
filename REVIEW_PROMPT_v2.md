You are reviewing FDA adverse-event reports about surgical robots (mostly da Vinci). Label each case independently, using ONLY the text given.

For every row in the attached CSV, give three labels, choosing exactly one value from each list.

## component (which part the report is about)
instrument, patient_cart_arm, surgeon_console, vision_camera, energy_generator, drape_accessory, system_unspecified, unknown
- instrument = tools mounted on the robot (EndoWrist forceps, scissors, needle drivers, staplers, clip appliers, Harmonic, vessel sealers)
- patient_cart_arm = robot arms and the cart (USM, PSM, ECM, set-up joints, patient side cart, cart drive)
- surgeon_console = the console itself, master tool manipulators (MTM, the surgeon's hand controllers), stereo viewer
- vision_camera = endoscope, camera, video processor, endoscope controller, illuminator, monitors
- energy_generator = electrosurgical unit / generator (IESU, ERBE, E-100)
- drape_accessory = drapes, sterile adapters, cannulas, tip covers
- If the field engineer replaced a specific part, the component is the part that was replaced.
- A passing mention of the console (e.g. "an error appeared on the console") does not make the component the console.

## subsystem (what engineering part failed; first match in this order wins)
1. sensor_perception: encoders, potentiometers, sensors
2. controller_software: circuit boards (PCA/PCB), processors, communication links, software, firmware. A plain error code alone does NOT count.
3. vision_optics: video processor, endoscope, camera, illuminator, optics, monitors
4. power_electrical: generators, power supply, connectors, wiring, cables
5. actuator_drive: motors, brakes, joints, a replaced arm/manipulator, cart drive
6. end_effector_tooling: instrument tip, jaw, wrist, blade, cables inside an instrument, insulation
7. structure: housing, covers, cracks
- Always use end_effector_tooling for instrument reports with a device problem.
- For energy_generator reports, default to power_electrical; for vision_camera reports, default to vision_optics.
- none_identified = investigation found no fault; unknown = fault alleged but failed part not stated.

## failure_mode (how it failed; first match in this order wins)
1. unintended_motion: moved on its own, jumped, drifted, did not stop, moved opposite to the surgeon
2. energy_electrical: arcing, smoke, burning, melting, energy not delivered, cautery/coag not working, generator errors
3. detachment_falling: a part came off, detached or fell (into the patient or elsewhere)
4. material_wear_breakage: broken, frayed, cracked, bent, damaged
5. mechanical_function: sticking, won't open/close, won't move, trouble engaging or installing
6. no_output_inoperable: doesn't work, not recognised, no output
7. software_display: only an error message, fault or display problem is described
8. no_device_problem; or unknown if nothing applies
- Ignore negated statements (e.g. "nothing fell into the patient" is NOT detachment).

Return ONLY a CSV with columns: case,component,subsystem,failure_mode
One row per case, same order, no commentary.
