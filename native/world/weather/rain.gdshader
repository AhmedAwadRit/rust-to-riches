// Falling rain: one mesh of thin quads. Every quad is a drop that falls through a box around the eye and comes in again at the top.
// VERTEX: where it starts in the box, 0 to 1. UV: the corner. UV2.x: 0 near, 1 far, 2 falling from the edge over a gate. UV2.y: its number, 0 to 1.
shader_type spatial;
render_mode unshaded, world_vertex_coords, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://world/weather/rain_common.gdshaderinc"
uniform vec3 fall = vec3(1.1, -8.4, 0.5);        // meters a second
uniform vec3 eye_speed = vec3(0.0);
uniform vec3 ahead = vec3(0.0, 0.0, -1.0);       // where the eye looks, level
uniform float edge = 0.0;                        // how much still runs off the roof
const float LOOKS = 0.034;                       // seconds an eye sees as one
varying vec4 v_c; varying vec2 v_uv;

float hash(float n) { return fract(sin(n * 91.3458) * 47453.5453); }

void vertex() {
	int kind = int(UV2.x + 0.5); vec3 r = VERTEX, p, move = fall; float many = much, wide, dim; bool here = true;
	if (kind < 2) {
		vec3 box = kind == 0 ? vec3(11.0, 8.0, 11.0) : vec3(42.0, 16.0, 42.0);
		vec3 mid = eye + ahead * box.x * 0.33 + vec3(0.0, kind == 0 ? 0.6 : 3.0, 0.0);
		if (in_garage(eye)) mid.z = max(mid.z, box.z * 0.5);      // you stand dry and look out: all of them fall before the gate
		move *= 0.86 + 0.28 * hash(UV2.y + 0.3);
		p = r * box + move * TIME; p = mod(p - mid + box * 0.5, box) + mid - box * 0.5;
		vec3 e = abs(p - mid) / (box * 0.5);
		wide = kind == 0 ? 0.0020 + 0.0020 * r.x * r.x : 0.0075; dim = (kind == 0 ? 0.62 : 0.55) * (1.0 - smoothstep(0.75, 1.0, max(e.x, e.z)));
		if (kind == 1) dim *= smoothstep(4.0, 8.0, distance(p, eye));
	} else {                                      // gathers at the edge, lets go, falls faster and faster
		many = edge * 0.92; float every = mix(2.6, 0.55, edge) * (0.6 + 0.9 * hash(UV2.y)), t = fract(TIME / every + r.y) * every - 0.12;
		here = t < 0.9; t = max(t, 0.0); move = vec3(0.0, -9.8 * t - 0.15, 0.0);
		p = vec3(r.x, 0.0, r.z) + vec3(0.0, 0.0, 0.03 * hash(UV2.y * 3.0)); p.y = 3.38 - 4.9 * t * t; wide = 0.0075; dim = 1.0;
	}
	vec4 roof = cell_at(ivec2(floor(p.xz / CELL)));
	vec3 streak = (move - eye_speed) * LOOKS * (kind == 0 ? 1.0 : 1.5); if (length(streak) < 0.008) streak = vec3(0.0, -0.008, 0.0);
	vec3 a = p - streak * 0.5, b = p + streak * 0.5;
	here = here && UV2.y < many && (kind == 2 ? p.y > roof.r || p.y > 0.05 : p.y > roof.r && !in_garage(p)) && !in_car(p);
	if (here) {
		float d = distance(p, eye), px = d * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y), w = max(wide, px * 2.3);
		vec3 side = normalize(cross(streak, p - eye) + vec3(1e-6));
		VERTEX = mix(a, b, UV.y) + side * UV.x * w * 0.5;
		// Thinner than a pixel means fainter, not thinner. Right before the eye it would be a pane of glass.
		v_c = vec4(light_on(p) * 1.15, dim * clamp(pow(wide * 1.6 / w, 0.50), 0.0, 1.0) * smoothstep(0.30, 1.0, d));
	} else { VERTEX = vec3(0.0, -900.0, 0.0); v_c = vec4(0.0); }
	v_uv = UV;
}

void fragment() {
	float x = v_uv.x, y = v_uv.y;
	ALBEDO = v_c.rgb; ALPHA = v_c.a * max(1.0 - x * x, 0.0) * smoothstep(0.0, 0.35, y) * smoothstep(1.0, 0.8, y);
}
