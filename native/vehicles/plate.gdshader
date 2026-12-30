shader_type spatial;
// One license plate, any number: eight places, each picks a letter from the strip. The letters are pressed, so they catch light at their rims.
uniform sampler2D blank : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D glyphs : filter_linear_mipmap_anisotropic;
uniform int letters[8];                 // index into the strip, 30 is empty
uniform float dirt : hint_range(0.0, 1.0) = 0.3;
const float LEFT = 0.115;               // where the first place starts, of the width
const float STEP = 0.107;
const vec2 CELL = vec2(1.0 / 16.0, 0.5);

float ink(vec2 uv) {
	float x = (uv.x - LEFT) / STEP;
	int i = int(floor(x));
	if (i < 0 || i > 7) { return 0.0; }
	float y = (uv.y - 0.5) * 0.96 + 0.5;
	if (y < 0.02 || y > 0.98) { return 0.0; }
	int g = letters[i];
	vec2 at = (vec2(float(g % 16), float(g / 16)) + vec2(clamp(fract(x), 0.02, 0.98), y)) * CELL;
	vec2 px = uv / vec2(STEP, 1.0) * CELL;
	return textureGrad(glyphs, at, dFdx(px), dFdy(px)).r;
}

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }

void fragment() {
	float k = ink(UV);
	vec2 e = vec2(0.003, 0.012);
	vec2 rise = vec2(ink(UV + vec2(e.x, 0.0)) - ink(UV - vec2(e.x, 0.0)), ink(UV + vec2(0.0, e.y)) - ink(UV - vec2(0.0, e.y)));
	NORMAL = normalize(NORMAL - TANGENT * rise.x * 0.35 + BINORMAL * rise.y * 0.35);
	vec3 c = mix(texture(blank, UV).rgb, vec3(0.012, 0.013, 0.016), k);
	float d = dirt * smoothstep(0.25, 0.85, noise(UV * vec2(9.0, 3.0)) * 0.7 + noise(UV * vec2(47.0, 15.0)) * 0.3 + UV.y * 0.25);
	ALBEDO = mix(c, vec3(0.16, 0.13, 0.1), d * 0.75);
	ROUGHNESS = mix(0.38, 0.92, d);
	SPECULAR = 0.5;
}
