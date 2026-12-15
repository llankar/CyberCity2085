shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
uniform sampler2D portrait : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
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
	float mask = (1.0 - smoothstep(portrait_width-.095,portrait_width,abs(UV.x-lip_center.x))) * smoothstep(0.05,0.15,UV.y)*(1.0-smoothstep(0.90,0.986,UV.y))*UV2.x;
	vec2 st = COLOR.rg*vec2(1.,.945);
	float pores = grain(floor(st*830.))-.5;
	float visible = 1.-smoothstep(.0008,.003,length(fwidth(st)));
	float freckles = grain(floor(st*212.))-.5;
	vec3 base = vec3(.51,.305,.212) * (1.+.14*pores*visible+.042*freckles);
	vec3 skin = mix(base,photo,mask);
	float shadow = mix(COLOR.b,1.,mask);
	skin *= shadow;
	AO = shadow;
	skin = mix(vec3(0.09,0.10,0.13),skin,1.0-UV2.y);
	// Soften the projected highlight at the corners of the mouth.
	float corner = length((abs(UV-lip_center)-vec2(.083,0.0))*vec2(48.,92.));
	skin *= 1.0 - .28*(1.0-smoothstep(.15,1.0,corner))*UV2.x;
	// Shield the inward-facing lip surfaces from the coloured rim lights.
	float mouth = 1.0-smoothstep(.90,1.0,length((UV-lip_center)*vec2(8.7,21.0)));
	float recess = 1.0-smoothstep(.25,.68,dot(NORMAL,VIEW));
	skin *= 1.0 - mix(.12,.91,smoothstep(.04,.44,opening))*mouth*recess*UV2.x;
	ALBEDO = skin * 0.72;
	EMISSION = skin * mix(.11,.28,mask);
	ROUGHNESS = mix(.82,.64,mask);
	SPECULAR = mix(.055,.16,mask);
}
