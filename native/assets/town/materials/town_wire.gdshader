// Wires, ropes and spokes. Never thinner than a pixel: what is thinner fades instead of breaking into dashes.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;
varying float v_cover;
void vertex() { // UV2.y: radius in meters
	float d = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); float px = d * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y); float r = max(UV2.y, 0.0005); float want = max(r, px * 0.6);
	v_cover = r / want; VERTEX += NORMAL * (want - r);
}
void fragment() { ALBEDO = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)); ROUGHNESS = 0.7; SPECULAR = 0.3; ALPHA = clamp(pow(v_cover, 0.8), 0.0, 1.0); }
