shader_type spatial;
render_mode cull_disabled;
// Beards and cropped hair: several thin layers over the skin. UV2: x how far out this layer is, y how thick the hair grows here.
uniform sampler2D map : filter_linear_mipmap, repeat_enable;
uniform vec3 color : source_color = vec3(0.12, 0.08, 0.05);
uniform float grey : hint_range(0.0, 1.0) = 0.0;
uniform vec2 scale = vec2(11.0, 12.0);

void fragment() {
	vec4 t = texture(map, UV * scale);
	vec3 c = mix(color, vec3(0.62, 0.60, 0.57), step(1.0 - grey, t.b));
	ALBEDO = c * (0.35 + 0.75 * UV2.x) * (0.7 + 0.8 * t.r);
	float grow = smoothstep(0.0, 0.55, UV2.y);
	ALPHA = step(0.12 + UV2.x * 0.62 + (1.0 - grow) * 0.75, t.a);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.62;
	SPECULAR = 0.25;
	AO = 0.45 + 0.55 * UV2.x;
}
