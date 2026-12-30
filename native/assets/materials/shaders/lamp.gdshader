// A tube or a bulb. `on` belongs to each lamp, so switching or flickering one never touches a material or a shadow map.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, shadows_disabled;
uniform vec3 glass : source_color = vec3(0.72, 0.74, 0.72);
uniform vec3 light : source_color = vec3(0.90, 0.96, 0.94);
uniform float energy = 6.0;
instance uniform float on : hint_range(0.0, 1.0) = 1.0;
void fragment() {
	float rim = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 0.6);
	ALBEDO = glass * mix(1.0, 0.3, on); ROUGHNESS = 0.25; SPECULAR = 0.5;
	EMISSION = light * energy * on * mix(0.55, 1.0, rim);
}
