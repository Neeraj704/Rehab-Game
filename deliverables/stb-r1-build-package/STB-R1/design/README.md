# STB-R1 reference design

[reference-hardware.json](reference-hardware.json) records component IDs, named electrical nets, selected controller header positions, unconnected pins, the pneumatic path, and power-mode rules. It is the data reference for the SVG generator and connection tables.

This is a **documented recommended prototype**, not an inventory of parts already owned or a physically tested assembly. The selected sensor is the Adafruit **MPRLS breakout** (not an unconditioned pressure chip or the earlier BME280/MPS example). See [the build guide](../docs/build/README.md).

The named 5V_SYS rail is supplied from USB in wired mode and from the approximately 5.2 V PowerBoost output in portable mode. These sources are selected by physically disconnecting the other source. They are not permanently paralleled.
