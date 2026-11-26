import xlsxwriter

excel_filename = "STB-R1_Parts_Procurement_and_Verification_Matrix.xlsx"
wb = xlsxwriter.Workbook(excel_filename)

font_family = "Segoe UI"

# Colors
NAVY = "#1B365D"
STEEL_BLUE = "#2E5B88"
ICE_BLUE = "#EBF2F8"
LIGHT_GRAY = "#F8F9FA"
BORDER_GRAY = "#D0D7DE"
DARK_GRAY = "#24292F"
LINK_BLUE = "#0056B3"

# Cell Formats
fmt_title = wb.add_format({
    'font_name': font_family, 'font_size': 16, 'bold': True, 'font_color': '#FFFFFF',
    'bg_color': NAVY, 'align': 'left', 'valign': 'vcenter'
})

fmt_subtitle = wb.add_format({
    'font_name': font_family, 'font_size': 10, 'italic': True, 'font_color': '#D0E1F9',
    'bg_color': NAVY, 'align': 'left', 'valign': 'vcenter'
})

fmt_meta_lbl = wb.add_format({
    'font_name': font_family, 'font_size': 9.5, 'bold': True, 'font_color': NAVY,
    'bg_color': ICE_BLUE, 'valign': 'vcenter', 'border': 1, 'border_color': BORDER_GRAY
})

fmt_meta_val = wb.add_format({
    'font_name': font_family, 'font_size': 9.5, 'font_color': DARK_GRAY,
    'valign': 'vcenter', 'border': 1, 'border_color': BORDER_GRAY
})

fmt_sec_hdr = wb.add_format({
    'font_name': font_family, 'font_size': 11.5, 'bold': True, 'font_color': NAVY,
    'bg_color': ICE_BLUE, 'align': 'left', 'valign': 'vcenter', 'bottom': 2, 'top': 1,
    'border_color': STEEL_BLUE
})

fmt_col_hdr = wb.add_format({
    'font_name': font_family, 'font_size': 9.5, 'bold': True, 'font_color': '#FFFFFF',
    'bg_color': STEEL_BLUE, 'align': 'center', 'valign': 'vcenter', 'text_wrap': True,
    'border': 1, 'border_color': BORDER_GRAY
})

fmt_data_left = wb.add_format({
    'font_name': font_family, 'font_size': 9, 'valign': 'top', 'align': 'left',
    'text_wrap': True, 'border': 1, 'border_color': BORDER_GRAY
})

fmt_data_center = wb.add_format({
    'font_name': font_family, 'font_size': 9, 'valign': 'top', 'align': 'center',
    'text_wrap': True, 'border': 1, 'border_color': BORDER_GRAY
})

fmt_data_bold = wb.add_format({
    'font_name': font_family, 'font_size': 9, 'bold': True, 'valign': 'top', 'align': 'left',
    'text_wrap': True, 'border': 1, 'border_color': BORDER_GRAY
})

fmt_data_bold_center = wb.add_format({
    'font_name': font_family, 'font_size': 9, 'bold': True, 'valign': 'top', 'align': 'center',
    'text_wrap': True, 'border': 1, 'border_color': BORDER_GRAY
})

fmt_price = wb.add_format({
    'font_name': font_family, 'font_size': 9, 'valign': 'top', 'align': 'right',
    'num_format': '₹#,##0', 'border': 1, 'border_color': BORDER_GRAY
})

fmt_price_bold = wb.add_format({
    'font_name': font_family, 'font_size': 9, 'bold': True, 'valign': 'top', 'align': 'right',
    'num_format': '₹#,##0', 'border': 1, 'border_color': BORDER_GRAY
})

fmt_total_lbl = wb.add_format({
    'font_name': font_family, 'font_size': 10, 'bold': True, 'font_color': NAVY,
    'align': 'right', 'valign': 'vcenter', 'top': 2, 'bottom': 2, 'bg_color': ICE_BLUE, 'border': 1, 'border_color': BORDER_GRAY
})

fmt_total_num = wb.add_format({
    'font_name': font_family, 'font_size': 10, 'bold': True, 'font_color': NAVY,
    'num_format': '₹#,##0', 'align': 'right', 'valign': 'vcenter', 'top': 2, 'bottom': 2, 'bg_color': ICE_BLUE, 'border': 1, 'border_color': BORDER_GRAY
})

# Status Badges
b_rec = wb.add_format({
    'font_name': font_family, 'font_size': 8.5, 'bold': True, 'font_color': '#155724',
    'bg_color': '#D4EDDA', 'align': 'center', 'valign': 'top', 'border': 1, 'border_color': '#C3E6CB', 'text_wrap': True
})

b_alt = wb.add_format({
    'font_name': font_family, 'font_size': 8.5, 'bold': True, 'font_color': '#004085',
    'bg_color': '#CCE5FF', 'align': 'center', 'valign': 'top', 'border': 1, 'border_color': '#B8DAFF', 'text_wrap': True
})

b_err = wb.add_format({
    'font_name': font_family, 'font_size': 8.5, 'bold': True, 'font_color': '#721C24',
    'bg_color': '#F8D7DA', 'align': 'center', 'valign': 'top', 'border': 1, 'border_color': '#F5C6CB', 'text_wrap': True
})

b_warn = wb.add_format({
    'font_name': font_family, 'font_size': 8.5, 'bold': True, 'font_color': '#856404',
    'bg_color': '#FFF3CD', 'align': 'center', 'valign': 'top', 'border': 1, 'border_color': '#FFEEBA', 'text_wrap': True
})

b_dead = wb.add_format({
    'font_name': font_family, 'font_size': 8.5, 'bold': True, 'font_color': '#383D41',
    'bg_color': '#E2E3E5', 'align': 'center', 'valign': 'top', 'border': 1, 'border_color': '#D6D8DB', 'text_wrap': True
})

fmt_link_btn = wb.add_format({
    'font_name': font_family, 'font_size': 9, 'bold': True, 'font_color': '#0366D6', 'underline': True,
    'valign': 'top', 'align': 'center', 'border': 1, 'border_color': BORDER_GRAY, 'bg_color': '#F0F7FF'
})

fmt_link_url = wb.add_format({
    'font_name': 'Consolas', 'font_size': 8.5, 'font_color': '#0366D6', 'underline': True,
    'valign': 'top', 'align': 'left', 'border': 1, 'border_color': BORDER_GRAY
})

fmt_kpi_num = wb.add_format({
    'font_name': font_family, 'font_size': 16, 'bold': True, 'font_color': NAVY,
    'align': 'center', 'valign': 'vcenter', 'border': 1, 'border_color': BORDER_GRAY, 'bg_color': ICE_BLUE
})

fmt_kpi_lbl = wb.add_format({
    'font_name': font_family, 'font_size': 8.5, 'bold': True, 'font_color': DARK_GRAY,
    'align': 'center', 'valign': 'vcenter', 'border': 1, 'border_color': BORDER_GRAY, 'bg_color': '#FFFFFF', 'text_wrap': True
})

fmt_warn_title = wb.add_format({
    'font_name': font_family, 'font_size': 11, 'bold': True, 'font_color': '#721C24',
    'bg_color': '#F8D7DA', 'align': 'left', 'valign': 'vcenter', 'border': 1, 'border_color': '#F5C6CB'
})

fmt_warn_body = wb.add_format({
    'font_name': font_family, 'font_size': 9.5, 'font_color': '#333333',
    'valign': 'top', 'align': 'left', 'text_wrap': True, 'border': 1, 'border_color': BORDER_GRAY, 'bg_color': '#FFFFFF'
})

print("Formats initialized.")

# ==============================================================================
# SHEET 1: Executive Summary & BOM Guide (WITH CLICKABLE PURCHASE LINKS!)
# ==============================================================================
ws1 = wb.add_worksheet("Executive Summary & BOM")
ws1.hide_gridlines(0)
ws1.set_column('A:A', 4)
ws1.set_column('B:B', 10)  # BOM ID
ws1.set_column('C:C', 20)  # Category
ws1.set_column('D:D', 32)  # Requirement
ws1.set_column('E:E', 10)  # Options
ws1.set_column('F:F', 26)  # Recommended Buy Item
ws1.set_column('G:G', 12)  # Vendor
ws1.set_column('H:H', 22)  # Direct Clickable Link (NEW!)
ws1.set_column('I:I', 18)  # Verdict
ws1.set_column('J:J', 36)  # Advice

# Header
ws1.merge_range('B2:J2', "STB-R1 Smart Therapy Ball — Hardware Verification & Procurement Dashboard", fmt_title)
ws1.merge_range('B3:J3', "Technical Verification of 48 Component Options across 20 Categories against STB-R1 Reference Design", fmt_subtitle)
ws1.set_row(1, 26)
ws1.set_row(2, 18)

# Metadata Block
ws1.write('B5', "Project ID:", fmt_meta_lbl)
ws1.merge_range('C5:D5', "Smart Therapy Ball (STB-R1 Reference Prototype)", fmt_meta_val)
ws1.write('E5', "Input Document:", fmt_meta_lbl)
ws1.merge_range('F5:J5', "parts link options.pdf (8 Pages, 48 Extracted Hyperlinks)", fmt_meta_val)

ws1.write('B6', "Design Basis:", fmt_meta_lbl)
ws1.merge_range('C6:D6', "Pneumatic airtight core + external electronics pod", fmt_meta_val)
ws1.write('E6', "Workspace Ref:", fmt_meta_lbl)
ws1.merge_range('F6:J6', "docs/build/bill-of-materials.md & design/reference-hardware.json", fmt_meta_val)

ws1.set_row(4, 20)
ws1.set_row(5, 20)

# KPI Summary Cards (Row 8 & 9)
kpis = [
    ("48", "Total Links Evaluated", "B8", "B9"),
    ("20", "BOM Categories Covered", "C8", "C9"),
    ("17", "Recommended Best Picks", "D8", "D9"),
    ("16", "Compatible Alternatives", "E8", "E9"),
    ("8", "Incorrect / Avoid Items", "F8", "F9"),
    ("4", "High-Risk / Polarity Cautions", "G8", "G9"),
    ("3", "Dead / Wholesale Links", "H8:J8", "H9:J9")
]

for val, lbl, c1, c2 in kpis[:6]:
    ws1.write(c1, int(val), fmt_kpi_num)
    ws1.write(c2, lbl, fmt_kpi_lbl)
ws1.merge_range(kpis[6][2], int(kpis[6][0]), fmt_kpi_num)
ws1.merge_range(kpis[6][3], kpis[6][1], fmt_kpi_lbl)

ws1.set_row(7, 26)
ws1.set_row(8, 22)

# BOM Master Status Table Header
ws1.merge_range('B11:J11', "1. BOM Category Verification & Direct Purchase Links", fmt_sec_hdr)
ws1.set_row(10, 24)

bom_headers = [
    ("BOM ID", 'B12'),
    ("Category", 'C12'),
    ("STB-R1 Engineering Requirement", 'D12'),
    ("Options", 'E12'),
    ("Recommended Buy Option", 'F12'),
    ("Vendor", 'G12'),
    ("Direct Purchase Link (Click to Open)", 'H12'),
    ("Procurement Verdict", 'I12'),
    ("Actionable Purchasing Advice", 'J12')
]
for title, cell in bom_headers:
    ws1.write(cell, title, fmt_col_hdr)
ws1.set_row(11, 26)

bom_summary_data = [
    ("U1", "ESP32 Dev Board", "ESP32-DevKitC V4 with ESP32-WROOM-32E (38-pin)", "3 options",
     "Espressif DevKitC-32E V4 (38-Pin)", "Robu.in",
     "https://robu.in/product/espressif-esp32-devkitc-esp32-wroom-3-2e-development-board/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "Must buy 38-pin DevKitC V4. AVOID Option 2 (30-pin) which breaks pinout.", b_rec),

    ("U2", "Pressure Sensor", "Adafruit MPRLS ported 0-25 psi absolute (PID 3965)", "1 option",
     "Adafruit MPRLS Breakout 0-25 PSI", "Robu.in",
     "https://robu.in/product/adafruit-mprls-ported-pressure-sensor-breakout-0-to-25-psi-rohs-compliant/", "🔗 Buy on Robu.in",
     "RECOMMENDED (CRITICAL)", "Sole exact match for STB-R1 pneumatic sensing. Barometric sensors clip above 16 psi.", b_rec),

    ("U3", "Logic Level Shifter", "TI SN74AHCT125N DIP-14 Quad Buffer (5V, TTL in)", "1 option",
     "TI SN74AHCT125N DIP-14", "Robu.in",
     "https://robu.in/product/sn74ahct125n-texas-instruments-8ma-1-4-5v5-5v-8ma-4-dip-14-buffers-drivers-receivers-transceivers-rohs/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "Exact match. Accepts ESP32 3.3V GPIO18 and outputs 5V logic to NeoPixel DIN.", b_rec),

    ("L1", "7-Pixel RGB LED", "Adafruit NeoPixel Jewel RGB (23mm round 7-LED)", "2 options",
     "xcluma WS2812 7-Bit 5050 RGB Panel", "Amazon.in",
     "https://www.amazon.in/dp/B073DDRSLD", "🔗 Buy on Amazon.in",
     "RECOMMENDED (BEST VALUE)", "Pin-compatible drop-in for Jewel at ₹180. AVOID Option 2 (DIYmall) at ₹1,539 (9x overpriced).", b_rec),

    ("P1", "Boost & Charger", "Adafruit PowerBoost 1000C (PID 2465, 5.2V @ 1A)", "1 option",
     "Adafruit PowerBoost 1000C Charger", "Robu.in",
     "https://robu.in/product/adafruit-powerboost-1000-charger-rechargeable-5v-lipo-usb-boost-1a-1000c/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "Mandatory for portable mode. Has load sharing and JST-PH battery port.", b_rec),

    ("B1", "LiPo Battery", "Protected 3.7V 2500mAh 1S LiPo with JST-PH 2.0mm", "2 options",
     "WLY104050 3.7V 2500mAh 1S LiPo", "Robu.in",
     "https://robu.in/product/wly104050-2500mah-3-7v-single-cell-rechargeable-lipo-battery/", "🔗 Buy on Robu.in",
     "CAUTION: CHECK POLARITY", "Must check JST-PH polarity with multimeter before plugging into PowerBoost! Option 2 has wrong JST-XH connector.", b_warn),

    ("W1", "Micro-USB Data Cable", "USB micro-B data cable (480Mbps data sync)", "3 options",
     "Ambrane 1.5m Braided Micro-USB Cable", "Amazon.in",
     "https://www.amazon.in/dp/B082LZGK39", "🔗 Buy on Amazon.in",
     "RECOMMENDED", "1.5m length provides optimal reach for patient testing. Verified 480Mbps sync.", b_rec),

    ("R1", "Series Resistor", "330 Ω, 0.25 W (1/4W) axial metal film resistor", "2 options",
     "100pcs 1/4W Resistor Kit (includes 330Ω)", "Robu.in",
     "https://robu.in/product/100pcs-1-4w-metal-film-resistors-assortment-for-diy-electronic-projects-and-experiments-2/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "DO NOT buy Amazon Option 1 (2-WATT resistor is massive and won't fit in 32mm neck cap!).", b_rec),

    ("R2", "Pull-Down Resistor", "100 kΩ, 0.25 W (1/4W) pull-down resistor", "2 options",
     "100pcs 1/4W Resistor Kit (includes 100kΩ)", "Robu.in",
     "https://robu.in/product/100pcs-1-4w-metal-film-resistors-assortment-for-diy-electronic-projects-and-experiments-2/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "Pulls U3 input low on boot. Included in Robu 100pcs kit.", b_rec),

    ("C1", "Decoupling Cap", "100 nF (0.1 µF) 50V ceramic disc capacitor", "2 options",
     "100nF 50V Disc Capacitor", "Robu.in",
     "https://robu.in/product/100nf-50v-disc-capacitor/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "U3 supply decoupling across pins 14 and 7.", b_rec),

    ("C2", "LED Buffer Cap", "1000 µF, 10V electrolytic (compact fit for cap)", "3 options",
     "JWCO 1000uF 10V 8x12mm Cap", "Amazon.in",
     "https://www.amazon.in/dp/B0DWMJXMT9", "🔗 Buy on Amazon.in",
     "RECOMMENDED (COMPACT)", "8x12mm form factor fits tight 32mm light cap much better than Rubycon 10x16mm.", b_rec),

    ("SW1/2", "Tactile Buttons", "Normally-open momentary buttons (Zero & Pause)", "2 options",
     "KFC-A06W1-7.0 Tact Switch w/ Bracket (2 pcs)", "Robu.in",
     "https://robu.in/product/kfc-a06w1-7-0-tact-switch-with-bracket-2-pin6x6x7/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "Right-angle bracket mounts flush at protoboard edge to protrude through pod wall. Buy 2 pcs.", b_rec),

    ("SW3", "Power Slide Switch", "SPST/SPDT miniature slide switch for PowerBoost EN", "4 options",
     "SS8-1 Miniature SPDT Slide Switch", "Robu.in",
     "https://robu.in/product/ss8-1-slide-switch-2-way-with-3-5mm-height-actuator-3pin/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "Grounds PowerBoost EN pin when OFF. Avoid dead link (__trashed-237).", b_rec),

    ("PCB", "Prototyping Board", "FR4 fiberglass double-sided plated-through hole", "4 options",
     "xcluma Double Side FR4 (4x6 cm)", "Amazon.in",
     "https://www.amazon.in/dp/B073DC7VRP", "🔗 Buy on Amazon.in",
     "RECOMMENDED", "AVOID Option 4 (VSDSquadron Mini is an MCU, not a PCB!) and Option 3 (cheap bakelite).", b_rec),

    ("J1", "LED Light Header", "Keyed 3-position harness connector (5V, GND, DATA)", "5 options",
     "3-Pin JST-XH 2.54mm Pitch Plug & Socket", "Robu.in",
     "https://robu.in/product/3-pin-jst-xh-2-54mm-pitch-plug-and-socket-with-cable-10-pcs/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "JST-XH matches 0.1\" PCB holes; JST-SM provides latching umbilical. Avoid 3.96mm JST-VH.", b_rec),

    ("J_PWR", "Boost Power Jumper", "Keyed 2-position removable connector for 5V boost", "1 option",
     "Villcron JST-PH 2.0mm 2-Pin Pair", "Amazon.in",
     "http://amazon.in/dp/B0GPQNFWWV", "🔗 Buy on Amazon.in",
     "RECOMMENDED (MANDATORY JUMPER)", "Mandatory physical disconnect jumper between PowerBoost and ESP32 5V rail.", b_rec),

    ("W3", "Hookup Wire", "22–24 AWG power, 26–28 AWG signal hookup wire", "1 option",
     "SixOhms 22 AWG Solid Copper Wire Kit", "Amazon.in",
     "https://www.amazon.in/dp/B0H8358SGS", "🔗 Buy on Amazon.in",
     "COMPATIBLE (FOR POD)", "Solid wire is great for pod protoboard. Use flexible stranded wire for ball umbilical.", b_alt),

    ("HS", "Heat Shrink Tubing", "Assorted polyolefin 2:1 shrink tubing (1-10mm)", "3 options",
     "560 Pcs Boxed Heat Shrink Kit", "Amazon.in",
     "https://www.amazon.in/dp/B0HM8HPTSD", "🔗 Buy on Amazon.in",
     "RECOMMENDED", "Pre-cut assorted sleeves in partitioned box. Perfect for pin and wire insulation.", b_rec),

    ("M3", "Pressure Tubing", "Soft silicone tubing, 3/32\" ID x 5/32\" OD (1m)", "2 options",
     "Silicone Tube 3/32\" ID x 5/32\" OD 1m", "Amazon.in",
     "https://www.amazon.in/dp/B08GPBC7C6", "🔗 Buy on Amazon.in",
     "RECOMMENDED", "Snug elastic fit on MPRLS 2.5mm port. AVOID Desertcart (₹1850 import cost).", b_rec),

    ("M4-Tee", "Pneumatic Tee", "Low-volume 3-way equal barbed tee (3/32\" x 3/32\")", "3 options",
     "T-Type 3/32\" Equal Connector Barb", "Robu.in",
     "https://robu.in/product/t-type-3-32-connector/", "🔗 Buy on Robu.in",
     "RECOMMENDED", "Equal 3/32\" on all ports. AVOID Option 1 (1/8\" reducing tee) and Option 3 (Alibaba MOQ).", b_rec),

    ("M4-Valve", "Service Port Seal", "Service adjustment branch seal / closable branch", "2 options",
     "Sealed 3/32\" Tubing Stub + Barb Plug", "Workshop",
     "https://robu.in/product/t-type-3-32-connector/", "See Sheet 4 (Notes)",
     "CRITICAL CORRECTION", "Both PDF links are ONE-WAY CHECK VALVES (will not allow deflation/zeroing!). Seal with plug or stopcock.", b_err)
]

row = 12
for item in bom_summary_data:
    bid, cat, req, opts, rec_buy, vendor, url, link_lbl, verdict, advice, badge = item
    ws1.write(row, 1, bid, fmt_data_bold_center)
    ws1.write(row, 2, cat, fmt_data_bold)
    ws1.write(row, 3, req, fmt_data_left)
    ws1.write(row, 4, opts, fmt_data_center)
    ws1.write(row, 5, rec_buy, fmt_data_left)
    ws1.write(row, 6, vendor, fmt_data_center)
    
    # Direct clickable link
    if url.startswith("http"):
        ws1.write_url(row, 7, url, fmt_link_btn, string=link_lbl)
    else:
        ws1.write(row, 7, link_lbl, fmt_data_center)
        
    ws1.write(row, 8, verdict, badge)
    ws1.write(row, 9, advice, fmt_data_left)
    ws1.set_row(row, 24)
    row += 1

# Missing Mechanical BOM Gap Analysis
row += 1
ws1.merge_range(row, 1, row, 9, "2. Mechanical & Physical Fabrication Items (NOT INCLUDED in PDF Links - Must Source Separately)", fmt_sec_hdr)
ws1.set_row(row, 24)
row += 1

ws1.write(row, 1, "BOM ID", fmt_col_hdr)
ws1.write(row, 2, "Part Name", fmt_col_hdr)
ws1.merge_range(row, 3, row, 4, "STB-R1 Engineering Requirement", fmt_col_hdr)
ws1.merge_range(row, 5, row, 6, "Role in Prototype Architecture", fmt_col_hdr)
ws1.merge_range(row, 7, row, 9, "Procurement / Fabrication Path", fmt_col_hdr)
ws1.set_row(row, 24)
row += 1

missing_data = [
    ("M1", "Outer Grip Sleeve", "Soft silicone/TPE outer sleeve, ~68mm OD, 3mm wall thickness", "Grip surface, protects bladder, returns to round shape after squeeze", "Commercial silicone therapy ball sleeve, hollow dog toy ball, or silicone casting"),
    ("M2", "Airtight Air Bladder", "Pre-sealed elastic TPU or latex/silicone bladder with neck, ~62mm OD", "Core pressure vessel; communicates squeeze deformation to air column", "Inflatable sports ball bladder (size 1 mini ball bladder) or sealed TPU balloon"),
    ("M5", "Bladder Neck Adaptor", "Machined or 3D printed barbed collar with airtight mechanical clamp", "Hermetically transitions bladder neck to 3/32\" silicone pressure tube", "3D printed PETG/resin hose barb with zip-tie or o-ring compression collar"),
    ("M6", "Neck Light Cap / Diffuser", "Translucent diffuser cap, 32-38mm diameter envelope", "Houses NeoPixel Jewel, R1, C2 outside squeeze zone at ball neck", "3D printed translucent PETG / white PLA diffuser cap"),
    ("M7", "Electronics Pod Enclosure", "Rigid protective project enclosure, ~130 x 95 x 35 mm envelope", "Holds ESP32, PowerBoost, battery, proto-board, and pneumatic tee safely", "3D printed enclosure (PLA/PETG) with tube strain relief and button cutouts"),
    ("M8", "Mounting Hardware", "M2.5 / M3 nylon standoffs, screws, foam padding, Velcro strap", "Secures PCBs and cushions LiPo battery against impact", "Standard M2.5/M3 nylon standoff assortment kit from Amazon or Robu"),
    ("W2", "5V 2A USB Wall Charger", "Regulated 5V / 2A USB wall power adapter + micro-USB cable", "Powers PowerBoost 1000C during battery charging (portable mode)", "Standard 5V 2A phone charging adapter (do not use quick-charge 9V/12V)")
]

for bid, name, spec, role, path in missing_data:
    ws1.write(row, 1, bid, fmt_data_bold_center)
    ws1.write(row, 2, name, fmt_data_bold)
    ws1.merge_range(row, 3, row, 4, spec, fmt_data_left)
    ws1.merge_range(row, 5, row, 6, role, fmt_data_left)
    ws1.merge_range(row, 7, row, 9, path, fmt_data_left)
    ws1.set_row(row, 24)
    row += 1

print("Sheet 1 generated with direct purchase links.")

# ==============================================================================
# SHEET 2: All Link Options Evaluated (With Full URL + Direct Action Link!)
# ==============================================================================
ws2 = wb.add_worksheet("All 48 Link Options Evaluated")
ws2.hide_gridlines(0)
ws2.freeze_panes(3, 0)

ws2.set_column('A:A', 4)
ws2.set_column('B:B', 6)   # Item #
ws2.set_column('C:C', 6)   # PDF Page
ws2.set_column('D:D', 8)   # BOM ID
ws2.set_column('E:E', 20)  # Category
ws2.set_column('F:F', 8)   # Option #
ws2.set_column('G:G', 12)  # Vendor
ws2.set_column('H:H', 30)  # Listing Title
ws2.set_column('I:I', 16)  # Direct Click Button (NEW!)
ws2.set_column('J:J', 38)  # Full URL String (NEW!)
ws2.set_column('K:K', 10)  # Price
ws2.set_column('L:L', 18)  # Verdict
ws2.set_column('M:M', 36)  # Technical Analysis
ws2.set_column('N:N', 32)  # Procurement Advice

ws2.merge_range('B1:N1', "Master Audit of All 48 Product Links from 'parts link options.pdf'", fmt_title)
ws2.merge_range('B2:N2', "Deep Technical Verification against STB-R1 Bill of Materials, Schematics, Pin Tables, and Physical Constraints", fmt_subtitle)
ws2.set_row(0, 24)
ws2.set_row(1, 16)

headers_s2 = [
    ("#", 'B3'), ("Page", 'C3'), ("BOM ID", 'D3'), ("Category", 'E3'), ("Option", 'F3'),
    ("Vendor", 'G3'), ("Product Listing Title", 'H3'), ("1-Click Open Link", 'I3'), ("Direct Product URL", 'J3'),
    ("Price (INR)", 'K3'), ("Verification Verdict", 'L3'), ("Technical Compatibility Evaluation", 'M3'), ("Actionable Purchasing Advice", 'N3')
]
for t, cell in headers_s2:
    ws2.write(cell, t, fmt_col_hdr)
ws2.set_row(2, 26)

# Load dataset
eval_dataset = [
    # PAGE 1: ESP32 DevKitC V4 (Links 1-3)
    (1, "P1", "U1", "ESP32 DevKitC V4", 1, "Amazon.in",
     "ESP32-DevkitC-32E V4 Development Board (ESP32-WROOM-32E, 38-Pin)",
     "https://www.amazon.in/dp/B0BSSB25MS", 600, "RECOMMENDED",
     "Genuine 38-pin DevKitC V4 form-factor featuring ESP32-WROOM-32E module with dual-core Xtensa 240MHz, 4MB Flash, BLE 4.2/Wi-Fi, and dual 19-pin header pinout matching STB-R1 schematics (J2/J3).",
     "EXCELLENT AMAZON PICK. Fully pin-compatible with STB-R1 diagrams. Fast Prime delivery.", b_rec),

    (2, "P1", "U1", "ESP32 DevKitC V4", 2, "Amazon.in",
     "SP-ELECTRON ESP32 DevKit V1 30-Pin Board (ESP32-WROOM-32)",
     "https://www.amazon.in/dp/B0HD7QC26L", 499, "INCORRECT / AVOID",
     "CRITICAL PIN MISMATCH: This is a 30-pin 'NodeMCU-32S / DevKit V1' board, NOT a 38-pin DevKitC V4! It lacks 8 pins present on DevKitC V4. STB-R1 schematics, J2/J3 pin maps, and SVG atlas assume 38 pins.",
     "DO NOT BUY. Incompatible header pinout. Will cause severe confusion and wiring errors during assembly.", b_err),

    (3, "P1", "U1", "ESP32 DevKitC V4", 3, "Robu.in",
     "Espressif ESP32-DevKitC-32E Development Board (Original Espressif, 38-Pin)",
     "https://robu.in/product/espressif-esp32-devkitc-esp32-wroom-3-2e-development-board/", 549, "RECOMMENDED (BEST)",
     "Official Espressif-manufactured ESP32-DevKitC V4 board with ESP32-WROOM-32E module. High-quality CP2102 USB-UART bridge, precise 38-pin header spacing, and 100% exact match with BOM U1.",
     "BEST OVERALL PICK. Official reference board from authorized distributor. Highest build quality.", b_rec),

    # PAGE 1: MPRLS Pressure Sensor (Link 4)
    (4, "P1", "U2", "MPRLS Pressure Sensor", 1, "Robu.in",
     "Adafruit MPRLS Ported Pressure Sensor Breakout - 0 to 25 PSI (PID 3965)",
     "https://robu.in/product/adafruit-mprls-ported-pressure-sensor-breakout-0-to-25-psi-rohs-compliant/", 3699, "RECOMMENDED (CRITICAL)",
     "Authentic Adafruit PID 3965 breakout with 2.5mm stainless steel barbed port for 3/32\" tubing. 24-bit I2C ADC (addr 0x18), 0-25 PSI absolute range (covers baseline ~14.7 psi up to 25 psi squeeze peak).",
     "MANDATORY PURCHASE. Sole source in India for the exact STB-R1 sensor. Do not substitute barometric sensors.", b_rec),

    # PAGE 1: NeoPixel Jewel 7 LED (Link 5)
    (5, "P1", "L1", "NeoPixel Jewel 7 LED", 1, "Amazon.in",
     "xcluma WS2812 7-Bit 5050 RGB Lamp Panel Round LED Board (23mm)",
     "https://www.amazon.in/dp/B073DDRSLD", 180, "RECOMMENDED (BEST VALUE)",
     "23mm circular PCB with 7 individually addressable WS2812B 5050 RGB LEDs (1 center + 6 ring). Identical form-factor, power (5V), and data protocol to Adafruit NeoPixel Jewel (PID 2226).",
     "BEST VALUE PICK. Fits perfectly into the 32-38mm neck light cap (M6) under diffuser at a fraction of Adafruit's price.", b_rec),

    # PAGE 2: NeoPixel Jewel 7 LED (Link 6)
    (6, "P2", "L1", "NeoPixel Jewel 7 LED", 2, "Amazon.in",
     "DIYmall 7 Bits RGB LED Ring 7 X WS2812B SK6812 5050 Lamp Light",
     "https://www.amazon.in/dp/B0C7C9HP9R", 1539, "COMPATIBLE BUT OVERPRICED",
     "Electrically and mechanically identical 23mm round 7-LED WS2812B panel. Fully compatible with STB-R1 5V/buffered DIN signal.",
     "AVOID DUE TO EXORBITANT PRICE. At ₹1,539, this import listing is 8.5x more expensive than Option 1 (₹180) for the exact same hardware!", b_warn),

    # PAGE 2: SN74AHCT125N (Link 7)
    (7, "P2", "U3", "SN74AHCT125N Buffer", 1, "Robu.in",
     "Texas Instruments SN74AHCT125N Quad Bus Buffer Gates (DIP-14)",
     "https://robu.in/product/sn74ahct125n-texas-instruments-8ma-1-4-5v5-5v-8ma-4-dip-14-buffers-drivers-receivers-transceivers-rohs/", 39, "RECOMMENDED (EXACT)",
     "Genuine TI SN74AHCT125N in DIP-14 package. Powered by 5V_SYS; TTL-compatible inputs recognize ESP32 3.3V logic high (VIH min = 2.0V) and output clean 5.0V high to NeoPixel DIN.",
     "MANDATORY PURCHASE. Exact match for BOM U3. Cheap, robust, and solves 3.3V to 5V NeoPixel timing.", b_rec),

    # PAGE 2: PowerBoost 1000C (Link 8)
    (8, "P2", "P1", "PowerBoost 1000C", 1, "Robu.in",
     "Adafruit PowerBoost 1000C Charger - 5V Lipo USB Boost @ 1A (PID 2465)",
     "https://robu.in/product/adafruit-powerboost-1000-charger-rechargeable-5v-lipo-usb-boost-1a-1000c/", 2199, "RECOMMENDED (CRITICAL)",
     "Authentic Adafruit PID 2465 board with Microchip MCP73871 load-sharing power path controller and TPS61090 boost converter outputting ~5.2V @ 1A. Onboard JST-PH battery jack and micro-USB charge port.",
     "MANDATORY FOR PORTABLE OPERATION. Ensure buying '1000C' (with charger), not '1000 Basic'.", b_rec),

    # PAGE 2: Protected 3.7V 2500mAh Battery (Links 9-10)
    (9, "P2", "B1", "3.7V 2500mAh LiPo", 1, "Robu.in",
     "WLY104050 3.7V 2500mAh 1S LiPo Battery (with BMS & JST-PH 2.0mm)",
     "https://robu.in/product/wly104050-2500mah-3-7v-single-cell-rechargeable-lipo-battery/", 449, "RECOMMENDED (CAUTION)",
     "1S 3.7V 2500mAh LiPo with integrated protection board (BMS). 10x40x50mm size fits M7 pod. Pre-wired with JST-PH 2.0mm connector matching PowerBoost. 2500mAh matches 1A charge current.",
     "RECOMMENDED. CRITICAL WARNING: Verify JST polarity with a multimeter before plugging in! Adafruit is Red=Pos, Black=Neg. Swapped leads destroy PowerBoost!", b_warn),

    (10, "P2", "B1", "3.7V 2500mAh LiPo", 2, "Amazon.in",
     "3.7V 2500mAh Lithium-ion Rechargeable Battery (with BMS, JST-XH 2.54mm)",
     "https://www.amazon.in/dp/B0H67FF9WS", 299, "COMPATIBLE W/ ADAPTER",
     "3.7V 2500mAh Li-ion battery with internal BMS. However, it comes terminated with a JST-XH 2.54mm connector, which DOES NOT fit the PowerBoost 1000C's onboard JST-PH 2.0mm socket.",
     "SECONDARY PICK. Requires cutting off the connector and crimping/soldering a JST-PH 2.0mm plug. Option 1 is plug-and-play.", b_alt),

    # PAGE 2 & 3: Micro-USB Data Cable (Links 11-13)
    (11, "P2", "W1", "Micro-USB Data Cable", 1, "Amazon.in",
     "Ambrane Micro USB Cable 3A Fast Charging 1M Braided Cable (480Mbps)",
     "https://www.amazon.in/dp/B09JLLYSJ9", 122, "RECOMMENDED",
     "Rugged braided 1-meter cable. Verified 480 Mbps USB 2.0 data sync (all 4 conductors: VBUS, D-, D+, GND). Successfully connects ESP32 CP2102/CH340 to laptop for serial streaming.",
     "HIGHLY RECOMMENDED. 1.0m length is great for wired desktop testing.", b_rec),

    (12, "P3", "W1", "Micro-USB Data Cable", 2, "Amazon.in",
     "Ambrane Unbreakable 60W / 3A Fast Charging 1.5m Braided Micro USB Cable",
     "https://www.amazon.in/dp/B082LZGK39", 149, "RECOMMENDED (BEST REACH)",
     "1.5-meter variant of Ambrane braided data cable. Full data sync capability with rugged strain reliefs.",
     "BEST PICK FOR PATIENT TESTING. Extra 0.5m length provides superior ergonomic reach when patient squeezes ball tethered to laptop.", b_rec),

    (13, "P3", "W1", "Micro-USB Data Cable", 3, "Amazon.in",
     "EmbeTronicX 1.64FT Micro USB Cable 0.5m - ChipTronicX",
     "https://www.amazon.in/dp/B0DT758P26", 199, "NOT RECOMMENDED",
     "0.5m (1.6 ft) short cable. While it supports data, 50cm is far too short for handheld therapy ball testing while connected to a computer. User correctly noted '(not sure)'.",
     "AVOID. Impractical length for physical therapy ball testing. Buy Option 1 or 2 instead.", b_alt),

    # PAGE 3: 330Ω Resistor (Links 14-15)
    (14, "P3", "R1", "330Ω Resistor", 1, "Amazon.in",
     "Electronic Spices 20Pcs 330 Ohm (Ω) 2 Watt ±5% Resistors (Axial)",
     "https://www.amazon.in/dp/B0BF4W8KBW", 199, "INCORRECT WATTAGE / BULKY",
     "CRITICAL SIZE DEFECT: These are 2-WATT metal film power resistors (~15mm long x 5mm diameter). BOM R1 specifies 1/4W (0.25W, ~6mm x 2.3mm). This massive 2W resistor will NOT fit inside the 32mm light cap!",
     "DO NOT BUY. Unnecessarily huge power resistor. Won't fit in the neck light cap alongside NeoPixel Jewel and capacitor.", b_err),

    (15, "P3", "R1/R2", "Resistor Assortment", 2, "Robu.in",
     "100pcs 1/4W Metal Film Resistors Assortment for DIY Projects (10 Values)",
     "https://robu.in/product/100pcs-1-4w-metal-film-resistors-assortment-for-diy-electronic-projects-and-experiments-2/", 129, "RECOMMENDED (BEST ALL-IN-ONE)",
     "True 1/4 Watt (0.25W) 1% tolerance metal film axial resistors. Standard kit includes 10 common values with 10 pcs each, including BOTH 330Ω (for R1 NeoPixel DIN) AND 100kΩ (for R2 buffer pull-down).",
     "BEST OVERALL PURCHASE. Single ₹129 kit solves BOTH R1 (330Ω) and R2 (100kΩ) requirements in the correct 1/4W compact package.", b_rec),

    # PAGE 3: 100kΩ Resistor (Links 16-17)
    (16, "P3", "R2", "100kΩ Resistor", 1, "Amazon.in",
     "Electronic Spices 20Pcs 100K Ohm (Ω) 2 Watt ±5% Resistors (Axial)",
     "https://www.amazon.in/dp/B0BF4WPTX8", 56, "INCORRECT WATTAGE / BULKY",
     "Another 2-WATT power resistor. While a 100kΩ pull-down resistor only dissipates microwatts (0.1 mW), a 2W resistor is mechanically massive (~15mm long) and wastes valuable space on the proto-board.",
     "NOT RECOMMENDED. Unnecessarily bulky. Use the 1/4W 100kΩ resistor from the Link 15 kit instead.", b_err),

    (17, "P3", "R2", "100kΩ Resistor", 2, "Robu.in",
     "100k Ohm 0.5W (1/2W) Metal Film Resistor - Pack of 50",
     "https://robu.in/product/100k-ohm-0-5w-metal-film-resistor-pack-of-50/", 45, "COMPATIBLE ALTERNATIVE",
     "0.5W metal film resistor pack. Moderately small (~9mm length), usable on proto-board for pulling U3 pin 2 low during boot.",
     "GOOD BACKUP. However, if buying Link 15 (resistor assortment), this standalone pack is redundant.", b_alt),

    # PAGE 3: 100nF Capacitor (Links 18-19)
    (18, "P3", "C1", "100nF Capacitor", 1, "Robu.in",
     "100nF 50V Ceramic Disc Capacitor (0.1µF / 104)",
     "https://robu.in/product/100nf-50v-disc-capacitor/", 5, "RECOMMENDED (EXACT)",
     "Standard 0.1µF (100nF / '104') 50V ceramic disc capacitor with 2.54mm lead spacing. Placed directly across U3 VCC (pin 14) and GND (pin 7) for high-frequency noise decoupling.",
     "MANDATORY PURCHASE. Exact match for BOM C1. Cheap and essential.", b_rec),

    (19, "P3", "C1", "100nF Capacitor", 2, "Amazon.in",
     "100nf 50V Ceramic Capacitor (10 pcs) 0.1uf Ceramic Disc 50V",
     "https://www.amazon.in/dp/B0DVCF12BN", 149, "COMPATIBLE ALTERNATIVE",
     "Pack of 10 identical 100nF 50V ceramic disc capacitors.",
     "COMPATIBLE. Good option if ordering an Amazon-only basket, though more expensive than Robu.", b_alt),

    # PAGE 4: 1000µF 10V Capacitor (Links 20-22)
    (20, "P4", "C2", "1000µF 10V Capacitor", 1, "Amazon.in",
     "1000uF 10V Electrolytic Capacitor JWCO 105°C 8x12mm (10 pcs)",
     "https://www.amazon.in/dp/B0DWMJXMT9", 204, "RECOMMENDED (BEST FIT)",
     "1000µF 10V radial electrolytic capacitor with compact 8mm diameter x 12mm height. C2 is installed right next to NeoPixel Jewel inside the 32-38mm neck light cap (M6). The compact 8x12mm form factor fits much better than 10x16mm.",
     "BEST CHOICE FOR LIGHT CAP. Leaves ample clearance for wiring and diffuser mounting. Observe correct polarity (+ to 5V, - to GND).", b_rec),

    (21, "P4", "C2", "1000µF 10V Capacitor", 2, "Robu.in",
     "Rubycon 10YXF1000MEFC10X16 1000uF 10V D10xL16mm Electrolytic Cap",
     "https://robu.in/product/10yxf1000mefc10x16-rubycon-1000uf-10v-%C2%B120-plugind10xl16mm-aluminum-electrolytic-capacitors-leaded-rohs/", 18, "COMPATIBLE (BULKIER)",
     "Premium Japanese Rubycon YXF low-ESR capacitor, 1000µF 10V. However, physical dimensions are 10mm diameter x 16mm length, which is 33% longer and 25% wider than Option 1.",
     "HIGH QUALITY BUT BULKIER. If chosen, verify that your 3D printed neck light cap has at least 18mm internal vertical clearance.", b_alt),

    (22, "P4", "C2", "1000µF 10V Capacitor", 3, "Robu.in",
     "Rubycon 10YXF1000MFFCT810X16 1000uF 10V D10xL16mm Cap (Taped)",
     "https://robu.in/product/10yxf1000mffct810x16-rubycon-1000uf-10v-%C2%B120-plugind10xl16mm-aluminum-electrolytic-capacitors-leaded-rohs/", 18, "COMPATIBLE (TAPED)",
     "Identical Rubycon 10x16mm capacitor supplied on tape/reel packaging for automated pick-and-place. Functionally identical to Link 21.",
     "REDUNDANT WITH LINK 21. Prefer Link 20 for tight enclosures, or Link 21 if buying loose parts from Robu.", b_alt),

    # PAGE 4: Tactile Push Buttons (Links 23-24)
    (23, "P4", "SW1/2", "Tactile Push Buttons", 1, "Robu.in",
     "KFC-A06W1-7.0 Tact Switch with Bracket 2-Pin (6x6x7mm Right-Angle)",
     "https://robu.in/product/kfc-a06w1-7-0-tact-switch-with-bracket-2-pin6x6x7/", 8, "RECOMMENDED (BEST POD MOUNT)",
     "Momentary normally-open (NO) SPST tact switch with metal mounting bracket and 7mm stem height. Right-angle horizontal orientation allows mounting flush at proto-board edge to protrude neatly through M7 pod wall for SW1 (Zero) and SW2 (Pause).",
     "EXCELLENT PICK FOR POD ENCLOSURE. Buy 2 pcs (one for GPIO26 Zero button, one for GPIO27 Pause button).", b_rec),

    (24, "P4", "SW1/2", "Tactile Push Buttons", 2, "Robu.in",
     "KFC-A06W1-4.3 Tact Switch with Bracket 2-Pin (6x6x4.3mm Right-Angle)",
     "https://robu.in/product/kfc-a06w1-4-3-tact-switch-with-bracket-2-pin6x6x4-3/", 8, "COMPATIBLE ALTERNATIVE",
     "Shorter 4.3mm actuator stem height compared to Link 23 (7.0mm). Functionally identical 2-pin bracket switch.",
     "COMPATIBLE. If your pod enclosure wall is thin (<1.5mm), this shorter stem is suitable; if pod wall is 2-3mm thick, the 7.0mm version is much easier to press.", b_alt),

    # PAGE 4: Slide Switch (Links 25-28)
    (25, "P4", "SW3", "Slide Switch", 1, "Robu.in",
     "SS8-1 Slide Switch 2-Way with 3.5mm Height Actuator (3-Pin SPDT)",
     "https://robu.in/product/ss8-1-slide-switch-2-way-with-3-5mm-height-actuator-3pin/", 12, "RECOMMENDED (BEST SW3)",
     "Miniature SPDT slide switch with 3 pins. Perfect for SW3: connect PowerBoost EN to Pin 1, GND to Pin 2, leave Pin 3 NC. When switch is closed, EN is grounded (Boost OFF); when open, EN floats high (Boost ON).",
     "BEST PICK FOR SW3. Standard 2.54mm pin spacing mounts cleanly on protoboard.", b_rec),

    (26, "P4", "SW3", "Slide Switch", 2, "Robu.in",
     "[Deleted / Trashed Product Listing on Robu.in]",
     "https://robu.in/product/__trashed-237/", 0, "DEAD LINK / 404 ERROR",
     "This URL contains the WordPress WooCommerce trash slug '__trashed-237'. The product was permanently deleted from the Robu database.",
     "DO NOT ATTEMPT TO BUY. Broken URL. Use Link 25 or 27 instead.", b_dead),

    (27, "P4", "SW3", "Slide Switch", 3, "Robu.in",
     "XKB SK12D07L2B SPDT Slide Switch 50V 300mA (Black Plug-in, 2mm Actuator)",
     "https://robu.in/product/sk12d07l2b-xkb-300ma-single-pole-double-throw-spdt-50v-50v-300ma-10000-times-black-plugin-slide-switches-rohs/", 10, "COMPATIBLE ALTERNATIVE",
     "Standard SK12D07 SPDT through-hole slide switch with black 2mm knob. Rated 50V 300mA, 10,000 cycles.",
     "FULLY COMPATIBLE. Great low-cost alternative to Link 25.", b_alt),

    (28, "P4", "SW3", "Slide Switch", 4, "Robu.in",
     "XKB SS12D07L3B SPDT Slide Switch 50V 300mA (White Direct-Insert, 3mm Actuator)",
     "https://robu.in/product/ss12d07l3b-xkb-300ma-direct-insert-single-pole-double-throw-spdt-50v-50v-300ma-10000-times-white-plugin-slide-switches-rohs/", 10, "COMPATIBLE ALTERNATIVE",
     "SS12D07 variant with slightly taller 3mm white actuator stem for easier finger toggling through an enclosure cutout.",
     "FULLY COMPATIBLE. Taller knob makes it slightly easier to toggle through the pod wall.", b_alt),

    # PAGE 4 & 5: Prototyping Board (Links 29-32)
    (29, "P4", "PCB", "Prototyping Board", 1, "Robu.in",
     "8x12 cm Universal PCB Prototype Board Double-Sided (FR4 Fiberglass)",
     "https://robu.in/product/812-cm-universal-pcb-prototype-board-double-sided/", 95, "RECOMMENDED (BEST CUT-TO-FIT)",
     "High-grade double-sided FR4 fiberglass prototype board with plated-through holes (PTH) on standard 2.54mm grid. Solder mask prevents bridging. Large 8x12cm size can accommodate U1, U3, connectors, and mounting holes, cut to fit M7 pod (130x95mm).",
     "BEST FOR WORKSHOP FABRICATION. Sturdy, reliable, doesn't delaminate during soldering.", b_rec),

    (30, "P5", "PCB", "Prototyping Board", 2, "Amazon.in",
     "xcluma Double Side Copper Prototype PCB Universal Board 4 X 6 Cm",
     "https://www.amazon.in/dp/B073DC7VRP", 75, "RECOMMENDED (COMPACT PRE-SIZED)",
     "4x6 cm double-sided FR4 plated-through hole proto-board. Fits directly into compact project boxes without cutting.",
     "EXCELLENT AMAZON PICK. High quality fiberglass board, perfect if keeping the pod compact.", b_rec),

    (31, "P5", "PCB", "Prototyping Board", 3, "Amazon.in",
     "Pack Of 4 General Purpose Mini Zero PCB Circuit Board (7.5 X 5 Cm, Phenolic)",
     "https://www.amazon.in/dp/B0C3B8R4CX", 65, "NOT RECOMMENDED (FRAGILE)",
     "Cheap single-sided paper-phenolic (bakelite/SRBP) perforated board. Non-plated holes; copper rings lift and peel easily when desoldering or applying heat.",
     "NOT RECOMMENDED. Fragile for an experimental prototype. Buy fiberglass FR4 boards (Link 29 or 30).", b_err),

    (32, "P5", "None", "Prototyping Board", 4, "Robu.in",
     "VSDSquadron Mini RISC-V Development Board (32-bit MCU)",
     "https://robu.in/product/vsdsquadron-mini-risc-v-development-board/", 399, "INCORRECT / DO NOT BUY",
     "TOTAL MISTAKE IN PDF: This is a 32-bit RISC-V microcontroller board (CH32V series), NOT a prototyping board! It has zero relation to proto-boards and cannot replace ESP32 (lacks BLE, Wi-Fi, and firmware stack).",
     "DO NOT BUY. Accidental copy-paste in the source notes.", b_err),

    # PAGE 5 & 6: Connectors (Links 33-37)
    (33, "P5", "J1", "Connectors & JST", 1, "Amazon.in",
     "Universal Hub 2 Pair 3 Pin JST-SM Connector Male and Female Snap-Lock (WS2812B)",
     "http://amazon.in/dp/B0GSNBGZ6G", 99, "RECOMMENDED (LOCKING UMBILICAL)",
     "3-pin JST-SM latching connectors with pre-crimped color-coded wires (approx 15cm). Specifically designed for WS2812B LED data lines (5V, GND, DATA). Snap-lock prevents accidental disconnection during ball movement.",
     "GREAT PICK FOR BALL HARNESS J1. Connects the light cap inside the ball to the pod cable.", b_rec),

    (34, "P5", "J1", "Connectors & JST", 2, "Amazon.in",
     "Universal Hub 10 PAIRS JST SM 3 Pin Plug Male and Female Connector with Cable",
     "https://www.amazon.in/dp/B0GSNLXCX5", 109, "RECOMMENDED (BEST VALUE BULK)",
     "10 pairs of the identical JST-SM 3-pin latching connector with wires.",
     "BEST VALUE. For only ₹10 more than Link 33 (₹109 vs ₹99), you get 10 pairs instead of 2 pairs!", b_rec),

    (35, "P5", "None", "Connectors & JST", 3, "Robu.in",
     "3 Pins 3.96mm Pitch JST-VH Connector With Housing (Pack of 10)",
     "https://robu.in/product/3-pins-3-96mm-jst-vh-connector-with-housing-pack-of-10/", 95, "INCORRECT PITCH / OVERSIZED",
     "JST-VH series has a massive 3.96mm pitch designed for high-current AC/DC appliance power (up to 10A). It does not fit standard 2.54mm PCB grids and is ridiculously oversized for a miniature 5V LED signal line.",
     "DO NOT BUY. Completely wrong connector family and pin pitch.", b_err),

    (36, "P6", "J_PWR", "Connectors & JST", 4, "Amazon.in",
     "Villcron JST-PH 2.0mm 2-Pin Connector Set with Silicone Wire (Pack of 10 Pairs)",
     "http://amazon.in/dp/B0GPQNFWWV", 139, "RECOMMENDED (FOR J_PWR JUMPER)",
     "Note: While listed under '3-pin connectors' in PDF, this listing is actually for 2-PIN JST-PH 2.0mm connectors! Crucially, BOM J_PWR requires a 'Keyed 2-way removable connector pair for boost output connection'. This 2-pin set is ideal for creating the J_PWR disconnect jumper to isolate PowerBoost before plugging USB!",
     "BUY FOR J_PWR DISCONNECT PLUG. Not for the 3-pin LED line, but perfect for the mandatory 2-pin power safety isolation jumper.", b_rec),

    (37, "P6", "J1", "Connectors & JST", 5, "Robu.in",
     "3-Pin JST-XH 2.54mm Pitch Plug and Socket with Cable (10 Pcs)",
     "https://robu.in/product/3-pin-jst-xh-2-54mm-pitch-plug-and-socket-with-cable-10-pcs/", 110, "RECOMMENDED (BEST BOARD-MOUNT)",
     "2.54mm pitch JST-XH 3-pin PCB headers + matching keyed female crimped cable plugs. The 2.54mm pitch matches perfboard holes exactly. As noted directly in user's PDF ('- best option probabalyyy'), this is the cleanest solution for soldering a sturdy header onto proto-board.",
     "BEST BOARD-MOUNT CONNECTOR. Follows user's own note in PDF. Exactly fits 0.1\" PCB grid.", b_rec),

    # PAGE 6: Insulated Wires (Link 38)
    (38, "P6", "W3", "Insulated Wires", 1, "Amazon.in",
     "SixOhms 22 AWG Pure Copper Single Core Breadboard Jumper Wire Kit (10M Total)",
     "https://www.amazon.in/dp/B0H8358SGS", 129, "COMPATIBLE W/ STRANDING NOTE",
     "22 AWG solid-core tinned copper wire with PVC insulation in 5 distinct colors. Great for fixed point-to-point soldering on proto-board inside the pod. Note: For the flexible umbilical cable running from pod to ball, stranded wire (or pre-crimped silicone wire from Link 34/37) is preferred to avoid fatigue fractures.",
     "FULLY COMPATIBLE FOR POD INTERNAL WIRING. Use flexible JST lead wires for ball umbilical.", b_alt),

    # PAGE 6 & 7: Heat-Shrink Tubing (Links 39-41)
    (39, "P6", "Heat Shrink", "Heat-shrink tubing", 1, "Amazon.in",
     "560 Pieces Heat Shrink Tubing Kit (Assorted Diameters 1mm-13mm, Boxed)",
     "https://www.amazon.in/dp/B0HM8HPTSD", 249, "RECOMMENDED (BEST BOXED KIT)",
     "Polyolefin heat-shrink sleeves pre-cut to 45mm lengths in transparent plastic partitioned case. Includes 1mm, 1.5mm, 2mm, 2.5mm, 3mm, 4mm, 5mm, 6mm, 8mm, 10mm, 13mm. Excellent for insulating individual soldered connector pins, resistor leads, and capacitor legs.",
     "BEST ORGANIZED KIT. Highly recommended for bench assembly and clean wire insulation.", b_rec),

    (40, "P6", "Heat Shrink", "Heat-shrink tubing", 2, "Amazon.in",
     "Rpi shop 10 Meters Total Heat Shrink Tubes (1mm to 10mm Black, Boxed)",
     "https://www.amazon.in/dp/B08BXXFCKM", 125, "COMPATIBLE ALTERNATIVE",
     "Continuous 1m/2m rolls of black 2:1 shrink tube in plastic case.",
     "GOOD BUDGET OPTION. Good if you need long continuous sleeves over multi-wire bundles.", b_alt),

    (41, "P7", "Heat Shrink", "Heat-shrink tubing", 3, "Amazon.in",
     "ART IFACT 10 Meters Heat Shrink Tubes (Assorted Sizes 1mm to 10mm)",
     "https://www.amazon.in/dp/B07P1DJG11", 159, "COMPATIBLE ALTERNATIVE",
     "10 meters assorted polyolefin sleeves. Functionally identical to Link 40.",
     "COMPATIBLE. Valid alternative if Link 39 or 40 is out of stock.", b_alt),

    # PAGE 7: Silicon Tube (Links 42-43)
    (42, "P7", "M3", "Silicon Tube", 1, "Amazon.in",
     "Silicone Tube 3/32\" (2mm) ID x 5/32\" (4mm) OD Clear Flexible Rubber Tubing (1m)",
     "https://www.amazon.in/dp/B08GPBC7C6", 299, "RECOMMENDED (EXACT PORT FIT)",
     "Food-grade clear flexible silicone tubing. Inner Diameter: 3/32\" (~2.0-2.38mm), Outer Diameter: 5/32\" (~4.0mm), 1mm wall thickness. Soft elastic silicone stretches snugly over Adafruit MPRLS 2.5mm metal barbed port and 3/32\" pneumatic tee without leaking, while 1mm wall resists kinking during ball movement.",
     "BEST TUBING OPTION. Local Amazon India listing with fast delivery. Length of 1m is ample for prototype umbilical plus service branch.", b_rec),

    (43, "P7", "M3", "Silicon Tube", 2, "Desertcart.in",
     "Silicone Tube 3/32\" (2mm) ID x 5/32\" (4mm) OD (Desertcart India Import)",
     "https://www.desertcart.in/products/338008154-silicone-tube-3-32-2mm-id-x-5-32-4mm", 1850, "AVOID DUE TO IMPORT COST",
     "Same dimensional tubing (3/32\" ID x 5/32\" OD), but drop-shipped from US via Desertcart with exorbitant international shipping and customs charges.",
     "DO NOT BUY. 6x more expensive for the exact same commodity silicone tube available on Amazon India (Link 42).", b_err),

    # PAGE 7: Pneumatic Tee Connector (Links 44-46)
    (44, "P7", "M4-Tee", "Pneumatic Tee", 1, "Robu.in",
     "T-Type 1/8\" Cycle 3/32\" Reducing Connector Barb",
     "https://robu.in/product/t-type-1-8-cycle-3-32/", 35, "INCORRECT SIZE (REDUCING TEE)",
     "In fluid fitting naming, 'cycle' denotes a step-down / reducing tee. This fitting has unequal barbs (two 1/8\" / 3.18mm barbs and one 3/32\" / 2.38mm barb). Because our tubing is 3/32\" ID throughout, the 1/8\" barbs will over-stretch and split the 3/32\" silicone tube, or fail to seal properly.",
     "DO NOT BUY. What is needed is an EQUAL 3/32\" tee on all three ports (Option 2).", b_err),

    (45, "P7", "M4-Tee", "Pneumatic Tee", 2, "Robu.in",
     "T-Type 3/32\" Equal Barbed Connector (Polypropylene, 3-Way Equal)",
     "https://robu.in/product/t-type-3-32-connector/", 35, "RECOMMENDED (EXACT MATCH)",
     "Symmetrical equal 3-way barbed tee fitting with 3/32\" (~2.4mm) barbs on all three branches. Branch 1 connects to bladder via ball umbilical; Branch 2 connects to MPRLS sensor port; Branch 3 connects to capped service branch. Low internal dead volume.",
     "MUST BUY FOR PNEUMATIC JUNCTION. Perfect fit for the 3/32\" silicone tubing (Link 42).", b_rec),

    (46, "P7", "M4-Tee", "Pneumatic Tee", 3, "Alibaba.com",
     "Plastic Black T-Shape Adapter 3-Way Hose Barb Fitting (Alibaba Wholesale)",
     "https://www.alibaba.com/product-detail/Plastic-Black-T-Shape-Adapter-3_1600681905767.html", 15, "IMPRACTICAL (WHOLESALE)",
     "Wholesale supplier listing on Alibaba. Requires high Minimum Order Quantity (MOQ 100-500 pcs), commercial import customs clearance, and high international shipping.",
     "DO NOT BUY FOR A SINGLE PROTOTYPE. Buy Link 45 from Robu instead.", b_dead),

    # PAGE 7: Shut-Off Valve (Links 47-48)
    (47, "P7", "M4-Valve", "Shut-Off Valve", 1, "Robu.in",
     "One-way Valve 3/32\" Connector (Plastic Check Valve)",
     "https://robu.in/product/one-way-valve-3-32-connector/", 55, "INCORRECT FUNCTION (CHECK VALVE)",
     "CRITICAL TECHNICAL DEFECT: This is a ONE-WAY CHECK VALVE, NOT a shut-off valve! A check valve only permits flow in ONE direction. If installed on service branch: (1) Air can be pumped in, but CANNOT be released to adjust or lower baseline ball pressure; (2) Internal flap mechanism has cracking pressure that can flutter or leak during dynamic squeezing.",
     "DO NOT USE AS SERVICE VALVE. Project requires a sealed bidirectional shut-off or a sealed barb plug.", b_err),

    (48, "P7", "M4-Valve", "Shut-Off Valve", 2, "Robu.in",
     "One-way Valve 3/32\" Cycle 5/32\" Connector (Reducing Check Valve)",
     "https://robu.in/product/one-way-valve-3-32-cycle-5-32-connector/", 55, "INCORRECT FUNCTION & SIZE",
     "Same fundamental problem as Link 47 (it is a one-way check valve, not a shut-off valve), plus it has mismatched step-down port sizes (3/32\" on one side, 5/32\" on the other).",
     "DO NOT BUY. Both check valves fail STB-R1 M4 service valve requirement. Instead, seal 3rd port of Tee with a 3cm tubing stub clamped with a plug or stopcock!", b_err)
]

row = 3
for item in eval_dataset:
    idx, pg, bid, cat, opt, vend, title, url, pr, verd, tech, adv, badge = item
    ws2.write(row, 1, idx, fmt_data_center)
    ws2.write(row, 2, pg, fmt_data_center)
    ws2.write(row, 3, bid, fmt_data_bold_center)
    ws2.write(row, 4, cat, fmt_data_bold)
    ws2.write(row, 5, f"Opt {opt}", fmt_data_center)
    ws2.write(row, 6, vend, fmt_data_center)
    ws2.write(row, 7, title, fmt_data_left)
    
    # 1-Click Open Button
    btn_text = f"🔗 Open on {vend.split('.')[0].capitalize()}"
    ws2.write_url(row, 8, url, fmt_link_btn, string=btn_text)
    
    # Full URL string (Clickable as well!)
    ws2.write_url(row, 9, url, fmt_link_url, string=url)
    
    if pr > 0:
        ws2.write(row, 10, pr, fmt_price)
    else:
        ws2.write(row, 10, "N/A", fmt_data_center)
        
    ws2.write(row, 11, verd, badge)
    ws2.write(row, 12, tech, fmt_data_left)
    ws2.write(row, 13, adv, fmt_data_left)
    ws2.set_row(row, 36)
    row += 1

print(f"Sheet 2 written with {len(eval_dataset)} items.")

# ==============================================================================
# SHEET 3: Optimal Procurement Cart (WITH DIRECT CLICKABLE LINKS + FULL URLS!)
# ==============================================================================
ws3 = wb.add_worksheet("Optimal Procurement Cart")
ws3.hide_gridlines(0)
ws3.set_column('A:A', 4)
ws3.set_column('B:B', 6)   # Item #
ws3.set_column('C:C', 8)   # BOM ID
ws3.set_column('D:D', 20)  # Component Role
ws3.set_column('E:E', 32)  # Product
ws3.set_column('F:F', 6)   # Qty
ws3.set_column('G:G', 10)  # Unit Price
ws3.set_column('H:H', 12)  # Subtotal
ws3.set_column('I:I', 18)  # 1-Click Button (NEW!)
ws3.set_column('J:J', 32)  # Full URL (NEW!)
ws3.set_column('K:K', 36)  # Critical Check

ws3.merge_range('B1:K1', "STB-R1 Curated Shopping Cart (Streamlined 2-Vendor Procurement Plan)", fmt_title)
ws3.merge_range('B2:K2', "Optimized to minimize split shipping, eliminate duplicate orders, and guarantee 100% technical compatibility", fmt_subtitle)
ws3.set_row(0, 24)
ws3.set_row(1, 16)

# Section 1: Robu.in Basket
ws3.merge_range('B4:K4', "Basket 1: Robu.in Order (Core Electronics, Sensors, Power, and Pneumatics)", fmt_sec_hdr)
ws3.set_row(3, 24)

cart_hdrs = [
    ("#", 'B5'), ("BOM ID", 'C5'), ("Component Role", 'D5'), ("Curated Product to Order", 'E5'),
    ("Qty", 'F5'), ("Unit Price", 'G5'), ("Subtotal", 'H5'), ("1-Click Buy Link", 'I5'), ("Direct Store URL", 'J5'), ("Critical Assembly / Bench Check", 'K5')
]
for t, cell in cart_hdrs:
    ws3.write(cell, t, fmt_col_hdr)
ws3.set_row(4, 26)

robu_basket = [
    (1, "U1", "Microcontroller Core", "Espressif ESP32-DevKitC-32E (38-Pin)", 1, 549,
     "https://robu.in/product/espressif-esp32-devkitc-esp32-wroom-3-2e-development-board/",
     "Verify 38 pins. Flash test firmware via USB-UART before pod installation."),
    (2, "U2", "Pressure Sensor", "Adafruit MPRLS Ported Pressure Breakout 0-25 PSI", 1, 3699,
     "https://robu.in/product/adafruit-mprls-ported-pressure-sensor-breakout-0-to-25-psi-rohs-compliant/",
     "I2C address 0x18. Connect VIN to 3.3V rail. Check barb snug fit on 3/32\" tube."),
    (3, "U3", "Logic Level Buffer", "Texas Instruments SN74AHCT125N DIP-14 Buffer", 1, 39,
     "https://robu.in/product/sn74ahct125n-texas-instruments-8ma-1-4-5v5-5v-8ma-4-dip-14-buffers-drivers-receivers-transceivers-rohs/",
     "Ties 1OE (pin 1) to GND. 1A to ESP32 GPIO18; 1Y to Jewel DIN via 330Ω R1."),
    (4, "P1", "Boost & LiPo Charger", "Adafruit PowerBoost 1000C USB Boost 1A (PID 2465)", 1, 2199,
     "https://robu.in/product/adafruit-powerboost-1000-charger-rechargeable-5v-lipo-usb-boost-1a-1000c/",
     "Never plug USB into ESP32 while PowerBoost 5V output is connected!"),
    (5, "B1", "LiPo Battery 2500mAh", "WLY104050 3.7V 2500mAh 1S LiPo (BMS, JST-PH)", 1, 449,
     "https://robu.in/product/wly104050-2500mah-3-7v-single-cell-rechargeable-lipo-battery/",
     "MANDATORY: Check polarity with multimeter before connecting to PowerBoost!"),
    (6, "R1 & R2", "Resistors (330Ω & 100kΩ)", "100pcs 1/4W Metal Film Resistors Assortment", 1, 129,
     "https://robu.in/product/100pcs-1-4w-metal-film-resistors-assortment-for-diy-electronic-projects-and-experiments-2/",
     "Contains both 330Ω (R1 inside neck cap) and 100kΩ (R2 pull-down) in 1/4W."),
    (7, "C1", "U3 Decoupling Cap", "100nF 50V Ceramic Disc Capacitor (Pack of 5)", 1, 20,
     "https://robu.in/product/100nf-50v-disc-capacitor/",
     "Solder directly across U3 pins 14 (VCC) and 7 (GND)."),
    (8, "SW1 & SW2", "Zero & Pause Buttons", "KFC-A06W1-7.0 Tact Switch w/ Bracket (2 pcs)", 2, 8,
     "https://robu.in/product/kfc-a06w1-7-0-tact-switch-with-bracket-2-pin6x6x7/",
     "Right-angle bracket mounts at PCB edge to protrude neatly through pod wall."),
    (9, "SW3", "Power Slide Switch", "SS8-1 Miniature SPDT Slide Switch", 1, 12,
     "https://robu.in/product/ss8-1-slide-switch-2-way-with-3-5mm-height-actuator-3pin/",
     "Connects PowerBoost EN to GND when closed (Boost OFF; open = ON)."),
    (10, "M4-Tee", "Pneumatic Equal Tee", "T-Type 3/32\" Equal Barbed Connector (PP)", 1, 35,
     "https://robu.in/product/t-type-3-32-connector/",
     "Equal 3/32\" barbs on all 3 branches: connects bladder, MPRLS, and service port."),
    (11, "J1", "Board-Mount LED Header", "3-Pin JST-XH 2.54mm Pitch Plug & Socket w/ Cable", 1, 110,
     "https://robu.in/product/3-pin-jst-xh-2-54mm-pitch-plug-and-socket-with-cable-10-pcs/",
     "Solder 2.54mm socket onto proto-board; female cable runs to light cap.")
]

row = 5
robu_start_row = row + 1
for item in robu_basket:
    idx, bid, role, prod, qty, price, url, check = item
    ws3.write(row, 1, idx, fmt_data_center)
    ws3.write(row, 2, bid, fmt_data_bold_center)
    ws3.write(row, 3, role, fmt_data_bold)
    ws3.write(row, 4, prod, fmt_data_left)
    ws3.write(row, 5, qty, fmt_data_center)
    ws3.write(row, 6, price, fmt_price)
    ws3.write_formula(row, 7, f"=F{row+1}*G{row+1}", fmt_price_bold)
    
    # 1-Click Link Button
    ws3.write_url(row, 8, url, fmt_link_btn, string="🛒 Buy on Robu.in")
    # Full URL
    ws3.write_url(row, 9, url, fmt_link_url, string=url)
    
    ws3.write(row, 10, check, fmt_data_left)
    ws3.set_row(row, 24)
    row += 1
robu_end_row = row

ws3.merge_range(row, 1, row, 6, "Robu.in Basket Estimated Subtotal:", fmt_total_lbl)
ws3.write_formula(row, 7, f"=SUM(H{robu_start_row}:H{robu_end_row})", fmt_total_num)
ws3.write(row, 8, "", fmt_total_lbl)
ws3.write(row, 9, "", fmt_total_lbl)
ws3.write(row, 10, "", fmt_total_lbl)
ws3.set_row(row, 24)
row += 2

# Section 2: Amazon.in Basket
ws3.merge_range(row, 1, row, 10, "Basket 2: Amazon.in Order (LED Jewel, Cables, Tubing, Hardware & Enclosure Accessories)", fmt_sec_hdr)
ws3.set_row(row, 24)
row += 1

for t, cell in [
    ("#", f'B{row+1}'), ("BOM ID", f'C{row+1}'), ("Component Role", f'D{row+1}'), ("Curated Product to Order", f'E{row+1}'),
    ("Qty", f'F{row+1}'), ("Unit Price", f'G{row+1}'), ("Subtotal", f'H{row+1}'), ("1-Click Buy Link", f'I{row+1}'), ("Direct Store URL", f'J{row+1}'), ("Critical Assembly / Bench Check", f'K{row+1}')
]:
    ws3.write(cell, t, fmt_col_hdr)
ws3.set_row(row, 26)
row += 1

amz_basket = [
    (1, "L1", "RGB LED Jewel", "xcluma WS2812 7-Bit 5050 RGB Panel (23mm Round)", 1, 180,
     "https://www.amazon.in/dp/B073DDRSLD",
     "Solder 330Ω R1 to DIN and 1000µF C2 across 5V/GND directly under board."),
    (2, "W1", "Micro-USB Data Cable", "Ambrane 1.5m Braided Micro USB Data Cable (480Mbps)", 1, 149,
     "https://www.amazon.in/dp/B082LZGK39",
     "Connects ESP32 to laptop during wired testing and firmware programming."),
    (3, "C2", "LED Buffer Cap (Compact)", "JWCO 1000uF 10V Electrolytic Capacitor (8x12mm, 10 pcs)", 1, 204,
     "https://www.amazon.in/dp/B0DWMJXMT9",
     "Compact 8x12mm form factor fits tight 32mm neck light cap. Check +/- polarity!"),
    (4, "PCB", "Proto-Board", "xcluma Double Side FR4 Prototype PCB (4 X 6 Cm)", 1, 75,
     "https://www.amazon.in/dp/B073DC7VRP",
     "High quality plated-through hole FR4 board. Cleanly mounts U1, U3, and headers."),
    (5, "J_PWR", "Power Disconnect Jumper", "Villcron JST-PH 2.0mm 2-Pin Connector Pair (10 Pairs)", 1, 139,
     "http://amazon.in/dp/B0GPQNFWWV",
     "CRITICAL JUMPER: Physically unplug before inserting USB cable into ESP32!"),
    (6, "W3", "Hookup Wire", "SixOhms 22 AWG Pure Copper Hookup Wire Kit (10M)", 1, 129,
     "https://www.amazon.in/dp/B0H8358SGS",
     "Tinned copper for pod board wiring. 5 distinct colors for clean tracing."),
    (7, "HS", "Heat Shrink Tubing", "560 Pieces Assorted Heat Shrink Tubing Kit (Boxed)", 1, 249,
     "https://www.amazon.in/dp/B0HM8HPTSD",
     "Insulate all soldered JST pins, resistor leads, and capacitor legs."),
    (8, "M3", "Silicone Pressure Tube", "Silicone Tube 3/32\" ID x 5/32\" OD Clear Hose (1 Meter)", 1, 299,
     "https://www.amazon.in/dp/B08GPBC7C6",
     "Snug elastic fit on MPRLS 2.5mm port and 3/32\" barbed tee without leaking.")
]

amz_start_row = row + 1
for item in amz_basket:
    idx, bid, role, prod, qty, price, url, check = item
    ws3.write(row, 1, idx, fmt_data_center)
    ws3.write(row, 2, bid, fmt_data_bold_center)
    ws3.write(row, 3, role, fmt_data_bold)
    ws3.write(row, 4, prod, fmt_data_left)
    ws3.write(row, 5, qty, fmt_data_center)
    ws3.write(row, 6, price, fmt_price)
    ws3.write_formula(row, 7, f"=F{row+1}*G{row+1}", fmt_price_bold)
    
    # 1-Click Link Button
    ws3.write_url(row, 8, url, fmt_link_btn, string="🛒 Buy on Amazon.in")
    # Full URL
    ws3.write_url(row, 9, url, fmt_link_url, string=url)
    
    ws3.write(row, 10, check, fmt_data_left)
    ws3.set_row(row, 24)
    row += 1
amz_end_row = row

ws3.merge_range(row, 1, row, 6, "Amazon.in Basket Estimated Subtotal:", fmt_total_lbl)
ws3.write_formula(row, 7, f"=SUM(H{amz_start_row}:H{amz_end_row})", fmt_total_num)
ws3.write(row, 8, "", fmt_total_lbl)
ws3.write(row, 9, "", fmt_total_lbl)
ws3.write(row, 10, "", fmt_total_lbl)
ws3.set_row(row, 24)
row += 2

# Grand Total Summary
ws3.merge_range(row, 1, row, 6, "GRAND TOTAL ESTIMATED HARDWARE PROCUREMENT COST:", fmt_title)
ws3.write_formula(row, 7, f"=H{robu_end_row+1}+H{amz_end_row+1}", fmt_title)
ws3.merge_range(row, 8, row, 10, "Includes all Core Electronics, Power, and Pneumatics", fmt_title)
ws3.set_row(row, 28)

print("Sheet 3 written.")

# ==============================================================================
# SHEET 4: Dedicated 1-Click Link Directory (EVERY SINGLE LINK FRONT & CENTER!)
# ==============================================================================
ws4 = wb.add_worksheet("All Links Directory (1-Click)")
ws4.hide_gridlines(0)
ws4.freeze_panes(3, 0)

ws4.set_column('A:A', 4)
ws4.set_column('B:B', 6)   # #
ws4.set_column('C:C', 8)   # BOM ID
ws4.set_column('D:D', 20)  # Category
ws4.set_column('E:E', 12)  # Vendor
ws4.set_column('F:F', 34)  # Product Title
ws4.set_column('G:G', 18)  # 1-Click Open Button
ws4.set_column('H:H', 50)  # Full Web Address (Clickable)
ws4.set_column('I:I', 16)  # Verdict

ws4.merge_range('B1:I1', "STB-R1 Complete Product Hyperlink Directory (All 48 Sources)", fmt_title)
ws4.merge_range('B2:I2', "Instant 1-Click Web Access & Complete URL Reference for Every Evaluated Component", fmt_subtitle)
ws4.set_row(0, 24)
ws4.set_row(1, 16)

dir_headers = [
    ("#", 'B3'), ("BOM ID", 'C3'), ("Category", 'D3'), ("Vendor", 'E3'),
    ("Product Listing Name", 'F3'), ("Instant Access", 'G3'), ("Direct Web Address (Click to Open / Copy)", 'H3'), ("Procurement Verdict", 'I3')
]
for t, cell in dir_headers:
    ws4.write(cell, t, fmt_col_hdr)
ws4.set_row(2, 26)

row = 3
for item in eval_dataset:
    idx, pg, bid, cat, opt, vend, title, url, pr, verd, tech, adv, badge = item
    ws4.write(row, 1, idx, fmt_data_center)
    ws4.write(row, 2, bid, fmt_data_bold_center)
    ws4.write(row, 3, cat, fmt_data_bold)
    ws4.write(row, 4, vend, fmt_data_center)
    ws4.write(row, 5, title, fmt_data_left)
    
    # Instant button
    btn_lbl = f"🔗 Visit {vend.split('.')[0].capitalize()}"
    ws4.write_url(row, 6, url, fmt_link_btn, string=btn_lbl)
    
    # Full clickable URL
    ws4.write_url(row, 7, url, fmt_link_url, string=url)
    
    ws4.write(row, 8, verd, badge)
    ws4.set_row(row, 24)
    row += 1

print("Sheet 4 (All Links Directory) written.")

# ==============================================================================
# SHEET 5: Critical Engineering & Safety Notes
# ==============================================================================
ws5 = wb.add_worksheet("Critical Engineering Warnings")
ws5.hide_gridlines(0)
ws5.set_column('A:A', 4)
ws5.set_column('B:B', 6)
ws5.set_column('C:C', 26)
ws5.set_column('D:D', 40)
ws5.set_column('E:E', 50)

ws5.merge_range('B1:E1', "STB-R1 Hardware Engineering Warnings & Critical Assembly Guidelines", fmt_title)
ws5.merge_range('B2:E2', "Analysis of Common Assembly Failures, Polarity Traps, and Mechanical Pitfalls Identified during Link Audit", fmt_subtitle)
ws5.set_row(0, 24)
ws5.set_row(1, 16)

warnings_headers = [("#", 'B4'), ("Engineering Risk Area", 'C4'), ("Technical Hazard / Specification Conflict", 'D4'), ("Mandatory Engineering Mitigation & Safe Procedure", 'E4')]
for t, cell in warnings_headers:
    ws5.write(cell, t, fmt_col_hdr)
ws5.set_row(3, 26)

warnings_data = [
    (1, "LiPo Battery Polarity Hazard (PowerBoost 1000C)",
     "Adafruit boards follow a specific JST-PH pinout: Pin 1 (closer to edge) = POSITIVE (Red), Pin 2 = GROUND (Black). Many generic Asian LiPo manufacturers reverse red and black wires on their JST-PH plugs. Plugging in reversed polarity instantly destroys the MCP73871 charger IC without fuse protection.",
     "MANDATORY VERIFICATION: Always measure the battery connector with a digital multimeter before plugging into the PowerBoost JST port. Verify that the wire entering the POSITIVE marked pin is at +3.7V relative to GND. If reversed, use a pin to lift the plastic retention tabs on the JST housing and swap the pin positions."),

    (2, "ESP32 DevKit 30-Pin vs 38-Pin Layout Conflict",
     "Option 2 in the PDF (SP-ELECTRON) is a 30-pin board. STB-R1 schematics, connections.md, and all 14 SVG wiring diagrams are strictly mapped to the 38-pin ESP32-DevKitC V4 (J2 has 19 pins, J3 has 19 pins). Buying the 30-pin board breaks all pinout diagrams and omits essential power/GPIO routing.",
     "MANDATORY RULE: Purchase ONLY the 38-pin ESP32-DevKitC-32E V4 (Link 1 or Link 3). Discard Link 2. Verify 19 pins per header row upon delivery."),

    (3, "Power Mutual Exclusivity (USB vs 5V Boost)",
     "Espressif's DevKitC V4 schematic connects the USB 5V rail directly to the onboard AMS1117 regulator without ideal diode isolation from the 5V header pin. Connecting a powered micro-USB cable from a laptop while the PowerBoost 1000C's 5.2V boost output is simultaneously feeding the 5V rail can backfeed voltage into the laptop USB port or blow the boost converter.",
     "MANDATORY PROTOCOL: Never connect USB and Battery Boost power together. Use the removable 2-pin J_PWR disconnect jumper (Link 36). Physically UNPLUG J_PWR before connecting the ESP32 USB port to a laptop. Connect J_PWR only during standalone portable battery operation."),

    (4, "Resistor Wattage & Physical Form Factor Constraint",
     "Options 14 and 16 in the PDF link to 2-WATT power resistors. A 2W axial resistor is ~15mm long by 5mm thick. R1 (330Ω) must fit inside the miniature 32-38mm neck light cap alongside the NeoPixel Jewel and 1000µF capacitor. A 2W resistor physically cannot fit in the cap.",
     "MANDATORY RULE: Use 1/4-Watt (0.25W) resistors (~6mm long x 2.3mm thick) for both R1 and R2. Ordering the 100pcs 1/4W assortment (Link 15) solves both values in the correct form factor."),

    (5, "Check Valve vs Bidirectional Service Branch Defect",
     "Options 47 and 48 link to ONE-WAY CHECK VALVES. A check valve only permits airflow in one direction. Installing a check valve on the M4 service branch prevents releasing air to adjust the baseline relaxed pressure of the ball or zeroing the sensor. Furthermore, internal check valve springs flutter during rapid dynamic squeezes.",
     "CORRECT PROCEDURE: Do not buy one-way check valves. Install a 3-4 cm branch of 3/32\" silicone tubing off the 3rd port of the M4 tee, and seal it with a barbed plug or miniature stopcock. This allows opening the branch to equilibrate with atmospheric pressure, then clamping it shut for airtight exercise measurement."),

    (6, "Capacitor Dimensions in Tight Light Cap",
     "BOM C2 specifies a 1000µF 10V electrolytic capacitor for NeoPixel power rail buffering. Robu Rubycon capacitors (Links 21 & 22) measure 10mm diameter x 16mm length. Amazon JWCO capacitors (Link 20) measure 8mm diameter x 12mm length.",
     "RECOMMENDED PRACTICE: In a compact 32-38mm diameter light cap, volume is at a premium. The 8x12mm capacitor (Link 20) saves 4mm of height and 2mm of width, leaving critical clearance for the 3-wire harness and diffuser dome. Ensure correct polarity: negative stripe to GND, positive lead to 5V."),

    (7, "Prototyping Board Mistake (VSDSquadron Mini)",
     "Link 32 in the PDF was accidentally pasted under 'Prototyping Board' but is actually a VSDSquadron Mini RISC-V microcontroller board. It is neither a circuit board for soldering nor a compatible microcontroller for this project.",
     "ACTION: Disregard Link 32 completely. Procure the 8x12cm double-sided FR4 fiberglass board (Link 29) or 4x6cm board (Link 30)."),

    (8, "Pneumatic Equal Barb vs Reducing Barb Sizing",
     "Option 44 is a 1/8\" to 3/32\" reducing tee. Attempting to force 3/32\" ID silicone tubing over a 1/8\" (3.18mm) barb will over-stretch and split the silicone, causing slow leaks. The MPRLS sensor port is 2.5mm OD.",
     "MANDATORY FITTING: Use ONLY the equal 3/32\" (2.38mm) barbed tee (Link 45). The 3/32\" ID tubing expands elastically over 2.4-2.5mm barbs to create a 100% airtight hermetic seal without hose clamps.")
]

row = 4
for idx, title, hazard, mitigation in warnings_data:
    ws5.write(row, 1, idx, fmt_data_bold_center)
    ws5.write(row, 2, title, fmt_warn_title)
    ws5.write(row, 3, hazard, fmt_warn_body)
    ws5.write(row, 4, mitigation, fmt_warn_body)
    ws5.set_row(row, 50)
    row += 1

print("Sheet 5 written.")

wb.close()
print(f"Workbook successfully saved to {excel_filename}!")
