// Tires, hoses, seals, mats, and the black plastic of bumpers and trims. Age turns black rubber gray and opens fine cracks, dust sits in the low spots, oil makes it black and shiny.
// Vertex color, if the model has it: red 1 clean .. 0 where dirt gathers, green 1 dry .. 0 where oil gets to (white is clean).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
#include "paint_common.gdshaderinc"

uniform sampler2D detail_rust : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_paint : repeat_enable, filter_linear_mipmap;
uniform sampler2D albedo_tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic, hint_default_white;      // tire lettering
uniform sampler2D normal_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool has_normal = false;
uniform vec3 color : source_color = vec3(0.180, 0.180, 0.184);
uniform float rough : hint_range(0.0, 1.0) = 0.78;
uniform bool vertex_mask = false;
uniform bool tint_mask = false;                          // the model's color is a tint, as for materials we do not know: the shares come from its darkness and alpha
uniform bool road = false;                               // tires, bumpers, trims, foot mats: dust of the road on every side
instance uniform float wear : hint_range(0.0, 1.0), instance_index(4) = 0.3;
instance uniform float dirt : hint_range(0.0, 1.0), instance_index(3) = 0.2;

varying vec3 v_p;
varying vec3 v_n;

void vertex() { v_p = to_rest(VERTEX); v_n = dir_to_rest(NORMAL); }

void fragment() {
	vec3 p = v_p, n = normalize(v_n), s_skin, s_wide, s_crack;
	Lay l = lay_on(p, n, dFdx(p), dFdy(p));
	vec4 skin = lay(detail_rust, l, 0.05, RUST_STEEP, s_skin), wide = lay(detail_rust, l, 0.61, RUST_STEEP, s_wide), crack = lay(detail_paint, l, 0.07, PEEL_STEEP, s_crack);
	vec3 mask = tint_mask ? 1.0 - COLOR.rar : vertex_mask ? 1.0 - COLOR.rgb : vec3(0.40, 0.0, 0.0);
	float split = smoothstep(1.05 - wear, 1.25 - wear, crack.a) * smoothstep(0.35, 0.8, wear);
	float veil, oil;
	if (road) {
		veil = clamp(smoothstep(0.0, 0.9, dirt * 0.94 * (0.5 + wide.a)), 0.0, 0.92); oil = 0.0;
	} else {                                                 // hoses, leads and covers of the engine stay nearly black
		vec3 lies = settles(n, mask, dirt, wide.a, skin.a);
		veil = lies.x * 0.75; oil = max(lies.z, lies.y * 0.35);
	}
	vec3 c = mix(color * texture(albedo_tex, UV).rgb, vec3(0.072, 0.071, 0.069), wear * (road ? 0.45 + 0.5 * wide.a : 0.12 + 0.22 * wide.a)) * (0.88 + 0.24 * skin.a) * (1.0 - 0.75 * split);
	c = mix(c, (road ? vec3(0.205, 0.172, 0.130) : DUST_COLOR) * (0.85 + 0.3 * skin.a), veil * (1.0 - oil));
	ALBEDO = mix(c, c * 0.55 + vec3(0.004, 0.003, 0.002), oil);
	METALLIC = 0.0;
	SPECULAR = mix(0.4, 0.5, oil);
	ROUGHNESS = mix(mix(rough, 0.92, max(veil, wear * 0.5)), 0.16 + 0.15 * skin.r, oil);
	AO = 1.0 - 0.6 * split; AO_LIGHT_AFFECT = 0.4;
	vec3 slope = s_skin * mix(0.10, 0.03, oil);
	vec3 base = normalize(NORMAL), flat_n = base;
	if (has_normal) {
		vec3 t = texture(normal_tex, UV).xyz * 2.0 - 1.0;
		t.z = sqrt(max(1.0 - dot(t.xy, t.xy), 0.0));
		base = normalize((TANGENT * t.x + BINORMAL * t.y) * (1.0 - veil * 0.4) + NORMAL * t.z);
	}
	vec3 bent = (VIEW_MATRIX * MODEL_MATRIX * vec4(dir_from_rest(normalize(n - (slope - n * dot(slope, n)))), 0.0)).xyz;
	NORMAL = normalize(normalize(bent) + base - flat_n);
}
