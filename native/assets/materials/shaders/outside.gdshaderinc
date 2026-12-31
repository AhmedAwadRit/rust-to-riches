// Under a shut sky the garage's light grid starves the outside of its own walls: it holds the room's light, and out here there is no sun to make up for it.
// out_light: what the sky gives there, garage.gd sets it. 0 in clear weather, and then nothing is added.
uniform vec3 out_light = vec3(0.0);
float outside(vec3 p, vec3 n) {
	if (p.z < -10.5 || p.z > 0.6 || abs(p.x) > 8.2) return 0.0;
	return max(max(step(-0.35, p.z) * max(n.z, 0.0), step(p.z, -9.75) * max(-n.z, 0.0)), max(step(7.62, abs(p.x)) * max(n.x * sign(p.x), 0.0), step(4.55, p.y) * max(n.y, 0.0) * 1.35));
}
