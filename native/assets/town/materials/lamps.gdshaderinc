// The town at night. Real lamps light what is near the eye; they fade out between 70 and 100 m and this picture of their light, painted from above
// (art/town/lampmap.py), takes over. A: light that falls out of windows and shop fronts, at every distance. And a little light from the sky, so nothing is a hole.
uniform sampler2D lamp_tex : filter_linear_mipmap, repeat_disable;
uniform float night : hint_range(0.0, 1.0) = 0.0;
const vec3 SKYGLOW = vec3(0.120, 0.138, 0.185);
vec3 town_night(vec3 w, vec3 eye, float up) {
	if (night < 0.01) return vec3(0.0);
	vec4 l = texture(lamp_tex, (w.xz - vec2(-232.0, -256.0)) / vec2(464.0, 344.0)); l *= l; float on = smoothstep(0.15, 0.55, night);
	return SKYGLOW * night * (0.6 + 0.4 * up) + (l.rgb * 2.0 * smoothstep(66.0, 102.0, distance(w, eye)) + vec3(1.0, 0.66, 0.36) * 2.0 * l.a) * on * up;
}
