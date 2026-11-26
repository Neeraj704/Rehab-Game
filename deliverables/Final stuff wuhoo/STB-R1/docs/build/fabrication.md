# Making the ball and electronics pod

The physical prototype is a soft pneumatic ball with a neck-mounted light, connected by a short tube/harness to a protected pod. This solves the first sensing and game demonstration without burying full-size electronics in the grip. Drawings are assembly concepts, not production CAD or certified medical-device drawings.

## Physical stack and starting dimensions

| Part | Starting envelope | What to validate |
| --- | --- | --- |
| Outer sleeve M1 | Approximately 68 mm outside diameter, 3 mm wall | Hand fit, natural grip/release, surface comfort and resistance |
| Bladder M2 | Approximately 62 mm inflated diameter | Close sleeve contact without a large slack gap; repeatability and neck seal |
| Light M6 | Jewel 23 mm PCB; cap approximately 32–38 mm diameter | R1/C2 fit, diffuser coverage, solder clearance, no hard contact in grip |
| Tube M3 | Approximately 150–300 mm; approximately 2.38 mm ID | Actual port fit, kink resistance, comfort, leak rate and response time |
| Pod M7 | Approximately 130 × 95 × 35 mm outside | Actual board/battery dimensions, connectors, mounting, thermal/antenna clearance |

These dimensions are a starting proposal. Measure the actual components and selected bladder before making molds/enclosure. The sleeve should closely follow the bladder; a large foam/air gap can absorb deformation before changing pressure.

## Acquire or fabricate the airtight element first

Prefer a presealed, repeatedly compressible bladder with a usable neck, made by a supplier capable of joining TPU or suitable silicone. Its material, wall thickness, seal method, neck geometry, and fatigue behavior are procurement criteria. No exact 62 mm commercial bladder is claimed to have been found.

A balloon can demonstrate a pressure response on the bench but is not equivalent to a durable therapy bladder. A standard solid foam stress ball has no sealed air chamber; drilling it and inserting a tube does not create the specified pneumatic core.

If a custom bladder is made, its joined seam and neck must be tested as the **pressure enclosure** before the outer sleeve is installed. Material-compatible joining and bond preparation are supplier/process-specific. This document does not assert that household adhesive creates an airtight fatigue-resistant seal.

## Make the ergonomic outer sleeve

Two practical routes:

1. **Matched premade cover:** fit an appropriate soft cover over the selected sealed bladder with a neck opening. Evaluate its resistance and recovery.
2. **Cast removable sleeve:** create a spherical mold and removable central former for the intended wall thickness; cast a suitable skin-contact silicone according to the supplier's mix, degas, cure, and handling instructions. Provide a removable/closable opening or two cover halves so the sealed bladder can be inserted and serviced.

The sleeve does not need to carry the air seal. Its seam can be located away from the main finger contact region and retained mechanically. Avoid sharp parting lines, hard edges, and unplanned stretch around the neck. Select actual silicone hardness from squeeze testing; a Shore value is not prescribed by the source material.

A printed rigid sphere is a mold/former, not the final squeezable shell. Surface finishing and material compatibility matter where the patient touches the sleeve.

## Make the sealed pressure network

```text
Bladder neck
  → matched adaptor + retention collar
  → short flexible tube
  → low-volume tee
       → pressure sensor port
       → service valve + sealed cap (closed while playing)
```

Adafruit specifies a **2.5 mm diameter, 3.7 mm long** stainless sensor port and suggests approximately **3/32 inch ID tubing**. Test the actual fit rather than relying on nominal dimensions. Use a non-destructive fitting/retention method appropriate for that port; forcing an oversized clamp or rigid fitting onto the sensor may damage it.

The neck adaptor must match the bladder's real neck. A collar and flange can retain a soft neck on a compatible barb while keeping the seal away from tensile loads. The pod's strain relief should absorb tugs; the sensor's metal port should not be the cable anchor.

The service branch is used to adjust relaxed inflation and connect a pressure reference during setup. It stays shut and capped during gameplay. Venting the bladder continuously to the room would erase the intended pressure signal. The sensor's electrical pins are not pneumatic ports.

Keep tube and tee volume low, avoid kinks, and do not fill this air sensor with liquid. Mount the pod nearby rather than extending the tube indefinitely; tube changes alter response/calibration.

## Integrate the light

Mount the Jewel on an isolated neck collar/cap with standoffs or a suitable retained board pocket. It sits outside the active squeeze region and shines through a translucent diffuser. The collar retains the light independently of the bladder seal so servicing the LED does not open the air chamber.

Place R1 near IN/DIN and C2 across PWR/GND near the light. Insulate capacitor leads and PCB solder joints, allow component clearance, and keep rigid edges covered. If C2 is too large for the proposed cap, enlarge the cap or choose a documented mechanically suitable capacitor; do not omit it simply to force a fit.

Use a keyed removable three-wire harness. Provide service slack and strain relief. Secure the harness beside the tube without squeezing the tube flat. The tube/harness connection exits toward the wrist or a comfortable side; exact orientation must be evaluated with the intended hand.

## Build and pack the pod

First arrange real boards and pack on a paper/card mock-up. Reserve room for the USB plug bend, tube connection, capacitor, wire bend radius, connector access, and the ESP32 antenna region. The development-board footprint alone is not the full enclosure footprint.

Recommended layout: U1/U2/U3 on insulated standoffs/protoboard in the upper electronics area; battery in a separate retained pocket; PowerBoost near its accessible charge socket and EN switch. Keep the battery free from compression, pointed solder joints, screws, and board edges. Provide appropriate separation from heat-generating components and check temperature during charge/operation.

Do not pot the battery, sensor port, or radio antenna into silicone as an assumed shortcut. The port needs its unobstructed pressure connection; the radio needs a suitable antenna environment. Enclosure sealing, ventilation, cleaning, and sweat ingress need evaluation for actual use.

Prototype mounting can be tabletop or belt/wrist-adjacent with a comfortable strap, depending on mass and reach. A 2500 mAh pack and development boards may be too bulky for a wrist mount; that is a physical evaluation, not a promise of wearable comfort.

## Assembly sequence

1. Measure/inspect parts and prototype their fit. Identify all pins from their own labels and the connection table.
2. Validate U1/U2 pressure sensing on the bench with a short tube before making the final sleeve.
3. Assemble U3, R1/R2/C1/C2 and light on a low-brightness bench circuit; verify color and supply current.
4. Make the bladder neck/tube/tee/service connections. Check the seal and relaxed return with a reference pressure setup.
5. Fit the soft sleeve and repeat the pressure-response check; the sleeve can change the reading substantially.
6. Mount the light cap, protect soldering, install the harness and strain relief; repeat leakage and squeeze tests.
7. Transfer verified bench wiring to secured protoboard/harness. Mount boards in the pod, then inspect and measure rails before attaching the pressure/light assemblies.
8. Add the optional compatible battery/power assembly, using the portable power-mode rules. Check current and heat before closing the pod.
9. Re-measure the assembled ball's pressure range, response, orientation, and release behavior. Calibrate force estimates only if the intended claim requires them.
10. Integrate the host game and record the complete device/calibration identity.

## Route toward a fully integrated final ball

Replace the development board, DIP buffer, large charger, and generic protoboard with a purpose-designed PCB and appropriately rated battery/power circuit. Put them in a protected compartment outside direct squeeze loads, provide a stable pressure path, a serviceable charging interface, and a light diffuser. The compartment changes ball deformation; re-test comfort, load-path effects, sealing, heat, and calibration.

The reference diagrams intentionally document the achievable external-pod prototype. A polished all-in-ball product is a later mechanical/electronic design iteration, not a packaging step already solved by this bill of materials.
