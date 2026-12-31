// Ground between things. COLOR: grass, dirt, gravel, leaves; what is missing to 1 is the hard surface named in UV2.x.
// Lots have a painted mask (UV2.y = 1, UV finds the place in it): newer asphalt, cracks, bay lines, wheel tracks, oil, standing water. See art/town/lotmap.py.
shader_type spatial;
#include "res://assets/town/materials/lamps.gdshaderinc"
#include "res://assets/town/materials/rings.gdshaderinc"
uniform sampler2DArray albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D lot_tex : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wet : hint_range(0.0, 1.0) = 0.0;
uniform vec3 out_light = vec3(0.0); // The garage's light grid reaches four meters out onto the apron and holds the room's light there. The sun drowns that; under a shut sky it lay before the gates as a black carpet. This is the light that is missing.
varying vec3 v_world; varying flat float v_hard; varying flat float v_lot;
void vertex() { v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_hard = floor(UV2.x + 0.5); v_lot = UV2.y; }
void lay(float w, float layer, float tile, vec3 tone, vec2 p, vec2 dx, vec2 dy, inout vec3 c, inout vec4 d, inout float sum) {
	if (w < 0.02) return;
	vec4 a = textureGrad(albedo_tex, vec3(p / tile, layer), dx / tile, dy / tile); vec4 e = textureGrad(detail_tex, vec3(p / tile, layer), dx / tile, dy / tile);
	float k = pow(clamp(w, 0.0, 1.0), 1.4) * (0.12 + a.a); k = k * k; c += mix(vec3(dot(a.rgb, vec3(0.3, 0.6, 0.1))), a.rgb, 0.72) * tone * k; d += e * k; sum += k;
}
void fragment() {
	vec2 w = v_world.xz; vec2 dx = dFdx(w), dy = dFdy(w); vec4 g = texture(noise_tex, w * 0.11); vec4 g2 = texture(noise_tex, w * 0.017 + 0.2); vec4 g3 = texture(noise_tex, vec2(w.y, -w.x) * 0.047 + 0.7); vec4 q = COLOR;
	// two noises of different size, one turned: the edge between two grounds never repeats
	float hard = clamp(1.0 - q.r - q.g - q.b - q.a, 0.0, 1.0); float brk = (g.r * 0.5 + g3.r * 0.5 - 0.5) * 1.9; vec4 k = clamp(q + brk * q * (1.0 - q) * 2.0, 0.0, 1.0);
	vec3 c = vec3(0.0); vec4 d = vec4(0.0); float s = 0.0; float dry = smoothstep(0.42, 0.68, g2.r * 0.65 + g.g * 0.35); float asphalt = step(v_hard, 1.5);
	lay(k.r * (1.0 - dry), 4.0, 2.3, vec3(0.92, 0.88, 0.74), w, dx, dy, c, d, s); lay(k.r * dry, 5.0, 2.0, vec3(0.88, 0.87, 0.76), w, dx, dy, c, d, s); lay(k.g, 6.0, 3.0, vec3(0.86), w, dx, dy, c, d, s); lay(k.b, 7.0, 1.7, vec3(0.74, 0.76, 0.78), w, dx, dy, c, d, s); lay(k.a, 9.0, 3.0, vec3(0.62, 0.62, 0.60), w, dx, dy, c, d, s);
	lay(hard, v_hard, v_hard < 0.5 ? 3.6 : 2.1, v_hard < 0.5 ? vec3(0.66, 0.67, 0.69) : vec3(0.84, 0.85, 0.86), w, dx, dy, c, d, s);
	c /= max(s, 1e-4); d /= max(s, 1e-4); c *= 0.74 + 0.52 * g2.g; c = mix(c, c * vec3(1.06, 0.98, 0.86), g2.r);
	// heath: darker growth in the grass, in patches of some meters
	float heath = q.r * smoothstep(0.50, 0.62, g3.g * 0.55 + g2.b * 0.30 + g.b * 0.15); c = mix(c, c * vec3(0.52, 0.60, 0.50), heath * 0.85);
	float still = 0.0; vec2 nd = d.rg; float rough = d.b;
	// big flat yards: each pour has its own gray, joints between them
	if (hard > 0.4) {
		if (v_hard > 1.5 && v_hard < 2.5 || v_hard > 10.5) { vec2 cell = floor(w / 4.0 + 0.5); float h = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5); c *= 0.86 + 0.26 * h; vec2 j = abs(fract(w / 4.0 + 0.5) - 0.5) * 4.0; float fw = length(dx) + length(dy); float e = (1.0 - smoothstep(0.012, 0.03 + 0.5 * fw, min(j.x, j.y))) * min(1.0, 0.045 / (fw + 0.02)); c *= 1.0 - 0.6 * e; }
		c *= 1.0 - 0.30 * smoothstep(0.62, 0.86, g2.b * 0.5 + g.r * 0.5);
	}
	if (v_lot > 0.5) {
		vec4 m = texture(lot_tex, UV); float patch = smoothstep(0.30, 0.52, m.r + (g.a - 0.5) * 0.16);
		if (patch > 0.01) { vec4 pa = textureGrad(albedo_tex, vec3(w / 2.0, 1.0), dx / 2.0, dy / 2.0); vec4 pd = textureGrad(detail_tex, vec3(w / 2.0, 1.0), dx / 2.0, dy / 2.0); c = mix(c, pa.rgb * mix(1.75, 1.0, smoothstep(0.55, 0.95, m.r)) * (0.85 + 0.3 * g2.r), patch); rough = mix(rough, pd.b, patch); nd = mix(nd, pd.rg, patch); }
		float solid_here = max(smoothstep(0.35, 0.7, hard + 0.2 * g.r), patch); float cr = (1.0 - smoothstep(0.045, 0.16, m.g + (g.a - 0.5) * 0.06)) * solid_here;
		c = mix(c, mix(vec3(0.024, 0.023, 0.021), vec3(0.060, 0.066, 0.026), smoothstep(0.50, 0.66, g3.r)), cr * 0.86); rough = mix(rough, 0.8, cr);
		float worn = 0.62 * g.r + 0.30 * g3.g + 0.25 * m.a; float pt = smoothstep(0.44, 0.54, m.b) * (1.0 - smoothstep(0.46, 0.70, worn)) * solid_here; c = mix(c, vec3(0.50, 0.49, 0.44) * (0.75 + 0.3 * g.g), pt * 0.85); rough = mix(rough, 0.6, pt);
		float stain = smoothstep(0.06, 0.86, m.a) * (0.55 + 0.6 * g.r); c *= 1.0 - 0.62 * stain; rough = mix(rough, 0.45, stain * 0.6 * solid_here); still = smoothstep(0.90, 0.97, m.a);
	}
	float level = smoothstep(0.9970, 0.9992, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y); // water runs off everything that is not flat, and what stays is a puddle, not a lake
	float low = g2.r * 0.50 + g.r * 0.34 + g3.r * 0.16, pool = g.r * 0.42 + g3.r * 0.42 + g2.r * 0.16 + 0.05 * smoothstep(17.0, 9.0, distance(w, vec2(-3.0, 7.0))); // it dries from the high spots down, and the puddles shrink last
	float damp = clamp((low - mix(0.78, 0.10, wet)) * 5.5, 0.0, 1.0) * step(0.001, wet), full = min(wet * 4.0, 1.0), film = smoothstep(0.55, 1.0, damp) * hard; // film: water stands in the pores of asphalt and evens it out
	float pud = max(full * level * smoothstep(0.0, 0.05, pool - 0.615 - 0.10 * (1.0 - wet)) * smoothstep(0.35, 0.6, hard + q.g + q.b), still); c *= 1.0 - mix(0.35, 0.46, clamp(hard + q.b, 0.0, 1.0)) * damp; c *= 1.0 - 0.45 * max(still, pud); rough = mix(rough, 0.30, damp * mix(0.4, 0.85, hard)); rough = mix(rough, 0.16, film * 0.75); rough = mix(rough, 0.03, pud); vec2 b = (nd - 0.5) * 2.0 * mix(1.2, 0.0, pud) * (1.0 - 0.55 * film); if (rain > 0.0 && pud > 0.02) b += rings(w, dx, dy) * pud;
	ALBEDO = c; ROUGHNESS = clamp(rough, 0.03, 1.0); SPECULAR = mix(mix(0.14, 0.4, max(damp, hard * 0.5)), 0.5, max(pud, film)); AO = d.a; AO_LIGHT_AFFECT = 0.3; NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(b.x, 0.0, -b.y, 0.0)).xyz);
	EMISSION = c * town_night(v_world, CAMERA_POSITION_WORLD, 1.0);
	// On a wet night the lit room comes through that grid and clouds keep the moon off the rest: a straight edge again. So it fades toward there.
	if (night > 0.0 && wet > 0.0 && abs(w.x) < 8.3 && w.y < 3.95 && w.y > -10.65) AO *= mix(1.0, mix(0.5, 1.0, smoothstep(0.0, 3.0, 3.95 - w.y) * smoothstep(0.5, 1.8, 8.3 - abs(w.x))), min(night * wet * 2.0, 1.0));
	if (out_light.g > 0.0 && abs(w.x) < 8.3 && w.y < 3.95 && w.y > -10.65) EMISSION += out_light * (c * mix(1.0, d.a, 0.5) + mix(0.02, 0.6, pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0)) * (1.0 - ROUGHNESS) * (1.0 - ROUGHNESS));
}
