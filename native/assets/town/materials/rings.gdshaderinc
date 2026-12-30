// Rain on standing water: every drop leaves a ring that runs outward and fades. Comes back as a slope along x and z.
uniform float rain : hint_range(0.0, 1.0) = 0.0;
vec2 rings(vec2 w, vec2 dx, vec2 dy) {
	float px = length(dx) + length(dy); if (px > 0.07) return vec2(0.0);      // from about 15 m on they are smaller than a pixel
	vec2 s = vec2(0.0);
	for (int i = 0; i < 3; i++) {
		vec2 q = w * (3.3 + 1.4 * float(i)) + vec2(0.37, 0.71) * float(i), c = floor(q); float h = fract(sin(dot(c, vec2(127.1, 311.7)) + float(i) * 3.7) * 43758.5453);
		float t = TIME * (1.4 + h) + h * 9.0, n = floor(t), f = t - n; vec2 o = 0.30 + 0.40 * fract(sin(vec2(h + n * 0.371, h * 1.7 + n * 0.733) * vec2(91.7, 57.3)) * 4375.5453);
		vec2 d = q - c - o; float r = length(d), a = r - f * 0.30; s += d / max(r, 0.002) * sin(a * 75.0) * exp(-a * a * 800.0) * (1.0 - f) * step(fract(h * 7.7 + n * 0.417), rain * 0.9);
	}
	return s * 0.30 * smoothstep(0.07, 0.02, px);
}
