"""Builds every interface icon as SVG.   python make_icons.py [proof.png]

One set, one hand: 24 unit grid, 2 unit stroke, square ends, sharp joints, corners cut like a bolt head. White, so the game can tint them.
An item is a path to stroke. A leading `!` fills it. A leading `~` draws it with a 1.5 stroke, for fine marks inside a shape.
`turn` tilts a tool 45 degrees, the way it lies on a bench.
"""
import os, re, sys
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons"))


def hx(cx, cy, r, flat=True):
    a, b = r / 2, r * .866
    p = [(-r, 0), (-a, -b), (a, -b), (r, 0), (a, b), (-a, b)] if flat else [(0, -r), (b, -a), (b, a), (0, r), (-b, a), (-b, -a)]
    return "M" + " L".join(f"{cx + x:.2f} {cy + y:.2f}" for x, y in p) + "Z"


def ring(cx, cy, r):
    return f"M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0Z"


DRIVER = ["M9.5 2 H14.5 L16 4 V11 H8 V4 Z", "~M12 4.5 V8.5"]
SPRAY = ["M4 5 H15 V10 H11 L9 20 H5 L7 10 H4 Z", "M15 7.5 H18"]
PAGE = "M5 3 H15 L19 7 V21 H5 Z"
PADC = ring(12, 12, 9)
MOUSE = "M12 2.5 L17 4.5 L18.5 9 V15 L16.5 20 L12 21.5 L7.5 20 L5.5 15 V9 L7 4.5 Z"

TILT = {"ratchet", "wrench", "torque_wrench", "breaker_bar", "extension", "screwdriver_slotted", "screwdriver_phillips", "torx", "extractor_set", "pry_bar", "hammer", "wire_brush", "pliers", "file", "filler"}
ICONS = {
    # ---- tools ----
    "hand": ["M8 21 V17 L4 12 L6 10.5 L8.5 13 V5 H11 V11 V3 H13.5 V11 V4.5 H16 V11.5 V7 H18.5 V16 L16.5 21"],
    "ratchet": ["M9.5 2 H14.5 L16.5 5.5 L14.5 9 H9.5 L7.5 5.5 Z", "!M11 4.5 H13 V6.5 H11Z", "M10.5 9 V22 H13.5 V9"],
    "wrench": ["M7.5 1.5 L5 5 L6 9 L10.4 11.5 V15.2 M16.5 1.5 L19 5 L18 9 L13.6 11.5 V15.2", "M8 1.5 L9.5 2.7 V6 L12 7.4 L14.5 6 V2.7 L16 1.5", hx(12, 18.9, 4.2)],
    "torque_wrench": ["M9.5 1.5 H14.5 L16 4.5 L14.5 7.5 H9.5 L8 4.5 Z", "M12 7.5 V12", "M10 12 H14 V22.5 H10 Z", "~M10 15 H12.2 M10 17.3 H12.2 M10 19.6 H12.2"],
    "breaker_bar": ["M9 2 H15 V6 H9 Z", "M12 6 V9", hx(12, 9.5, 2.4), "M12 11.5 V23"],
    "socket": ["M7 3 H17 V12 L15 14.5 V21 H9 V14.5 L7 12 Z", "~M10.3 3 V9 M13.7 3 V9"],
    "extension": ["M9.5 1.5 H14.5 V6 H13 V18 H14.5 V22.5 H9.5 V18 H11 V6 H9.5 Z"],
    "screwdriver_slotted": DRIVER + ["M12 11 V18.5", "!M10 18 H14 V22.5 H10Z"],
    "screwdriver_phillips": DRIVER + ["M12 11 V19", "!M9.8 17.5 H14.2 L12.9 21 L12 23 L11.1 21Z"],
    "torx": DRIVER + ["M12 11 V18", "!" + hx(12, 20, 2.9, False)],
    "allen": ["M5 2.5 H9 V15 H21 V19 H7.5 L5 16.5 Z"],
    "pliers": ["M10.5 1.5 L8.5 4.5 L9.5 9.5 L12 12 L14.5 9.5 L15.5 4.5 L13.5 1.5", "M12 2 V7", "M10.2 10.5 L7.5 14 V22.5 M13.8 10.5 L16.5 14 V22.5", "!" + hx(12, 11, 1.8)],
    "hammer": ["M6.5 3 H15 L18.5 6 H15 V8.5 H6.5 Z", "M10 8.5 V22.5 H13 V8.5"],
    "pry_bar": ["M17 6 L15.8 2 H12.5 L10.4 5 V18.5 L9 22.5 H15 L13.6 18.5 V6.8 L14.4 5.8 Z"],
    "impact_wrench": ["M3 5 H16 V12 H12.5 L13.5 20 H8.5 L7.5 12 H3 Z", "M16 8.5 H21.5", "!M9 13 H11.5 V15.2 H9.3Z"],
    "penetrating_oil": ["M7 9 H15 V21 H7 Z", "M9 9 V6 H13 V9", "M13 6 L20.5 3", "~M7 13 H15"],
    "wire_brush": ["M9.5 1.5 H14.5 V12 H9.5 Z", "M9.5 12 H14.5 V15 H9.5Z", "~M8.5 22 L10 15 M11.2 22.5 V15 M12.9 22.5 V15 M15.5 22 L14 15"],
    "rag": ["M4 5 L9 3 L20 5 L18.5 12 L20 19 L13 21 L10 18.5 L5 20 L6 12 Z", "~M9 7.5 L11 12 L9.5 16 M15 8 L14 13"],
    "drain_pan": ["M2 11 H22 L19.5 19.5 H4.5 Z", "!M12 2 L14 5.5 L12 7.5 L10 5.5Z"],
    "floor_jack": ["M4 21 H20", "M12 5.5 L20 12.5 L12 19.5 L4 12.5 Z", "M8 4.5 H16", "M1.5 12.5 H22.5"],
    "jack_stands": ["M12 3 V12", "M8 3 H16", "M9 9.5 H15 L20 21 H4 Z", "~M9.5 15 H14.5"],
    "engine_hoist": ["M4 21.5 V4 H18", "M2 21.5 H16", "M4 10 L11 4", "M18 4 V11", "M15.5 11 H20.5 V15 L18 18 L15.5 15.5"],
    "multimeter": ["M4 2.5 H15 V21.5 H4 Z", "M7 5.5 H12 V9 H7 Z", ring(9.5, 15, 2.8), "~M9.5 15 L11 13.3", "M15 18 H19 V7", "!M18 3 H20 V8 H18Z"],
    "stethoscope": ["M5 2.5 V9 L8.5 13 L12 9 V2.5", "M8.5 13 V17 L11 20.5 H16 L18.5 17.5 V14", hx(18.5, 11.5, 2.9)],
    "compression_tester": [ring(12, 8.5, 6.5), "~M12 8.5 L15 5.5", "~M7.6 8.5 H8.8 M12 4 V5.2 M15.2 8.5 H16.4", "M12 15 V18.5 L14 20.5 H22", "!M9.8 15 H14.2 V17.4 H9.8Z"],
    "ramps": ["M2 20 H22", "M2 20 L12 10 H20 V20", "~M12 20 V14 M16 20 V14"],
    "analyser": ["M3 4 H21 V16 H3 Z", "~M5.5 10 H8.5 L10 7 L12.5 13 L14 10 H18.5", "M12 16 V21", "M7 21 H17"],
    "magnet": ["M4 3 H9 V11.5 L10.5 14 H13.5 L15 11.5 V3 H20 V13.5 L16.5 20 H7.5 L4 13.5 Z", "~M4 7 H9 M15 7 H20"],
    "flashlight": ["M2.5 9.5 H13 L17 6 H20 V18 H17 L13 14.5 H2.5 Z", "~M6.5 12 H9.5", "~M22.7 8 V16"],
    "grinder": ["M2 8 H13 L15.5 10.5 V13.5 H2 Z", "M12 13.5 V16.5", "M6.5 16.5 H17.5 V19 H6.5 Z", "~M19.5 20.5 L22 22 M19.5 17.5 L22.3 16.5", "M15.5 11 H20"],
    "diagnostic_scanner": ["M4 2.5 H16 V15 L14 17.5 V21.5 H6 V17.5 L4 15 Z", "M7 5.5 H13 V10 H7 Z", "!M7 12.3 H9 V14.3 H7Z M11 12.3 H13 V14.3 H11Z", "M16 6 H20 V14", "!M18 14 H22 V18 H18Z"],
    "pressure_washer": ["M3 7 H9 V10.5 H7.5 V17 H3 Z", "M9 8.7 H16.5", "M5 17 V21.5 H15", "~M18.3 8.7 H22.7 M18 6.7 L22 3.7 M18 10.7 L22 13.7"],
    "sanding_block": ["M7 8.5 L9 4 H15 L17 8.5", "M3 8.5 H21 V14 H3 Z", "!M3 14 H21 V17.5 H3Z", "~M5 21 H9 M11 21 H15 M17 21 H19"],
    "filler": ["M6 2 H18 L15.5 11.5 H8.5 Z", "M10 11.5 H14 V22.5 H10 Z", "!M6 2 H18 L17.2 5 L14.5 6.8 L11.5 5.3 L9.3 7.5 L7.4 7.3Z"],
    "spray_gun": ["M7 2 H15 V7 H7 Z", "M11 7 V10", "M4 10 H17 V13.5 H10.5 L9.5 21.5 H5 L6 13.5 H4 Z", "~M12.7 13.8 L12 17.5", "~M19 11.7 H23 M18.8 9.3 L22 7.3 M18.8 14.1 L22 16.1"],
    "polish": ["M4 10 H13 V21.5 H4 Z", "M6 10 V7 H11 V10", "!M6.5 2.5 H10.5 V5.5 H6.5Z", "~M4 14 H13 M4 18 H13", "~M16 9.5 L21 4.5 M16 15 L22.5 8.5 M18 18.5 L22 14.5"],
    "washer": SPRAY + ["~M20 4 L22.5 3 M20.3 7.5 H23 M20 11 L22.5 12"],
    "primer": SPRAY + ["!M19 5 H21 V10 H19Z"],
    "paint": ["M9 8 H17 V21.5 H9 Z", "M10.5 8 V5 H15.5 V8", "!M11.5 2 H14.5 V4 H11.5Z", "~M2.5 1.5 L4 2.5 M2 4 H4.2 M2.5 6.5 L4 5.5", "~M9 12 H17 M9 17 H17"],
    "dent_puller": ["M3 4 V20", "M3 12 H17", "M17 7 V17", "M8 8.5 H13 V15.5 H8 Z", "M17 12 H21.5"],
    "filter_wrench": [ring(9, 13, 6.8), "M14.5 9 L21.5 2", "!M13.2 12.5 L9.6 8.9 L12 5.6 L16.6 10.2Z", "~M6.5 13 H11.5 M9 10.5 V15.5"],
    "extractor_set": ["M9.5 1.5 H14.5 V7 H9.5 Z", "M12 7 V11", "!M9 11 H15 L13.2 23 H10.8Z", "~M7.5 14.5 L10 13 M16.5 14.5 L14 13"],
    "torch": ["M4 9.5 H11 V21.5 H4 Z", "M7.5 9.5 V5.5 H14 L16.5 3", "~M18 5.5 L22.5 5 M18.5 2.8 L22 1 M17 7.5 L20 10", "~M4 13.5 H11"],
    "lift": ["M4 2 V21.5 M20 2 V21.5", "M1.5 21.5 H7 M17 21.5 H22.5", "M4 14.5 H9.5 M20 14.5 H14.5", "~M7 11.5 L8.5 8 H15.5 L17 11.5 Z"],
    "engine_stand": ["M20 21.5 V6 H14", "M3 21.5 H22", "M4 4 H12 L14 6 V11 L12 13 H4 L2.5 11 V6 Z", "M20 15 L14 21.5"],
    "rounded": [ring(12, 12, 9.5), "M9 7.5 H15 L17 10 L16.5 14 L14 16.5 H10 L7.5 14.5 L7 10 Z"],
    "snapped": ["M7 3 H17 V8 H7 Z", "M9.5 8 V12.5 L12 11 L14.5 13.5 V8", "M9.5 21.5 V17.5 L12 16 L14.5 18.5 V21.5"],
    "file": ["M10 1.5 H14 V15 H10Z", "~M10 5 L14 3.5 M10 8 L14 6.5 M10 11 L14 9.5 M10 14 L14 12.5", "M12 15 V22.5"],
    "gauge": ["M3.6 16 L2.8 12 L4 7.5 L7.2 4 L12 2.8 L16.8 4 L20 7.5 L21.2 12 L20.4 16", "M12 13 L16.5 8.5", "!" + hx(12, 13.5, 2.2), "~M6 12 H7.4 M12 6 V7.4 M16.6 12 H18"],
    "toolbox": ["M2.5 9 H21.5 V20 H2.5 Z", "M8 9 V5 H16 V9", "~M2.5 14 H9.5 M14.5 14 H21.5", "M9.5 12.5 H14.5 V16 H9.5Z"],
    # ---- what drives a fastener, seen from above ----
    "head_hex": [ring(12, 12, 10), hx(12, 12, 5.8)],
    "head_slotted": [ring(12, 12, 9.5), "!M5 10.7 H19 V13.3 H5Z"],
    "head_phillips": [ring(12, 12, 9.5), "!M10.6 6 H13.4 V10.6 H18 V13.4 H13.4 V18 H10.6 V13.4 H6 V10.6 H10.6Z"],
    "head_torx": [ring(12, 12, 9.5), "!M12 5.8 L13.9 8.7 L17.4 8.9 L15.8 12 L17.4 15.1 L13.9 15.3 L12 18.2 L10.1 15.3 L6.6 15.1 L8.2 12 L6.6 8.9 L10.1 8.7Z"],
    "head_allen": [ring(12, 12, 9.5), "!" + hx(12, 12, 5)],
    "head_hand": [ring(12, 12, 9.5), "~M7 9 L10 6.5 M7 12.5 L13.5 7 M8 15.5 L17 8 M11 16.8 L17.3 11.5"],
    # ---- systems ----
    "engine": ["M7.5 8 H16 L18.5 10.5 H20 V8.5 H22 V17 H20 V15 H18 L15.5 18 H9 L7 16 H5 V9.5 H7.5 Z", "M12 8 V5", "M8.5 5 H15.5", "M2.5 9.5 V16 M2.5 12.7 H5"],
    "cooling": ["M3 5 H21 V19 H3 Z", "~M6.5 8 V16 M10.2 8 V16 M13.8 8 V16 M17.5 8 V16", "M6 5 V2.5 M18 19 V21.5"],
    "fuel": ["M4 21 V3.5 H13 V21", "M2 21 H15", "M6.5 6.5 H10.5 V10.5 H6.5 Z", "M13 12 H16 V18 H19.5 V8.5 L16.5 5.5"],
    "ignition": ["M9.5 1.5 H14.5 V6 H9.5 Z", "M8 6 H16 V11 H8 Z", "M9.5 11 V16 H14.5 V11", "M12 16 V19", "M15.5 16.5 V21.5 H11.5"],
    "drivetrain": [hx(12, 12, 4), "M12 2 V5.5 M12 18.5 V22 M2 12 H5.5 M18.5 12 H22 M4.9 4.9 L7.4 7.4 M16.6 16.6 L19.1 19.1 M19.1 4.9 L16.6 7.4 M7.4 16.6 L4.9 19.1", ring(12, 12, 6.8)],
    "brakes": [ring(11, 12, 8.5), ring(11, 12, 2.8), "!M16.5 5 L20.5 3.5 L22.5 8 V16 L20.5 20.5 L16.5 19 L18.4 15.5 V8.5Z"],
    "suspension": ["M7 2.5 H17", "M7 21.5 H17", "M12 2.5 V5", "M17 5.5 L7 8.5 L17 11.5 L7 14.5 L17 17.5", "M12 19 V21.5"],
    "electrics": ["M2.5 7 H21.5 V20 H2.5 Z", "M6 7 V4 M18 7 V4", "~M5.5 13.5 H9.5 M7.5 11.5 V15.5 M14.5 13.5 H18.5"],
    "exhaust": ["M2 12 H6 L8 8 H18 V16 H8 L6 12", "M18 12 H22", "~M10.5 10.8 H15.5 M10.5 13.2 H15.5"],
    "body": ["M2 16.5 V12 L6 11 L9 6.5 H15.5 L19 11 L22 12 V16.5 H19.5", "M9.5 16.5 H14.5", "M4.5 16.5 H2", ring(7, 16.5, 2.3), ring(17, 16.5, 2.3), "~M12.2 6.5 V11 M7 11 H18"],
    "interior": ["M8 2.5 H13 L14.5 12 H19 V16.5 H9.5 L7 5 Z", "M10 16.5 V21 M18 16.5 V21", "M8 21 H20"],
    "structure": ["M6 2 V22 M18 2 V22", "M6 6 H18 M6 12 H18 M6 18 H18"],
    "history": ["M2.5 7.5 H21.5 V16.5 H2.5 Z", "~M8.8 7.5 V16.5 M15.2 7.5 V16.5", "~M5 10.2 H6.5 V14 M11.2 10.2 H12.8 V14 H11.2 Z M17.5 10.2 H19 V12 H17.5 V14 H19"],
    "wheels": [ring(12, 12, 9.5), ring(12, 12, 5), "!" + hx(12, 12, 1.9), "~M12 7 V9.6 M12 14.4 V17 M7 12 H9.6 M14.4 12 H17"],
    "car": ["M2 16.5 V12 L6 11 L9 6.5 H15.5 L19 11 L22 12 V16.5 H19.5", "M9.5 16.5 H14.5", "M4.5 16.5 H2", ring(7, 16.5, 2.3), ring(17, 16.5, 2.3)],
    # ---- what you know ----
    "proven": ["!M7 1.5 H17 L22.5 7 V17 L17 22.5 H7 L1.5 17 V7Z x M7.4 9.2 L9.2 7.4 L12 10.2 L14.8 7.4 L16.6 9.2 L13.8 12 L16.6 14.8 L14.8 16.6 L12 13.8 L9.2 16.6 L7.4 14.8 L10.2 12Z"],
    "suspected": ["M12 2 L22 12 L12 22 L2 12 Z", "~M9.6 9.6 L10.8 8.2 H13.2 L14.4 9.6 V10.8 L12 12.6 V14", "!M11.1 15.2 H12.9 V17 H11.1Z"],
    "fine": ["M4 12.5 L9.5 18.5 L20.5 6"],
    "cleared": [hx(12, 12, 9.8), "M8 12 L11 15 L16 9"],
    "seized": [hx(12, 12, 9.8), "M8.5 11 H15.5 V16.5 H8.5 Z", "~M10 11 V8 H14 V11"],
    "missing": ["M8 3 H4 V7 M16 3 H20 V7 M8 21 H4 V17 M16 21 H20 V17", "~M8 12 H16"],
    "stripped": [ring(12, 12, 9.5), "M8 9 L10 7.5 H14 L16.5 10 L15.5 14.5 L12.5 16.5 L9 15.5 Z", "~M4.5 19.5 L19.5 4.5"],
    "loose": [hx(12, 12, 5), "M21.2 12 L20 7.4 L16.6 4 L12 2.8 L7.4 4 L4 7.4 L2.8 12", "!M0 11 H5.8 L2.9 15.5Z"],
    "tight": [hx(12, 12, 5), "M2.8 12 L4 7.4 L7.4 4 L12 2.8 L16.6 4 L20 7.4 L21.2 12", "!M18.2 11 H24 L21.1 15.5Z"],
    "worn": [hx(12, 12, 9.8), "M8 12 H16"],
    # ---- the business ----
    "money": ["M2 6 H22 V18 H2 Z", hx(12, 12, 3.2), "~M5 9 V10.5 M19 13.5 V15"],
    "time": [ring(12, 12, 9.5), "M12 6 V12 L16 14.5"],
    "day": ["M3 5 H21 V21 H3 Z", "M3 10 H21", "M8 2 V6.5 M16 2 V6.5", "!M7 13 H10 V16 H7Z"],
    "notebook": ["M6 2.5 H19.5 V21.5 H6 Z", "M3.5 6.5 H8 M3.5 12 H8 M3.5 17.5 H8", "~M11.5 7.5 H16.5 M11.5 11 H16.5"],
    "phone": ["M2.5 9.5 L5 5 H19 L21.5 9.5 L18.5 11.5 L16 9 H8 L5.5 11.5 Z", "M8 9 V11.5 L4.5 16 V20.5 H19.5 V16 L16 11.5 V9", ring(12, 15.7, 2.2)],
    "key": [hx(7.5, 12, 5), "M12.5 12 H22", "M17.5 12 V16 M21 12 V15", "!" + hx(6.6, 12, 1.4)],
    "warning": ["M12 2.5 L22.5 21 H1.5 Z", "M12 9 V15", "!M11 16.5 H13 V18.5 H11Z"],
    "info": [hx(12, 12, 10, False), "M12 11 V17", "!M11 6.8 H13 V8.8 H11Z"],
    "save": ["M3 3 H17 L21 7 V21 H3 Z", "M7.5 3 V8.5 H15 V3", "M7 21 V14 H17 V21"],
    "clipboard": ["M8 4.5 H4.5 V21.5 H19.5 V4.5 H16", "M8 2.5 H16 V6.5 H8 Z", "~M8 11 H16 M8 14.5 H16 M8 18 H12.5"],
    "receipt": ["M5 2.5 H19 V21.5 L16.7 19.5 L14.3 21.5 L12 19.5 L9.7 21.5 L7.3 19.5 L5 21.5 Z", "~M8.5 7 H15.5 M8.5 10.5 H15.5 M8.5 14 H12"],
    "letter": ["M2 5 H22 V19 H2 Z", "M2 6 L12 13.5 L22 6"],
    "newspaper": ["M2.5 4 H18 V20 H2.5 Z", "M18 8.5 H21.5 V20 H18", "M6 7.5 H14.5 V11.5 H6Z", "~M6 14.5 H14.5 M6 17 H14.5"],
    "gavel": ["M8.5 6.5 L13.5 1.5 L20 8 L15 13 Z", "M11.5 9.5 L3 18", "M12 21.5 H22"],
    "person": ["M9.5 2.5 H14.5 L16 5 V8 L14 11 H10 L8 8 V5 Z", "M3.5 21.5 V17 L8 14 H16 L20.5 17 V21.5"],
    "handshake": ["M2 7 H6 L10 5.5 L12.5 7", "M22 7 H18 L14 5.5 L8.5 10.5 L10.5 12.5 L14 10.5 L19 15.5 L16 19 L12.5 20 L6 15 H2", "~M13.5 16 L15.5 18 M11 18 L13 19.7"],
    "truck": ["M1.5 6 H14 V17 H8.5", "M14 9.5 H18.5 L22.5 13.5 V17 H20", "M4 17 H1.5 V6", ring(6.3, 17.5, 2.2), ring(17.7, 17.5, 2.2), "M15.5 17 H8.5"],
    "computer": ["M3 3 H21 V15.5 H3 Z", "~M6 7 H11 M6 10 H15", "M9 15.5 V18 H15 V15.5", "M5 21 H19"],
    "parts": [hx(8, 8, 5.5), ring(8, 8, 1.7), hx(16.5, 16.5, 5), "!" + hx(16.5, 16.5, 1.7)],
    "garage": ["M2.5 21.5 V9 L12 3 L21.5 9 V21.5 Z", "M6.5 21.5 V12 H17.5 V21.5", "~M6.5 15.2 H17.5 M6.5 18.4 H17.5"],
    "tag": ["M2.5 3 H12 L21.5 12.5 L12.5 21.5 L2.5 12 Z", "!M6 6.2 H8.4 V8.6 H6Z"],
    "eye": ["M1.5 12 L6.5 6.5 H17.5 L22.5 12 L17.5 17.5 H6.5 Z", hx(12, 12, 3)],
    "speech": ["M2.5 3.5 H21.5 V16 H12 L7 21 V16 H2.5 Z"],
    "silence": ["M2.5 3.5 H21.5 V16 H12 L7 21 V16 H2.5 Z", "!M6.5 8.8 H8.7 V11 H6.5Z M10.9 8.8 H13.1 V11 H10.9Z M15.3 8.8 H17.5 V11 H15.3Z"],
    "leave": ["M13 3 H4 V21 H13", "M9 12 H21", "M17 7.5 L21.5 12 L17 16.5"],
    "risk": ["M3 3 H21 V21 H3 Z", "!M6.5 6.5 H9.3 V9.3 H6.5Z M14.7 6.5 H17.5 V9.3 H14.7Z M10.6 10.6 H13.4 V13.4 H10.6Z M6.5 14.7 H9.3 V17.5 H6.5Z M14.7 14.7 H17.5 V17.5 H14.7Z"],
    # ---- the interface itself ----
    "left": ["M15.5 4 L7.5 12 L15.5 20"], "right": ["M8.5 4 L16.5 12 L8.5 20"], "up": ["M4 15.5 L12 7.5 L20 15.5"], "down": ["M4 8.5 L12 16.5 L20 8.5"],
    "plus": ["M12 4 V20 M4 12 H20"], "minus": ["M4 12 H20"], "close": ["M5 5 L19 19 M19 5 L5 19"],
    "trash": ["M3 6 H21", "M9 6 V3 H15 V6", "M5.5 6 L6.5 21.5 H17.5 L18.5 6", "~M10 10 V17.5 M14 10 V17.5"],
    "search": [hx(10, 10, 7.5), "M14 15 L21 22"],
    "display": ["M2.5 4 H21.5 V16.5 H2.5 Z", "M12 16.5 V20.5 M7 20.5 H17"],
    "graphics": ["M2.5 4 H21.5 V20 H2.5 Z", "M2.5 17 L8.5 10.5 L13 15 L16 12.5 L21.5 17.5", "!M15.5 6.8 H18.5 V9.8 H15.5Z"],
    "sound": ["M3 9 H7 L12 4.5 V19.5 L7 15 H3 Z", "M15.5 9 L16.8 12 L15.5 15", "M18.7 6 L21.2 12 L18.7 18"],
    "controls": ["M7 6.5 H17 L20 9 L22 17.5 L19 19 L15.5 15.5 H8.5 L5 19 L2 17.5 L4 9 Z", "~M8 9 V13 M6 11 H10", "!M14.2 10 H16 V11.8 H14.2Z M16.6 11.7 H18.4 V13.5 H16.6Z"],
    "gameplay": [hx(12, 12, 9.8), hx(12, 12, 4)],
    "folder": ["M2.5 5 H9.5 L12 8 H21.5 V20 H2.5 Z"], "exit": ["M12 2.5 V11", "M7 5 L3.5 9 V15.5 L8 20.5 H16 L20.5 15.5 V9 L17 5"],
    "lock": ["M4.5 10.5 H19.5 V21 H4.5 Z", "M8 10.5 V5 L10 2.8 H14 L16 5 V10.5", "~M12 14 V17.5"],
    # ---- hands on a controller or a mouse ----
    "pad_a": [PADC, "M8.8 16 L11.2 8 H12.8 L15.2 16 M9.8 13.2 H14.2"],
    "pad_b": [PADC, "M9.3 8 H13.3 L14.5 9.4 V10.6 L13.3 12 H9.3 M13.3 12 L15 13.4 V14.8 L13.6 16 H9.3 V7"],
    "pad_x": [PADC, "M8.8 7.6 L15.2 16.4 M15.2 7.6 L8.8 16.4"],
    "pad_y": [PADC, "M8.6 7.6 L12 12 L15.4 7.6 M12 12 V16.6"],
    "pad_lb": ["M2 17 V11 L7 7 H22 V17 Z", "~M7.5 10 V14.2 H10.8 M13.5 14.2 V10 H16.2 L17 10.8 V11.4 L16.2 12.1 H13.5 M16.2 12.1 L17.2 12.8 V13.4 L16.4 14.2 H12.8"],
    "pad_rb": ["M22 17 V11 L17 7 H2 V17 Z", "~M5.5 14.9 V10 H8 L8.8 10.8 V11.8 L8 12.5 H5.5 M7.4 12.5 L9 14.9 M12 14.2 V10 H14.7 L15.5 10.8 V11.4 L14.7 12.1 H12 M14.7 12.1 L15.7 12.8 V13.4 L14.9 14.2 H11.3"],
    "pad_lt": ["M4 21 V8 L9 3 H18 V21 Z", "~M7.5 10 V15 H10.8 M12 10.6 H16 M14 10.6 V15.7"],
    "pad_rt": ["M20 21 V8 L15 3 H6 V21 Z", "~M8.5 15.7 V10.6 H10.7 L11.5 11.4 V12.4 L10.7 13.2 H8.5 M10 13.2 L11.8 15.7 M13 10.6 H17 M15 10.6 V15.7"],
    "pad_ls": [ring(12, 12, 9.5), ring(12, 12, 5.5), "~M10.8 9.4 V14 H13.8"],
    "pad_rs": [ring(12, 12, 9.5), ring(12, 12, 5.5), "~M10.6 14.6 V9.8 H12.6 L13.4 10.6 V11.6 L12.6 12.4 H10.6 M12.2 12.4 L13.7 14.6"],
    "pad_up": ["M8.5 2 H15.5 V8.5 H22 V15.5 H15.5 V22 H8.5 V15.5 H2 V8.5 H8.5 Z", "!M10 4 H14 V9.5 H10Z"],
    "pad_down": ["M8.5 2 H15.5 V8.5 H22 V15.5 H15.5 V22 H8.5 V15.5 H2 V8.5 H8.5 Z", "!M10 14.5 H14 V20 H10Z"],
    "pad_left": ["M8.5 2 H15.5 V8.5 H22 V15.5 H15.5 V22 H8.5 V15.5 H2 V8.5 H8.5 Z", "!M4 10 H9.5 V14 H4Z"],
    "pad_right": ["M8.5 2 H15.5 V8.5 H22 V15.5 H15.5 V22 H8.5 V15.5 H2 V8.5 H8.5 Z", "!M14.5 10 H20 V14 H14.5Z"],
    "pad_dpad": ["M8.5 2 H15.5 V8.5 H22 V15.5 H15.5 V22 H8.5 V15.5 H2 V8.5 H8.5 Z"],
    "pad_menu": [ring(12, 12, 9.5), "~M8 9 H16 M8 12 H16 M8 15 H16"],
    "pad_view": [ring(12, 12, 9.5), "~M8 8.5 H13.5 V12.5 H8 Z M10.5 15.5 H16 V11"],
    "mouse": [MOUSE, "~M12 6 V10"],
    "mouse_left": [MOUSE, "!M12 2.5 V11 H5.5 V9 L7 4.5Z"],
    "mouse_right": [MOUSE, "!M12 2.5 V11 H18.5 V9 L17 4.5Z"],
    "mouse_middle": [MOUSE, "!M10.5 5.5 H13.5 V11.5 H10.5Z"],
    "wheel_up": [MOUSE, "!M12 5.5 L15 9.5 H9Z", "~M12 9 V13"],
    "wheel_down": [MOUSE, "!M12 13.5 L15 9.5 H9Z", "~M12 6 V10"],
}


def svg(name, px=24):
    out = []
    for it in ICONS[name]:
        if it[0] == "!":
            out.append(f'<path fill="#fff" fill-rule="evenodd" d="{it[1:].replace(" x ", " ")}"/>')
        else:
            w = 1.5 if it[0] == "~" else 2
            out.append(f'<path fill="none" stroke="#fff" stroke-width="{w}" stroke-linejoin="miter" stroke-miterlimit="6" d="{it.lstrip("~")}"/>')
    body = "".join(out)
    if name in TILT:
        body = f'<g transform="rotate(45 12 12)">{body}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{px}" viewBox="0 0 24 24">{body}</svg>\n'


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in ICONS:
        with open(os.path.join(OUT, n + ".svg"), "w", newline="\n") as f:
            f.write(svg(n))
    keep = {n + ".svg" for n in ICONS}
    for f in os.listdir(OUT):
        if f.endswith(".svg") and f not in keep:
            os.remove(os.path.join(OUT, f))
    print(len(ICONS), "icons")
