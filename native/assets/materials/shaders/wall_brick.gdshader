// Brick with up to two bands of old paint. The paint sits in the hollows and is gone from the faces that get knocked.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grunge_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float size_m = 1.4;
uniform float painted : hint_range(0.0, 1.0) = 1.0;
uniform vec3 paint_low : source_color = vec3(0.26, 0.36, 0.31);
uniform vec3 paint_high : source_color = vec3(0.72, 0.69, 0.60);
uniform float band_y = 0.92;
uniform float paint_loss : hint_range(0.0, 1.0) = 0.35;
uniform vec3 grime_color : source_color = vec3(0.09, 0.08, 0.065);
uniform float grime : hint_range(0.0, 1.5) = 0.8;
#include "outside.gdshaderinc"
varying vec3 w_pos; varying vec3 w_normal;
void vertex() { w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; w_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec2 uv = UV / size_m;
	vec3 b = texture(albedo_tex, uv).rgb; vec3 orm = texture(orm_tex, uv).rgb;
	vec4 g = texture(grunge_tex, UV * 0.31); vec4 g2 = texture(grunge_tex, UV * 1.37 + 0.31);
	float open = clamp(UV2.y, 0.0, 1.0);
	b *= mix(0.72, 1.15, g.a);
	float line = smoothstep(band_y - 0.004, band_y + 0.004, w_pos.y + (g2.a - 0.5) * 0.012);
	vec3 p = mix(paint_low, paint_high, line);
	float stripe = smoothstep(0.018, 0.013, abs(w_pos.y - band_y - 0.02 + (g2.a - 0.5) * 0.006)); p = mix(p, vec3(0.06, 0.07, 0.065), stripe);
	p *= mix(0.80, 1.10, g.a) * mix(0.93, 1.05, g2.r);
	float low = smoothstep(0.55, 0.0, w_pos.y);
	float loss = paint_loss * (0.35 + low * 0.55 + g.a * 0.45) + UV2.x * 0.35;
	float gone = smoothstep(g2.r * 0.62 + g.r * 0.38 - 0.05, g2.r * 0.62 + g.r * 0.38 + 0.05, loss);
	float pa = painted * (1.0 - gone);
	vec3 col = mix(b, p, pa);
	float rough = mix(orm.g, 0.48 + g2.r * 0.2, pa);
	float splash = low * low * (0.55 + g.g * 0.6) + smoothstep(0.45, 0.95, g.g) * 0.28;
	float d = clamp(grime * ((1.0 - open) * 0.9 + splash * 0.75), 0.0, 0.9);
	col = mix(col, grime_color, d);
	ALBEDO = col; ROUGHNESS = mix(rough, 0.92, d); SPECULAR = 0.4; METALLIC = 0.0;
	NORMAL_MAP = texture(normal_tex, uv).rgb; NORMAL_MAP_DEPTH = mix(1.1, 0.75, pa);
	AO = mix(0.4, 1.0, open) * mix(orm.r, 1.0, pa * 0.4); AO_LIGHT_AFFECT = 0.3;
	if (out_light.g > 0.0) EMISSION = col * AO * out_light * outside(w_pos, w_normal);
}
