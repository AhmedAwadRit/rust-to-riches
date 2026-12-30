// Chain link: wire 3 mm, holes 50 mm. Far away it fades to a thin veil instead of flickering.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;
void fragment() {
	vec2 p = UV * 10.0; vec2 q = vec2(p.x + p.y, p.x - p.y) * 0.7071; vec2 w = fwidth(q); vec2 e = abs(fract(q) - 0.5); float line = 0.045; vec2 k = smoothstep(vec2(line) + w * 0.8, vec2(line) - w * 0.2, 0.5 - e); float a = max(k.x, k.y); float far = smoothstep(0.25, 0.8, max(w.x, w.y));
	ALBEDO = vec3(0.33, 0.34, 0.34); METALLIC = 0.6; ROUGHNESS = 0.5; ALPHA = mix(a, 0.16, far); 
}
