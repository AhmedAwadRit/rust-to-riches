// The glass or plastic in front of a lamp: molded ribs, color, a bulb that lights it up from behind, haze with age, dirt and a crack.
// `lit` is the bulb, 0..1 or more. `middle` is where the bulb sits (on the car at rest) and how wide it lights the lens.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;
#include "paint_common.gdshaderinc"

uniform sampler2D detail_rust : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_paint : repeat_enable, filter_linear_mipmap;
uniform vec3 color : source_color = vec3(0.93, 0.94, 0.93);
uniform float solid : hint_range(0.0, 1.0) = 0.22;                // 0.2 clear glass, 0.8 colored plastic
uniform float rib : hint_range(0.002, 0.05) = 0.011;              // width of one rib in meters
uniform float rib_height : hint_range(0.0, 1.0) = 0.35;
uniform bool prisms = false;                                      // small squares instead of upright ribs
uniform vec3 bulb : source_color = vec3(1.0, 0.86, 0.64);
uniform float strength = 5.0;
instance uniform float lit : instance_index(6) = 0.0;
instance uniform vec4 middle : instance_index(9) = vec4(0.0, 0.0, 0.0, 0.0);
instance uniform float dirt : hint_range(0.0, 1.0), instance_index(3) = 0.2;
instance uniform float wear : hint_range(0.0, 1.0), instance_index(4) = 0.3;

varying vec3 v_p;
varying vec3 v_n;

void vertex() { v_p = to_rest(VERTEX); v_n = dir_to_rest(NORMAL); }

void fragment() {
	vec3 p = v_p, n = normalize(v_n), s_a, s_b;
	Lay l = lay_on(p, n, dFdx(p), dFdy(p));
	vec4 wide = lay(detail_rust, l, 0.33, RUST_STEEP, s_a), hair = lay(detail_paint, l, 0.21, PEEL_STEEP, s_b);
	bool side_on = abs(n.x) > abs(n.z);
	vec3 axis = side_on ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
	float x = dot(p, axis) / rib, y = p.y / rib, fade = clamp(1.3 - fwidth(x) * 1.6, 0.0, 1.0);      // ribs thinner than two pixels only blur
	float u = fract(x) * 2.0 - 1.0, v = fract(y) * 2.0 - 1.0;
	vec3 slope = axis * -u * rib_height * fade;
	if (prisms) slope += vec3(0.0, -v, 0.0) * rib_height * fade;
	slope += s_b * 0.05 * wear;

	float haze = wear * (0.25 + 0.5 * wide.a), film = clamp(dirt * (0.4 + 0.8 * wide.a), 0.0, 1.0), scratch = hair.a * wear * 0.5;
	vec3 c = mix(color * mix(0.25, 0.75, solid), mix(color, vec3(0.62, 0.55, 0.36), 0.5) * 0.7, haze * 0.7);
	c = mix(c, vec3(0.215, 0.180, 0.135), film * 0.8);
	ALBEDO = mix(c, vec3(0.6), scratch * 0.5);
	METALLIC = 0.0;
	SPECULAR = 0.5;
	ROUGHNESS = clamp(0.05 + haze * 0.35 + film * 0.6 + scratch * 0.2, 0.03, 0.95);
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0), mirrors = 0.04 + 0.96 * pow(1.0 - facing, 5.0);
	ALPHA = clamp(solid + mirrors * 0.7 + haze * 0.35 + film * 0.6 + scratch * 0.3 + min(lit, 1.0) * 0.35, 0.0, 0.98);
	if (lit > 0.0) {
		vec3 q = middle.w > 0.0 ? (p - middle.xyz) / middle.w : vec3(0.35);
		q -= n * dot(q, n);
		float spot = exp(-dot(q, q) * 3.0), ribs = mix(1.0, 0.55 + 0.9 * pow(1.0 - abs(u), 1.5), fade);
		EMISSION = color * bulb * strength * lit * (0.12 + spot * 1.1) * ribs * (1.0 - film * 0.65);
	}
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(dir_from_rest(normalize(n - (slope - n * dot(slope, n)))), 0.0)).xyz);
}
