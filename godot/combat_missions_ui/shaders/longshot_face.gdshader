shader_type spatial;
render_mode cull_disabled;

uniform sampler2D tactical_atlas : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

void fragment() {
	vec3 atlas = texture(tactical_atlas, UV).rgb;
	vec3 face = texture(face_albedo, UV2).rgb;
	float mask = COLOR.r;
	atlas = mix(atlas, atlas * vec3(1.95, 1.05, 0.66), COLOR.g);
	// The frontal source already contains subtle facial shading.
	ALBEDO = mix(atlas, face * 0.38, mask);
	EMISSION = face * mask * 0.62;
	ROUGHNESS = mix(0.77, 0.70, mask);
	METALLIC = 0.02;
}
