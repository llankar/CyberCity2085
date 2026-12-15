shader_type spatial;
uniform sampler2D portrait : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment(){
	vec3 photo = texture(portrait,UV).rgb;
	float mask = (1.0 - smoothstep(0.20,0.295,abs(UV.x-0.5))) * smoothstep(0.05,0.15,UV.y)*(1.0-smoothstep(0.90,0.986,UV.y))*UV2.x;
	vec3 skin = mix(vec3(0.49,0.276,0.186),photo,mask);
	skin = mix(vec3(0.09,0.10,0.13),skin,1.0-UV2.y);
	ALBEDO = skin * 0.72;
	EMISSION = skin * 0.28;
	ROUGHNESS = 0.64;
	SPECULAR = 0.16;
}
