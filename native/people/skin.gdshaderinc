// Skin that takes any tone: textures say where, uniforms say what color.
uniform vec3 tone : source_color = vec3(0.72, 0.53, 0.41);
uniform vec3 tone_palm : source_color = vec3(0.82, 0.62, 0.51);
uniform vec3 tone_blush : source_color = vec3(0.66, 0.38, 0.30);
uniform vec3 tone_nail : source_color = vec3(0.86, 0.66, 0.57);
uniform float sss : hint_range(0.0, 1.0) = 0.25;
const vec3 GREASE = vec3(0.018, 0.015, 0.012);
