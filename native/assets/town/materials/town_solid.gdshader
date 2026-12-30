// Everything built in town: one texture array, one draw per building. What a surface is made of, its color, its decay and its lamps travel in the mesh.
shader_type spatial;
#include "res://assets/town/materials/layers.gdshaderinc"
#include "res://assets/town/materials/lamps.gdshaderinc"
uniform sampler2DArray albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float wet : hint_range(0.0, 1.0) = 0.0;
varying flat vec2 v_what; // layer, decay
varying vec3 v_world;
varying vec3 v_n;
varying flat vec3 v_one; varying flat vec4 v_col; // direction and color of one corner
void vertex() {
	float l = floor(UV2.x + 0.02); v_what = vec2(l, clamp((UV2.x - l - 0.05) / 0.9, 0.0, 1.0));
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; v_n = normalize(mat3(MODEL_MATRIX) * NORMAL); v_one = v_n; v_col = COLOR;
}
void fragment() {
	vec4 L = LAYER[int(v_what.x)]; vec4 a = texture(albedo_tex, vec3(UV, v_what.x)); vec4 d = texture(detail_tex, vec3(UV, v_what.x));
	// With MSAA a pixel is also drawn when its middle lies outside the triangle. On edges seen from the side the direction is then guessed far beyond its corners
	// (it gets longer than 1) and may point at any lamp: rows of sparks on battens, gutters and sheets. There one corner has to do.
	bool out_of_it = dot(v_n, v_n) > 1.01; vec3 n = out_of_it ? v_one : v_n / max(length(v_n), 0.001);
	vec4 col = out_of_it ? v_col : COLOR; vec3 tint = pow(max(col.rgb, vec3(0.0)), vec3(2.2)); float h = col.a * 8.0;
	// corrugated sheets from far away: waves smaller than a few pixels shimmer in rings, so their mean direction takes over
	float px = length(fwidth(v_world)); bool wave = UV2.y > 0.002 && UV2.y < 0.008; float flat_ = wave ? smoothstep(0.010, 0.036, px) : 0.0;
	if (flat_ > 0.0) {
		vec3 b = (INV_VIEW_MATRIX * vec4(BINORMAL, 0.0)).xyz; vec3 mean_n = UV2.y < 0.0045 ? vec3(sign(n.x), 0.0, 0.0) : vec3(0.0, 0.0, sign(n.z));
		if (abs(n.y) > 0.3 && dot(b, b) > 0.1) { b = normalize(b); mean_n = normalize(vec3(0.0, sign(n.y), 0.0) - b * b.y * sign(n.y)); }
		n = normalize(mix(n, mean_n, flat_) + vec3(0.0, 0.0001, 0.0));
	}
	float side = 1.0 - abs(n.y);
	vec2 p = abs(n.y) > 0.6 ? v_world.xz : vec2((wave ? UV2.y > 0.0045 : abs(n.z) > abs(n.x)) ? v_world.x : v_world.z, v_world.y); // one axis (for corrugated sheets that of the whole wall, or every flank would be a stripe), never a mix: on round things a mix runs through meters of noise and draws rings
	vec4 g = texture(noise_tex, p * 0.19); vec4 g2 = texture(noise_tex, p * 0.043 + 0.37);
	float streak = texture(noise_tex, vec2(p.x * 0.31 + g2.g * 0.05, p.y * 0.021)).b * 0.6 + texture(noise_tex, vec2(p.x * 0.083, p.y * 0.012)).r * 0.4;
	vec3 c = a.rgb * tint * L.x; float rough = d.b; float metal = L.y; float sea = max(n.z, 0.0) * side; float ao = d.a;
	c *= 0.90 + 0.20 * g2.r;
	// sun and salt pale what faces the sea
	float grey = dot(c, vec3(0.3, 0.6, 0.1)); c = mix(c, vec3(grey) * 1.08 + 0.02, 0.16 * sea * (1.0 - metal)); rough = mix(rough, 0.95, 0.25 * sea);
	// rain runs down, splash and dust sit at the foot
	c *= 1.0 - 0.13 * side * smoothstep(0.48, 0.80, streak) * smoothstep(0.1, 0.8, h) * smoothstep(0.35, 0.65, g2.b);
	float foot = side * smoothstep(0.75, 0.0, h + 0.55 * g.r - 0.1); c = mix(c, vec3(0.105, 0.095, 0.078), 0.62 * foot); rough = mix(rough, 0.92, foot);
	float moss = side * max(-n.z, 0.0) * smoothstep(1.3, 0.0, h + g.g) * smoothstep(0.45, 0.75, g2.g); c = mix(c, vec3(0.075, 0.095, 0.045), 0.5 * moss);
	// decay: rust, bare wood, bare render, stain
	float k = v_what.y; float amt = k * (1.0 + 0.45 * sea); 
	if (amt > 0.01) {
		float nz; float m;
		if (L.w > 1.5) { // paint and render let go board by board, in flakes
			bool wood = v_what.x < 1.5; vec2 q = wood ? UV * 2.0 : p; // boards of 14 cm along U; render and brick are one skin
			float bd = wood ? floor(q.y / 0.14 + 0.02) : 0.0; vec4 f = texture(noise_tex, vec2(q.x * 0.5 + fract(sin(bd * 12.9898) * 43758.5) * 3.0, q.y * (wood ? 1.7 : 0.55)));
			nz = 0.40 * f.r + 0.12 * f.g + 0.18 * a.a + 0.30 * g2.r; float t = 0.82 - 0.36 * amt; m = smoothstep(t, t + 0.035, nz);
		} else { nz = 0.45 * g.r + 0.25 * g.g + 0.2 * a.a + 0.25 * streak * side + 0.12; m = smoothstep(1.06 - amt, 1.14 - amt * 0.92, nz); }
		float grain = 0.45 + 0.62 * texture(noise_tex, p * vec2(1.9, 1.3)).g + 0.48 * texture(noise_tex, p * 5.7 + 0.21).r; // scale and pits, or rust is a cloud when one stands before it
		vec3 bare = L.w < 0.5 ? c * 0.55 : L.w < 1.5 ? mix(vec3(0.070, 0.036, 0.022), vec3(0.150, 0.076, 0.040), g.g) * grain : L.w < 2.5 ? vec3(0.25, 0.23, 0.20) * (0.65 + 0.6 * a.a) : vec3(0.23, 0.215, 0.19) * (0.7 + 0.5 * g.g);
		c = mix(c, bare, m * 0.94); rough = mix(rough, 0.92, m); metal *= 1.0 - m;
		float halo = smoothstep(0.90 - amt, 1.06 - amt, nz) * (1.0 - m) * step(0.5, L.w) * step(L.w, 1.5); c = mix(c, c * vec3(0.72, 0.52, 0.38), 0.5 * halo);
	}
	float w = wet * (0.55 + 0.45 * smoothstep(0.2, 0.9, n.y)); c *= 1.0 - 0.35 * w * (1.0 - metal); rough = mix(rough, 0.18 + 0.4 * rough, w);
	if (!(c.r + c.g + c.b < 50.0)) c = vec3(0.2); ALBEDO = c; ROUGHNESS = clamp(rough, 0.08, 1.0); METALLIC = metal; SPECULAR = 0.42; AO = ao * (1.0 + clamp(UV2.y, -1.0, 0.0)); AO_LIGHT_AFFECT = 0.25;
	// One broken pixel is a black dot with a white ball of glow around it: slivers may have no direction of their own.
	if (!(dot(NORMAL, NORMAL) > 0.1)) NORMAL = VIEW; if (!(dot(TANGENT, TANGENT) > 0.1) || !(dot(BINORMAL, BINORMAL) > 0.1)) { TANGENT = normalize(cross(NORMAL, vec3(0.31, 0.93, 0.19))); BINORMAL = cross(NORMAL, TANGENT); }
	if (out_of_it) NORMAL = normalize((VIEW_MATRIX * vec4(v_one, 0.0)).xyz);
	if (flat_ > 0.0) NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(n, 0.0)).xyz, flat_));
	NORMAL_MAP = vec3(d.rg, 1.0); NORMAL_MAP_DEPTH = L.z;
	EMISSION = ALBEDO * (1.0 - metal) * (1.0 + clamp(UV2.y, -1.0, 0.0)) * town_night(v_world, CAMERA_POSITION_WORLD, clamp(n.y, 0.0, 1.0) * smoothstep(1.6, 1.25, h));
	if (UV2.y > 0.012) { // lamps: 0..1 a lit room, 1..2 a bulb or a light box
		float bulb = step(1.0, UV2.y); float on = smoothstep(0.0, 0.05, night - (UV2.y - bulb) * 0.9); EMISSION = mix(c * vec3(1.0, 0.66, 0.36) * 2.6 + vec3(0.03, 0.017, 0.007), tint * 3.2, bulb) * on;
	}
}
