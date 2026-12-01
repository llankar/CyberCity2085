shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

void fragment() {
	vec2 edge = min(UV, vec2(1.0) - UV);
	float distance_to_edge = min(edge.x, edge.y);
	float outline = 1.0 - smoothstep(0.05, 0.09, distance_to_edge);
	float rim = smoothstep(0.005, 0.04, distance_to_edge);
	ALBEDO = mix(vec3(0.005, 0.02, 0.025), vec3(0.10, 0.95, 1.0), rim);
	ALPHA = mix(0.07, 0.80, outline);
}
