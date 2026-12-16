shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;

uniform sampler2D pavement : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool market;

void fragment() {
	// Only the two western building footprints exposed by the camera cut.
	// Keep the neon border and the paved pedestrian route intact.
	float wall = market ? .135 + .103 * UV.y : .197;
	float band = market ? 1.-smoothstep(.20,.24,UV.y) :
		smoothstep(.285,.31,UV.y)*(1.-smoothstep(.67,.695,UV.y));
	float apron = wall-UV.x;
	if (apron < -.004 || band < .001) { discard; }
	// Borrow the grain and reflected light of the adjoining walkway.
	vec2 sample_uv = market ? vec2(.49 + apron,.29 + UV.y) : vec2(.35 + apron,UV.y);
	vec3 stone = texture(pavement,sample_uv).rgb;
	stone = stone/(1.+stone*2.);
	vec2 metres = vec2(apron*40., UV.y*28.);
	vec2 gap = abs(fract(metres/vec2(.72,.48)+.5)-.5)*vec2(.72,.48);
	float joint = min(gap.x,gap.y);
	float panel = smoothstep(.003,.012,joint);
	float curb = 1.-smoothstep(.07,.08,metres.x);
	vec3 tile = mix(vec3(dot(stone,vec3(.3,.55,.15))),stone,.65);
	ALBEDO = mix(tile*.74,vec3(.08,.095,.13),curb)*mix(.32,1.,panel);
	ROUGHNESS = .78;
	METALLIC = .1;
	ALPHA = band*smoothstep(-.003,0.,apron);
}
