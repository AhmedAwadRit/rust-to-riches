#[versions]
pad = "#define PAD";
tiles = "#define TILES";
score = "#define SCORE";
cut = "#define CUT";
generate = "#define GENERATE";
cull = "#define CULL";
brush = "#define BRUSH";
whole = "#define WHOLE";
measure = "#define MEASURE";
sum = "#define SUM";
mip = "#define MIP";
pack = "#define PACK";
unpack = "#define UNPACK";

#[compute]
#version 450
#VERSION_DEFINES
#include "common.glslinc"

#if defined(TILES) || defined(CULL) || defined(MEASURE)
layout(local_size_x = 64) in;
#elif defined(SUM)
layout(local_size_x = 16) in;
#elif defined(CUT)
layout(local_size_x = 1) in;
#else
layout(local_size_x = 8, local_size_y = 8) in;
#endif

#if defined(MIP)
// ---------------------------------------------------------------- smaller copies, so nothing shimmers from far away
layout(set = 0, binding = 0, rgba8) uniform restrict readonly image2D from_map[3];
layout(set = 0, binding = 1, rgba8) uniform restrict writeonly image2D to_map[3];
layout(set = 0, binding = 2, std430) restrict readonly buffer List { uint args[16]; uint tile[]; } list;
layout(push_constant, std430) uniform Push { ivec2 size; int side; int across; } push;  // side: texels of this level per tile, 0 = do it all
void main() {
	ivec2 t = ivec2(gl_GlobalInvocationID.xy);
	if (push.side > 0) {
		int n = push.side / 8, each = n * n, g = int(gl_WorkGroupID.x), tile = int(list.tile[g / each]), sub = g % each;
		t = ivec2(tile % push.across, tile / push.across) * push.side + ivec2(sub % n, sub / n) * 8 + ivec2(gl_LocalInvocationID.xy);
	}
	if (any(greaterThanEqual(t, push.size))) return;
	for (int i = 0; i < 3; i++) {
		ivec2 s = t * 2;
		vec4 v = imageLoad(from_map[i], s) + imageLoad(from_map[i], s + ivec2(1, 0)) + imageLoad(from_map[i], s + ivec2(0, 1)) + imageLoad(from_map[i], s + ivec2(1, 1));
		imageStore(to_map[i], t, v * 0.25);
	}
}

#elif defined(PAD)
// ---------------------------------------------------------------- texels just outside an island copy its edge
layout(set = 0, binding = 0, rgba16) uniform restrict readonly image2D at_in;
layout(set = 0, binding = 1, rgba8) uniform restrict readonly image2D normal_in;
layout(set = 0, binding = 2, rgba16) uniform restrict writeonly image2D at_out;
layout(set = 0, binding = 3, rgba8) uniform restrict writeonly image2D normal_out;
void main() {
	ivec2 t = ivec2(gl_GlobalInvocationID.xy), size = imageSize(at_in);
	vec4 a = imageLoad(at_in, t), n = imageLoad(normal_in, t);
	if (n.a > 0.998) {
		int best = 1000;
		for (int y = -6; y <= 6; y++) for (int x = -6; x <= 6; x++) {
			ivec2 q = t + ivec2(x, y);
			int d = x * x + y * y;
			if (d >= best || any(lessThan(q, ivec2(0))) || any(greaterThanEqual(q, size))) continue;
			vec4 m = imageLoad(normal_in, q);
			if (m.a > 0.998) continue;
			best = d; n = m; a = vec4(imageLoad(at_in, q).xyz, 0.0);   // no area: it is painted along, never counted
		}
	}
	imageStore(at_out, t, a);
	imageStore(normal_out, t, n);
}

#else
layout(set = 0, binding = 0, rgba16) uniform restrict readonly image2D at_map;
layout(set = 0, binding = 1, rgba8) uniform restrict readonly image2D normal_map;
layout(set = 0, binding = 2, rgba8) uniform restrict image2D map_a;
layout(set = 0, binding = 3, rgba8) uniform restrict image2D map_b;
layout(set = 0, binding = 4, rgba8) uniform restrict image2D map_c;
layout(set = 0, binding = 5, std430) restrict buffer Work { float cut[16]; uint stroke[16]; uint hist[4096]; } work;
layout(set = 0, binding = 6, std430) restrict buffer Balls { vec4 ball[]; } balls;         // center and radius of every tile, radius below 0: empty
layout(set = 0, binding = 7, std430) restrict buffer List { uint args[16]; uint tile[]; } list;
layout(set = 0, binding = 8, std140) uniform Params {
	vec4 low;     // corner of the car's box, area that 1.0 in at_map.w stands for
	vec4 size;    // size of the box, texels across
	vec4 car;     // rust level, cover, dirt, age 0..1
	vec4 axles;   // forward position of the front and rear axle, wheel radius, radius of the wheel arch
	vec4 shape;   // sill height, forward position of the nose and of the tail, height of the roof
	vec4 more;    // width, masks are there, tools: how much of the job to do, everything
	vec4 paint;   // color of new paint, gloss a spray gun can reach
	vec4 orig;    // color the car came in
	vec4 odd;     // color of the odd panel
	vec4 share;   // parts of the body: rusty, bare, primed, freshly painted
	ivec4 num;    // seed, odd panel or -1, what to do, count of tiles
} P;
layout(set = 0, binding = 9, rg32f) uniform restrict image2D score_map;
layout(set = 0, binding = 10, std430) restrict buffer Sums { uint dirty[4096]; float part[]; } sums;
layout(set = 0, binding = 11, std430) restrict buffer Total { float total[16]; } result;
layout(set = 0, binding = 12) uniform sampler2D masks;     // R where rust starts, G where dirt gathers. B is not read: BodyLayout finds out what is in reach

#define SIZE int(P.size.w)
#define ACROSS (SIZE / TILE)

vec3 rest_at(vec4 a) { return P.low.xyz + a.xyz * P.size.xyz; }
// The rules think in the prototype's axes: x forward, y up, z to the side.
vec3 car_axes(vec3 p) { return vec3(-p.z, p.y, p.x); }
State load_state(ivec2 t) { return unpack(imageLoad(map_a, t), imageLoad(map_b, t), imageLoad(map_c, t)); }
void save_state(ivec2 t, State s) { imageStore(map_a, t, pack_a(s)); imageStore(map_b, t, pack_b(s)); imageStore(map_c, t, pack_c(s)); }
float near_color(vec3 a, vec3 b) { return clamp(length(a - b) * 6.0, 0.0, 1.0); }  // 0 same, 1 clearly another color
bool is_fresh(State s) { return s.coat > 0.5 && near_color(s.color, P.paint.rgb) < 0.5; }
int part_of(vec4 n) { return int(n.a * 255.0 + 0.5) & 127; }

#if defined(TILES)
// ---------------------------------------------------------------- a ball around every tile: strokes skip what they cannot reach
void main() {
	int k = int(gl_GlobalInvocationID.x);
	if (k >= P.num.w) return;
	ivec2 o = ivec2(k % ACROSS, k / ACROSS) * TILE;
	vec3 lo = vec3(1e9), hi = vec3(-1e9);
	for (int y = 0; y < TILE; y++) for (int x = 0; x < TILE; x++) {
		if (imageLoad(normal_map, o + ivec2(x, y)).a > 0.998) continue;
		vec3 p = rest_at(imageLoad(at_map, o + ivec2(x, y)));
		lo = min(lo, p); hi = max(hi, p);
	}
	balls.ball[k] = lo.x > hi.x ? vec4(0.0, 0.0, 0.0, -1.0) : vec4((lo + hi) * 0.5, length(hi - lo) * 0.5 + 1e-4);
	sums.dirty[k] = 1;
}

#elif defined(SCORE)
// ---------------------------------------------------------------- how likely every texel is to rust, and how much area scores what
void main() {
	ivec2 t = ivec2(gl_GlobalInvocationID.xy);
	vec4 n = imageLoad(normal_map, t), a = imageLoad(at_map, t);
	float area = a.w * P.low.w, value, lo = -0.2, hi = 2.6;
	if (n.a > 0.998) return;
	State s;
	int stage = P.num.z;
	if (stage == 0) {
		vec3 p = car_axes(rest_at(a));
		int seed = P.num.x;
		float arch = max(bump(length(p.xy - vec2(P.axles.x, P.axles.z)) - P.axles.w, 0.1), bump(length(p.xy - vec2(P.axles.y, P.axles.z)) - P.axles.w, 0.13) * 1.1);
		float sill = bump(p.y - P.shape.x, 0.13), nose = bump(p.x - P.shape.y, 0.14) * 0.45, tail = bump(p.x - P.shape.z, 0.16) * 0.7;
		float roofline = p.y > P.shape.w - 0.09 ? bump(abs(p.z) - P.more.x * 0.36, 0.05) * 0.35 : 0.0;
		float place = max(max(max(arch, sill), max(nose, tail)), roofline);
		if (P.more.y > 0.5) place = max(place * 0.55, textureLod(masks, (vec2(t) + 0.5) / P.size.w, 0.0).r * 1.1);
		float big = noise3(p * 2.6, seed), mid = noise3(p * 7.0, seed + 1), fine = noise3(p * 21.0, seed + 2);
		float grit = noise3(p * 70.0, seed + 4) - 0.5;
		value = place * 0.75 + big * 0.7 + mid * 0.45 + fine * 0.28 + grit * 0.10;
		imageStore(score_map, t, vec4(value, noise3(p * 1.3 + vec3(40.0, 0.0, 0.0), seed + 3) + fine * 0.05, 0.0, 0.0));
	} else if (stage == 1) {
		vec2 v = imageLoad(score_map, t).rg;
		if (v.r <= work.cut[0]) return;
		value = v.g;
	} else {           // who the paid helper gets to first: from the nose backwards
		value = car_axes(rest_at(a)).x; lo = P.shape.z - 0.3; hi = P.shape.y + 0.3;
		s = load_state(t);
		int tool = P.num.y;
		bool all = P.more.w > 0.5, rusty = s.rust > SHOW && !covered(s);
		float need = tool == 0 ? s.dirt : tool == 1 ? (rusty ? 0.25 + s.rust : 0.0) : tool == 2 ? (is_bare(s) && (s.rust <= SHOW || s.filler > 0.5) ? 1.0 : 0.0)
			: all ? (is_fresh(s) ? 0.0 : 1.0) : (rusty || is_bare(s) || is_primer(s) || (part_of(n) == P.num.x && s.old > 0.5 && !is_fresh(s)) ? 1.0 : 0.0);
		area *= need;
	}
	if (int(n.a * 255.0 + 0.5) > 127) return;                       // out of reach: rusts along, never counted
	atomicAdd(work.hist[clamp(int((value - lo) / (hi - lo) * 4096.0), 0, 4095)], uint(area * 1e7 + 0.5));
}

#elif defined(CUT)
// ---------------------------------------------------------------- the score that separates the worst 8 % of the area from the rest
void main() {
	int stage = P.num.z;
	float lo = stage == 2 ? P.shape.z - 0.3 : -0.2, hi = stage == 2 ? P.shape.y + 0.3 : 2.6, all = 0.0;
	for (int i = 0; i < 4096; i++) all += float(work.hist[i]);
	vec4 want = stage == 0 ? P.share : stage == 1 ? vec4(P.car.y, 0.0, 0.0, 0.0) : vec4(P.more.z, 0.0, 0.0, 0.0);
	float seen = 0.0, goal = 0.0;
	int k = 4096;
	for (int w = 0; w < (stage == 0 ? 4 : 1); w++) {
		float value = 9.0;
		goal += want[w] * all;
		if (goal > 0.0) {
			while (k > 0 && seen + float(work.hist[k - 1]) < goal) { k--; seen += float(work.hist[k]); }
			float part = k > 0 && work.hist[k - 1] > 0 ? (goal - seen) / float(work.hist[k - 1]) : 0.0;
			value = lo + (float(k) - part) / 4096.0 * (hi - lo);
			if (stage == 2 && want.x >= 0.9999) value = -1e9;
		}
		work.cut[stage == 0 ? w : stage + 3] = value;
	}
	work.cut[8] = all * 1e-7;
	for (int i = 0; i < 4096; i++) work.hist[i] = 0;
}

#elif defined(GENERATE)
// ---------------------------------------------------------------- a car as it was found
float drips(vec3 p, int seed) {
	// Rust water runs down from rust. Look at what is above.
	float sum = 0.0;
	for (int i = 1; i <= 7; i++) {
		vec3 q = p + vec3(0.0, float(i) * 0.022, 0.0);
		float arch = bump(length(q.xy - vec2(P.axles.y, P.axles.z)) - P.axles.w, 0.13) * 1.1, sill = bump(q.y - P.shape.x, 0.13), tail = bump(q.x - P.shape.z, 0.16) * 0.7;
		float place = max(max(arch, sill), tail);
		if (P.more.y > 0.5) place *= 0.55;
		float v = place * 0.75 + noise3(q * 2.6, seed) * 0.7 + noise3(q * 7.0, seed + 1) * 0.45 + noise3(q * 21.0, seed + 2) * 0.28;
		sum += smoothstep(-0.02, 0.05, v - work.cut[0]) * (1.0 - float(i) / 8.0);
	}
	return clamp(sum * 0.4, 0.0, 1.0);
}
void main() {
	ivec2 t = ivec2(gl_GlobalInvocationID.xy);
	vec4 n = imageLoad(normal_map, t);
	State s = State(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, vec3(0.0), 0.0);
	if (n.a > 0.998) { s.old = 1.0; s.primer = 1.0; s.gloss = 0.5; s.color = P.orig.rgb; save_state(t, s); return; }
	vec3 p = car_axes(rest_at(imageLoad(at_map, t))), nn = normalize(n.xyz * 2.0 - 1.0);
	int seed = P.num.x;
	float dirt = P.car.z, age = P.car.w, up = max(0.0, nn.y);
	vec2 v = imageLoad(score_map, t).rg;
	float over = v.r - work.cut[0], fine = noise3(p * 21.0, seed + 2);
	s.rust = over > 0.0 ? 1.0 - 0.765 * exp(-over * 4.0) : over > -0.05 ? (over + 0.05) * 700.0 / 255.0 : 0.0;
	s.old = clamp(0.5 - over * 10.0, 0.0, 1.0);
	s.primer = clamp(0.58 - over * 10.0, 0.0, 1.0);

	// Sun turns the top of a car to chalk first, and a hand on the door polishes it.
	float cloud = noise3(p * 3.1, seed + 11) * 0.6 + noise3(p * 9.0, seed + 12) * 0.4;
	float chalk = clamp(age * (0.35 + 0.75 * up) + (cloud - 0.5) * 0.5 * age, 0.0, 1.0);
	s.gloss = clamp(0.97 - chalk * 0.9, 0.04, 1.0);
	s.scratch = clamp(age * 0.35 * noise3(p * 2.2, seed + 13), 0.0, 0.3);
	bool is_odd = int(n.a * 255.0 + 0.5) % 128 == P.num.y;
	s.color = is_odd ? P.odd.rgb : P.orig.rgb;
	if (is_odd) s.gloss = mix(s.gloss, 0.8, 0.6);
	float streak = noise3(vec3(p.x * 46.0, p.y * 3.0, p.z * 46.0), seed + 14);
	float stain = nn.y < 0.6 ? drips(p, seed) * smoothstep(0.35, 0.75, streak) * 0.55 : 0.0;
	stain = max(stain, smoothstep(-0.045, 0.0, over) * 0.35);
	stain *= (1.0 - smoothstep(-0.12, 0.0, v.g - work.cut[4]));      // whoever hid the rust also wiped off what ran out of it
	s.color = mix(s.color, s.color * vec3(0.72, 0.50, 0.34) + vec3(0.10, 0.045, 0.01), stain);

	if (over > -0.045 && v.g > work.cut[4]) {     // somebody has been here before with filler and a spray can
		s.old = 1.0; s.primer = 0.0; s.filler = 200.0 / 255.0; s.scratch = max(s.scratch, 0.12);
		s.gloss = clamp(s.gloss - 0.06 * fine, 0.0, 1.0); s.color = P.orig.rgb * 0.994;
	}
	// A car from an old save: worked areas sit where the rust was, because that is where people work.
	if (v.r <= work.cut[0] && v.r > work.cut[3] && work.cut[3] < 8.0) {
		s.rust = 0.0; s.filler = 0.0; s.old = 0.0; s.primer = 0.0; s.coat = 0.0;
		if (v.r > work.cut[1]) { s.scratch = 0.9; s.gloss = 0.3; }
		else if (v.r > work.cut[2]) { s.primer = 1.0; s.gloss = 0.35; s.scratch = 0.2; }
		else { s.primer = 1.0; s.coat = 0.75; s.gloss = 0.85; s.scratch = 0.05; s.color = P.paint.rgb; }
	}

	float grime = noise3(p * 4.0, seed + 7) * 0.7 + noise3(vec3(p.x * 15.0, p.y * 9.0, p.z * 15.0), seed + 8) * 0.4 + bump(p.y - P.shape.x, 0.35) * 0.7 + up * 0.15;
	if (P.more.y > 0.5) grime += (textureLod(masks, (vec2(t) + 0.5) / P.size.w, 0.0).g - 0.35) * 0.6;
	s.dirt = clamp((grime * (0.35 + dirt) - 0.42) * 260.0 / 255.0 * (0.4 + dirt), 0.0, 1.0);
	save_state(t, s);
}

#elif defined(CULL)
// ---------------------------------------------------------------- which tiles a stroke can reach
layout(push_constant, std430) uniform Push { vec4 a; vec4 b; vec4 normal; vec4 color; uvec4 parts; vec4 more; } push;
void main() {
	int k = int(gl_GlobalInvocationID.x);
	if (k >= P.num.w) return;
	vec4 ball = balls.ball[k];
	if (ball.w < 0.0) return;
	vec3 ab = push.b.xyz - push.a.xyz, q = ball.xyz - push.a.xyz;
	q -= ab * clamp(dot(q, ab) / max(dot(ab, ab), 1e-9), 0.0, 1.0);
	float reach = push.a.w + ball.w;
	if (dot(q, q) > reach * reach) return;
	uint i = atomicAdd(list.args[4], 1);     // one group per tile
	atomicAdd(list.args[0], 16);             // 8 x 8 groups in a tile
	atomicAdd(list.args[8], 4);              // and in its half-size copy
	list.tile[i] = uint(k);
	sums.dirty[k] = 1;
}

#elif defined(BRUSH)
// ---------------------------------------------------------------- a tool on the surface
layout(push_constant, std430) uniform Push {
	vec4 a;        // start of the stroke on the car at rest, radius
	vec4 b;        // end of the stroke, power
	vec4 normal;   // out of the surface, tool
	vec4 color;    // color of new paint, gloss this stroke can reach
	uvec4 parts;   // panels this stroke may touch, one bit each; count of strokes so far
	vec4 more;     // water already dried
} push;
shared uint s_sum[8];

// 8 bits are coarse next to one frame of work: rounding by chance keeps slow strokes honest.
float nudge(ivec2 t, int k) { return (hash3(ivec3(t, int(push.parts.w)), k) - 0.5) / 255.0; }

void main() {
	if (gl_LocalInvocationIndex == 0) for (int i = 0; i < 8; i++) s_sum[i] = 0;
	barrier();
	int g = int(gl_WorkGroupID.x), tile = int(list.tile[g >> 4]), sub = g & 15;
	ivec2 t = ivec2(tile % ACROSS, tile / ACROSS) * TILE + ivec2(sub & 3, sub >> 2) * 8 + ivec2(gl_LocalInvocationID.xy);
	vec4 n = imageLoad(normal_map, t), at = imageLoad(at_map, t);
	int part = part_of(n);
	bool skip = n.a > 0.998 || (push.parts[part >> 5 > 2 ? 2 : part >> 5] & (1u << (part & 31))) == 0u;
	float dist = 1e9, r2 = push.a.w * push.a.w;
	if (!skip) {
		vec3 q = rest_at(at) - push.a.xyz, ab = push.b.xyz - push.a.xyz;
		q -= ab * clamp(dot(q, ab) / max(dot(ab, ab), 1e-9), 0.0, 1.0);
		dist = dot(q, q);
		skip = dist > r2 || dot(n.xyz * 2.0 - 1.0, push.normal.xyz) < -0.35; // a disc or a jet also takes what lies just round an edge, but not the back of the panel
	}
	if (!skip) {
		State s = load_state(t), was = s;
		int tool = int(push.normal.w);
		float fall = 1.0 - dist / r2, power = push.b.w, changed = 0.0;
		float grit = hash3(ivec3(t, 0), 77 + int(push.parts.w));
		if (tool == 0) {                                                                 // wash
			s.dirt = max(0.0, s.dirt - power * (0.4 + fall));
			changed = was.dirt - s.dirt;
			s.wet = 1.0;
		} else if (tool == 1) {                                                          // grind
			float bite = power * (0.35 + fall);
			bool hides = covered(s), rusty = s.rust > FAINT, strip = rusty ? hides || fall > 0.25 : fall > 0.55;
			if (rusty) { s.rust = max(0.0, s.rust - bite * 300.0 / 255.0); if (s.rust <= FAINT) s.rust = 0.0; changed += was.rust - s.rust; }
			if (strip) {
				float film = max(max(s.coat, s.old), max(s.primer, s.filler)), take = power * 3.2 * (0.5 + fall), k;
				k = min(s.coat, take); s.coat -= k; take -= k;
				k = min(s.old, take); s.old -= k; take -= k;
				k = min(s.primer, take); s.primer -= k; take -= k;
				k = min(s.filler, take * 0.6); s.filler -= k;
				changed += (rusty ? 0.25 : 0.5) * (film - max(max(s.coat, s.old), max(s.primer, s.filler)));
			}
			if (rusty || strip) { s.dirt = max(0.0, s.dirt - bite * 6.0); s.scratch = mix(s.scratch, 1.0, min(1.0, bite * 5.0)); s.gloss = mix(s.gloss, 0.30, min(1.0, bite * 5.0)); }
		} else if (tool == 2) {                                                          // sand
			float bite = power * (0.3 + fall), k;
			if (s.rust > 0.0 && !covered(s)) s.rust = max(0.0, s.rust - bite * (s.rust > SHOW ? 0.10 : 0.5));
			if (s.coat > 0.8) s.coat = max(0.8, s.coat - bite * 0.8);                      // runs go first
			k = min(s.coat, bite * 0.10); s.coat -= k;
			if (s.coat < 0.02) { k = min(s.old, bite * 0.10); s.old -= k; if (s.old < 0.02) { k = min(s.primer, bite * 0.06); s.primer -= k; if (s.primer < 0.02) s.filler = max(0.0, s.filler - bite * 0.12); } }
			s.scratch = mix(s.scratch, 0.35, min(1.0, bite * 2.5));
			s.gloss = mix(s.gloss, 0.5, min(1.0, bite * 2.5));
			s.dirt = max(0.0, s.dirt - bite * 2.0);
			changed = abs(was.scratch - s.scratch) + abs(was.gloss - s.gloss);
		} else if (tool == 3) {                                                          // fill
			bool holds = !painted(s) || s.scratch > 0.25;
			if (holds && fall > 0.05) {
				s.filler = min(1.0, s.filler + power * 1.6 * fall * (0.7 + 0.6 * grit));
				float under = clamp(s.filler * 4.0, 0.0, 1.0);
				s.coat = min(s.coat, 1.0 - under); s.old = min(s.old, 1.0 - under); s.primer = min(s.primer, 1.0 - under);
				s.scratch = mix(s.scratch, 1.0, min(1.0, power * 5.0)); s.gloss = mix(s.gloss, 0.15, min(1.0, power * 5.0));
				s.dirt = max(0.0, s.dirt - power * 5.0);
				changed = clamp(s.filler * 2.0, 0.0, 1.0) - clamp(was.filler * 2.0, 0.0, 1.0);
			}
		} else if (tool == 4) {                                                          // prime
			bool metal = !painted(s) && (s.rust <= SHOW || s.filler > 0.5), keyed = painted(s) && s.scratch > 0.25;
			if ((metal || keyed) && fall > 0.15) {
				float add = power * 3.0 * fall * (0.55 + 0.9 * grit);
				if (keyed) { if (s.primer > 0.95 && s.old > 0.5) s.primer = 0.0; s.primer = min(0.5, s.primer + add); if (s.primer >= 0.5) { s.old = 0.0; s.coat = 0.0; s.primer = 0.55; } }
				else { s.primer = min(1.0, s.primer + add); s.old = min(s.old, 0.4); }
				if (s.primer > 0.5 && s.filler <= 0.5) s.rust = 0.0;                          // sealed
				s.dirt = max(0.0, s.dirt - add * 3.0); s.scratch *= 1.0 - min(0.8, add * 0.5);
				s.gloss = mix(s.gloss, 0.35, min(1.0, add * 3.0));
				changed = is_primer(s) && !is_primer(was) ? 1.0 : 0.0;
			}
		} else if (tool == 5) {                                                          // spray
			float add = power * 3.0 * pow(fall, 1.3) * (0.45 + 1.1 * grit);
			float before = near_color(was.color, push.color.rgb), clear = 1.0 - clamp(s.coat * 2.0, 0.0, 1.0);
			s.coat = min(1.0, s.coat + add);
			float left = 1.0 - clamp(s.coat * 2.0, 0.0, 1.0), keep = clear > 0.01 ? min(left / clear, 1.0 - min(1.0, add * 2.0)) : 1.0 - min(1.0, add * 2.0);
			s.color = mix(push.color.rgb, s.color, keep);
			float best = clamp(push.color.a - was.scratch * 0.55 - was.dirt * 0.8 - (was.rust > SHOW && was.coat < 0.5 && was.old < 0.5 ? 0.35 : 0.0), 0.05, 1.0);
			s.gloss = mix(s.gloss, best, min(1.0, add * 2.5));
			s.scratch *= 1.0 - min(0.9, add * 0.7);
			s.dirt = max(0.0, s.dirt - add * 3.0);
			bool now = s.coat > 0.5 && near_color(s.color, push.color.rgb) < 0.5, then = was.coat > 0.5 && before < 0.5;
			changed = now && !then ? 1.0 : 0.0;
		} else if (tool == 6) {                                                          // polish
			if (painted(s)) {
				float rub = power * (0.3 + fall);
				s.scratch = clamp(s.scratch + rub * (s.dirt > 0.15 ? s.dirt * 0.8 : -0.9), 0.0, 1.0);   // polishing dirt in is how swirls are made
				s.gloss = min(1.0, s.gloss + rub * 0.8 * (1.02 - s.gloss) * (s.dirt > 0.15 ? 0.1 : 1.0));
				s.dirt = max(0.0, s.dirt - rub * 0.4);
				changed = max(0.0, s.gloss - was.gloss);
			}
		}
		vec4 a4 = pack_a(s), b4 = pack_b(s), c4 = pack_c(s);
		vec4 da = a4 - pack_a(was), db = b4 - pack_b(was), dc = c4 - pack_c(was);
		vec4 wob = vec4(nudge(t, 1), nudge(t, 2), nudge(t, 3), nudge(t, 4));
		a4 += wob * vec4(notEqual(da, vec4(0.0))) * vec4(greaterThan(a4, vec4(0.0))) * vec4(lessThan(a4, vec4(1.0)));
		b4 += wob.yzwx * vec4(notEqual(db, vec4(0.0))) * vec4(greaterThan(b4, vec4(0.0))) * vec4(lessThan(b4, vec4(1.0)));
		c4 += wob.zwxy * vec4(notEqual(dc, vec4(0.0))) * vec4(greaterThan(c4, vec4(0.0))) * vec4(lessThan(c4, vec4(1.0)));
		imageStore(map_a, t, a4); imageStore(map_b, t, b4); imageStore(map_c, t, c4);

		float area = at.w * P.low.w * 1e8;                                              // hundredths of a square millimeter
		if (int(n.a * 255.0 + 0.5) < 128) {
			atomicAdd(s_sum[0], uint(changed * area + grit));
			atomicAdd(s_sum[2], uint(area));
			if (was.rust > SHOW && !covered(was)) atomicAdd(s_sum[1], uint(area));
			else if (is_bare(was)) atomicAdd(s_sum[was.filler > 0.5 ? 6 : 3], uint(area));
			else if (is_primer(was)) atomicAdd(s_sum[7], uint(area));
			else atomicAdd(s_sum[4], uint(area));
			atomicAdd(s_sum[5], uint(was.dirt * area));
		}
	}
	barrier();
	if (gl_LocalInvocationIndex == 0) for (int i = 0; i < 8; i++) if (s_sum[i] > 0) atomicAdd(work.stroke[i], s_sum[i]);
}

#elif defined(WHOLE)
// ---------------------------------------------------------------- things that happen to the whole car at once
void main() {
	ivec2 t = ivec2(gl_GlobalInvocationID.xy);
	vec4 n = imageLoad(normal_map, t);
	if (n.a > 0.998) return;
	State s = load_state(t);
	vec3 p = car_axes(rest_at(imageLoad(at_map, t)));
	int what = P.num.z;
	bool rusty = s.rust > SHOW && !covered(s), all = P.more.w > 0.5;
	if (what == 0) {                    // overnight: unprimed metal starts again, paint over rust fails in clusters
		if (unsealed(s) && s.rust <= SHOW) s.rust = min(1.0, s.rust + 5.0 / 255.0);
		else if (s.rust > SHOW && covered(s)) {
			float v = noise3(p * 9.0, P.num.x) + (noise3(p * 60.0, P.num.x + 1) - 0.5) * 0.06;
			if (v > (unsealed(s) ? 0.74 : 0.86)) { s.old = 0.0; s.coat = 0.0; s.primer = 0.0; s.filler = 0.0; s.gloss = 0.2; }
		}
	} else if (what == 1) {             // forget the water that has dried
		s.wet = max(0.0, s.wet - P.more.z);
	} else if (p.x >= work.cut[5]) {    // paid work, from the nose backwards
		int tool = P.num.y;
		if (tool == 0) s.dirt = 0.0;
		else if (tool == 1 && rusty) { s.rust = 0.0; s.old = 0.0; s.coat = 0.0; s.primer = 0.0; s.filler = 0.0; s.dirt = 0.0; s.scratch = 0.8; s.gloss = 0.3; }
		else if (tool == 2 && is_bare(s) && (s.rust <= SHOW || s.filler > 0.5)) { s.primer = 1.0; s.old = 0.0; if (s.filler <= 0.5) s.rust = 0.0; s.dirt = 0.0; s.scratch = 0.25; s.gloss = 0.35; }
		else if (tool == 3 && (all ? !is_fresh(s) : rusty || is_bare(s) || is_primer(s) || (part_of(n) == P.num.x && s.old > 0.5 && !is_fresh(s)))) {
			s.gloss = clamp(P.paint.a - 0.3 * s.scratch - 0.3 * s.dirt, 0.1, 1.0); s.coat = 0.72; s.color = P.paint.rgb; s.dirt = 0.0; s.scratch *= 0.3;
		}
	}
	save_state(t, s);
}

#elif defined(MEASURE)
// ---------------------------------------------------------------- one tile at a time, only those that changed
void main() {
	int k = int(gl_GlobalInvocationID.x);
	if (k >= P.num.w || sums.dirty[k] == 0) return;
	sums.dirty[k] = 0;
	float m[16];
	for (int i = 0; i < 16; i++) m[i] = 0.0;
	ivec2 o = ivec2(k % ACROSS, k / ACROSS) * TILE;
	if (balls.ball[k].w >= 0.0) for (int y = 0; y < TILE; y++) for (int x = 0; x < TILE; x++) {
		ivec2 t = o + ivec2(x, y);
		vec4 n = imageLoad(normal_map, t);
		float w = imageLoad(at_map, t).w;
		if (w <= 0.0 || int(n.a * 255.0 + 0.5) > 127) continue;
		State s = load_state(t);
		bool rusty = s.rust > SHOW && !covered(s), bare = is_bare(s) && !rusty, fresh = is_fresh(s), primer = is_primer(s), odd = part_of(n) == P.num.y && s.old > 0.5 && s.coat <= 0.5;
		m[0] += w;
		if (rusty) m[1] += w; else if (s.rust > SHOW) m[2] += w;
		if (bare) m[3] += w;
		if (primer) m[4] += w;
		if (fresh) m[5] += w; else if (painted(s)) m[6] += w;
		if (odd) m[7] += w;
		m[8] += s.dirt * w;
		if (s.filler > 0.2) m[9] += w;
		if (rusty) m[10] += (0.25 + s.rust) * w;
		if (bare) m[11] += w;
		if (rusty || is_bare(s) || primer || odd) m[12] += w;
		if (!fresh) m[13] += w;
		if (painted(s)) m[14] += s.gloss * w;
		if (s.coat > 0.88) m[15] += w;
	}
	for (int i = 0; i < 16; i++) sums.part[k * 16 + i] = m[i] * P.low.w;
}

#elif defined(SUM)
void main() {
	int c = int(gl_GlobalInvocationID.x);
	float v = 0.0;
	for (int k = 0; k < P.num.w; k++) v += sums.part[k * 16 + c];
	result.total[c] = v;
}

#elif defined(PACK) || defined(UNPACK)
// ---------------------------------------------------------------- saving: only texels that differ from the car as it was found
layout(set = 1, binding = 0, std430) restrict buffer Bytes { uint word[]; } bytes;
#if defined(PACK)
layout(set = 1, binding = 1, rgba8) uniform restrict readonly image2D found[3];
// Steps a channel is saved in. Layers keep their edges; gloss, dirt, scratches and color are averaged over 2 x 2 texels, because the
// chance in every stroke would otherwise be most of the file. Saving what was loaded gives the same bytes again.
const float STEPS[12] = float[12](51.0, 15.0, 15.0, 15.0, 25.0, 15.0, 15.0, 10.0, 51.0, 51.0, 51.0, 1.0);
vec4 now_at(int m, ivec2 t) { return m == 0 ? imageLoad(map_a, t) : m == 1 ? imageLoad(map_b, t) : imageLoad(map_c, t); }
void main() {
	ivec2 g = ivec2(gl_GlobalInvocationID.xy);
	int size = SIZE, plane = size * size / 4;
	if (g.x * 4 >= size) return;
	uint w[12];
	for (int i = 0; i < 12; i++) w[i] = 0;
	for (int k = 0; k < 4; k++) {
		ivec2 t = ivec2(g.x * 4 + k, g.y), o = t & ~1;
		if (imageLoad(normal_map, t).a > 0.998) continue;
		for (int m = 0; m < 3; m++) {
			vec4 now = now_at(m, t), diff = abs(now - imageLoad(found[m], t)), soft = vec4(0.0), any_diff = vec4(0.0);
			float n = 0.0;
			for (int j = 0; j < 4; j++) {
				ivec2 q = o + ivec2(j & 1, j >> 1);
				if (imageLoad(normal_map, q).a > 0.998) continue;
				vec4 v = now_at(m, q);
				soft += v; any_diff = max(any_diff, abs(v - imageLoad(found[m], q))); n += 1.0;
			}
			soft /= n;
			for (int c = 0; c < 4; c++) {
				int i = m * 4 + c;
				if (i == 11) continue;                                                    // water: cars dry on their own
				bool fine = i < 5;
				if ((fine ? diff[c] : any_diff[c]) > 2.5 / 255.0) w[i] |= (1u + uint(floor((fine ? now[c] : soft[c]) * STEPS[i] + 0.5) * 254.0 / STEPS[i] + 0.5)) << (8 * k);
			}
		}
	}
	for (int i = 0; i < 12; i++) bytes.word[i * plane + g.y * (size / 4) + g.x] = w[i];
}
#else
void main() {
	ivec2 t = ivec2(gl_GlobalInvocationID.xy);
	int size = P.num.z, plane = size * size / 4;                                       // the save may be smaller or larger than the map
	ivec2 q = ivec2((vec2(t) + 0.5) * float(size) / P.size.w);
	vec4 v[3] = vec4[3](imageLoad(map_a, t), imageLoad(map_b, t), imageLoad(map_c, t));
	for (int m = 0; m < 3; m++) for (int c = 0; c < 4; c++) {
		uint b = (bytes.word[(m * 4 + c) * plane + (q.y * size + q.x) / 4] >> (8 * (q.x & 3))) & 255u;
		if (b > 0) v[m][c] = float(b - 1) / 254.0;
	}
	imageStore(map_a, t, v[0]); imageStore(map_b, t, v[1]); imageStore(map_c, t, v[2]);
}
#endif
#endif
#endif
