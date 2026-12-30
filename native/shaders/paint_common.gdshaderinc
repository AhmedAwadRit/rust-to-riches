// Shared by the materials of a car: tiling detail laid over the body in meters, and the arithmetic of bumps.
// Everything is measured on the car standing still with its doors closed ("rest"), so rust runs on across a door gap and
// does not swim when the door swings. BodySurface sets rest_x..z for every mesh; without it a mesh is its own rest.

// A mesh with two of our materials has one set of instance numbers, so every name has the same place in all shaders:
// rest_x 0, rest_y 1, rest_z 2, dirt 3, wear 4, rain 5, lit 6, crack 7, wiper 8, middle 9.
instance uniform vec4 rest_x : instance_index(0) = vec4(1.0, 0.0, 0.0, 0.0);
instance uniform vec4 rest_y : instance_index(1) = vec4(0.0, 1.0, 0.0, 0.0);
instance uniform vec4 rest_z : instance_index(2) = vec4(0.0, 0.0, 1.0, 0.0);

// Real width of the tiles in meters, see tex/make_textures.py
const float RUST_TILE = 0.25;
const float PAINT_TILE = 0.25;
const float FINE_TILE = 0.12;
const float WATER_TILE = 0.12;
const float RUST_STEEP = 1.6;      // slope that 0 and 1 in the green and blue channel stand for
const float PEEL_STEEP = 0.25;
const float FINE_STEEP = 0.08;
const float WATER_STEEP = 1.2;

vec3 to_rest(vec3 p) { vec4 q = vec4(p, 1.0); return vec3(dot(rest_x, q), dot(rest_y, q), dot(rest_z, q)); }
vec3 dir_to_rest(vec3 d) { return vec3(dot(rest_x.xyz, d), dot(rest_y.xyz, d), dot(rest_z.xyz, d)); }
vec3 dir_from_rest(vec3 d) { return mat3(rest_x.xyz, rest_y.xyz, rest_z.xyz) * d; }

// A texture laid on the body from the side it faces most. Only where a surface turns away at 45 degrees a second look is needed.
// The mip level is worked out once for all textures, without anisotropy: fewer samples per pixel. What it saves was never measured under equal load.
struct Lay { vec2 uv1; vec2 uv2; vec2 share; vec2 lod; ivec2 ax1; ivec2 ax2; };

vec2 pick(vec3 v, ivec2 i) { return vec2(v[i.x], v[i.y]); }

// log2 of the pixel's footprint in meters. Seen from the side a pixel is long and thin: between its two widths, at most 1.5 levels sharper than the long one.
float footprint(vec2 dx, vec2 dy) {
	float a = dot(dx, dx), b = dot(dy, dy), across = abs(dx.x * dy.y - dx.y * dy.x);
	float far = max(max(a, b), 1e-14), near = max(across * across / far, 1e-16);
	return max(0.25 * log2(far * near), 0.5 * log2(far) - 1.5);
}

Lay lay_on(vec3 p, vec3 n, vec3 dx, vec3 dy) {
	vec3 a = abs(n);
	int ma = a.x > a.y && a.x > a.z ? 0 : (a.y > a.z ? 1 : 2);
	int mi = a.x < a.y && a.x < a.z ? 0 : (a.y < a.z ? 1 : 2);
	int me = 3 - ma - mi;
	Lay l;
	l.ax1 = ivec2((ma + 1) % 3, (ma + 2) % 3);
	l.ax2 = ivec2((me + 1) % 3, (me + 2) % 3);
	l.uv1 = pick(p, l.ax1); l.uv2 = pick(p, l.ax2);
	l.lod = vec2(footprint(pick(dx, l.ax1), pick(dy, l.ax1)), 0.0);
	float second = smoothstep(0.58, 0.70, a[me] / max(a[ma], 1e-4) * 0.7071);
	if (second > 0.02) l.lod.y = footprint(pick(dx, l.ax2), pick(dy, l.ax2));
	l.share = vec2(1.0 - 0.5 * second, 0.5 * second);
	return l;
}

vec3 spread(vec2 v, ivec2 i) { vec3 r = vec3(0.0); r[i.x] = v.x; r[i.y] = v.y; return r; }

// The texture's four channels; `slope` gets the bumps in G and B as a direction on the body.
vec4 lay(sampler2D tex, Lay l, float tile, float steep, out vec3 slope) {
	float k = 1.0 / tile, m = log2(float(textureSize(tex, 0).x) * k);
	vec4 t = textureLod(tex, l.uv1 * k, l.lod.x + m);
	slope = spread((t.gb - 0.5) * 2.0 * steep, l.ax1);
	if (l.share.y > 0.01) {
		vec4 u = textureLod(tex, l.uv2 * k, l.lod.y + m);
		slope = slope * l.share.x + spread((u.gb - 0.5) * 2.0 * steep, l.ax2) * l.share.y;
		t = t * l.share.x + u * l.share.y;
	}
	return t;
}

// Edge of a layer at 0.5, never sharper than a pixel.
float edge(float x, float at, float soft, out float steep) {
	float w = max(soft, fwidth(x) * 0.75);
	float t = clamp((x - at) / (2.0 * w) + 0.5, 0.0, 1.0);
	steep = 3.0 * t * (1.0 - t) / w;
	return t * t * (3.0 - 2.0 * t);
}

float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
vec3 linear(vec3 c) { return mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, vec3(lessThan(c, vec3(0.04045)))); }

// What settles on machinery in twenty years. Not a coat of dust: thin gray-brown dust only where a face looks up, and a dark film of oil and
// soot in the pockets, around joints and toward the bottom. What stands free, is touched or gets hot stays the metal or rubber it is.
// mask: 1 minus the model's vertex color (gathers dirt, gets oil, is shaded). Returns dust, film, wet oil.
const vec3 DUST_COLOR = vec3(0.105, 0.090, 0.071), FILM_COLOR = vec3(0.030, 0.0245, 0.019);
vec3 settles(vec3 n, vec3 mask, float dirt, float wide, float skin) {
	float up = smoothstep(0.35, 0.92, n.y), rough_edge = (wide - 0.5) * 0.55 + (skin - 0.5) * 0.35;
	float dust = clamp(dirt * up * (0.12 + 0.75 * mask.r + rough_edge * 0.6), 0.0, 0.62);
	float film = smoothstep(0.06, 0.60, dirt * (mask.r * mix(1.0, 0.40, up) + mask.g * 1.1 + mask.b * 0.35 + max(-n.y, 0.0) * 0.25 + 0.06) + rough_edge * dirt * 0.8) * 0.90;
	float wet = smoothstep(0.45, 0.90, mask.g * 1.35 + (wide - 0.5) * 0.4 * step(0.01, mask.g)) * smoothstep(0.0, 0.35, dirt);
	return vec3(dust * (1.0 - wet), film, wet);
}
