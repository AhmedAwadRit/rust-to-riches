// What falling and splashing water have in common. rain.gd keeps the numbers up to date.
// roofs: the highest thing under the sky, measured by rays, one point in every cell of a grid that rolls along with the eye.
//        R its height, GB where in the cell it was measured, A 1 if it is level enough to splash on.
const int CELLS = 96;
const float CELL = 0.25;
uniform sampler2D roofs : filter_nearest, repeat_disable;
uniform float much : hint_range(0.0, 1.0) = 0.0;
uniform vec3 eye = vec3(0.0);
uniform vec3 sky_light : source_color = vec3(0.7);
uniform sampler2D lamp_tex : filter_linear_mipmap, repeat_disable;     // the street lamps' light from above, see town/materials/lamps.gdshaderinc
uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform vec4 beam_at = vec4(0.0);                                       // head lamps: where, how bright
uniform vec3 beam_to = vec3(0.0, 0.0, -1.0);
uniform vec4 car_x = vec4(0.0);                                         // from the world into the car you sit in
uniform vec4 car_y = vec4(0.0);
uniform vec4 car_z = vec4(0.0);
uniform vec4 car_box = vec4(0.0);                                       // half its width, its height, half its length. 0: you are not in one
uniform vec4 car_cabin = vec4(0.0);                                     // the cabin from z to z, and how high the body is below the windows

vec4 cell_at(ivec2 c) { return texelFetch(roofs, ivec2((c.x % CELLS + CELLS) % CELLS, (c.y % CELLS + CELLS) % CELLS), 0); }

// Under the garage's roof, to the centimeter: the grid is too coarse for the line where the gate begins.
bool in_garage(vec3 p) { return p.z < 0.03 && p.z > -10.2 && p.x < 7.95 && p.x > -14.1 && p.y < 4.2; }

bool in_car(vec3 p) {
	if (car_box.x <= 0.0) return false;
	vec4 q = vec4(p, 1.0); vec3 c = vec3(dot(car_x, q), dot(car_y, q), dot(car_z, q));
	return abs(c.x) < car_box.x && abs(c.z) < car_box.z && c.y < (c.z > car_cabin.x && c.z < car_cabin.y ? car_box.y : car_cabin.z);
}

// Water has no color of its own. It shows the light it stands in.
vec3 light_on(vec3 p) {
	vec3 l = sky_light;
	if (night > 0.02) {
		vec4 t = textureLod(lamp_tex, (p.xz - vec2(-232.0, -256.0)) / vec2(464.0, 344.0), 0.0);
		l += (t.rgb * t.rgb * 0.8 + vec3(1.0, 0.66, 0.36) * 0.5 * t.a * t.a) * night;
	}
	if (beam_at.w > 0.0) {
		vec3 d = p - beam_at.xyz; float r = length(d);
		l += vec3(1.0, 0.88, 0.68) * beam_at.w * smoothstep(0.86, 0.97, dot(d / max(r, 0.01), beam_to)) / (1.0 + r * r * 0.05);
	}
	return l;
}
