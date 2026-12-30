class_name DriveNumbers
extends RefCounted
## How each car drives: power, gears, air, springs, tires, brakes. Everything else about a car (weight, wheels, balance point) is in its own data
## file. `t100` and `top` are what tests/play/drive.gd expects: seconds to 100 km/h and top speed in km/h. `radius` is only for that test, as long as the car has no body.

const OF := {
	"pico": {"mass": 780.0, "radius": 0.2735, "drive": "fwd", "power_kw": 36.0, "peak_rpm": 5400.0, "torque_nm": 78.0, "torque_rpm": 3000.0, "idle": 850.0, "redline": 6000.0, "gears": [3.9, 2.05, 1.35, 0.97, 0.77], "reverse": 3.8, "final": 3.9,
		"drag_area": 0.66, "spring_hz": 1.45, "damping": 0.38, "grip": 0.98, "steer": 34.0, "brake_g": 0.92, "t100": 17.0, "top": 145.0},
	"loaf": {"mass": 860.0, "radius": 0.256, "drive": "fwd", "power_kw": 38.0, "peak_rpm": 5500.0, "torque_nm": 82.0, "torque_rpm": 3200.0, "idle": 850.0, "redline": 6100.0, "gears": [3.9, 2.2, 1.45, 1.05, 0.82], "reverse": 3.9, "final": 4.3,
		"drag_area": 0.86, "spring_hz": 1.6, "damping": 0.34, "grip": 0.88, "steer": 37.0, "brake_g": 0.82, "t100": 20.0, "top": 134.0},
	"nonna": {"mass": 520.0, "radius": 0.262, "drive": "rwd", "power_kw": 15.0, "peak_rpm": 4600.0, "torque_nm": 36.0, "torque_rpm": 3000.0, "idle": 750.0, "redline": 5100.0, "gears": [3.7, 2.07, 1.33, 0.9], "reverse": 4.1, "final": 4.9,
		"drag_area": 0.58, "spring_hz": 1.6, "damping": 0.32, "grip": 0.84, "steer": 38.0, "brake_g": 0.74, "t100": 32.0, "top": 106.0},
	"wagon": {"mass": 1350.0, "radius": 0.315, "drive": "rwd", "power_kw": 85.0, "peak_rpm": 5400.0, "torque_nm": 185.0, "torque_rpm": 2750.0, "idle": 800.0, "redline": 6000.0, "gears": [4.03, 2.16, 1.37, 1.0, 0.8], "reverse": 3.7, "final": 3.73,
		"drag_area": 0.88, "spring_hz": 1.3, "damping": 0.36, "grip": 0.9, "steer": 38.0, "brake_g": 0.88, "t100": 12.0, "top": 178.0},
	"hauler": {"mass": 1840.0, "radius": 0.366, "drive": "rwd", "power_kw": 112.0, "peak_rpm": 3900.0, "torque_nm": 348.0, "torque_rpm": 2000.0, "idle": 650.0, "redline": 4700.0, "gears": [3.25, 1.85, 1.22, 0.86], "reverse": 3.3, "final": 3.42,
		"drag_area": 1.18, "travel": 0.2, "spring_hz": 1.55, "damping": 0.3, "grip": 0.86, "steer": 35.0, "brake_g": 0.8, "t100": 12.5, "top": 176.0},
	"sedan": {"mass": 1090.0, "radius": 0.298, "drive": "rwd", "power_kw": 92.0, "peak_rpm": 5800.0, "torque_nm": 172.0, "torque_rpm": 4000.0, "idle": 800.0, "redline": 6400.0, "gears": [3.72, 2.04, 1.34, 1.0, 0.81], "reverse": 3.6, "final": 3.91,
		"drag_area": 0.72, "spring_hz": 1.5, "damping": 0.42, "grip": 1.0, "steer": 36.0, "brake_g": 0.98, "t100": 10.0, "top": 197.0},
	"sprint": {"mass": 960.0, "radius": 0.29, "drive": "rwd", "power_kw": 95.0, "peak_rpm": 6600.0, "torque_nm": 149.0, "torque_rpm": 5000.0, "idle": 900.0, "redline": 7600.0, "gears": [3.59, 2.02, 1.38, 1.0, 0.86], "reverse": 3.6, "final": 4.3,
		"drag_area": 0.66, "spring_hz": 1.75, "damping": 0.48, "grip": 1.02, "steer": 39.0, "brake_g": 1.0, "t100": 8.8, "top": 200.0},
	"magpie": {"mass": 930.0, "radius": 0.3, "drive": "rwd", "power_kw": 70.0, "peak_rpm": 5400.0, "torque_nm": 149.0, "torque_rpm": 3000.0, "idle": 850.0, "redline": 6000.0, "gears": [3.44, 2.17, 1.38, 1.0], "reverse": 3.1, "final": 3.9,
		"drag_area": 0.76, "spring_hz": 1.7, "damping": 0.35, "grip": 0.9, "steer": 37.0, "brake_g": 0.84, "t100": 11.0, "top": 174.0},
	"quarry": {"mass": 1620.0, "radius": 0.37, "drive": "awd", "power_kw": 62.0, "peak_rpm": 4000.0, "torque_nm": 180.0, "torque_rpm": 2000.0, "idle": 700.0, "redline": 4700.0, "gears": [3.6, 2.22, 1.5, 1.0], "reverse": 4.0, "final": 4.7,
		"drag_area": 1.5, "travel": 0.24, "spring_hz": 1.5, "damping": 0.32, "grip": 0.85, "steer": 33.0, "brake_g": 0.76, "t100": 21.0, "top": 128.0},
	"kanzler": {"mass": 1660.0, "radius": 0.33, "drive": "rwd", "power_kw": 170.0, "peak_rpm": 5200.0, "torque_nm": 385.0, "torque_rpm": 3600.0, "idle": 650.0, "redline": 5900.0, "gears": [3.87, 2.25, 1.44, 1.0], "reverse": 4.0, "final": 2.75,
		"drag_area": 0.8, "spring_hz": 1.2, "damping": 0.42, "grip": 0.94, "steer": 39.0, "brake_g": 0.95, "t100": 9.0, "top": 228.0},
	"brute": {"mass": 1690.0, "radius": 0.34, "drive": "rwd", "power_kw": 276.0, "peak_rpm": 5000.0, "torque_nm": 600.0, "torque_rpm": 3200.0, "idle": 700.0, "redline": 5600.0, "gears": [2.52, 1.88, 1.46, 1.0], "reverse": 2.6, "final": 3.23,
		"drag_area": 1.0, "spring_hz": 1.3, "damping": 0.3, "grip": 0.88, "steer": 34.0, "brake_g": 0.78, "t100": 7.0, "top": 220.0},
	"goshawk": {"mass": 1300.0, "radius": 0.33, "drive": "rwd", "power_kw": 185.0, "peak_rpm": 5400.0, "torque_nm": 370.0, "torque_rpm": 4000.0, "idle": 750.0, "redline": 5700.0, "gears": [2.68, 1.74, 1.27, 1.0], "reverse": 3.1, "final": 3.31,
		"drag_area": 0.68, "spring_hz": 1.35, "damping": 0.36, "grip": 0.92, "steer": 35.0, "brake_g": 0.86, "t100": 7.5, "top": 225.0},
	"cuneo": {"mass": 1420.0, "radius": 0.32, "drive": "rwd", "power_kw": 220.0, "peak_rpm": 7000.0, "torque_nm": 320.0, "torque_rpm": 5000.0, "idle": 950.0, "redline": 7900.0, "gears": [3.23, 2.1, 1.53, 1.12, 0.86], "reverse": 3.3, "final": 3.9,
		"drag_area": 0.68, "spring_hz": 1.9, "damping": 0.5, "grip": 1.12, "steer": 34.0, "brake_g": 1.05, "t100": 6.5, "top": 255.0},
}

## The numbers for `model`, to be laid over what its data file says. A car that borrows a body for now brings its own weight.
static func of(model: String, borrowed := false) -> Dictionary:
	var d: Dictionary = OF.get(model, {}).duplicate(true)
	d.erase("t100")
	d.erase("top")
	d.erase("radius")
	if not borrowed:
		d.erase("mass")
	return d
