shader_type spatial;
render_mode cull_back, diffuse_burley;
// What an old gasket leaves behind: islands of paper and glue that get smaller while you scrape.

uniform float left = 1.0;
uniform vec3 paper : source_color = vec3(0.20, 0.17, 0.13);
uniform vec3 glue : source_color = vec3(0.34, 0.24, 0.13);
uniform float grain = 95.0; // islands per meter

varying vec3 spot;

float hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	spot = VERTEX;
	VERTEX += NORMAL * 0.00012;
}

void fragment() {
	float n = noise(spot * grain) * 0.62 + noise(spot * grain * 3.1) * 0.26 + noise(spot * grain * 9.0) * 0.12;
	// Noise keeps to the middle, so spread it before comparing.
	float x = smoothstep(0.22, 0.78, n);
	if (x > left) {
		discard;
	}
	float edge = smoothstep(left - 0.12, left, x);
	ALBEDO = mix(paper, glue, edge) * (0.75 + 0.5 * noise(spot * 420.0));
	ROUGHNESS = 0.92 - edge * 0.25;
	SPECULAR = 0.3;
}
