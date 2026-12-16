shader_type spatial;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 centre;
uniform vec3 extent;
uniform bool glass;
varying vec3 local;
varying vec3 radial;

void vertex() {
	local = VERTEX - centre;
	radial = MODELVIEW_NORMAL_MATRIX * vec3(local.x,0.,local.z);
}

void fragment() {
	float h = local.y / extent.y;
	float angle = atan(local.z,abs(local.x)<.00001 ? .00001 : local.x);
	vec2 uv = vec2(angle*0.63661977,local.y);
	vec4 wear = texture(grain,uv);
	if (glass) {
		// Opaque frosted liner, with the rim light seen through a curved shell.
		// Keep depth writes so that the actor can cross in front of the pods.
		vec3 n = length(radial) > .001 ? normalize(radial) : NORMAL;
		vec3 ray = reflect(-VIEW,n);
		float rim = pow(1.-clamp(dot(n,VIEW),0.,1.),2.);
		float edge = 1.-abs(h);
		float seal = smoothstep(.015,.095,edge);
		float light = exp(-12.*abs(edge-.115));
		float streak = exp(-36.*abs(ray.x+.36))+.34*exp(-8.*abs(ray.x-.58));
		float haze = .65+.5*wear.r+.16*texture(grain,uv*3.).b;
		// Repeated calibration marks on four faces of the same cylinder.
		float x = fract(uv.x+.5)-.5;
		float step_y = h*16.;
		float aa = max(.001,fwidth(h));
		float tick = 1.-smoothstep(.002,.003+aa,abs(fract(step_y+.5)-.5)/16.);
		float major = 1.-smoothstep(.2,.35,abs(fract(step_y*.25+.5)-.5)*4.);
		float scale = tick*(1.-smoothstep(.023,.028,abs(x-.17)-.026*major))
			*smoothstep(.18,.22,edge);
		float band = 1.-smoothstep(.003,.005+aa,abs(edge-.114));
		vec3 blue = vec3(.036,.45,.56);
		ALBEDO = vec3(.009,.058,.081)*haze;
		EMISSION = seal*(blue*(.39+.44*rim+.63*light-.08*h)*haze+
			vec3(.32,.68,.76)*(.55*streak+.61*band+.8*scale));
		NORMAL = n;
		ROUGHNESS = .23+.18*wear.g;
		SPECULAR = .29;
	} else {
		float lip = smoothstep(.68,.95,abs(h));
		ALBEDO = mix(vec3(.045,.078,.099),vec3(.21,.26,.29),lip)*(.58+wear.r);
		METALLIC = .69;
		ROUGHNESS = .22+.46*wear.g;
		EMISSION = vec3(.082,.128,.16)*(.54+lip)*(.66+wear.r);
	}
}
