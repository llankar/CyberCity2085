// Both surfaces use the same material coordinates in the moving chest frame.
uniform mat4 torso_inverse;
varying vec3 chest_position;

vec3 neck_knit(vec3 point) {
	float rib = 0.90 + 0.10 * cos(680.0 * (point.z + 0.12 * point.y));
	float shade = 0.75 + 0.25 * smoothstep(1.38, 1.49, point.y);
	return vec3(0.090, 0.115, 0.149) * rib * shade;
}
