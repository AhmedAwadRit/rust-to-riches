// Castings and machined parts of an engine under twenty years of dust and oil. `dirt` (0 clean .. 1 never washed) fades all of it, so a
// part gets clean while you wipe it. The model says where things gather, in its vertex color (white is a clean part):
//   red   1 clean .. 0 dust and crust sit here: pockets, tops of flanges, behind ribs
//   green 1 dry .. 0 oil runs here: under seals and covers, down to the lowest edge
//   blue  1 open .. 0 shaded by its neighbors
// `wear` is rust on iron and white bloom on alloy. The metal itself comes from the model's own textures when it has them.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;
#include "paint_common.gdshaderinc"

uniform sampler2D detail_rust : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_fine : repeat_enable, filter_linear_mipmap;
uniform sampler2D albedo_tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic, hint_default_white;
uniform sampler2D orm_tex : repeat_enable, filter_linear_mipmap_anisotropic, hint_default_white;      // glTF: green roughness, blue metal
uniform sampler2D normal_tex : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool has_normal = false;
uniform vec3 color : source_color = vec3(0.70, 0.70, 0.69);
uniform float metal : hint_range(0.0, 1.0) = 1.0;
uniform float rough : hint_range(0.0, 1.0) = 0.58;
uniform float grain : hint_range(0.0, 1.0) = 0.6;       // sand casting 0.6, machined 0.05
uniform float iron : hint_range(0.0, 1.0) = 0.0;        // 1 rusts, 0 goes dull and white
uniform float take : hint_range(0.0, 1.0) = 1.0;        // how much of the dirt around it stays on it
uniform float shade : hint_range(0.0, 1.0) = 0.0;       // how deep it sits in the shade of something else
uniform bool vertex_mask = true;
uniform bool road = false;                              // sits outside under the car, where road dirt gets on all sides
instance uniform float dirt : hint_range(0.0, 1.0), instance_index(3) = 0.6;
instance uniform float wear : hint_range(0.0, 1.0), instance_index(4) = 0.3;

varying vec3 v_p;
varying vec3 v_n;

void vertex() { v_p = to_rest(VERTEX); v_n = dir_to_rest(NORMAL); }

void fragment() {
	vec3 p = v_p, n = normalize(v_n), s_sand, s_wide, s_fine;
	Lay l = lay_on(p, n, dFdx(p), dFdy(p));
	vec4 sand = lay(detail_rust, l, 0.075, RUST_STEEP, s_sand), wide = lay(detail_rust, l, 0.43, RUST_STEEP, s_wide), fine = lay(detail_fine, l, FINE_TILE, FINE_STEEP, s_fine);
	vec3 mask = vertex_mask ? 1.0 - COLOR.rgb : vec3(0.40, 0.12, 0.0);
	float k;
	vec4 orm = texture(orm_tex, UV);
	vec3 c = texture(albedo_tex, UV).rgb * color * (0.92 + 0.16 * wide.a);
	float m = orm.b * metal, r = orm.g * rough, sp = 0.5;
	vec3 slope = s_sand * 0.30 * grain + s_fine * 0.5;

	// Age: iron flowers orange, alloy goes white and dull where water stood.
	float old = edge(wear * 1.1 + (sand.a * 0.5 + wide.a * 0.5 - 0.5) * 1.1 + mask.r * 0.15, 0.72, 0.16, k) * smoothstep(0.02, 0.2, wear);
	vec3 bloom = mix(vec3(0.27, 0.265, 0.25), mix(vec3(0.24, 0.078, 0.030), vec3(0.085, 0.034, 0.018), sand.a), iron);
	float share = old * mix(0.45, 0.95, iron);
	c = mix(c, bloom, share); m *= 1.0 - share; r = mix(r, 0.9, share);
	slope += s_sand * 0.35 * old * iron;

	float veil, wet, crust, on = dirt * take;
	if (road) {                                             // wheels, exhaust, tank: what the tires throw covers every side
		veil = clamp(smoothstep(0.02, 0.85, on * (0.62 + (wide.a - 0.5) * 0.45 + (sand.a - 0.5) * 0.25)), 0.0, 0.90); wet = 0.0; crust = 0.0;
		c = mix(c, vec3(0.170, 0.142, 0.107) * (0.8 + 0.4 * sand.a), veil);
	} else {
		vec3 lies = settles(n, mask, on, wide.a, sand.a);
		veil = lies.x; crust = lies.y; wet = lies.z;
		c = mix(c, FILM_COLOR * (0.6 + 0.9 * sand.r), crust); m *= 1.0 - 0.9 * crust; r = mix(r, 0.62 + 0.2 * sand.r, crust);
		c = mix(c, DUST_COLOR * (0.8 + 0.4 * sand.a), veil);
	}
	m *= 1.0 - veil; r = mix(r, 0.93, veil);
	c *= 1.0 - 0.45 * wet; r = mix(r, 0.14 + 0.12 * sand.r, wet); sp = mix(mix(0.5, 0.25, veil), 0.55, wet);
	slope = slope * (1.0 - 0.65 * max(veil * 0.8, wet)) + s_sand * 0.35 * crust * (1.0 - 0.6 * wet);

	ALBEDO = c;
	METALLIC = m;
	ROUGHNESS = clamp(r, 0.05, 1.0);
	SPECULAR = sp;
	AO = (1.0 - shade) * (1.0 - 0.75 * mask.b) * (1.0 - 0.45 * crust * (1.0 - sand.r)); AO_LIGHT_AFFECT = 0.3;
	vec3 base = NORMAL;
	if (has_normal) {
		vec3 t = texture(normal_tex, UV).xyz * 2.0 - 1.0;
		t.z = sqrt(max(0.0, 1.0 - dot(t.xy, t.xy)));
		base = normalize(TANGENT * t.x * (1.0 - veil * 0.5) + BINORMAL * t.y * (1.0 - veil * 0.5) + NORMAL * t.z);
	}
	vec3 lean = (VIEW_MATRIX * MODEL_MATRIX * vec4(dir_from_rest(slope - n * dot(slope, n)), 0.0)).xyz;
	NORMAL = normalize(base - lean);
}
