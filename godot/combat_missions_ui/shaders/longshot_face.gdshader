shader_type spatial;
render_mode cull_disabled;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

uniform vec3 neck_offset;

void vertex() {
	VERTEX += neck_offset * COLOR.b;
}

uniform bool clay = false;
void fragment() {
	vec3 base = texture(face_albedo, UV).rgb;
	vec3 back = mix(vec3(0.15, 0.038, 0.018), vec3(0.38, 0.18, 0.12), smoothstep(0.35, 0.63, UV.y));
	base = mix(back, base, COLOR.r);
	float throat = COLOR.g;
	base = mix(base, vec3(0.28, 0.128, 0.080), throat);
	float occlusion = 1.0 - 0.49 * smoothstep(0.80, 0.95, UV.y) * throat;
	ALBEDO = base * mix(0.44, 0.8, throat) * occlusion;
	EMISSION = base * mix(0.66, 0.17, throat) * occlusion;
	// Raised ribbed undersuit follows the same continuous neck surface.
	float collar_y = UV2.y + abs(UV2.x) * 0.24;
	float fabric = smoothstep(492.0, 497.0, collar_y) * throat;
	float rib = 0.9 + 0.1 * cos(UV2.x * 0.62);
	float piping = exp(-pow(abs(collar_y - 501.0) / 3.0, 2.0));
	vec3 cloth = vec3(0.110, 0.143, 0.180) * rib + vec3(0.06, 0.08, 0.10) * piping;
	ALBEDO = mix(ALBEDO, cloth, fabric);
	EMISSION = mix(EMISSION, cloth * 0.53, fabric);
	float lower_collar = smoothstep(508.0, 558.0, UV2.y);
	EMISSION *= 1.0 - 0.65 * lower_collar;
	ALBEDO *= 1.0 - 0.40 * lower_collar;
	float edge = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.0);
	vec3 rim = mix(vec3(0.03, 0.17, 0.24), vec3(0.23, 0.075, 0.045), smoothstep(-0.2, 0.2, NORMAL.x));
	EMISSION += edge * rim * (1.0 - fabric);
	ROUGHNESS = 0.86;
	SPECULAR = 0.12;
	if (clay) {
		ALBEDO = vec3(0.42);
		EMISSION = vec3(0.0);
	}
}
