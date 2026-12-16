shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool corner;

void fragment() {
	// Register to the baked wall footprints in the 40 x 28 m floor UVs.
	vec2 p = (UV-.5)*vec2(40.,28.);
	vec2 run = vec2(p.y+3.,p.x+11.13);
	float width = .71;
	float span = 6.0;
	if (corner) {
		vec2 turn = vec2(-13.32-p.x,-5.29-p.y);
		run = vec2(max(turn.x,turn.y),min(turn.x,turn.y));
		span = turn.x > turn.y ? 6.12 : 6.7;
		width = .48;
	}
	float margin = width-abs(run.y);
	vec2 cover = abs(p-vec2(-13.48,-5.49));
	float lip = .76-max(cover.x,cover.y);
	bool hatch = corner && lip >= 0.;
	if (!hatch && (margin < 0. || abs(run.x) > span)) { discard; }
	// Recessed cooling grilles with a bolted flange and short status bars.
	vec2 bay = vec2(abs(fract(run.x+.5)-.5),abs(run.y));
	float aa = max(.001,fwidth(run.x));
	float rim = min(.5-bay.x,margin);
	float seam = 1.-smoothstep(.004,.012+aa,rim);
	float inset = smoothstep(.074,.088+aa,rim);
	float vent = smoothstep(.155,.225+aa*10.,abs(fract(run.x*14.)-.5));
	vent *= 1.-smoothstep(.025,.055,aa);
	float rib = 1.-smoothstep(.011,.018+aa,abs(bay.y-.24));
	float bolt = 1.-smoothstep(.012,.019+aa,length(vec2(.449-bay.x,margin-.05)));
	float lamp = (1.-smoothstep(.012,.018+aa,abs(margin-.041)))*(1.-smoothstep(.18,.2,bay.x));
	vec4 metal = texture(grain,run*1.65);
	float light = (1.-.81*seam)*(1.-.63*inset*vent*(1.-rib))+.35*bolt;
	if (hatch) {
		// A bolted access hatch closes the two perpendicular grille runs.
		metal = texture(grain,p*1.65);
		float bevel = smoothstep(.012,.036,lip)-smoothstep(.043,.061,lip);
		float stud = 1.-smoothstep(.021,.029,length(cover-vec2(.65)));
		float inset_line = 1.-smoothstep(.009,.017,abs(lip-.16));
		light = (.79+.42*bevel+.63*stud-.43*inset_line)*smoothstep(.0,.017,lip);
		lamp = (1.-smoothstep(.012,.018,abs(lip-.101)))*(1.-smoothstep(.17,.2,min(cover.x,cover.y)));
	}
	ALBEDO = vec3(.105,.142,.185)*(.48+metal.r)*light;
	ROUGHNESS = .31+.48*metal.g;
	METALLIC = .44;
	EMISSION = vec3(.012,.31,.52)*lamp;
	ALPHA = 1.;
}
