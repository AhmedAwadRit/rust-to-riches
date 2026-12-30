// Car windows: clear glass, then a film of dirt with the wiper's arc left clean, hairline scratches, cracks and rain.
// Everything is laid on in meters, so no UVs are needed. Rain is animated: beads sit, some of them let go and run.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;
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
}
