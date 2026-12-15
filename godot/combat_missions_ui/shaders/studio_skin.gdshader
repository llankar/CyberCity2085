shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
uniform sampler2D portrait : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float opening = 0.0;
uniform vec2 lip_center = vec2(.5,.706);
uniform float portrait_width = .295;
void fragment(){
#ifdef TACTICAL
	ALPHA = 1.0;
#endif
	vec3 photo = texture(portrait,UV).rgb;
	float mask = (1.0 - smoothstep(portrait_width-.095,portrait_width,abs(UV.x-lip_center.x))) * smoothstep(0.05,0.15,UV.y)*(1.0-smoothstep(0.90,0.986,UV.y))*UV2.x;
	vec3 skin = mix(vec3(0.49,0.276,0.186),photo,mask);
	skin = mix(vec3(0.09,0.10,0.13),skin,1.0-UV2.y);
	// Soften the projected highlight at the corners of the mouth.
	float corner = length((abs(UV-lip_center)-vec2(.083,0.0))*vec2(48.,92.));
	skin *= 1.0 - .28*(1.0-smoothstep(.15,1.0,corner))*UV2.x;
	// Shield the inward-facing lip surfaces from the coloured rim lights.
	float mouth = 1.0-smoothstep(.90,1.0,length((UV-lip_center)*vec2(8.7,21.0)));
	float recess = 1.0-smoothstep(.25,.68,dot(NORMAL,VIEW));
	skin *= 1.0 - mix(.12,.91,smoothstep(.04,.44,opening))*mouth*recess*UV2.x;
	ALBEDO = skin * 0.72;
	EMISSION = skin * 0.28;
	ROUGHNESS = 0.64;
	SPECULAR = 0.16;
}
