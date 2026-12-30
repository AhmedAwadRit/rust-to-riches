shader_type spatial;
// Mirror glass that shows what the little camera behind it sees. `middle` and `half` measure the glass in its own space.
render_mode unshaded, fog_disabled, cull_disabled;
uniform sampler2D view : filter_linear, repeat_disable;
uniform vec3 middle;
uniform vec2 half_size = vec2(0.1, 0.05);
uniform float dirt = 0.12;
varying vec2 at;
void vertex() { at = (VERTEX.xy - middle.xy) / half_size; }
void fragment() {
	vec3 seen = texture(view, vec2(0.5 - at.x * 0.5, 0.5 - at.y * 0.5)).rgb;
	float rim = smoothstep(0.80, 1.05, max(abs(at.x), abs(at.y)));                     // the silver is tired at the edge
	float dust = dirt * (0.6 + 0.4 * sin(at.x * 7.0 + sin(at.y * 9.0) * 2.0));
	ALBEDO = max(seen, vec3(0.0)) * vec3(0.80, 0.84, 0.83) * (1.0 - 0.45 * rim) * (1.0 - dust);
}
