// Car windows: clear glass, then a film of dirt with the wiper's arc left clean, hairline scratches, cracks and rain.
// Everything is laid on in meters, so no UVs are needed. Rain is animated: beads sit, some of them let go and run.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;
#include "glass_body.gdshaderinc"
