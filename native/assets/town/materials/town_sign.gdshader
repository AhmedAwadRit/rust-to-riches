// Lettering: one sheet for the whole town. UV2.y: 0 not lit, 1..2 a light box.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back;
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
#include "res://assets/town/materials/lamps.gdshaderinc"
varying vec3 v_world; varying float v_lit; varying float v_sea;
void vertex() { v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_lit = UV2.y; v_sea = max(normalize(mat3(MODEL_MATRIX) * NORMAL).z, 0.0); }
void fragment() {
	vec4 a = texture(sheet, UV); vec4 g = texture(noise_tex, v_world.xy * 0.21 + v_world.zz * vec2(0.21, 0.0)); vec3 c = a.rgb * pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)); float grey = dot(c, vec3(0.3, 0.6, 0.1));
	c = mix(c, vec3(grey) * 0.9 + 0.05, 0.22 * v_sea); c *= 0.88 + 0.2 * g.g; ALBEDO = c; ROUGHNESS = mix(0.42, 0.75, g.r); SPECULAR = 0.4; ALPHA = a.a;
	EMISSION = c * town_night(v_world, CAMERA_POSITION_WORLD, 0.0);
	if (v_lit > 0.5) { float on = smoothstep(0.0, 0.05, night - (v_lit - 1.0) * 0.9); EMISSION += c * c * 2.6 * on; }
}
