// The country behind the town: a painted map of its fields (art/town/farland.py), grain from the noise, the haze does the rest.
shader_type spatial;
uniform sampler2D land : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray ground_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 area = vec4(-1024.0, -960.0, 2048.0, 1088.0); // x, z, width, depth: the same as in farland.py
varying vec3 v_world;
void vertex() { v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = v_world.xz; vec3 c = texture(land, (p - area.xy) / area.zw).rgb;
	float a = texture(noise_tex, p * 0.0061).r, b = texture(noise_tex, p * 0.047).g, d = texture(noise_tex, p * 0.31).r;
	float near = smoothstep(210.0, 60.0, -VERTEX.z); // the town's own grass, as far as it can be told from paint
	if (near > 0.0) { vec3 k = vec3(0.3, 0.6, 0.1); float g = mix(dot(texture(ground_tex, vec3(p / 2.3, 4.0)).rgb, k) / 0.109, dot(texture(ground_tex, vec3(p / 2.0, 5.0)).rgb, k) / 0.218, smoothstep(0.42, 0.62, b)); c *= mix(1.0, 0.3 + 0.7 * g, near); }
	ALBEDO = c * (0.72 + 0.24 * a + 0.20 * b + 0.18 * d); ROUGHNESS = 0.96; SPECULAR = 0.18;
}
