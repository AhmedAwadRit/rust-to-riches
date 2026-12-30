shader_type canvas_item;
// A photograph on the office computer: four grays, dots, and it arrives from the top down over the phone line.
uniform vec4 dark : source_color = vec4(0.082, 0.094, 0.102, 1.0);
uniform vec4 light : source_color = vec4(0.875, 0.89, 0.862, 1.0);
uniform vec2 dots = vec2(172.0, 114.0);
uniform float came : hint_range(0.0, 1.0) = 1.0;

const float BAYER[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);

void fragment() {
	ivec2 p = ivec2(UV * dots);
	vec3 c = texture(TEXTURE, (vec2(p) + 0.5) / dots).rgb;
	float g = pow(clamp(dot(c, vec3(0.3, 0.55, 0.15)), 0.0, 1.0), 0.86);
	g = smoothstep(0.03, 0.92, g);
	float t = (BAYER[(p.y % 4) * 4 + p.x % 4] + 0.5) / 16.0;
	float k = floor(g * 3.0 + t) / 3.0;
	COLOR = float(p.y) / dots.y < came ? vec4(mix(dark.rgb, light.rgb, k), 1.0) : vec4(0.0);
}
