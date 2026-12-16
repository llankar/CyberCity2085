shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	// Floor UVs span the 40 by 28 metre ward. The two treatment beds
	// run at right angles to one another beside the west service duct.
	vec2 p = (UV-.5)*vec2(40.,28.);
	vec2 a = p-vec2(-15.54,-8.14);
	vec2 b = p.yx-vec2(-1.53,-16.79);
	vec2 duct = p-vec2(-19.14,-5.7);
	vec2 clearance = vec2(.93,1.98)-abs(a);
	vec2 other = vec2(1.38,1.92)-abs(b);
	bool second = min(other.x,other.y) > min(clearance.x,clearance.y);
	vec2 q = second ? b : a;
	if (second) { clearance = other; }
	float edge = min(clearance.x,clearance.y);
	bool service = edge < 0.;
	if (service) {
		q = duct;
		edge = min(.89-abs(q.x),5.5-abs(q.y));
	}
	if (edge < 0.) { discard; }
	vec4 metal = texture(grain,q*1.52);
	float aa = max(.001,fwidth(q.y));
	float panel = abs(fract(q.y*1.25+.5)-.5)*.8;
	float groove = 1.-smoothstep(.004,.012+aa,min(panel,edge));
	float band = 1.-smoothstep(.012,.019+aa,abs(edge-.074));
	float light = .54+metal.r;
	if (service) {
		float slots = smoothstep(.18,.37,abs(fract(q.y*12.)-.5));
		light *= 1.-.64*slots*(1.-smoothstep(.18,.21,abs(q.x)));
	} else {
		// Darken the recessed field below the frame, leaving a bright lip.
		light *= 1.-.52*smoothstep(.15,.55,edge);
	}
	ALBEDO = vec3(.092,.127,.17)*light*(1.-.81*groove);
	ALBEDO = mix(ALBEDO,vec3(.034,.32,.4),band*.74);
	METALLIC = .32;
	ROUGHNESS = .35+.46*metal.g;
	ALPHA = 1.;
}
