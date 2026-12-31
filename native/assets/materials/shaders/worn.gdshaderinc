// Shared by every worn material. UV is in meters, UV2.x is how much of an edge a spot is, UV2.y how open it is to the air
// (0 = crevice), COLOR is the paint color in sRGB. The Blender kit in art/garage/kit.py writes all three.
group_uniforms base;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D grunge_tex : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform vec3 albedo : source_color = vec3(1.0);
uniform float gain = 1.0;
uniform float size_m = 1.0;
uniform float normal_depth : hint_range(0.0, 3.0) = 1.0;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform float rough_mul = 1.0;
uniform float rough_add = 0.0;
uniform float specular : hint_range(0.0, 1.0) = 0.5;
group_uniforms wear;
uniform float edge_wear : hint_range(0.0, 1.5) = 0.4;
uniform float face_wear : hint_range(0.0, 1.0) = 0.0;
uniform vec3 under_albedo : source_color = vec3(0.35, 0.34, 0.33);
uniform float under_metallic : hint_range(0.0, 1.0) = 0.7;
uniform float under_rough : hint_range(0.0, 1.0) = 0.5;
uniform float scratches : hint_range(0.0, 1.0) = 0.2;
group_uniforms dirt;
uniform float grime : hint_range(0.0, 1.5) = 0.6;
uniform vec3 grime_color : source_color = vec3(0.10, 0.085, 0.07);
uniform float dust : hint_range(0.0, 1.0) = 0.25;
uniform vec3 dust_color : source_color = vec3(0.42, 0.39, 0.34);

#ifdef THIN
// Sheet metal is thinner than a shadow map can tell apart, so the side turned away from the sun is kept dark here.
// sun_dir points to the sun, garage.gd sets it. slats: the side is the one the camera stands on.
uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);
uniform bool slats = false;
#endif

#include "outside.gdshaderinc"

varying vec3 w_normal;
varying vec3 w_pos;

vec3 to_lin(vec3 c) { return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }

void vertex() {
	w_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
#ifdef THIN
	{
		vec3 n = FRONT_FACING ? w_normal : -w_normal;
		vec3 flat_n = abs(n.y) > 0.75 ? normalize(vec3(0.0, n.y, n.z)) : (abs(n.x) > abs(n.z) ? vec3(sign(n.x), 0.0, 0.0) : vec3(0.0, 0.0, sign(n.z)));
		if (slats) flat_n = vec3(0.0, 0.0, CAMERA_POSITION_WORLD.z > w_pos.z ? 1.0 : -1.0);
		float away = dot(n, sun_dir);
		if (dot(flat_n, sun_dir) < 0.0 && away > -0.3) NORMAL = normalize((VIEW_MATRIX * vec4(n - sun_dir * (away + 0.3), 0.0)).xyz);
	}
	{
		// From far away a wave of the sheet is smaller than a pixel and shimmers in rings. Its middle direction takes over there.
		float px = length(fwidth(w_pos));
		float even = slats ? 0.0 : smoothstep(0.010, 0.036, px);
		if (even > 0.0) {
			vec3 n = FRONT_FACING ? w_normal : -w_normal;
			vec3 mean_n = abs(n.y) > 0.75 ? normalize(vec3(0.0, n.y, n.z)) : (abs(n.x) > abs(n.z) ? vec3(sign(n.x), 0.0, 0.0) : vec3(0.0, 0.0, sign(n.z)));
			NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(mean_n, 0.0)).xyz, even));
		}
	}
#endif
	vec2 uv = UV / size_m;
	vec4 g = texture(grunge_tex, UV * 0.8 + fract(NODE_POSITION_WORLD.xz * 0.37));
	vec3 orm = texture(orm_tex, uv).rgb;
	vec3 col = texture(albedo_tex, uv).rgb * albedo * gain * to_lin(COLOR.rgb) * mix(0.86, 1.1, g.a);
	float rough = clamp(orm.g * rough_mul + rough_add + (g.r - 0.5) * 0.12, 0.05, 1.0);
	float metal = metallic * orm.b;
	float open = clamp(UV2.y, 0.0, 1.0);
	float bare = smoothstep(g.r - 0.07, g.r + 0.07, UV2.x * edge_wear + face_wear * g.a * 0.9);
	bare = max(bare, step(0.001, scratches) * smoothstep(1.0 - scratches * 0.8, 1.05 - scratches * 0.4, g.b));
	col = mix(col, under_albedo * mix(0.75, 1.2, g.a), bare);
	metal = mix(metal, under_metallic, bare);
	rough = mix(rough, under_rough, bare);
	float d = clamp(grime * ((1.0 - open) * 1.25 + (g.g - 0.55) * 0.35), 0.0, 0.92);
	col = mix(col, grime_color, d);
	metal *= 1.0 - d;
	rough = mix(rough, 0.85, d);
	float up = (FRONT_FACING ? w_normal.y : -w_normal.y);
	float du = dust * smoothstep(0.55, 0.95, up) * mix(0.45, 1.0, g.r);
	col = mix(col, dust_color, du);
	metal *= 1.0 - du;
	rough = mix(rough, 0.95, du);
	ALBEDO = col;
	METALLIC = metal;
	ROUGHNESS = rough;
	SPECULAR = specular;
	NORMAL_MAP = texture(normal_tex, uv).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	AO = mix(0.35, 1.0, open) * orm.r;
	AO_LIGHT_AFFECT = 0.35;
	if (out_light.g > 0.0) EMISSION = col * (1.0 - 0.45 * metal) * AO * out_light * outside(w_pos, FRONT_FACING ? w_normal : -w_normal);
}
