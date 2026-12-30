#[vertex]
#version 450
// Draws the car flat, unrolled into its UV2 atlas, so that every texel knows where on the car it sits.
layout(location = 0) in vec3 at;
layout(location = 1) in vec3 normal;
layout(location = 2) in vec2 uv2;
layout(location = 3) in float open;
layout(location = 0) out vec3 v_at;
layout(location = 1) out vec3 v_normal;
layout(location = 2) out flat float v_open;
layout(push_constant, std430) uniform Push { mat4 rest; vec4 low_part; vec4 size_area; } push;
void main() {
	v_at = (push.rest * vec4(at, 1.0)).xyz;
	v_normal = mat3(push.rest) * normal;
	v_open = open;
	gl_Position = vec4(uv2 * 2.0 - 1.0, 0.5, 1.0);
}

#[fragment]
#version 450
layout(location = 0) in vec3 v_at;
layout(location = 1) in vec3 v_normal;
layout(location = 2) in flat float v_open;
layout(location = 0) out vec4 o_at;      // xyz inside the box of the car, w area of the texel
layout(location = 1) out vec4 o_normal;  // xyz, w number of the panel, 128 more where nobody can reach it, 255 is no panel
layout(push_constant, std430) uniform Push { mat4 rest; vec4 low_part; vec4 size_area; } push;
void main() {
	float area = length(cross(dFdx(v_at), dFdy(v_at)));
	o_at = vec4((v_at - push.low_part.xyz) / push.size_area.xyz, max(area / push.size_area.w, 1.0 / 65535.0));
	o_normal = vec4(normalize(v_normal) * 0.5 + 0.5, (push.low_part.w + (v_open > 0.5 ? 0.0 : 128.0)) / 255.0);
}
