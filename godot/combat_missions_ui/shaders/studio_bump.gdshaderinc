// Screen-space surface gradient, valid on skinned meshes without tangents.
vec3 studio_bump(vec3 position, vec3 normal, float height, float strength) {
	vec3 dx = dFdx(position);
	vec3 dy = dFdy(position);
	vec3 r = cross(dy,normal);
	vec3 s = cross(normal,dx);
	float det = dot(dx,r);
	vec3 slope = (dFdx(height)*r+dFdy(height)*s)*sign(det);
	return normalize(normal - slope * strength / max(abs(det),1e-10));
}
