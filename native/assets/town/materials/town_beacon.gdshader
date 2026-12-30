// The harbor light: one flash every six seconds, also by day.
shader_type spatial;
uniform float night : hint_range(0.0, 1.0) = 0.0;
void fragment() { float p = fract(TIME / 6.0) * 6.0; float f = smoothstep(0.0, 0.12, p) * smoothstep(0.75, 0.25, p); ALBEDO = vec3(0.75, 0.74, 0.68); ROUGHNESS = 0.15; EMISSION = vec3(1.0, 0.9, 0.7) * f * mix(3.0, 26.0, night); }
