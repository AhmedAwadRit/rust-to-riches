// Painted sheet metal, from the steel up: grinding marks, surface rust, pits and holes, filler, primer, old paint, new paint, dirt, water.
// What lies where comes from three maps in UV2 that BodySurface owns and tools paint into (body/common.glslinc lists the channels).
// Those are a few millimeters a texel. Everything finer is laid over them in meters and decides the ragged edge.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

#include "paint_common.gdshaderinc"

uniform bool has_state = false;                 // false: a clean panel in base_color, for looking at a model without BodySurface
uniform sampler2D state_a : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;
uniform sampler2D state_b : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;
uniform sampler2D state_c : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;
uniform sampler2D shade_tex : filter_linear_mipmap, repeat_disable, hint_default_white;      // UV2: shade baked with the model, gaps and corners
uniform sampler2D detail_rust : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_paint : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_fine : repeat_enable, filter_linear_mipmap;
uniform sampler2D detail_water : repeat_enable, filter_linear_mipmap;

uniform vec4 base_color : source_color = vec4(0.36, 0.43, 0.42, 1.0);
uniform vec3 primer_color : source_color = vec3(0.47, 0.235, 0.19);
uniform vec3 filler_color : source_color = vec3(0.76, 0.69, 0.60);
uniform float metallic_flake : hint_range(0.0, 1.0) = 0.0;
uniform float wear : hint_range(0.0, 1.0) = 0.2;        // stone chips and hairline scratches of old paint
uniform float rain : hint_range(0.0, 1.0) = 0.0;
uniform float dried : hint_range(0.0, 1.0) = 0.0;       // how far the water in the maps has gone
uniform bool vertex_shade = false;                      // vertex color red holds baked shade

uniform int dent_count = 0;
uniform vec4 dent_at[8];                                // middle on the car at rest, radius
uniform vec4 dent_out[8];                               // out of the panel, depth in meters

varying vec3 v_rest;
varying vec3 v_rest_n;

const float SHOW = 46.0 / 255.0;

// Layers are mixed as light they scatter and light they mirror. Mixing albedo and METALLIC instead turns every soft edge
// between steel and paint white.
// The same goes for roughness: as long as steel shows between the specks it is the steel that shines.
void cover(inout vec3 matte, inout vec3 mirror, inout float rough, vec3 c, float metal, float r, float share) {
	float shiny = clamp(luma(mirror) * 2.5, 0.0, 1.0);
	rough = mix(rough, r, mix(share, smoothstep(0.55, 1.0, share), shiny));
	matte = mix(matte, c * (1.0 - metal), share);
	mirror = mix(mirror, c * metal, share);
}

// Height of the metal around the dents, and its slope.
float dented(vec3 p, vec3 n, inout vec3 slope) {
	float h = 0.0;
	for (int i = 0; i < dent_count; i++) {
		vec3 q = p - dent_at[i].xyz, o = dent_out[i].xyz;
		float r = dent_at[i].w, deep = dent_out[i].w;
		if (deep < 1e-5 || dot(q, q) > r * r * 1.7 || dot(n, o) < 0.25) continue;
		q -= o * dot(q, o);
		// A pushed-in bowl, wider than high, with a crease where the metal gave way.
		float turn = dent_at[i].x * 37.0 + dent_at[i].y * 91.0 + dent_at[i].z * 53.0;
		vec3 side = normalize(cross(o, vec3(0.01, 1.0, 0.02))), up = cross(side, o);
		vec3 cr = side * cos(turn) + up * sin(turn), al = side * -sin(turn) + up * cos(turn);
		vec2 u = vec2(dot(q, cr), dot(q, al)) / r;
		u.y *= 0.78;
		float e2 = dot(u, u);
		if (e2 >= 1.0) continue;
		float bowl = (1.0 - e2) * (1.0 - e2), c = u.x - 0.16 - 0.22 * u.y * u.y, line = exp(-c * c * 90.0) * (1.0 - e2);
		h -= deep * (bowl + 0.22 * line);
		vec2 g = -4.0 * (1.0 - e2) * u + 0.22 * vec2(-180.0 * c, 79.2 * c * u.y) * line;
		slope -= deep / r * (cr * g.x + al * g.y * 0.78);
	}
	return h;
}

void vertex() {
	v_rest = to_rest(VERTEX);
	v_rest_n = dir_to_rest(NORMAL);
	if (dent_count > 0) {
		vec3 s = vec3(0.0);
		VERTEX += NORMAL * dented(v_rest, normalize(v_rest_n), s);
	}
}

void fragment() {
	vec3 p = v_rest, n = normalize(v_rest_n);
	vec3 px = dFdx(p), py = dFdy(p);
	vec3 bend = vec3(0.0);                  // slope of the metal itself: every layer follows it
	dented(p, n, bend);

	// ---- what lies here
	vec4 a = vec4(0.0, 0.0, 1.0, 1.0), b = vec4(0.0, 0.85, 0.0, 0.0), c = vec4(base_color.rgb, 0.0);
	vec3 g_rust = vec3(0.0), g_old = vec3(0.0), g_fill = vec3(0.0);
	vec3 paint = base_color.rgb;
	if (has_state) {
		a = texture(state_a, UV2); b = texture(state_b, UV2); c = texture(state_c, UV2);
		paint = linear(c.rgb);
		// Slopes of the maps along the metal, per meter.
		vec2 ux = dFdx(UV2), uy = dFdy(UV2), e = 1.0 / vec2(textureSize(state_a, 0));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY // OpenGL has no textureQueryLod
		vec2 tx = ux / e, ty = uy / e;
		float lod = max(0.5 * log2(max(max(dot(tx, tx), dot(ty, ty)), 1e-12)), 0.0);
#else
		float lod = textureQueryLod(state_a, UV2).x;
#endif
		vec3 r1 = cross(py, n), r2 = cross(n, px);
		float det = dot(px, r1);
		if (abs(det) > 1e-14 && a.r + a.g > 0.001) {        // only rust and filler have a shape of their own
			vec3 gu = (ux.x * r1 + uy.x * r2) / det, gv = (ux.y * r1 + uy.y * r2) / det;
			vec4 au = (textureLod(state_a, UV2 + vec2(e.x, 0.0), lod) - a) / e.x, av = (textureLod(state_a, UV2 + vec2(0.0, e.y), lod) - a) / e.y;
			g_rust = gu * au.r + gv * av.r; g_fill = gu * au.g + gv * av.g; g_old = gu * au.a + gv * av.a;
		}
	}
	float deep = a.r, filler = a.g, primer = a.b, old = a.a, coat = b.r, gloss = b.g, dirt = b.b, scratch = b.a;

	// ---- detail in meters
	Lay l = lay_on(p, n, px, py);
	vec3 s_rust, s_wide, s_peel, s_fine, s_skip;
	vec4 d_rust = lay(detail_rust, l, RUST_TILE, RUST_STEEP, s_rust);
	vec4 d_wide = lay(detail_rust, l, RUST_TILE * 4.3, RUST_STEEP, s_wide);
	vec4 d_paint = lay(detail_paint, l, PAINT_TILE, PEEL_STEEP, s_peel);
	vec4 d_fine = lay(detail_fine, l, FINE_TILE, FINE_STEEP, s_fine);
	float rag = d_rust.r * 0.55 + d_wide.r * 0.45 - 0.5, grain = d_fine.a - 0.5, k;
	vec3 g_rag = s_rust * 260.0;                      // about what `rag` does per meter

	// ---- bare steel
	float cut = smoothstep(0.2, 0.9, scratch);
	vec3 steel = mix(vec3(0.46, 0.45, 0.435), vec3(0.58, 0.565, 0.545), d_fine.r * cut + (1.0 - cut) * 0.5) * (0.92 + 0.12 * d_wide.a);
	vec3 matte = vec3(0.0), mirror = steel;
	float rough = mix(0.30, 0.42 + 0.14 * d_fine.r, cut) + 0.05 * d_wide.r, spec = 0.5, shade = 1.0, porous = 0.0;
	vec3 slope = s_fine * mix(0.7, 2.6, cut);
	if (cut > 0.0 && a.a + a.b + b.r < 1.5) {              // the grinder went over it more than once: a second set of arcs hides the tile
		float again = lay(detail_fine, l, FINE_TILE * 1.732, FINE_STEEP, s_skip).r, over = smoothstep(0.35, 0.65, d_wide.r);
		mirror *= 1.0 + (again - d_fine.r) * 0.20 * over * cut;
		slope = mix(slope, s_skip * 2.6, over * cut);
	}

	// ---- corrosion: a bloom of orange first, then brown scale with pits, then nothing left
	float bloom = clamp(deep / SHOW, 0.0, 1.0);
	bloom = bloom > 0.0 ? edge(bloom * 1.25 + (d_rust.a * 0.55 + d_wide.a * 0.45 - 0.5) * 1.3, 0.62, 0.12, k) : 0.0;
	cover(matte, mirror, rough, vec3(0.175, 0.078, 0.034) * (0.6 + 0.7 * d_rust.r), 0.0, 0.82, bloom);
	 porous = bloom;
	float rust = edge(deep + rag * 0.14, SHOW, 0.035, k), hole = 0.0;
	if (rust > 0.0) {
		float eaten = clamp((deep - SHOW) / 0.72 + (d_wide.a - 0.5) * 0.35, 0.0, 1.0);
		vec3 powder = vec3(0.290, 0.088, 0.031), scale = vec3(0.138, 0.044, 0.019), black = vec3(0.046, 0.023, 0.016);
		float tone = clamp(eaten * 1.15 + (0.5 - d_rust.a) * 0.75, 0.0, 1.0);
		vec3 rc = tone < 0.5 ? mix(powder, scale, tone * 2.0) : mix(scale, black, tone * 2.0 - 1.0);
		rc = mix(rc, powder * 1.15, smoothstep(0.72, 0.95, d_rust.r) * 0.55 * (1.0 - eaten * 0.5));   // the high spots are where it flowers
		rc *= 0.55 + 0.75 * smoothstep(0.0, 0.45, d_rust.r);                                       // and the pits hold the dark
		cover(matte, mirror, rough, rc, 0.0, 0.93, rust); spec = mix(spec, 0.3, rust); porous = max(porous, rust);
		shade *= mix(1.0, 0.45 + 0.55 * smoothstep(0.0, 0.35, d_rust.r), rust);
		slope = mix(slope, s_rust * (0.65 + 0.7 * eaten) + s_wide * 0.5, rust) + (g_rust * 0.0006 + g_rag * 0.0001) * k * 0.12;
		hole = edge(deep + (0.5 - d_rust.r) * 0.10 + (0.5 - d_wide.r) * 0.05, 0.955, 0.012, k);
		slope -= (g_rust - g_rag * 0.10) * k * 0.0009;
	}

	// ---- filler, and what a bodge looks like
	float fill = edge(filler + rag * 0.05 + grain * 0.03, 0.06, 0.03, k);
	if (fill > 0.0) {
		float raw = smoothstep(0.45, 0.95, scratch), pin = smoothstep(0.80, 0.93, d_paint.r);
		vec3 fc = filler_color * (0.93 + 0.12 * d_wide.a - 0.05 * raw * d_rust.r) * (1.0 - 0.5 * pin);
		cover(matte, mirror, rough, fc, 0.0, 0.80, fill); spec = mix(spec, 0.35, fill); porous = mix(porous, 0.7, fill);
		slope = mix(slope, s_wide * mix(0.04, 0.26, raw) + s_fine * mix(1.4, 0.5, raw), fill) + g_fill * 0.0028 * mix(0.35, 1.0, raw);
		hole *= 1.0 - fill;
	}

	// ---- primer
	float prim = edge(primer + rag * 0.18 * smoothstep(0.0, 0.3, deep) + grain * 0.55 * (1.0 - primer), 0.38, 0.09, k);
	if (prim > 0.0) {
		vec3 pc = primer_color * (0.95 + 0.07 * d_wide.a + 0.06 * grain);
		cover(matte, mirror, rough, pc, 0.0, 0.72 + 0.1 * grain, prim); spec = mix(spec, 0.35, prim); porous = mix(porous, 0.6, prim);
		slope = mix(slope, slope * 0.35 + s_peel * 0.35, prim) + g_rag * 0.00002 * k;
		hole *= 1.0 - prim; shade = mix(shade, 1.0, prim * 0.8);
	}

	// ---- the film of paint: old and chalky, or new and as good as the painter
	float x_old = old + rag * 0.75 + (d_rust.a - 0.5) * 0.25, o_edge = edge(x_old, 0.5, 0.04, k), k_old = k;
	float low = smoothstep(0.75, 0.15, p.y), chip_at = 1.0 - wear * (0.25 + 0.75 * low) * (0.5 + d_wide.a) - smoothstep(0.0, 0.13, deep) * (1.0 - smoothstep(0.1, 0.5, filler)) * 0.55;
	float chip = has_state ? edge(d_paint.r, chip_at, 0.05, k) * (1.0 - smoothstep(0.2, 0.5, coat)) : 0.0;
	float film_old = o_edge * (1.0 - chip);
	float film_new = edge(coat + grain * 0.5 * (1.0 - coat), 0.26, 0.10, k);
	float film = max(film_old, film_new);
	if (chip > 0.0) {                                                    // old chips show rusty steel with a rim of primer
		float inside = smoothstep(chip_at + 0.05, chip_at + 0.3, d_paint.r) * chip * o_edge;
		cover(matte, mirror, rough, vec3(0.115, 0.050, 0.028), 0.0, 0.85, inside * 0.9);
	}
	shade *= mix(1.0, 0.55, smoothstep(0.25, 0.5, x_old) * (1.0 - o_edge) * (1.0 - film_new) * step(old, 0.99));   // the lifted skin throws a shadow
	if (film > 0.0) {
		float fresh = film_new, chalk = (1.0 - gloss) * (1.0 - fresh), poor = (1.0 - gloss) * fresh;
		vec3 pc = paint;
		float lum = luma(pc);
		pc = mix(pc, mix(vec3(lum), pc, 0.80) * 0.90 + 0.055, chalk * 0.75);                     // chalk is white and lies on top
		pc *= 1.0 + (d_wide.a - 0.5) * 0.10 * chalk;
		float hair = d_paint.a * (1.0 - fresh) * (0.10 + 0.9 * max(wear * 0.45, scratch)) + smoothstep(0.35, 0.95, d_fine.r) * scratch * 0.35;
		pc = mix(pc, mix(vec3(luma(pc)), pc, 0.5) * 0.8 + 0.12, hair * 0.55);
		float pr = mix(0.10 + 0.52 * pow(chalk, 0.75), 0.055 + 0.42 * poor, fresh) + 0.10 * hair + scratch * 0.32 + (d_wide.r - 0.5) * 0.08 * chalk;
		pc = mix(pc, pc * vec3(0.62, 0.42, 0.30) + vec3(0.070, 0.026, 0.007), smoothstep(0.0, 0.16, deep + (d_rust.a - 0.5) * 0.10) * (1.0 - smoothstep(0.2, 0.6, filler)) * (1.0 - fresh) * 0.75);
		// Metal flakes look bright head on and dark from the side.
		float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0), flake = metallic_flake * (1.0 - chalk * 0.6);
		pc *= mix(1.0, mix(0.58, 1.22, facing * facing) * (1.0 + (d_fine.a - 0.5) * 0.28 * facing), flake);
		float pm = flake * 0.42;
		pr = mix(pr, max(pr, 0.21), flake);

		vec3 ps = slope * mix(0.10, 0.05, fresh) + s_peel * mix(0.05, 0.03 + 0.55 * poor, fresh);
		// Rust under paint: the skin lies uneven, and blisters stand up where it has started to lift.
		float under = smoothstep(0.02, 0.5, deep);
		if (under > 0.0) {
			vec3 s_wave, s_blis;
			lay(detail_paint, l, PAINT_TILE * 7.0, PEEL_STEEP, s_wave);
			vec4 bl = lay(detail_water, l, WATER_TILE * 1.7, WATER_STEEP, s_blis);
			float many = mix(0.42, 0.16, smoothstep(0.1, 0.6, filler)) * smoothstep(0.0, 0.14, deep) + 0.10 * under;
			float up = smoothstep(1.0 - many, 1.0 - many * 0.6, bl.r * (0.55 + 0.6 * d_wide.r));
			// Straight on there is next to nothing to see. Along the panel every hollow bends the reflection.
			float along = 1.0 - facing, sly = 0.12 + 1.5 * along * along;
			ps += (s_wave * 0.75 + s_peel * 0.40 + s_wide * 0.10) * under * sly + s_blis * up * 0.55;
			pr += 0.22 * under * along * along; pc *= 1.0 - 0.02 * under * d_wide.a - 0.10 * up * (1.0 - bl.a) + (d_wide.r - 0.35) * 0.22 * under * along * along;
		}
		// Too much at once: it sags and hangs in curtains.
		float runs = smoothstep(0.84, 0.97, coat) * fresh * smoothstep(0.9, 0.5, abs(n.y));
		if (runs > 0.0) {
			bool side_on = abs(n.x) > abs(n.z);
			vec2 q = vec2(side_on ? p.z : p.x, p.y);
			float cell = floor(q.x / 0.017), h1 = fract(sin(cell * 91.7) * 4375.5), h2 = fract(h1 * 57.3), row = q.y / 0.21 + h1 * 9.0;
			float h3 = fract(sin((cell + floor(row) * 17.0) * 12.99) * 4375.5), tall = 0.20 + 0.6 * h2;
			vec2 d = vec2((fract(q.x / 0.017) - 0.5 - (h2 - 0.5) * 0.4) * 0.017 + sin(q.y * 55.0 + h1 * 6.0) * 0.0005, fract(row) - 0.14);
			float thin = clamp(d.y / tall, 0.0, 1.0), wide = mix(0.0036, 0.0019, sqrt(thin));     // a fat drop at the end of a thin trail
			d.y = min(d.y, 0.0) * 0.21;
			float r = length(d) / wide, there = step(h3, runs * 0.75) * (1.0 - smoothstep(0.75, 1.0, thin));
			if (r < 1.0) ps -= vec3(side_on ? 0.0 : d.x, d.y, side_on ? d.x : 0.0) / wide * there * 0.42 * (1.0 - r * r * 0.3);
		}
		cover(matte, mirror, rough, pc, pm, pr, film); spec = mix(spec, mix(0.5, 0.38, chalk), film); porous = mix(porous, 0.25 * chalk, film);
		slope = mix(slope, ps, film) + (g_old * 0.00016 + g_rag * 0.00011) * k_old * (1.0 - fresh);
		slope -= (g_old * 0.0022 + g_rag * 0.00016) * smoothstep(1.02, 0.55, x_old) * film_old * (1.0 - fresh);      // the rim lifts before it breaks
		shade = mix(shade, 1.0, film * 0.9); hole *= 1.0 - film_new;
	}
	hole *= 1.0 - film_old * 0.5;
	cover(matte, mirror, rough, vec3(0.006), 0.0, 1.0, hole); spec *= 1.0 - hole; shade *= 1.0 - hole;

	// ---- dirt: a veil of dust, crusts where it is thick
	if (dirt > 0.004) {
		float cloud = d_wide.r * 0.5 + d_wide.a * 0.3 + d_rust.a * 0.2;
		// Dust dulls everything evenly and is thinner on the high spots. Only the thickest of it cakes, and that has soft borders too.
		float veil = 1.0 - exp(-dirt * (1.1 + 1.5 * cloud) + grain * 0.12 * dirt), crust = edge(dirt + (cloud - 0.5) * 0.5 + (d_rust.r - 0.5) * 0.22, 0.93, 0.20, k);
		vec3 dc = mix(vec3(0.250, 0.212, 0.163), vec3(0.150, 0.118, 0.084), crust * 0.8) * (0.88 + 0.24 * d_rust.a);
		float hides = clamp(veil * 0.86 + crust * 0.14, 0.0, 0.97);
		cover(matte, mirror, rough, dc, 0.0, 0.95, hides); mirror *= 1.0 - min(1.0, veil * 1.2); rough = mix(rough, 0.95, min(1.0, veil * 1.5)); spec = mix(spec, 0.22, veil);
		slope = slope * (1.0 - 0.6 * hides) + s_rust * 0.22 * crust + s_wide * 0.08 * veil + g_rag * 0.0002 * k * 0.1;
		porous = max(porous, veil);
	}

	// ---- water
	float wet = max(rain, has_state ? smoothstep(0.02, 0.35, c.a - dried * (0.75 + 0.5 * d_wide.r)) : 0.0);
	if (wet > 0.0) {
		vec3 s_drop, s_small;
		vec4 dr = lay(detail_water, l, WATER_TILE * 0.9, WATER_STEEP, s_drop), ds = lay(detail_water, l, WATER_TILE * 1.47, WATER_STEEP, s_small);
		// Two sizes of the pattern share the metal between them, or the eye finds the tile at once.
		float here = smoothstep(0.42, 0.58, d_wide.a), least = 1.0 - 0.95 * wet;
		vec2 two = smoothstep(vec2(least), vec2(least + 0.08), vec2(dr.r * here, ds.r * (1.0 - here)) * 1.15);
		float sheet = max(porous, smoothstep(0.75, 0.35, gloss)) * wet, drop = max(two.x, two.y) * (1.0 - sheet);
		s_drop = s_drop * two.x + s_small * two.y;
		matte *= 1.0 - 0.48 * wet * porous;
		slope = slope * (1.0 - 0.55 * sheet) + s_drop * (1.0 - sheet) * 0.6;
		rough = mix(mix(rough, 0.16, sheet * 0.85), 0.03, max(drop, 0.35 * wet * (1.0 - sheet)));
		spec = mix(spec, 0.5, wet);
	}

	slope += bend;
	vec3 up = normalize(n - (slope - n * dot(slope, n)));
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(dir_from_rest(up), 0.0)).xyz);
	vec3 col = matte + mirror;
	ALBEDO = col;
	METALLIC = luma(mirror) / max(luma(col), 1e-4);
	SPECULAR = spec;
	ROUGHNESS = clamp(rough, 0.03, 1.0);
	AO = shade * (vertex_shade ? COLOR.r : 1.0) * mix(0.35, 1.0, texture(shade_tex, UV2).r);      // never quite black: a bake can hit the back of its own sheet
	AO_LIGHT_AFFECT = 0.35;
}
