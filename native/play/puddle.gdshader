shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;
// What a car leaves on the ground: a wet middle you can see the lamp in, a stain that has crept further into the concrete, and a few single drops.
uniform vec4 tint : source_color = vec4(0.02, 0.016, 0.012, 1.0);
uniform float wet : hint_range(0.0, 1.0) = 0.9;      // how much covers the ground: oil nearly all of it, coolant is see-through
uniform float stain : hint_range(0.0, 1.0) = 0.6;
uniform float reach : hint_range(0.0, 1.0) = 0.7;    // how far it has got, of the whole patch
uniform float seed = 0.0;
varying vec2 at;

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21) + seed * 0.137); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) { return noise(p) * 0.55 + noise(p * 2.1 + 7.3) * 0.28 + noise(p * 4.3 + 1.9) * 0.17; }

// Above 0 inside the liquid. It runs downhill, so it is longer than it is wide.
float pool(vec2 p) {
	float d = reach * 0.62 - length(p * vec2(1.15, 0.86)) + (fbm(p * 2.6 + seed) - 0.5) * 0.52;
	for (int i = 0; i < 9; i++) {
		float k = float(i);
		vec2 c = vec2(hash(vec2(k, 1.7)), hash(vec2(k, 9.1))) * 2.0 - 1.0;
		float r = 0.018 + 0.05 * hash(vec2(k, 4.4));
		d = max(d, (r * reach - length(p - c * (0.35 + 0.45 * reach))) * 1.6);
	}
	return d;
}

void vertex() { at = UV * 2.0 - 1.0; }

void fragment() {
	float d = pool(at);
	float e = 0.012;
	float in_pool = smoothstep(0.0, 0.02, d);
	float crept = smoothstep(-0.16, 0.05, d + (fbm(at * 9.0) - 0.5) * 0.12) * stain;
	// The skin of the liquid curves down at its rim, and that is what makes it look wet.
	vec2 slope = vec2(pool(at + vec2(e, 0.0)) - d, pool(at + vec2(0.0, e)) - d) / e;
	float rim = in_pool * (1.0 - smoothstep(0.02, 0.1, d));
	vec3 n = normalize(vec3(-slope.x * rim * 0.55, 1.0, -slope.y * rim * 0.55));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float deep = smoothstep(0.0, 0.3, d);
	ALBEDO = mix(tint.rgb * 0.8, tint.rgb, deep);
	ROUGHNESS = mix(0.82, 0.045, in_pool);
	SPECULAR = mix(0.25, 0.6, in_pool);
	float edge = 1.0 - smoothstep(0.9, 1.0, max(abs(at.x), abs(at.y)));
	ALPHA = max(crept * 0.62, in_pool * mix(wet * 0.75, wet, deep)) * edge;
}
