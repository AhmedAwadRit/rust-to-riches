// Shared by the materials of a car: tiling detail laid over the body in meters, and the arithmetic of bumps.
// Everything is measured on the car standing still with its doors closed ("rest"), so rust runs on across a door gap and
// does not swim when the door swings. BodySurface sets rest_x..z for every mesh; without it a mesh is its own rest.

instance uniform vec4 rest_x = vec4(1.0, 0.0, 0.0, 0.0);
instance uniform vec4 rest_y = vec4(0.0, 1.0, 0.0, 0.0);
instance uniform vec4 rest_z = vec4(0.0, 0.0, 1.0, 0.0);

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
struct Lay { vec2 uv1; vec2 dx1; vec2 dy1; vec2 uv2; vec2 dx2; vec2 dy2; vec2 share; ivec2 ax1; ivec2 ax2; };

vec2 pick(vec3 v, ivec2 i) { return vec2(v[i.x], v[i.y]); }

Lay lay_on(vec3 p, vec3 n, vec3 dx, vec3 dy) {
	vec3 a = abs(n);
	int ma = a.x > a.y && a.x > a.z ? 0 : (a.y > a.z ? 1 : 2);
	int mi = a.x < a.y && a.x < a.z ? 0 : (a.y < a.z ? 1 : 2);
	int me = 3 - ma - mi;
	Lay l;
	l.ax1 = ivec2((ma + 1) % 3, (ma + 2) % 3);
	l.ax2 = ivec2((me + 1) % 3, (me + 2) % 3);
	l.uv1 = pick(p, l.ax1); l.dx1 = pick(dx, l.ax1); l.dy1 = pick(dy, l.ax1);
	l.uv2 = pick(p, l.ax2); l.dx2 = pick(dx, l.ax2); l.dy2 = pick(dy, l.ax2);
	float second = smoothstep(0.52, 0.70, a[me] / max(a[ma], 1e-4) * 0.7071);
	l.share = vec2(1.0 - 0.5 * second, 0.5 * second);
	return l;
}

vec3 spread(vec2 v, ivec2 i) { vec3 r = vec3(0.0); r[i.x] = v.x; r[i.y] = v.y; return r; }

// The texture's four channels; `slope` gets the bumps in G and B as a direction on the body.
vec4 lay(sampler2D tex, Lay l, float tile, float steep, out vec3 slope) {
	float k = 1.0 / tile;
	vec4 t = textureGrad(tex, l.uv1 * k, l.dx1 * k, l.dy1 * k);
	slope = spread((t.gb - 0.5) * 2.0 * steep, l.ax1);
	if (l.share.y > 0.01) {
		vec4 u = textureGrad(tex, l.uv2 * k, l.dx2 * k, l.dy2 * k);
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
