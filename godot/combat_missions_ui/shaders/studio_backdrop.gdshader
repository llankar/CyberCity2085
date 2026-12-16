shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled;

// The opaque pass contains the map and its cast shadows. The studio
// materials draw later, so highlights on eyes and armour remain sharp.
uniform sampler2D backdrop : hint_screen_texture, repeat_disable, filter_linear_mipmap;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	vec3 scene = textureLod(backdrop, SCREEN_UV, 1.65).rgb;
	float peak = max(scene.r, max(scene.g, scene.b));
	float shoulder = smoothstep(.16, .95, peak);
	ALBEDO = scene * mix(.91, .61, shoulder);
	ALPHA = 1.0;
}
