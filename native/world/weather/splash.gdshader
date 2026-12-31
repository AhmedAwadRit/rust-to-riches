// Where drops hit something: a crown of small ones, a sixth of a second long. One mesh of quads; each takes another place on the grid of roofs every time.
// UV: the corner, UV2: its number and its beginning, 0 to 1. VERTEX.x: 0 within five meters, 1 within twelve.
shader_type spatial;
render_mode unshaded, world_vertex_coords, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://world/weather/rain_common.gdshaderinc"
varying vec4 v_c; varying vec2 v_uv; varying flat vec3 v_t;

float hash(float n) { return fract(sin(n * 91.3458) * 47453.5453); }

void vertex() {
	float every = 0.19 + 0.10 * UV2.x, t = TIME / every + UV2.y * 13.0, turn = floor(t), f = fract(t);
	int wide = VERTEX.x < 0.5 ? 40 : CELLS; float seed = UV2.x * 517.0 + mod(turn, 811.0) * 1.37;
	ivec2 c = ivec2(vec2(hash(seed), hash(seed + 0.71)) * float(wide)), e = ivec2(floor(eye.xz / CELL));
	c += wide * ivec2(round(vec2(e - c) / float(wide)));                    // the one of all cells with this number that is nearest to the eye
	vec4 roof = cell_at(c); vec3 p = vec3((float(c.x) + roof.g) * CELL, roof.r, (float(c.y) + roof.b) * CELL);
	if (UV2.x < much && roof.a > 0.5 && !in_garage(p) && !in_car(p + vec3(0.0, 0.05, 0.0))) {
		vec3 to = eye - p; float d = length(to), px = d * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
		vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), to) + vec3(1e-6)), up = normalize(cross(to, side)); float s = 0.050 + 0.045 * hash(seed + 0.3);
		VERTEX = p + side * UV.x * s + mix(up, vec3(0.0, 1.0, 0.0), 0.7) * (UV.y * s * 1.1 - s * 0.12);
		v_c = vec4(light_on(p), 0.52 * smoothstep(12.0, 8.0, d) * smoothstep(0.3, 0.8, d)); v_t = vec3(f, hash(seed + 0.9), clamp(px / s, 0.0, 1.0));
	} else { VERTEX = vec3(0.0, -900.0, 0.0); v_c = vec4(0.0); v_t = vec3(0.0); }
	v_uv = UV;
}

void fragment() {
	float f = v_t.x, soft = max(0.05, v_t.z * 1.3), a = 0.0; vec2 q = v_uv;
	for (int i = 0; i < 5; i++) {                     // thrown out, up, and down again
		float h = fract(v_t.y * 7.3 + float(i) * 0.618), x = (h * 2.0 - 1.0) * f * 0.85, y = 0.10 + (1.9 + 1.3 * fract(h * 5.7)) * f - 3.0 * f * f;
		a = max(a, 1.0 - smoothstep(0.03, 0.03 + soft, length((q - vec2(x, y)) * vec2(1.0, 0.75))));
	}
	float r = length((q - vec2(0.0, 0.11)) * vec2(1.0, 2.8));      // the ring at its foot
	a = max(a, (1.0 - smoothstep(0.02, 0.02 + soft * 1.4, abs(r - 0.12 - f * 0.5))) * 0.55);
	ALBEDO = v_c.rgb; ALPHA = clamp(v_c.a * a * (1.0 - f * f), 0.0, 1.0);
}
