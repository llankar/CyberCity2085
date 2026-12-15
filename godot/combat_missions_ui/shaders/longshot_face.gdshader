shader_type spatial;
render_mode cull_disabled;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

uniform vec3 neck_offset;
uniform mat3 shoulder_frame;

void vertex() {
	VERTEX = mix(VERTEX, shoulder_frame * VERTEX + neck_offset, COLOR.b);
	NORMAL = normalize(mix(NORMAL, shoulder_frame * NORMAL, COLOR.b));
}

uniform bool clay = false;
void fragment() {
	vec3 base = texture(face_albedo, UV).rgb;
	vec3 back = mix(vec3(0.15, 0.038, 0.018), vec3(0.38, 0.18, 0.12), smoothstep(0.35, 0.63, UV.y));
	base = mix(back, base, COLOR.r);
	float throat = COLOR.g;
	// Sample the unoccluded neck below the jaw on the portrait.
	float side = abs(UV2.x);
	vec2 neck_uv = vec2(0.5 + 0.19 * clamp(UV2.x / 132.0, -1.0, 1.0), 0.947 - side * 0.00052 + 0.039 * (clamp((UV2.y - 460.0) / 70.0, 0.0, 1.0) - 0.5));
	vec3 skin = textureLod(face_albedo, neck_uv, 2.0).rgb;
	float tendon = exp(-pow(abs(side - (530.0 - UV2.y) * 0.55 - 40.0) / 17.0, 2.0));
	float under_jaw = smoothstep(459.0, 525.0, UV2.y);
	base = mix(base, skin * (0.68 + 0.25 * under_jaw + 0.13 * tendon), throat);
	float occlusion = 1.0 - 0.12 * smoothstep(0.80, 0.95, UV.y) * throat;
	ALBEDO = base * mix(0.44, 0.8, throat) * occlusion;
	EMISSION = base * mix(0.66, 0.50, throat) * occlusion;
	// Raised ribbed undersuit follows the same continuous neck surface.
	float collar_y = UV2.y + abs(UV2.x) * 0.12;
	float fabric = smoothstep(527.0, 531.0, collar_y) * throat;
	float rib = 0.9 + 0.1 * cos(UV2.x * 0.62);
	float piping = exp(-pow(abs(collar_y - 536.0) / 3.0, 2.0));
	vec3 cloth = vec3(0.110, 0.143, 0.180) * rib + vec3(0.06, 0.08, 0.10) * piping;
	ALBEDO = mix(ALBEDO, cloth, fabric);
	EMISSION = mix(EMISSION, cloth * 0.53, fabric);
	float lower_collar = smoothstep(542.0, 602.0, UV2.y);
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
