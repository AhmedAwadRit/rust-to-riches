// Far away things: hills, the other shore. Color from the mesh, the haze does the rest.
shader_type spatial;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
varying vec3 v_world;
void vertex() { v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() { vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)); float g = texture(noise_tex, v_world.xz * 0.006).r * 0.6 + texture(noise_tex, vec2(v_world.x + v_world.z, v_world.y * 2.0) * 0.021).g * 0.4; ALBEDO = c * (0.65 + 0.7 * g); ROUGHNESS = 0.95; SPECULAR = 0.2; }
