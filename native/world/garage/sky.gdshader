// October sky over the sea: haze at the horizon, thin torn cloud, a sun or a moon. Colors come from garage.gd.
shader_type sky;
render_mode use_half_res_pass;
uniform vec3 zenith : source_color = vec3(0.30, 0.46, 0.66);
uniform vec3 horizon : source_color = vec3(0.79, 0.85, 0.91);
uniform vec3 ground : source_color = vec3(0.24, 0.27, 0.28);
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.97, 0.92);
uniform float energy = 1.0;
uniform float cover : hint_range(0.0, 1.0) = 0.42;
uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform vec2 lid = vec2(0.0);      // clouds: how much of the sky is shut, how dark they are
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
float n(vec2 p) { return texture(noise_tex, p).a; }
void sky() {
	float y = EYEDIR.y; float up = clamp(y, 0.0, 1.0);
	vec3 c = mix(horizon, zenith, 1.0 - pow(1.0 - up, 3.2));
	float s = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
	c += LIGHT0_COLOR * (pow(s, 8.0) * 0.10 + pow(s, 90.0) * 0.22) * (1.0 - night);
	if (y > 0.015) {
		vec2 p = EYEDIR.xz / (y + 0.12) * 0.11 + vec2(0.13, 0.4);
		float d = n(p) * 0.55 + n(p * 2.7 + 0.3) * 0.28 + n(p * 7.1) * 0.17;
		float k = smoothstep(1.0 - cover - 0.08, 1.0 - cover + 0.26, d) * smoothstep(0.015, 0.20, y);
		float sh = clamp((n(p + LIGHT0_DIRECTION.xz * 0.018) - n(p)) * 5.0 + 0.62, 0.25, 1.0);
		c = mix(c, mix(horizon * 0.72, cloud_lit * 1.05, sh), k * 0.82);
	}
	if (lid.x > 0.0) {
		// Shut: one gray lid, brighter overhead than low down, with slow swells on its underside and, before rain, torn darker rags below it.
		vec2 p = EYEDIR.xz / (max(y, 0.0) + 0.22) * 0.05 + vec2(0.31, 0.12); float w = n(p) * 0.6 + n(p * 2.3 + 0.4) * 0.28 + n(p * 5.9) * 0.12, rag = smoothstep(0.52, 0.80, n(p * 1.7 + vec2(0.6, 0.1)) * 0.7 + n(p * 6.3 + 0.2) * 0.3);
		vec3 g = horizon * mix(0.80, 1.06, sqrt(up)) * (1.0 + (w - 0.5) * mix(0.34, 0.75, lid.y) * smoothstep(0.0, 0.25, y)); g *= 1.0 - 0.34 * lid.y * rag * smoothstep(0.02, 0.22, y);
		c = mix(c, g, smoothstep(0.30, 0.80, lid.x + (w - 0.5) * 0.5 * (1.0 - lid.x)));
	}
	if (y < 0.0) c = mix(horizon * 0.92, ground, smoothstep(0.0, -0.12, y));
	if (!AT_CUBEMAP_PASS && !AT_HALF_RES_PASS && LIGHT0_ENABLED && lid.x < 0.8) {
		c += LIGHT0_COLOR * smoothstep(0.99994, 0.99998, dot(EYEDIR, LIGHT0_DIRECTION)) * mix(12.0, 2.0, night);
		if (night > 0.3 && y > 0.05) { vec2 q = EYEDIR.xz / (y + 0.4) * 60.0; vec2 f = floor(q); float h = fract(sin(dot(f, vec2(12.99, 78.23))) * 43758.5); if (h > 0.985) c += vec3(0.5) * smoothstep(0.18, 0.0, length(fract(q) - 0.5)) * night * h; }
	}
	c *= energy;
	if (lid.x > 0.0 && night > 0.0 && y > -0.12) c += vec3(1.0, 0.75, 0.55) * 0.026 * night * lid.x * mix(1.0, 0.45, up) * (0.72 + 0.56 * n(EYEDIR.xz / (max(y, 0.0) + 0.22) * 0.05 + vec2(0.31, 0.12))); // clouds hold the light of the street lamps
	COLOR = c;
}
