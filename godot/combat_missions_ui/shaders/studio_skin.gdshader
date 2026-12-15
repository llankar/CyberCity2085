shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
uniform sampler2D portrait : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D shoulder_ink : filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool has_ink;
uniform vec3 complexion = vec3(.51,.305,.212);
uniform float bounce = .11;
uniform vec3 lid_center;
uniform float lid_closure;
uniform float opening = 0.0;
uniform vec2 lip_center = vec2(.5,.706);
uniform float portrait_width = .295;
float grain(vec2 p) {
	vec3 v = fract(vec3(p.xyx)*.1031);
	v += dot(v,v.yzx+33.33);
	return fract((v.x+v.y)*v.z);
}
void fragment(){
#ifdef TACTICAL
	ALPHA = 1.0;
#endif
	vec3 photo = texture(portrait,UV).rgb;
	// Project cheek skin onto the exposed upper lid to keep the
	// portrait's brow hairs off the moving eyelid.
	if (lid_center.z > .0) {
		vec2 lid = vec2(abs(UV.x-lid_center.x)-lid_center.z,UV.y-lid_center.y);
		float span = 1.-smoothstep(.049,.084,abs(lid.x));
		float brow = smoothstep(-.095,-.049,lid.y)*(1.-smoothstep(-.022,.008,lid.y));
		photo = mix(photo,texture(portrait,UV+vec2(.0,.012*brow)).rgb,span);
		float band = smoothstep(-.039,-.026,lid.y)*(1.-smoothstep(-.018,.0,lid.y));
		vec3 fold = texture(portrait,vec2(UV.x,lid_center.y+.043-.58*lid.y)).rgb;
		photo = mix(photo,fold*.96,span*band*lid_closure);
	}
	float mask = (1.0 - smoothstep(portrait_width-.095,portrait_width,abs(UV.x-lip_center.x))) * smoothstep(0.05,0.15,UV.y)*(1.0-smoothstep(0.90,0.986,UV.y))*UV2.x;
	vec2 st = COLOR.rg*vec2(1.,.945);
	// The position stored in red saturates on the outer arms. The
	// portrait projection retains the unclamped horizontal coordinate.
	if (has_ink) {
		st.x = .5+(UV.x-.5)*(.18/.406);
		st *= mat2(vec2(.8,.6),vec2(-.6,.8));
	}
	float pores = grain(floor(st*830.))-.5;
	float visible = 1.-smoothstep(.0008,.003,length(fwidth(st)));
	float freckles = grain(floor(st*212.))-.5;
	vec3 base = complexion * (1.+.14*pores*visible+.042*freckles);
	vec3 skin = mix(base,photo,mask);
	float shadow = mix(COLOR.b,1.,mask);
	skin *= shadow;
	AO = shadow;
	if (has_ink) {
		float ink = texture(shoulder_ink,UV2).a * (1.-smoothstep(-.32,-.17,UV.x)) * (1.-smoothstep(.76,1.,UV.y));
		float pigment = grain(floor(st*116.))-.5;
		float speck = smoothstep(.465,.5,freckles)*(1.-smoothstep(.002,.005,length(fwidth(st))));
		vec3 tone = vec3(1.24,1.17,1.14)*(1.+.025*pigment-.066*speck);
		skin *= mix(tone,vec3(1.),mask);
		skin = mix(skin,vec3(.092,.113,.176)*shadow,(.77+.076*freckles)*ink);
	}
	// Soften the projected highlight at the corners of the mouth.
	float corner = length((abs(UV-lip_center)-vec2(.083,0.0))*vec2(48.,92.));
	skin *= 1.0 - .28*(1.0-smoothstep(.15,1.0,corner))*UV2.x;
	// Shield the inward-facing lip surfaces from the coloured rim lights.
	float mouth = 1.0-smoothstep(.90,1.0,length((UV-lip_center)*vec2(8.7,21.0)));
	float recess = 1.0-smoothstep(.25,.68,dot(NORMAL,VIEW));
	skin *= 1.0 - mix(.12,.91,smoothstep(.04,.44,opening))*mouth*recess*UV2.x;
	ALBEDO = skin * 0.72;
	EMISSION = skin * mix(has_ink ? .18 : bounce,.28,mask);
	ROUGHNESS = mix(has_ink ? .68 : .82,.64,mask);
	SPECULAR = mix(has_ink ? .17 : .055,.16,mask);
}
