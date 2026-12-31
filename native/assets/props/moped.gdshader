shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// The moped's metal, rubber, cloth and wood. Works like assets/materials/shaders/worn.gdshaderinc and reads the same three things that the kit writes:
// UV in meters, UV2 = (how much of an edge, how open to the air), COLOR = the paint. On top of that it rusts, and rain runs over it.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D grunge_tex : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D rust_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D water_tex : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform float size_m = 1.0;
uniform float gain = 1.0;
uniform float normal_depth : hint_range(0.0, 3.0) = 0.5;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform float rough_mul = 1.0;
uniform float rough_add = 0.0;
group_uniforms wear;
uniform float edge_wear : hint_range(0.0, 1.5) = 0.4;
uniform float scratches : hint_range(0.0, 1.0) = 0.2;
uniform vec3 under_albedo : source_color = vec3(0.35, 0.34, 0.33);
uniform float under_metallic : hint_range(0.0, 1.0) = 0.7;
uniform float under_rough : hint_range(0.0, 1.0) = 0.5;
uniform float rust : hint_range(0.0, 1.0) = 0.0;
group_uniforms dirt;
uniform float grime : hint_range(0.0, 1.5) = 0.6;
uniform float dust : hint_range(0.0, 1.0) = 0.2;
uniform float porous : hint_range(0.0, 1.0) = 0.0; // 1: soaks water up and turns dark, 0: drops stand on it
instance uniform float rain : hint_range(0.0, 1.0) = 0.0;

const vec3 GRIME = vec3(0.045, 0.036, 0.027);
const vec3 DUST = vec3(0.30, 0.265, 0.21);
varying vec3 w_normal;

vec3 to_lin(vec3 c) { return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }

void vertex() { w_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL); }

void fragment() {
	vec2 uv = UV / size_m;
	vec4 g = texture(grunge_tex, UV * 1.7), wide = texture(grunge_tex, UV * 0.55 + 0.31);
	vec3 orm = texture(orm_tex, uv).rgb;
	vec3 col = texture(albedo_tex, uv).rgb * gain * to_lin(COLOR.rgb) * mix(0.86, 1.1, wide.a);
	float rough = clamp(orm.g * rough_mul + rough_add + (g.r - 0.5) * 0.12, 0.05, 1.0), metal = metallic * orm.b, open = clamp(UV2.y, 0.0, 1.0), soak = porous;
	// paint or chrome gone at the edges and in the scratches
	float bare = smoothstep(g.r - 0.07, g.r + 0.07, UV2.x * edge_wear);
	bare = max(bare, step(0.001, scratches) * smoothstep(1.0 - scratches * 0.8, 1.05 - scratches * 0.4, g.b));
	col = mix(col, under_albedo * mix(0.75, 1.2, g.a), bare); metal = mix(metal, under_metallic, bare); rough = mix(rough, under_rough, bare);
	// rust: from bare edges and from corners where water stands, in patches
	float seat = rust * (0.55 + 0.65 * UV2.x + 0.75 * (1.0 - open)) + (wide.g - 0.5) * 0.55 + (g.r - 0.5) * 0.30;
	float eaten = rust > 0.0 ? smoothstep(0.50, 0.62, seat) : 0.0, stain = rust > 0.0 ? smoothstep(0.34, 0.56, seat) * 0.45 : 0.0;
	vec3 rc = texture(rust_tex, UV * 1.6).rgb;
	col = mix(mix(col, col * vec3(0.72, 0.50, 0.34), stain), rc * 0.85, eaten); metal *= 1.0 - eaten; rough = mix(rough, 0.92, max(eaten, stain * 0.6)); soak = max(soak, eaten);
	// dirt in the corners, dust on top
	float d = clamp(grime * ((1.0 - open) * 1.15 + (g.g - 0.55) * 0.35), 0.0, 0.9);
	col = mix(col, GRIME, d); metal *= 1.0 - d; rough = mix(rough, 0.85, d);
	float du = dust * smoothstep(0.45, 0.95, FRONT_FACING ? w_normal.y : -w_normal.y) * mix(0.45, 1.0, g.r) * (1.0 - rain);
	col = mix(col, DUST, du); metal *= 1.0 - du; rough = mix(rough, 0.95, du);
	vec3 nm = texture(normal_tex, uv).rgb; float depth = normal_depth * (1.0 + eaten);
	if (rain > 0.0) {
		float drop = smoothstep(1.0 - 0.80 * rain, 1.04 - 0.72 * rain, texture(water_tex, UV * 9.0).r) * (1.0 - soak);
		col *= 1.0 - rain * mix(0.12, 0.50, soak);
		rough = mix(mix(rough, rough * 0.55, rain), 0.04, drop); depth = mix(depth, depth * 0.6, rain * soak);
		nm.xy = mix(nm.xy, vec2(0.5) + clamp(vec2(dFdx(drop), dFdy(drop)) * 0.35, vec2(-0.4), vec2(0.4)), step(0.001, drop) * 0.8);
	}
	ALBEDO = col; METALLIC = metal; ROUGHNESS = rough; SPECULAR = 0.5;
	NORMAL_MAP = nm; NORMAL_MAP_DEPTH = depth;
	AO = mix(0.35, 1.0, open) * orm.r; AO_LIGHT_AFFECT = 0.35;
}
