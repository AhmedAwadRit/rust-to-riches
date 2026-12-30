// Ground between things. COLOR: grass, dirt, gravel, leaves; what is missing to 1 is the hard surface named in UV2.x.
shader_type spatial;
uniform sampler2DArray albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float wet : hint_range(0.0, 1.0) = 0.0;
varying vec3 v_world; varying flat float v_hard;
void vertex() { v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_hard = floor(UV2.x + 0.5); }
void lay(float w, float layer, float tile, vec3 tone, vec2 p, vec2 dx, vec2 dy, inout vec3 c, inout vec4 d, inout float sum, inout float top) {
	if (w < 0.02) return;
	vec4 a = textureGrad(albedo_tex, vec3(p / tile, layer), dx / tile, dy / tile); vec4 e = textureGrad(detail_tex, vec3(p / tile, layer), dx / tile, dy / tile);
	float k = pow(clamp(w, 0.0, 1.0), 1.4) * (0.12 + a.a); k = k * k; c += mix(vec3(dot(a.rgb, vec3(0.3, 0.6, 0.1))), a.rgb, 0.72) * tone * k; d += e * k; sum += k;
}
void fragment() {
	vec2 w = v_world.xz; vec2 dx = dFdx(w), dy = dFdy(w); vec4 g = texture(noise_tex, w * 0.11); vec4 g2 = texture(noise_tex, w * 0.017 + 0.2); vec4 q = COLOR;
	float hard = clamp(1.0 - q.r - q.g - q.b - q.a, 0.0, 1.0); float brk = (g.r - 0.5) * 1.3; vec4 k = clamp(q + brk * q * (1.0 - q) * 2.0, 0.0, 1.0);
	vec3 c = vec3(0.0); vec4 d = vec4(0.0); float s = 0.0, t = 0.0; float dry = smoothstep(0.42, 0.68, g2.r * 0.65 + g.g * 0.35);
	lay(k.r * (1.0 - dry), 4.0, 2.3, vec3(0.92, 0.88, 0.74), w, dx, dy, c, d, s, t); lay(k.r * dry, 5.0, 2.0, vec3(0.92, 0.90, 0.80), w, dx, dy, c, d, s, t); lay(k.g, 6.0, 3.0, vec3(0.95), w, dx, dy, c, d, s, t); lay(k.b, 7.0, 1.7, vec3(0.92, 0.94, 0.96), w, dx, dy, c, d, s, t); lay(k.a, 9.0, 3.0, vec3(0.62, 0.62, 0.60), w, dx, dy, c, d, s, t); lay(hard, v_hard, v_hard < 0.5 ? 3.6 : 2.1, vec3(0.97, 0.98, 1.0), w, dx, dy, c, d, s, t);
	c /= max(s, 1e-4); d /= max(s, 1e-4); c *= 0.80 + 0.40 * g2.g; c = mix(c, c * vec3(1.06, 0.98, 0.86), g2.r);
	// big flat yards: oil, damp, joints between pours
	if (hard > 0.6) { c *= 1.0 - 0.32 * smoothstep(0.62, 0.86, g2.b * 0.5 + g.r * 0.5); if (v_hard > 1.5 && v_hard < 2.5 || v_hard > 10.5) { vec2 j = abs(fract(w / 4.0 + 0.5) - 0.5) * 4.0; float e = 1.0 - smoothstep(0.012, 0.03, min(j.x, j.y)); c *= 1.0 - 0.65 * e; } }
	float pud = wet * smoothstep(0.56, 0.68, g2.r); c *= 1.0 - 0.35 * wet; float rough = mix(d.b, 0.5, wet * 0.5); rough = mix(rough, 0.03, pud * step(0.5, hard + q.g)); vec2 b = (d.rg - 0.5) * 2.0 * mix(1.2, 0.0, pud);
	ALBEDO = c; ROUGHNESS = clamp(rough, 0.03, 1.0); SPECULAR = 0.3; AO = d.a; AO_LIGHT_AFFECT = 0.3; NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(b.x, 0.0, -b.y, 0.0)).xyz);
}
