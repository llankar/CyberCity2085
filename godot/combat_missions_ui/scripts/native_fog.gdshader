shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled;

uniform sampler2D scene_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D fog_cells : repeat_disable, filter_nearest;
uniform vec2 grid_size;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	float depth = texture(scene_depth, SCREEN_UV).r;
	if (depth <= 0.000001) {
		discard;
	}
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(SCREEN_UV, depth) * 2.0 - 1.0;
	#else
	vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, depth);
	#endif
	vec4 point = INV_VIEW_MATRIX * INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	vec2 grid_uv = (point.xz / point.w) / grid_size + 0.5;
	if (any(lessThan(grid_uv, vec2(0.0))) || any(greaterThanEqual(grid_uv, vec2(1.0)))) {
		discard;
	}
	ALBEDO = vec3(0.005, 0.012, 0.025);
	ALPHA = texture(fog_cells, grid_uv).r;
}
