"""Design data for the BLDC Driver Board KiCad project.

The parts list, pin map and net map here are the single source for the
schematic and PCB generator scripts. Every net name is also used on the PCB.
"""

PROJECT = "bldc-driver-board"

# ---------------------------------------------------------------- symbols

def box_symbol(left, right, width, extra_bottom=()):
    rows = max(len(left), len(right))
    top = ((rows - 1) * 2.54) / 2.0
    h = (rows + 1) * 2.54
    pins = []
    for i, (num, name) in enumerate(left):
        pins.append((str(num), name, -width / 2.0 - 2.54, top - i * 2.54, "L"))
    for i, (num, name) in enumerate(right):
        pins.append((str(num), name, width / 2.0 + 2.54, top - i * 2.54, "R"))
    for num, name, xoff in extra_bottom:
        pins.append((str(num), name, xoff, -h / 2.0 - 2.54, "B"))
    return {"w": width, "h": h, "pins": pins, "show_names": True, "show_numbers": True}


def passive2(w=5.08, h=2.54):
    return {
        "w": w, "h": h, "show_names": False, "show_numbers": False,
        "pins": [
            ("1", "", -w / 2.0 - 1.27, 0.0, "L"),
            ("2", "", w / 2.0 + 1.27, 0.0, "R"),
        ],
    }


def conn1(names, width=7.62):
    n = len(names)
    top = ((n - 1) * 2.54) / 2.0
    pins = [(str(i + 1), names[i], -width / 2.0 - 2.54, top - i * 2.54, "L") for i in range(n)]
    return {"w": width, "h": (n + 1) * 2.54, "pins": pins, "show_names": True, "show_numbers": True}


def conn2(names_odd, names_even, width=15.24):
    rows = max(len(names_odd), len(names_even))
    top = ((rows - 1) * 2.54) / 2.0
    pins = []
    for i, (num, name) in enumerate(names_odd):
        pins.append((str(num), name, -width / 2.0 - 2.54, top - i * 2.54, "L"))
    for i, (num, name) in enumerate(names_even):
        pins.append((str(num), name, width / 2.0 + 2.54, top - i * 2.54, "R"))
    return {"w": width, "h": (rows + 1) * 2.54, "pins": pins, "show_names": True, "show_numbers": True}


STM32_LEFT = [
    (1, "VBAT"), (2, "PC13"), (3, "PC14"), (4, "PC15"), (5, "OSC_IN"), (6, "OSC_OUT"),
    (7, "NRST"), (8, "VSSA"), (9, "VDDA"), (10, "PA0"), (11, "PA1"), (12, "PA2"),
    (13, "PA3"), (14, "PA4"), (15, "PA5"), (16, "PA6"), (17, "PA7"), (18, "PB0"),
    (19, "PB1"), (20, "PB2"), (21, "PB10"), (22, "PB11"), (23, "VSS"), (24, "VDD"),
]
STM32_RIGHT = [
    (25, "PB12"), (26, "PB13"), (27, "PB14"), (28, "PB15"), (29, "PA8"), (30, "PA9"),
    (31, "PA10"), (32, "PA11"), (33, "PA12"), (34, "PA13"), (35, "VSS"), (36, "VDD"),
    (37, "PA14"), (38, "PA15"), (39, "PB3"), (40, "PB4"), (41, "PB5"), (42, "PB6"),
    (43, "PB7"), (44, "BOOT0"), (45, "PB8"), (46, "PB9"), (47, "VSS"), (48, "VDD"),
]

DRV_LEFT = [
    (1, "RT_CLK"), (2, "COMP"), (3, "VSENSE"), (4, "PWRGD"), (5, "nOCTW"), (6, "nFAULT"),
    (7, "DTC"), (8, "nSCS"), (9, "SDI"), (10, "SDO"), (11, "SCLK"), (12, "DC_CAL"),
    (13, "GVDD"), (14, "CP1"), (15, "CP2"), (16, "EN_GATE"), (17, "INH_A"), (18, "INL_A"),
    (19, "INH_B"), (20, "INL_B"), (21, "INH_C"), (22, "INL_C"), (23, "DVDD"), (24, "REF"),
    (25, "SO1"), (26, "SO2"), (27, "AVDD"), (28, "AGND"),
]
DRV_RIGHT = [
    (29, "PVDD1"), (30, "SP2"), (31, "SN2"), (32, "SP1"), (33, "SN1"), (34, "SL_C"),
    (35, "GL_C"), (36, "SH_C"), (37, "GH_C"), (38, "BST_C"), (39, "SL_B"), (40, "GL_B"),
    (41, "SH_B"), (42, "GH_B"), (43, "BST_B"), (44, "SL_A"), (45, "GL_A"), (46, "SH_A"),
    (47, "GH_A"), (48, "BST_A"), (49, "VDD_SPI"), (50, "PH"), (51, "PH"), (52, "BST_BK"),
    (53, "PVDD2"), (54, "PVDD2"), (55, "EN_BUCK"), (56, "SS_TR"),
]

SYMBOLS = {
    "R": passive2(),
    "C": passive2(),
    "CP": passive2(w=7.62, h=3.81),
    "L": passive2(w=7.62, h=3.81),
    "D_ZENER": passive2(w=7.62, h=3.81),
    "D_SCHOTTKY": passive2(w=7.62, h=3.81),
    "LED": passive2(w=7.62, h=3.81),
    "Q_NMOS": {
        "w": 5.08, "h": 5.08, "show_names": True, "show_numbers": True,
        "pins": [("1", "G", -5.08, 0.0, "L"), ("2", "D", 0.0, 5.08, "T"), ("3", "S", 0.0, -5.08, "B")],
    },
    "Q_PMOS": {
        "w": 5.08, "h": 5.08, "show_names": True, "show_numbers": True,
        "pins": [("1", "G", -5.08, 0.0, "L"), ("2", "D", 0.0, 5.08, "T"), ("3", "S", 0.0, -5.08, "B")],
    },
    "CRYSTAL4": {
        "w": 5.08, "h": 5.08, "show_names": True, "show_numbers": True,
        "pins": [("1", "XIN", -5.08, 0.0, "L"), ("3", "XOUT", 5.08, 0.0, "R"),
                 ("2", "GND", 0.0, -5.08, "B"), ("4", "GND", 0.0, 5.08, "T")],
    },
    "SW": passive2(w=5.08, h=2.54),
    "TP": {
        "w": 2.54, "h": 2.54, "show_names": False, "show_numbers": False,
        "pins": [("1", "", -2.54, 0.0, "L")],
    },
    "XT60": conn1(["+24V_IN", "GND"], width=10.16),
    "SWD_10": conn2(
        [(1, "VTref"), (3, "GND"), (5, "GND"), (7, "KEY"), (9, "GND")],
        [(2, "SWDIO"), (4, "SWCLK"), (6, "SWO"), (8, "NC"), (10, "NRST")], width=17.78),
    "HDR_06": conn1(["+5V", "GND", "HALL_A", "HALL_B", "HALL_C", "INDEX"], width=15.24),
    "HDR_04": conn1(["+5V", "UART_TX", "UART_RX", "GND"], width=15.24),
    "HDR_03": conn1(["PHASE_A", "PHASE_B", "PHASE_C"], width=15.24),
    "LM2596": box_symbol(
        [(1, "VIN"), (2, "OUT"), (3, "GND"), (4, "FB"), (5, "ON/OFF")], [], width=27.94),
    "AMS1117": box_symbol([(1, "GND"), (2, "VOUT"), (3, "VIN")], [], width=25.4),
    "STM32": box_symbol(STM32_LEFT, STM32_RIGHT, width=48.26),
    "DRV8301": box_symbol(DRV_LEFT, DRV_RIGHT, width=58.42, extra_bottom=[(57, "PPAD", 0.0)]),
    "MOUNT": {"w": 5.08, "h": 5.08, "show_names": False, "show_numbers": False, "pins": []},
}

# ---------------------------------------------------------------- parts

PARTS = []

def add(ref, value, sym, fp, mpn, mfr, desc, pins):
    PARTS.append({
        "ref": ref, "value": value, "sym": sym, "fp": fp, "mpn": mpn,
        "mfr": mfr, "desc": desc, "pins": pins,
    })

# Power input, reverse protection and bulk capacitors
add("J1", "XT60PW-M", "XT60", "AMASS_XT60PW-M_1x02_P7.20mm_Horizontal", "XT60PW-M", "Amass",
    "XT60 PCB mount male power connector, 2 pin", {"1": "+24V_IN", "2": "GND"})
add("Q7", "IPD90P04P4-05", "Q_PMOS", "TO-252-3_TabPin2", "IPD90P04P4-05", "Infineon",
    "P-channel MOSFET, -40 V, DPAK, reverse input protection", {"1": "GATE_P", "2": "+24V_IN", "3": "+24V"})
add("D1", "BZT52C15-7-F", "D_ZENER", "D_SOD-123", "BZT52C15-7-F", "Diodes Inc",
    "15 V zener, 500 mW, SOD-123, gate-source clamp", {"1": "+24V", "2": "GATE_P"})
add("R1", "10k", "R", "R_0603_1608Metric", "RC0603FR-0710KL", "Yageo",
    "10 kohm 1% 0603 resistor, reverse protection gate pull down", {"1": "GATE_P", "2": "GND"})
for ref in ("C1", "C2"):
    add(ref, "470uF 35V", "CP", "CP_Radial_D10.0mm_P5.00mm", "EEU-FM1V471", "Panasonic",
        "470 uF 35 V radial electrolytic capacitor, 10 mm", {"1": "+24V", "2": "GND"})
for ref in ("C3", "C4"):
    add(ref, "10uF 50V", "C", "C_1206_3216Metric", "GRM31CR61H106KA12L", "Murata",
        "10 uF 50 V X5R 1206 ceramic capacitor", {"1": "+24V", "2": "GND"})
add("C5", "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
    "100 nF 50 V X7R 0603 ceramic capacitor", {"1": "+24V", "2": "GND"})

# 5 V buck regulator (LM2596S-5.0)
add("U2", "LM2596S-5.0", "LM2596", "TO-263-5_TabPin3", "LM2596S-5.0/NOPB", "Texas Instruments",
    "5 V fixed 3 A step down switching regulator, TO-263-5", {"1": "+24V", "2": "SW_BUCK", "3": "GND", "4": "+5V", "5": "GND"})
add("C6", "10uF 50V", "C", "C_1206_3216Metric", "GRM31CR61H106KA12L", "Murata",
    "10 uF 50 V X5R 1206 ceramic capacitor, buck input", {"1": "+24V", "2": "GND"})
add("D2", "SS54", "D_SCHOTTKY", "D_SMA", "SS54-E3/57T", "Vishay",
    "5 A 40 V Schottky rectifier, SMA, buck catch diode", {"1": "SW_BUCK", "2": "GND"})
add("L1", "33uH", "L", "L_Bourns_SRP7028A_7.3x6.6mm", "SRP7028A-330M", "Bourns",
    "33 uH 3.0 A shielded power inductor, 7.3 x 6.6 mm", {"1": "SW_BUCK", "2": "+5V"})
add("C7", "220uF 16V", "CP", "CP_Radial_D10.0mm_P5.00mm", "EEU-FR1C221", "Panasonic",
    "220 uF 16 V radial electrolytic capacitor, 5 V output", {"1": "+5V", "2": "GND"})
add("C8", "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
    "100 nF 50 V X7R 0603 ceramic capacitor, 5 V decoupling", {"1": "+5V", "2": "GND"})
add("R2", "1k", "R", "R_0603_1608Metric", "RC0603FR-071KL", "Yageo",
    "1 kohm 1% 0603 resistor, 3.3 V power LED", {"1": "+3V3", "2": "LED_A"})
add("D3", "Green LED", "LED", "LED_0603_1608Metric", "LTST-C191KGKT", "Lite-On",
    "Green LED, 0603, 3.3 V rail indicator", {"1": "GND", "2": "LED_A"})

# 3.3 V regulator
add("U3", "AMS1117-3.3", "AMS1117", "SOT-223-3_TabPin2", "AMS1117-3.3", "Advanced Monolithic Systems",
    "3.3 V 1 A low dropout linear regulator, SOT-223", {"1": "GND", "2": "+3V3", "3": "+5V"})
add("C9", "10uF 25V", "C", "C_1206_3216Metric", "GRM31CR61E106KA12L", "Murata",
    "10 uF 25 V X5R 1206 ceramic capacitor, 3.3 V LDO input", {"1": "+5V", "2": "GND"})
add("C10", "22uF 16V", "C", "C_1206_3216Metric", "GRM31CR61C226ME15L", "Murata",
    "22 uF 16 V X5R 1206 ceramic capacitor, 3.3 V LDO output", {"1": "+3V3", "2": "GND"})
add("C39", "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
    "100 nF 50 V X7R 0603 ceramic capacitor, 3.3 V decoupling", {"1": "+3V3", "2": "GND"})

# Gate driver
add("U4", "DRV8301DCAR", "DRV8301", "HTSSOP-56-1EP_6.1x14mm_P0.5mm_EP3.61x6.35mm", "DRV8301DCAR", "Texas Instruments",
    "Three phase gate driver with dual current shunt amplifiers, HTSSOP-56",
    {
        "1": None, "2": None, "3": None, "4": None, "5": "DRV_OCTW", "6": "DRV_FAULT", "7": "DTC",
        "8": "DRV_SCS", "9": "DRV_SDI", "10": "DRV_SDO", "11": "DRV_SCLK", "12": "GND",
        "13": "GVDD", "14": "CP1", "15": "CP2", "16": "EN_GATE", "17": "PWM_AH", "18": "PWM_AL",
        "19": "PWM_BH", "20": "PWM_BL", "21": "PWM_CH", "22": "PWM_CL", "23": "DVDD", "24": "+3V3",
        "25": "ISENSE_A_RAW", "26": "ISENSE_B_RAW", "27": "AVDD", "28": "GND", "29": "+24V",
        "30": "GND", "31": "SENSE_B_L", "32": "GND", "33": "SENSE_A_L", "34": "GND",
        "35": "DRV_GLC", "36": "PHASE_C", "37": "DRV_GHC", "38": "BST_C", "39": "SENSE_B_L",
        "40": "DRV_GLB", "41": "PHASE_B", "42": "DRV_GHB", "43": "BST_B", "44": "SENSE_A_L",
        "45": "DRV_GLA", "46": "PHASE_A", "47": "DRV_GHA", "48": "BST_A", "49": "+3V3",
        "50": None, "51": None, "52": None, "53": "+24V", "54": "+24V", "55": "GND", "56": None, "57": "GND",
    })
add("R3", "100k", "R", "R_0603_1608Metric", "RC0603FR-07100KL", "Yageo",
    "100 kohm 1% 0603 resistor, dead time setting, about 350 ns", {"1": "DTC", "2": "GND"})
for ref, n1 in (("R4", "DRV_FAULT"), ("R5", "DRV_OCTW")):
    add(ref, "10k", "R", "R_0603_1608Metric", "RC0603FR-0710KL", "Yageo",
        "10 kohm 1% 0603 resistor, fault pull up to 3.3 V", {"1": n1, "2": "+3V3"})
add("R6", "10k", "R", "R_0603_1608Metric", "RC0603FR-0710KL", "Yageo",
    "10 kohm 1% 0603 resistor, gate driver enable pull down", {"1": "EN_GATE", "2": "GND"})
add("C11", "2.2uF 25V", "C", "C_1206_3216Metric", "GRM31CR71E225KA12L", "Murata",
    "2.2 uF 25 V X7R 1206 ceramic capacitor, GVDD", {"1": "GVDD", "2": "GND"})
add("C12", "22nF 50V", "C", "C_0603_1608Metric", "GRM188R71H223KA01D", "Murata",
    "22 nF 50 V X7R 0603 ceramic capacitor, charge pump CP1 to CP2", {"1": "CP1", "2": "CP2"})
add("C13", "1uF 16V", "C", "C_0603_1608Metric", "GRM188R61C105KA93D", "Murata",
    "1 uF 16 V X7R 0603 ceramic capacitor, DVDD", {"1": "DVDD", "2": "GND"})
add("C14", "1uF 16V", "C", "C_0603_1608Metric", "GRM188R61C105KA93D", "Murata",
    "1 uF 16 V X7R 0603 ceramic capacitor, AVDD", {"1": "AVDD", "2": "GND"})
for ref in ("C15", "C17"):
    add(ref, "4.7uF 50V", "C", "C_1210_3225Metric", "GRM32ER71H475KA88L", "Murata",
        "4.7 uF 50 V X7R 1210 ceramic capacitor, PVDD decoupling", {"1": "+24V", "2": "GND"})
for ref in ("C16", "C18", "C22", "C23"):
    add(ref, "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
        "100 nF 50 V X7R 0603 ceramic capacitor, driver decoupling", {"1": "+3V3" if ref in ("C22", "C23") else "+24V", "2": "GND"})
for ref, ph in (("C19", "PHASE_A"), ("C20", "PHASE_B"), ("C21", "PHASE_C")):
    add(ref, "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
        "100 nF 50 V X7R 0603 ceramic bootstrap capacitor", {"1": "BST_" + ph[-1], "2": ph})

# Three half bridges
for i, ph in enumerate(("A", "B", "C")):
    qh, ql = f"Q{2*i+1}", f"Q{2*i+2}"
    gh, gl = "DRV_GH" + ph, "DRV_GL" + ph
    gqh, gql = f"G_{qh}", f"G_{ql}"
    sl = "GND" if ph == "C" else f"SENSE_{ph}_L"
    add(qh, "IPD90N04S4-04", "Q_NMOS", "TO-252-3_TabPin2", "IPD90N04S404ATMA1", "Infineon",
        "N-channel MOSFET, 40 V, 4.1 mOhm, DPAK, high side", {"1": gqh, "2": "+24V", "3": f"PHASE_{ph}"})
    add(ql, "IPD90N04S4-04", "Q_NMOS", "TO-252-3_TabPin2", "IPD90N04S404ATMA1", "Infineon",
        "N-channel MOSFET, 40 V, 4.1 mOhm, DPAK, low side", {"1": gql, "2": f"PHASE_{ph}", "3": sl})

for ref, n1, n2 in (
    ("R7", "DRV_GHA", "G_Q1"), ("R8", "DRV_GLA", "G_Q2"), ("R9", "DRV_GHB", "G_Q3"),
    ("R10", "DRV_GLB", "G_Q4"), ("R11", "DRV_GHC", "G_Q5"), ("R12", "DRV_GLC", "G_Q6"),
):
    add(ref, "10R", "R", "R_0603_1608Metric", "RC0603FR-0710RL", "Yageo",
        "10 ohm 1% 0603 resistor, MOSFET gate", {"1": n1, "2": n2})

for ref, n1, n2 in (
    ("R13", "G_Q1", "PHASE_A"), ("R14", "G_Q2", "SENSE_A_L"), ("R15", "G_Q3", "PHASE_B"),
    ("R16", "G_Q4", "SENSE_B_L"), ("R17", "G_Q5", "PHASE_C"), ("R18", "G_Q6", "GND"),
):
    add(ref, "100k", "R", "R_0603_1608Metric", "RC0603FR-07100KL", "Yageo",
        "100 kohm 1% 0603 resistor, MOSFET gate pull down", {"1": n1, "2": n2})

# Current shunts and filters
for ref, top in (("R19", "SENSE_A_L"), ("R20", "SENSE_B_L")):
    add(ref, "2m", "R", "R_2512_6332Metric", "KRL3216T4-M-R002-F-T1", "Susumu",
        "2 milliohm 1% 3 W 2512 current shunt", {"1": top, "2": "GND"})
for ref, raw, filt in (("R21", "ISENSE_A_RAW", "ISENSE_A"), ("R22", "ISENSE_B_RAW", "ISENSE_B")):
    add(ref, "100R", "R", "R_0603_1608Metric", "RC0603FR-07100RL", "Yageo",
        "100 ohm 1% 0603 resistor, shunt amplifier filter", {"1": raw, "2": filt})
for ref, filt in (("C24", "ISENSE_A"), ("C25", "ISENSE_B")):
    add(ref, "1nF 50V", "C", "C_0603_1608Metric", "GRM1885C1H102JA01D", "Murata",
        "1 nF 50 V C0G 0603 capacitor, shunt amplifier filter", {"1": filt, "2": "GND"})
for ref in ("C26", "C27", "C28"):
    add(ref, "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
        "100 nF 50 V X7R 0603 ceramic capacitor, half bridge decoupling", {"1": "+24V", "2": "GND"})

# Microcontroller
add("U1", "STM32F103C8T6", "STM32", "LQFP-48_7x7mm_P0.5mm", "STM32F103C8T6", "STMicroelectronics",
    "Arm Cortex-M3 MCU, 72 MHz, 64 KB flash, LQFP-48",
    {
        "1": "+3V3", "2": None, "3": None, "4": None, "5": "XTAL_IN", "6": "XTAL_OUT", "7": "NRST",
        "8": "GND", "9": "+3V3", "10": "ISENSE_A", "11": "ISENSE_B", "12": "UART_TX",
        "13": "UART_RX", "14": "DRV_SCS", "15": "DRV_SCLK", "16": "DRV_SDO", "17": "DRV_SDI",
        "18": "DRV_FAULT", "19": "DRV_OCTW", "20": "BOOT1", "21": None, "22": None, "23": "GND",
        "24": "+3V3", "25": "EN_GATE", "26": "PWM_AL", "27": "PWM_BL", "28": "PWM_CL",
        "29": "PWM_AH", "30": "PWM_BH", "31": "PWM_CH", "32": None, "33": None, "34": "SWDIO",
        "35": "GND", "36": "+3V3", "37": "SWCLK", "38": None, "39": "SWO", "40": None, "41": None,
        "42": "HALL_A", "43": "HALL_B", "44": "BOOT0", "45": "HALL_C", "46": "INDEX",
        "47": "GND", "48": "+3V3",
    })
add("Y1", "8MHz", "CRYSTAL4", "Crystal_SMD_3225-4Pin_3.2x2.5mm", "ABM8G-8.000MHZ-18-D2Y-T", "Abracon",
    "8 MHz 18 pF crystal, 3.2 x 2.5 mm 4 pad", {"1": "XTAL_IN", "2": "GND", "3": "XTAL_OUT", "4": "GND"})
for ref, net in (("C29", "XTAL_IN"), ("C30", "XTAL_OUT")):
    add(ref, "18pF 50V", "C", "C_0603_1608Metric", "GRM1885C1H180JA01D", "Murata",
        "18 pF 50 V C0G 0603 crystal load capacitor", {"1": net, "2": "GND"})
add("R23", "10k", "R", "R_0603_1608Metric", "RC0603FR-0710KL", "Yageo",
    "10 kohm 1% 0603 resistor, reset pull up", {"1": "NRST", "2": "+3V3"})
add("C31", "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
    "100 nF 50 V X7R 0603 capacitor, reset filter", {"1": "NRST", "2": "GND"})
add("SW1", "RESET", "SW", "SW_SPST_TL3342", "TL3342AF160QG", "E-Switch",
    "Tactile reset switch, SMD, 2 terminal", {"1": "NRST", "2": "GND"})
add("R24", "10k", "R", "R_0603_1608Metric", "RC0603FR-0710KL", "Yageo",
    "10 kohm 1% 0603 resistor, BOOT0 pull down", {"1": "BOOT0", "2": "GND"})
add("R25", "10k", "R", "R_0603_1608Metric", "RC0603FR-0710KL", "Yageo",
    "10 kohm 1% 0603 resistor, BOOT1 pull down", {"1": "BOOT1", "2": "GND"})
for ref in ("C32", "C33", "C34", "C35", "C36"):
    add(ref, "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
        "100 nF 50 V X7R 0603 ceramic capacitor, MCU supply decoupling", {"1": "+3V3", "2": "GND"})
add("C37", "4.7uF 10V", "C", "C_1206_3216Metric", "GRM31CR61A475KA88L", "Murata",
    "4.7 uF 10 V X5R 1206 ceramic capacitor, MCU bulk decoupling", {"1": "+3V3", "2": "GND"})
for ref, net in (("R26", "HALL_A"), ("R27", "HALL_B"), ("R28", "HALL_C"), ("R29", "INDEX")):
    add(ref, "10k", "R", "R_0603_1608Metric", "RC0603FR-0710KL", "Yageo",
        "10 kohm 1% 0603 resistor, hall input pull up", {"1": net, "2": "+3V3"})
add("C38", "100nF 50V", "C", "C_0603_1608Metric", "GCM188R71H104KA57D", "Murata",
    "100 nF 50 V X7R 0603 capacitor, hall header supply", {"1": "+5V", "2": "GND"})

# Connectors and test points
add("J2", "SWD 10 pin", "SWD_10", "PinHeader_2x05_P1.27mm_Vertical", "FTSH-105-01-L-D-K", "Samtec",
    "10 pin 1.27 mm SWD debug header",
    {"1": "+3V3", "2": "SWDIO", "3": "GND", "4": "SWCLK", "5": "GND", "6": "SWO", "7": None, "8": None, "9": "GND", "10": "NRST"})
add("J3", "Hall / encoder 6 pin", "HDR_06", "PinHeader_1x06_P2.54mm_Vertical", "22-28-4060", "Molex",
    "6 pin 2.54 mm hall and encoder header",
    {"1": "+5V", "2": "GND", "3": "HALL_A", "4": "HALL_B", "5": "HALL_C", "6": "INDEX"})
add("J4", "UART 4 pin", "HDR_04", "PinHeader_1x04_P2.54mm_Vertical", "22-28-4040", "Molex",
    "4 pin 2.54 mm UART header",
    {"1": "+5V", "2": "UART_TX", "3": "UART_RX", "4": "GND"})
add("J5", "Motor 3 pin", "HDR_03", "TerminalBlock_CUI_TB007-508-03_1x03_P5.08mm_Horizontal", "TB007-508-03BE", "CUI Devices",
    "3 pin 5.08 mm terminal block, motor phases",
    {"1": "PHASE_A", "2": "PHASE_B", "3": "PHASE_C"})
for ref, net in (("TP1", "+24V"), ("TP2", "+5V"), ("TP3", "+3V3"), ("TP4", "GND")):
    add(ref, net, "TP", "TestPoint_Pad_D1.5mm", "5015", "Keystone Electronics",
        "1.5 mm SMD test point pad", {"1": net})
for ref in ("H1", "H2", "H3", "H4"):
    add(ref, "M3 mounting hole", "MOUNT", "MountingHole_3.2mm_M3", "M3", "Generic",
        "3.2 mm non plated mounting hole for M3 screw", {})

# ---------------------------------------------------------------- footprints

FOOTPRINT_FILES = [
    ("R_0603_1608Metric", "Resistor_SMD.pretty/R_0603_1608Metric.kicad_mod"),
    ("R_1206_3216Metric", "Resistor_SMD.pretty/R_1206_3216Metric.kicad_mod"),
    ("R_2512_6332Metric", "Resistor_SMD.pretty/R_2512_6332Metric.kicad_mod"),
    ("C_0603_1608Metric", "Capacitor_SMD.pretty/C_0603_1608Metric.kicad_mod"),
    ("C_1206_3216Metric", "Capacitor_SMD.pretty/C_1206_3216Metric.kicad_mod"),
    ("C_1210_3225Metric", "Capacitor_SMD.pretty/C_1210_3225Metric.kicad_mod"),
    ("CP_Radial_D10.0mm_P5.00mm", "Capacitor_THT.pretty/CP_Radial_D10.0mm_P5.00mm.kicad_mod"),
    ("TO-252-3_TabPin2", "Package_TO_SOT_SMD.pretty/TO-252-3_TabPin2.kicad_mod"),
    ("HTSSOP-56-1EP_6.1x14mm_P0.5mm_EP3.61x6.35mm", "Package_SO.pretty/HTSSOP-56-1EP_6.1x14mm_P0.5mm_EP3.61x6.35mm.kicad_mod"),
    ("LQFP-48_7x7mm_P0.5mm", "Package_QFP.pretty/LQFP-48_7x7mm_P0.5mm.kicad_mod"),
    ("SOT-223-3_TabPin2", "Package_TO_SOT_SMD.pretty/SOT-223-3_TabPin2.kicad_mod"),
    ("TO-263-5_TabPin3", "Package_TO_SOT_SMD.pretty/TO-263-5_TabPin3.kicad_mod"),
    ("D_SOD-123", "Diode_SMD.pretty/D_SOD-123.kicad_mod"),
    ("D_SMA", "Diode_SMD.pretty/D_SMA.kicad_mod"),
    ("LED_0603_1608Metric", "LED_SMD.pretty/LED_0603_1608Metric.kicad_mod"),
    ("Crystal_SMD_3225-4Pin_3.2x2.5mm", "Crystal.pretty/Crystal_SMD_3225-4Pin_3.2x2.5mm.kicad_mod"),
    ("L_Bourns_SRP7028A_7.3x6.6mm", "Inductor_SMD.pretty/L_Bourns_SRP7028A_7.3x6.6mm.kicad_mod"),
    ("AMASS_XT60PW-M_1x02_P7.20mm_Horizontal", "Connector_AMASS.pretty/AMASS_XT60PW-M_1x02_P7.20mm_Horizontal.kicad_mod"),
    ("PinHeader_2x05_P1.27mm_Vertical", "Connector_PinHeader_1.27mm.pretty/PinHeader_2x05_P1.27mm_Vertical.kicad_mod"),
    ("PinHeader_1x06_P2.54mm_Vertical", "Connector_PinHeader_2.54mm.pretty/PinHeader_1x06_P2.54mm_Vertical.kicad_mod"),
    ("PinHeader_1x04_P2.54mm_Vertical", "Connector_PinHeader_2.54mm.pretty/PinHeader_1x04_P2.54mm_Vertical.kicad_mod"),
    ("TerminalBlock_CUI_TB007-508-03_1x03_P5.08mm_Horizontal", "TerminalBlock_CUI.pretty/TerminalBlock_CUI_TB007-508-03_1x03_P5.08mm_Horizontal.kicad_mod"),
    ("MountingHole_3.2mm_M3", "MountingHole.pretty/MountingHole_3.2mm_M3.kicad_mod"),
    ("TestPoint_Pad_D1.5mm", "TestPoint.pretty/TestPoint_Pad_D1.5mm.kicad_mod"),
    ("SW_SPST_TL3342", "Button_Switch_SMD.pretty/SW_SPST_TL3342.kicad_mod"),
]
