// Chromed trim and tools. `wear` lets the plating go cloudy and freckle: rust comes up through pinholes. `dirt` lies on top.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
#include "paint_common.gdshaderinc"

uniform sampler2D detail_rust : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_fine : repeat_enable, filter_linear_mipmap;
uniform vec3 color : source_color = vec3(0.827, 0.847, 0.855);
uniform float polish : hint_range(0.0, 1.0) = 0.92;
instance uniform float wear : hint_range(0.0, 1.0), instance_index(4) = 0.15;
instance uniform float dirt : hint_range(0.0, 1.0), instance_index(3) = 0.0;

varying vec3 v_p;
varying vec3 v_n;

void vertex() { v_p = to_rest(VERTEX); v_n = dir_to_rest(NORMAL); }

void fragment() {
	vec3 p = v_p, n = normalize(v_n), s_pit, s_wide, s_fine;
	Lay l = lay_on(p, n, dFdx(p), dFdy(p));
	vec4 pit = lay(detail_rust, l, 0.10, RUST_STEEP, s_pit), wide = lay(detail_rust, l, 0.83, RUST_STEEP, s_wide), fine = lay(detail_fine, l, FINE_TILE, FINE_STEEP, s_fine);
	float k, cloud = wear * (0.35 + 0.65 * wide.a);
	float freckle = edge(1.0 - pit.r + (wide.r - 0.5) * 0.5, 1.12 - 0.62 * wear, 0.05, k) * step(0.02, wear);
	float veil = smoothstep(0.0, 0.8, dirt * (0.55 + 0.9 * wide.a) + (fine.a - 0.5) * 0.12 * dirt);
	vec3 rust = mix(vec3(0.29, 0.088, 0.031), vec3(0.10, 0.036, 0.018), pit.a), dust = vec3(0.215, 0.180, 0.135) * (0.8 + 0.4 * pit.a);
	float covered = max(freckle, veil * 0.92);
	ALBEDO = mix(mix(color * (1.0 - 0.12 * cloud), rust, freckle), dust, veil * 0.92);
	METALLIC = 1.0 - covered;
	SPECULAR = mix(0.5, 0.25, covered);
	ROUGHNESS = mix(mix(1.0 - polish, 0.38, cloud * 0.8) + 0.05 * fine.r * wear, 0.92, covered);
	vec3 slope = s_fine * 0.25 * wear + s_pit * (0.02 * cloud + 0.35 * freckle);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(dir_from_rest(normalize(n - (slope - n * dot(slope, n)))), 0.0)).xyz);
}
