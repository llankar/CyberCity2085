shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
uniform vec3 pigment = vec3(.21,.24,.23);
uniform bool iris;
uniform bool pupil;
void fragment() {
#ifdef TACTICAL
	ALPHA = 1.0;
#endif
	// UVs are measured relative to the iris, including on the sclera.
	vec2 p = (UV-.5)*2.;
	float radius = length(p);
	float upper = smoothstep(-.74,.44,p.y);
	float shading = mix(.36,1.,upper);
	vec3 color = mix(vec3(.47,.37,.31),vec3(.32,.18,.146),smoothstep(.97,2.,radius));
	if (iris) {
		float theta = atan(p.y,p.x);
		float grain = sin(57.*theta+sin(radius*14.+theta*9.));
		float fibers = .14*grain+.076*cos(29.*theta-3.*radius);
		vec3 ring = mix(pigment*1.52, vec3(.034,.022,.021),smoothstep(.69,.97,radius));
		color = ring*(1.+fibers)*(.78+.46*smoothstep(.43,.64,radius));
	}
	if (pupil) {
		color = vec3(.009,.005,.006);
	}
	// A single highlight straddles the pupil and iris. Fade with
	// distance to avoid a flickering pixel in the tactical camera.
	float width = max(.022,length(fwidth(p))*.48);
	float reflected = 1.-smoothstep(.073,.073+width,length(p-vec2(-.29,-.19)));
	reflected += .32*(1.-smoothstep(.04,.04+width,length(p-vec2(.38,.24))));
	reflected *= 1.-smoothstep(.085,.36,width);
	ALBEDO = color*shading*.68;
	EMISSION = color*shading*.45+vec3(.87,.91,1.)*reflected;
	ROUGHNESS = .24;
	SPECULAR = .065;
}
