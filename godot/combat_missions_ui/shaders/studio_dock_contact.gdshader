shader_type spatial;
render_mode unshaded, depth_draw_never, blend_mix;
void fragment() {
	vec2 d = abs(UV*2.-1.);
	float r = length(d*d);
	ALBEDO = vec3(.009,.007,.015);
	ALPHA = .74*(1.-smoothstep(.04,.97,r));
}
