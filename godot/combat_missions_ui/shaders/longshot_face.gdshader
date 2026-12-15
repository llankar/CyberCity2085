shader_type spatial;
render_mode cull_disabled;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

#include "res://shaders/longshot_knit.gdshaderinc"
uniform vec3 neck_offset;
uniform mat3 shoulder_frame;

void vertex() {
	VERTEX = mix(VERTEX, shoulder_frame * VERTEX + neck_offset, COLOR.b);
	chest_position = (torso_inverse * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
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
	float collar_y = UV2.y + side * 0.12 + 19.0 * smoothstep(65.0, 130.0, side);
	float fabric = smoothstep(527.0, 531.0, collar_y) * throat;
	float piping = exp(-pow(abs(collar_y - 536.0) / 3.0, 2.0));
	vec3 cloth = neck_knit(chest_position) + vec3(0.04, 0.05, 0.07) * piping;
	ALBEDO = mix(ALBEDO, cloth * 0.26, fabric);
	EMISSION = mix(EMISSION, cloth * 0.74, fabric);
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
