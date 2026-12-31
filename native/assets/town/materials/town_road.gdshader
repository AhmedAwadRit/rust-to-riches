// Roads. UV is meters across and along, UV2 finds the place in the road mask: patches, cracks, paint, dirt.
shader_type spatial;
#include "res://assets/town/materials/lamps.gdshaderinc"
#include "res://assets/town/materials/rings.gdshaderinc"
uniform sampler2DArray albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D mask_tex : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wet : hint_range(0.0, 1.0) = 0.0;
varying vec3 v_world;
void vertex() { v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	int kind = int(COLOR.r * 10.0 + 0.5); vec2 w = v_world.xz; vec4 m = texture(mask_tex, UV2); vec4 g = texture(noise_tex, w * 0.13); vec4 g2 = texture(noise_tex, w * 0.021 + 0.4);
	float l = abs(UV.x); vec2 dx = dFdx(w), dy = dFdy(w); bool hard = kind == 4 || kind == 5; int base = hard ? 2 : kind == 7 ? 6 : 0; float tile = hard ? 2.1 : kind == 7 ? 3.0 : 3.6;
	vec4 a = textureGrad(albedo_tex, vec3(w / tile, float(base)), dx / tile, dy / tile); vec4 d = textureGrad(detail_tex, vec3(w / tile, float(base)), dx / tile, dy / tile);
	float lane = kind == 7 ? 0.0 : 1.95; float dt = (abs(l - lane) - 0.74) / 0.27; float dl = (l - lane) / 0.30; float track = exp(-dt * dt); float oil = exp(-dl * dl) * (0.5 + 0.7 * g.r);
	// old asphalt is clearly darker than the sidewalk
	vec3 c = a.rgb * (hard ? 0.86 : kind == 7 ? 1.0 : 0.64); float rough = d.b; vec2 nn = d.rg; float depth = 0.9; float ao = d.a;
	if (kind == 2) { c *= 0.88; depth = 1.6; }
	if (kind == 6) { // stone setts come through where wheels have worn the asphalt
		vec2 q = vec2(UV.y, UV.x) / 1.9; vec4 sa = textureGrad(albedo_tex, vec3(q, 3.0), dx / 1.9, dy / 1.9); vec4 sd = textureGrad(detail_tex, vec3(q, 3.0), dx / 1.9, dy / 1.9);
		float s = smoothstep(0.40, 0.62, 0.55 * g2.r + 0.32 * g.r + 0.24 * track + 0.10 * sa.a - 0.10); c = mix(c * 0.92, sa.rgb, s); rough = mix(rough, sd.b - 0.12 * track, s); nn = mix(nn, sd.rg, s); depth = mix(0.9, 1.3, s); ao = mix(ao, sd.a, s);
	}
	if (kind == 4) { float fine = 1.0 - smoothstep(0.015, 0.045, fwidth(UV.y)); float r = sin(UV.y * TAU / 0.10) * fine; c *= 0.93 + 0.05 * r; nn.y += 0.10 * cos(UV.y * TAU / 0.10) * fine; } // brushed grooves, gone before they shimmer
	// patches of newer asphalt
	float patch = smoothstep(0.42, 0.58, m.r + (g.a - 0.5) * 0.12);
	if (patch > 0.01) { vec4 pa = textureGrad(albedo_tex, vec3(w / 2.0, 1.0), dx / 2.0, dy / 2.0); vec4 pd = textureGrad(detail_tex, vec3(w / 2.0, 1.0), dx / 2.0, dy / 2.0); float tone = smoothstep(0.55, 1.0, m.r); vec3 pc = pa.rgb * mix(1.35, 0.92, tone); c = mix(c, pc, patch); rough = mix(rough, pd.b, patch); nn = mix(nn, pd.rg, patch); }
	c *= 0.86 + 0.28 * g2.r; c *= 1.0 + 0.10 * track - 0.26 * oil * (hard ? 0.8 : 1.0); rough = clamp(rough - 0.13 * track - 0.12 * oil, 0.2, 1.0);
	// cracks and joints
	float cr = 1.0 - smoothstep(0.03, 0.13, m.g + (g.a - 0.5) * 0.05); c = mix(c, vec3(0.022, 0.021, 0.020), cr * 0.85); rough = mix(rough, 0.75, cr);
	// paint, worn thin where wheels go
	float worn = 0.30 * track + 0.42 * g.r + 0.30 * (1.0 - a.a); float pt = smoothstep(0.47, 0.53, m.b) * (1.0 - smoothstep(0.52, 0.74, worn)); c = mix(c, vec3(0.62, 0.61, 0.56) * (0.75 + 0.3 * g.g), pt * 0.88); rough = mix(rough, 0.6, pt); depth *= 1.0 - 0.5 * pt;
	// dirt washes to the edge and stays in the gutter
	float edge = 1.0 - smoothstep(0.0, 0.26, COLOR.g + 0.10 * (g.r - 0.5)); float dirt = clamp(edge * 0.75 + (kind == 3 ? 0.35 * edge : 0.0), 0.0, 0.9); c = mix(c, vec3(0.095, 0.085, 0.068) * (0.7 + 0.6 * g.g), dirt * 0.7); rough = mix(rough, 0.95, dirt);
	float stain = smoothstep(0.1, 0.9, m.a) * (0.6 + 0.5 * g.r); c *= 1.0 - 0.55 * stain; rough = mix(rough, 0.42, stain * 0.7);
	float low = g2.r * 0.6 + edge * 0.35 + 0.2 * m.a; float damp = clamp((low * 0.7 + g.r * 0.4 - mix(0.80, 0.0, wet)) * 5.5, 0.0, 1.0) * step(0.001, wet), film = smoothstep(0.55, 1.0, damp); // wheels and wind dry the high spots first
	float pud = min(wet * 4.0, 1.0) * smoothstep(0.0, 0.12, low - 0.50 - 0.08 * (1.0 - wet)); c *= 1.0 - 0.44 * damp; rough = mix(rough, 0.27, damp * 0.8); rough = mix(rough, 0.15, film * 0.75); rough = mix(rough, 0.03, pud); nn = mix(nn, vec2(0.5), max(pud, film * 0.55));
	ALBEDO = c; ROUGHNESS = rough; SPECULAR = mix(0.35, 0.5, max(pud, film)); AO = ao; AO_LIGHT_AFFECT = 0.2; vec3 t = normalize(nn.xyy * 2.0 - 1.0);
	vec2 b = (nn - 0.5) * 2.0 * depth; if (rain > 0.0 && pud > 0.02) b += rings(w, dx, dy) * pud; vec3 wn = normalize(NORMAL + (VIEW_MATRIX * vec4(b.x, 0.0, -b.y, 0.0)).xyz * 0.9); NORMAL = wn; EMISSION = c * town_night(v_world, CAMERA_POSITION_WORLD, 1.0);
}
