// Marks on walls and ground.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wet : hint_range(0.0, 1.0) = 0.0;
void fragment() { vec4 a = texture(sheet, UV); float d = length(VERTEX); ALBEDO = a.rgb * pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)); ROUGHNESS = mix(0.85, 0.4, wet * 0.6); SPECULAR = 0.3; ALPHA = a.a * UV2.y * smoothstep(70.0, 45.0, d); }
