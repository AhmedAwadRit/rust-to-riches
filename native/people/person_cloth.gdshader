shader_type spatial;
render_mode cull_disabled;
// One piece of clothing in up to three dyes. map_m: R light and dark (0.5 = as dyed), G where dye b goes, B where dye c goes, A shine.
uniform sampler2D map_m : filter_linear_mipmap_anisotropic;
uniform sampler2D map_n : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D weave : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 a : source_color = vec3(0.4);
uniform vec3 b : source_color = vec3(0.3);
uniform vec3 c : source_color = vec3(0.8);
uniform float weave_scale = 40.0;
uniform float weave_depth = 0.5;
uniform float relief = 1.0;
uniform float rough = 0.9;
uniform float fuzz = 0.0;       // fleece and wool catch light at the edges
uniform float worn = 0.0;       // faded on high spots, dirty in low ones
uniform float check = 0.0;      // tartan and flannel, in dyes b and c
uniform float check_size = 9.0;

void fragment() {
	vec4 m = texture(map_m, UV);
	// Threads and stitches fade out where they get smaller than a pixel.
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY // OpenGL has no textureQueryLod
	vec2 wx = dFdx(UV) * weave_scale * vec2(textureSize(weave, 0)), wy = dFdy(UV) * weave_scale * vec2(textureSize(weave, 0));
	float lod = 0.5 * log2(max(max(dot(wx, wx), dot(wy, wy)), 1e-12));
#else
	float lod = textureQueryLod(weave, UV * weave_scale).y;
#endif
	vec4 w = mix(texture(weave, UV * weave_scale), vec4(0.5, 0.5, 0.6, 0.5), smoothstep(0.6, 2.4, lod));
	vec3 col = a;
	if (check > 0.0) {
		vec2 q = fract(UV * check_size);
		vec2 wide = step(vec2(0.5), q);
		vec2 thin = step(abs(q - 0.25), vec2(0.022)) + step(abs(q - 0.75), vec2(0.014));
		float twill = 0.5 + 0.5 * step(0.5, fract((UV.x + UV.y) * check_size * 22.0));
		col = mix(col, b, check * (wide.x + wide.y) * 0.5 * (0.75 + 0.25 * twill));
		col = mix(col, c, check * clamp(thin.x + thin.y, 0.0, 1.0) * 0.4 * twill);
		col = mix(col, c, m.b);
	} else {
		col = mix(col, b, m.g);
		col = mix(col, c, m.b);
	}
	col *= 0.24 + 1.52 * m.r;
	col *= 0.82 + 0.36 * w.a;
	col = mix(col, col * 1.35 + 0.02, worn * smoothstep(0.5, 0.75, m.r));
	col = mix(col, vec3(0.03, 0.026, 0.02), worn * 0.4 * smoothstep(0.5, 0.2, m.r));
	// Wool is lighter at its edges. Not with RIM: on something this rough it covers everything and leaves dark holes where the folds face the eye.
	col *= 1.0 + fuzz * (0.6 + 3.5 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0));
	ALBEDO = col;
	ROUGHNESS = mix(rough, 0.35, m.a);
	METALLIC = m.a * 0.6;
	SPECULAR = 0.3;
	vec3 n = texture(map_n, UV).rgb;
	vec2 fold = n.xy - 0.5;
	n.xy = 0.5 + fold / (1.0 + min(1.0, fuzz * 8.0) * 5.0 * length(fold)) + (w.rg - 0.5) * weave_depth;   // soft cloth has no sharp folds
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = relief;
	AO = 0.72 + 0.28 * w.b;
}
