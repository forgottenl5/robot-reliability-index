You are reviewing FDA adverse-event reports about surgical robots (mostly da Vinci). Label each case independently. Use ONLY the text given. Do not guess beyond it.

For every row in the attached CSV, give three labels, choosing exactly one value from each list.

**component** (which part the report is about):
instrument, patient_cart_arm, surgeon_console, vision_camera, energy_generator, drape_accessory, system_unspecified, unknown
- instrument = handheld tools on the robot (EndoWrist forceps, scissors, needle drivers, staplers, Harmonic, vessel sealers)
- patient_cart_arm = robot arms / manipulators (USM, PSM, ECM, set-up joints, patient side cart)
- surgeon_console = console, master hand controllers (MTM), viewer
- energy_generator = electrosurgical unit / generator (IESU, ERBE, E-100)
- system_unspecified = the robot system, part not identifiable; also use for patient complications with no device problem

**subsystem** (what engineering part failed, per the text):
end_effector_tooling, actuator_drive, sensor_perception, controller_software, power_electrical, vision_optics, structure, none_identified, unknown
- end_effector_tooling = instrument tip, jaw, wrist, cables, blades, insulation
- actuator_drive = motors, brakes, joints, a replaced arm/manipulator
- sensor_perception = encoders, potentiometers, sensors
- controller_software = boards, software, faults/errors traced to electronics
- power_electrical = power, connectors, wiring, generators
- none_identified = no device fault found or alleged
- unknown = a fault is alleged but the failed part isn't stated

**failure_mode** (how it failed):
material_wear_breakage, mechanical_function, detachment_falling, energy_electrical, unintended_motion, software_display, no_output_inoperable, no_device_problem, unknown

Return ONLY a CSV with columns: case,component,subsystem,failure_mode
One row per case, in the same order, with no commentary.
