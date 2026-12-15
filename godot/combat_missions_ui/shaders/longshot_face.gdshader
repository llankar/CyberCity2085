shader_type spatial;
render_mode cull_disabled;

uniform sampler2D tactical_atlas : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

void fragment() {
	// UV2 stores the calibrated orthographic projection of the rest mesh.
	vec2 pixel = UV2 * 600.0;
	float y = pixel.y;
	float center = mix(290.0, 270.0, smoothstep(217.0, 296.0, y));
	float radius = mix(113.0, 76.0, smoothstep(335.0, 458.0, y));
	float mask = (1.0 - smoothstep(radius - 28.0, radius, abs(pixel.x - center)))
		* smoothstep(192.0, 220.0, y) * (1.0 - smoothstep(443.0, 467.0, y)) * COLOR.r;
	float face_y;
	if (y < 296.0) {
		face_y = mix(290.0, 549.0, (y - 216.0) / 80.0);
	} else if (y < 365.0) {
		face_y = mix(549.0, 744.0, (y - 296.0) / 69.0);
	} else if (y < 401.0) {
		face_y = mix(744.0, 905.0, (y - 365.0) / 36.0);
	} else {
		face_y = mix(905.0, 1165.0, (y - 401.0) / 68.0);
	}
	vec2 face_uv = vec2(625.0 + (pixel.x - center) * 2.86, face_y) / 1254.0;
	vec3 face = texture(face_albedo, face_uv).rgb;
	vec3 atlas = texture(tactical_atlas, UV).rgb;
	// Above the forehead, retain the sculpted hairstyle and carry over its arcade copper.
	float hair = 1.0 - smoothstep(173.0, 213.0, y);
	atlas = mix(atlas, atlas * vec3(1.95, 1.05, 0.66), hair);
	ALBEDO = mix(atlas, face, mask);
	ROUGHNESS = mix(0.77, 0.66, mask);
	METALLIC = 0.02;
}
