// The windows of a car: shaders/glass_car.gdshader, and with WET defined world/weather/glass_wet.gdshader.
#include "paint_common.gdshaderinc"

uniform sampler2D detail_rust : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_paint : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_water : repeat_enable, filter_linear_mipmap;
uniform vec3 tint : source_color = vec3(0.80, 0.88, 0.85);
uniform float dark : hint_range(0.0, 1.0) = 0.10;                 // how much light the glass itself takes
uniform vec3 dirt_color : source_color = vec3(0.50, 0.46, 0.39);
instance uniform float dirt : hint_range(0.0, 1.0), instance_index(3) = 0.25;
instance uniform float wear : hint_range(0.0, 1.0), instance_index(4) = 0.2;
instance uniform float rain : hint_range(0.0, 1.0), instance_index(5) = 0.0;
instance uniform vec4 crack : instance_index(7) = vec4(0.0);                          // where the stone hit, on the car at rest, and how far it ran in meters
instance uniform vec4 wiper : instance_index(8) = vec4(0.0);                          // pivot of the wiper, and its length in meters

varying vec3 v_p;
varying vec3 v_n;

void vertex() { v_p = to_rest(VERTEX); v_n = dir_to_rest(NORMAL); }

float hash(float x) { return fract(sin(x * 91.3458) * 47453.5453); }

#ifdef WET
// ---- water on a window you sit behind. world/weather/wet_glass.gd swaps this in while it rains and says how much there is and what the wipers do.
uniform sampler2D behind : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D swept : filter_linear, repeat_disable;     // for every blade (R, G) at which part of its way it passes here, and whether it does (B, A)
uniform bool has_wipers = false;
uniform vec3 along_u = vec3(1.0, 0.0, 0.0);                  // the pane's own right and up, in the car
uniform vec3 along_v = vec3(0.0, 1.0, 0.0);
uniform vec4 map_u = vec4(0.0);                              // from the car into the picture `swept`
uniform vec4 map_v = vec4(0.0);
uniform vec4 wipe = vec4(0.0, 1.0, -1.0, 999.0);             // where in their sweep, seconds a sweep, for how long they have been running (-1: they rest), seconds before that
uniform float falls : hint_range(0.0, 1.0) = 0.0;            // how hard it rains on it now
uniform float hangs : hint_range(0.0, 1.0) = 0.0;            // how much water is on it where nobody wipes
uniform vec4 flow = vec4(0.0);                                // x how far drops have run up (down is minus), y how fast, -1 to 1; z how far back, w how much of the water goes that way

vec3 hash3(vec2 c) { vec3 q = fract(vec3(c.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yxz + 33.33); return fract((q.xxy + q.yzz) * q.zyx); }

// Seconds since a blade went over this spot.
float since_wiped(vec3 p) {
	if (!has_wipers || wipe.w > 900.0 && wipe.z < 0.0) return 999.0;
	vec4 m = texture(swept, vec2(dot(map_u, vec4(p, 1.0)), dot(map_v, vec4(p, 1.0)))); float best = 999.0;
	for (int i = 0; i < 2; i++) {
		if (m[i + 2] < 0.5) continue;
		float out_at = acos(clamp(1.0 - 2.0 * m[i], -1.0, 1.0)) / TAU, a = min(fract(wipe.x - out_at), fract(wipe.x + out_at)) * wipe.y;     // it passes twice, going out and coming back
		if (wipe.z >= 0.0 && a > wipe.z) a += wipe.w;                      // not since they were switched on
		best = min(best, wipe.z < 0.0 ? a + wipe.w : a);
	}
	return best;
}

// Drops that sit: one in a cell, at a place and of a size of its own. xy its slope, z how much of the pixel it covers.
vec3 sitting(vec2 q, float cell, float seed, float much) {
	vec2 g = q / cell, c = floor(g); vec3 h = hash3(c + seed); float there = smoothstep(h.z * 0.95, h.z * 0.95 + 0.12, much); if (there <= 0.0) return vec3(0.0);
	float r = (0.13 + 0.29 * h.x * h.x) * (0.55 + 0.45 * there); vec2 d = g - c - 0.5 - (h.yx - 0.5) * (1.0 - 2.1 * r); d.x += 0.10 * r * sin(d.y / r * 2.3 + h.y * 30.0); d.y *= 0.86;
	float l = length(d) / r; return l >= 1.0 ? vec3(0.0) : vec3(d / r * (0.35 + 0.65 * l * l), smoothstep(1.0, 0.86, l));
}

// Drops that run: one in a lane, a fat head and the wet thread behind it. gone: how far they have come, way: which way that is.
vec3 running(vec2 q, float lane, float seed, float much, float gone, float way, out float thread) {
	thread = 0.0; float c = floor(q.x / lane); vec3 h = hash3(vec2(c, seed)); float tall = 0.30 + 0.25 * h.y, y = (q.y - gone * (0.55 + 0.9 * h.x)) / tall + h.z * 7.0, t = floor(y);
	vec3 k = hash3(vec2(c * 1.7 + 3.1, t + seed)); if (k.x > much) return vec3(0.0);
	float x = q.x - (c + 0.5 + (k.y - 0.5) * 0.5) * lane - 0.0016 * sin(q.y * 75.0 + k.z * 20.0) - 0.0011 * sin(q.y * 190.0 + k.y * 9.0), at = (fract(y) - 0.5) * tall * way, r = 0.0021 + 0.0020 * k.z;
	vec2 d = vec2(x, at * way * 0.72); float l = length(d) / r;                                         // the head, at is 0 there and minus behind it
	thread = smoothstep(r * 0.75, r * 0.45, abs(x)) * step(at, 0.0) * smoothstep(-tall * 0.46, -tall * 0.10, at);
	if (l < 1.0) return vec3(d / r * (0.35 + 0.65 * l * l), smoothstep(1.0, 0.86, l));
	return vec3(x / r * 0.5, 0.0, thread * 0.55);
}

// All of it. Returns how much of what you see goes through water, and where that is bent to.
float drops_on(vec3 p, inout float film, out vec2 shift, out float blur) {
	vec2 q = vec2(dot(p, along_u), dot(p, along_v)); float age = since_wiped(p), rest = hangs; bool clean = age < 900.0;
	if (clean) rest = min(1.0 - exp(-age * falls * 0.42), max(hangs, falls));
	film *= 1.0 - 0.85 * max(hangs, falls); shift = vec2(0.0); blur = 0.0;
	if (rest <= 0.002) return 0.0;
	vec3 a = sitting(q, 0.0052, 3.0, rest * 1.05), b = sitting(q * mat2(vec2(0.96, 0.28), vec2(-0.28, 0.96)), 0.0105, 11.0, rest * 0.95), d = sitting(q, 0.019, 23.0, rest * rest * 0.62);
	float t1 = 0.0, t2 = 0.0, more = rest * smoothstep(0.35, 1.2, age) * (0.25 + 0.75 * falls);
	vec3 e = running(q, 0.021, 5.0, more * 0.75 * (1.0 - flow.w), flow.x, flow.y >= 0.0 ? 1.0 : -1.0, t1), f = flow.w > 0.02 ? running(q.yx, 0.017, 9.0, more * flow.w, flow.z, 1.0, t2) : vec3(0.0); f.xy = f.yx;
	float dry = 1.0 - max(t1, t2); a *= dry; b *= dry; d *= dry;                                       // a thread takes the drops along that sat there
	vec3 o = a; o = b.z > o.z ? b : o; o = d.z > 0.0 ? d : o; o = e.z > 0.05 ? e : o; o = f.z > 0.05 ? f : o;
	// Where nobody wipes, heavy rain is not drops any more but a skin that flows.
	float skin = smoothstep(0.55, 1.0, rest * (0.45 + 0.55 * falls)) * smoothstep(1.0, 4.0, age); vec2 w = q * vec2(38.0, 17.0) - vec2(0.0, flow.x * 14.0);
	vec2 wave = vec2(sin(w.x + 1.7 * sin(w.y * 0.9 + w.x * 0.31)), sin(w.y * 1.3 + 1.4 * sin(w.x * 0.7))) + 0.5 * vec2(sin(w.x * 2.7 - w.y * 1.9), sin(w.y * 3.1 + w.x * 1.7));
	shift = mix(wave * 0.011 * skin, o.xy * 0.24, o.z); blur = mix(1.2 * skin, 2.0, o.z);
	return max(o.z, skin * 0.92);
}
#endif

// Lines from the middle that wander and stop at different lengths, a few rings between them near the hit, and a crushed spot.
float cracked(vec3 p, vec3 n, out float glint) {
	glint = 0.0;
	vec3 q = p - crack.xyz;
	float run = crack.w, seed = dot(crack.xyz, vec3(37.0, 91.0, 53.0));
	vec3 side = normalize(cross(n, vec3(0.02, 1.0, 0.03))), up = cross(side, n);
	vec2 d = vec2(dot(q, side), dot(q, up));
	float r = length(d), w = max(0.0005, fwidth(r) * 0.8), sum = 0.0;
	if (r > run * 1.05) return 0.0;
	float around = atan(d.y, d.x) / TAU + 0.5, many = 9.0;
	for (int i = -1; i <= 1; i++) {
		float id = mod(floor(around * many) + float(i), many), at = (id + 0.2 + 0.6 * hash(id + seed)) / many, len = run * (0.25 + 0.75 * pow(hash(id * 3.1 + seed), 1.5));
		float off = around - at; off -= round(off);
		float away = abs(off * TAU * r + (sin(r * 41.0 + id * 5.0) * 0.004 + sin(r * 133.0 + id) * 0.0012) * smoothstep(0.0, 0.05, r));
		float line = smoothstep(w * 2.0, w * 0.4, away) * step(r, len) * mix(1.0, 0.45, r / len);
		sum = max(sum, line);
		glint = max(glint, line * step(0.5, hash(id * 7.0 + seed)));
	}
	float sector = floor(around * many), ring = 0.0;
	for (int i = 1; i <= 2; i++) {
		float at = run * (0.05 + 0.07 * float(i)) * (0.8 + 0.4 * hash(sector + float(i) * 13.0 + seed));
		ring = max(ring, smoothstep(w * 1.8, w * 0.3, abs(r - at)) * step(0.35, hash(sector * 2.0 + float(i) + seed)));
	}
	return max(max(sum, ring * 0.8), smoothstep(0.006, 0.003, r + 0.002 * hash(sector)));
}

void fragment() {
	vec3 p = v_p, n = normalize(v_n), s_a, s_b, s_drop, s_c;
	Lay l = lay_on(p, n, dFdx(p), dFdy(p));
	vec4 wide = lay(detail_rust, l, 0.71, RUST_STEEP, s_a), fine = lay(detail_rust, l, 0.12, RUST_STEEP, s_b), hair = lay(detail_paint, l, 0.31, PEEL_STEEP, s_c);
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);

	float film = dirt * (0.62 + 0.26 * wide.a + 0.16 * fine.a);            // an even haze, a little thicker here and there
	if (wiper.w > 0.0) {                                               // the arc the blade keeps clean, and the streaks it leaves
		float r = length(p - wiper.xyz), streak = 0.10 + 0.22 * smoothstep(0.6, 0.9, fract(sin(floor(r * 420.0) * 12.99) * 4375.5));
		film *= mix(1.0, streak, smoothstep(0.006, -0.006, r - wiper.w) * smoothstep(wiper.w * 0.26, wiper.w * 0.26 + 0.012, r));
	}
	float scratch = hair.a * wear * 0.55, glint = 0.0, split = crack.w > 0.0 ? cracked(p, n, glint) : 0.0;

	vec3 slope = s_a * 0.01 * film;
	float bead = 0.0;
#ifdef WET
	vec2 shift = vec2(0.0); float blur = 0.0, through = drops_on(p, film, shift, blur);
#else
	if (rain > 0.0) {
		vec3 s_more;
		vec4 drop = lay(detail_water, l, 0.085, WATER_STEEP, s_drop), more = lay(detail_water, l, 0.137, WATER_STEEP, s_more);
		float which = smoothstep(0.44, 0.56, wide.a);              // two sizes share the pane, so the pattern does not repeat
		drop = mix(drop, more, which); s_drop = mix(s_drop, s_more, which);
		bead = smoothstep(1.0 - 0.85 * rain, 1.06 - 0.85 * rain, drop.r) * smoothstep(0.02, 0.12, drop.a);
		vec3 bow = s_drop * bead;
		// Drops that let go: one a column, a head and a wet trail that wipes the beads away.
		if (abs(n.y) < 0.93) {
			bool side_on = abs(n.x) > abs(n.z);
			float x = side_on ? p.z : p.x, cell = floor(x / 0.028), h = hash(cell), fall = 0.10 + 0.16 * h, y = p.y / 0.45 + TIME * fall * (0.6 + 0.4 * sin(TIME * 0.7 + h * 20.0) * 0.3) + h * 7.0;
			float turn = floor(y), there = step(hash(cell + turn * 17.0), rain * 0.7), at = fract(y);
			vec2 d = vec2((fract(x / 0.028) - 0.5 - (h - 0.5) * 0.5) * 0.028 + sin(p.y * 60.0 + h * 9.0) * 0.0012, (at - 0.08) * 0.45);
			float head = 1.0 - smoothstep(0.0024, 0.0034, length(d * vec2(1.0, 0.75))), trail = (1.0 - smoothstep(0.0012, 0.0024, abs(d.x))) * step(0.0, d.y) * smoothstep(0.55, 0.05, at);
			bow *= 1.0 - trail * there; bead = max(bead * (1.0 - trail * there), head * there);
			vec3 axis = side_on ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
			bow += (axis * d.x + vec3(0.0, d.y, 0.0)) / 0.003 * -0.7 * head * there + axis * d.x / 0.002 * -0.25 * trail * there;
			film *= 1.0 - 0.8 * trail * there;
		}
		slope += bow * 0.8;
		film *= 1.0 - 0.5 * bead;
	}
#endif

	slope += (s_b * 0.5 + 0.2) * split * (glint * 2.0 - 0.6);

	vec3 c = mix(tint * 0.10, dirt_color * (0.8 + 0.4 * fine.a), clamp(film * 1.6, 0.0, 1.0));
	// A drop turns the view behind it upside down: bright at its lower edge, dark at the upper.
	c = mix(c, mix(vec3(0.02), vec3(0.75, 0.80, 0.82), smoothstep(-0.35, 0.45, slope.y)), bead * 0.8);
	c = mix(c, vec3(0.62, 0.66, 0.65), clamp(scratch + split * 0.8, 0.0, 1.0));
	ALBEDO = c;
	METALLIC = 0.0;
	SPECULAR = 0.5;
	ROUGHNESS = clamp(0.03 + film * 0.75 + scratch * 0.3, 0.03, 0.9) * (1.0 - 0.8 * bead);
	// The mirrored light has to survive the transparency: Fresnel goes into alpha.
	float mirrors = 0.04 + 0.96 * pow(1.0 - facing, 5.0);
	ALPHA = clamp(max(max(dark + mirrors * 0.85, film * 0.9), max(split * 0.75, scratch * 0.8)) + bead * (0.12 + 0.45 * smoothstep(0.05, 0.6, abs(slope.y))), 0.0, 0.98);
	vec3 up = normalize(n - (slope - n * dot(slope, n)));
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(dir_from_rest(up), 0.0)).xyz);
#ifdef WET
	if (through > 0.0) {                                       // the drop is a lens: the world behind it, upside down and small
		vec2 s = (VIEW_MATRIX * MODEL_MATRIX * vec4(dir_from_rest(along_u * shift.x + along_v * shift.y), 0.0)).xy; s.x *= VIEWPORT_SIZE.y / VIEWPORT_SIZE.x;
		vec3 seen = textureLod(behind, clamp(SCREEN_UV + vec2(-s.x, s.y), vec2(0.002), vec2(0.998)), blur).rgb;
		float all = through + ALPHA * (1.0 - through);
		EMISSION = seen * (1.0 - dark) * through / max(all, 0.001); ALBEDO = mix(ALBEDO, vec3(0.0), through); ALPHA = all;
	}
#endif
}
