// A car's window in the rain, seen from the seat: the same glass, and on it drops that bend the view. It reads the picture behind it, so it is only
// there while water is on the glass.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;
#define WET
#include "res://shaders/glass_body.gdshaderinc"
