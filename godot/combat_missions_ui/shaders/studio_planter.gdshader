shader_type spatial;
uniform sampler2D grain_map : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 world;
varying float up;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	up = NORMAL.y;
}

void fragment() {
	vec2 uv = vec2(world.x + world.z,world.y);
	float grain = texture(grain_map,uv).r;
	float polish = smoothstep(.26,.265,world.y);
	float groove = 1.-smoothstep(.006,.011,abs(world.y-.236));
	float reveal = 1.-smoothstep(.004,.012,abs(world.y-.278));
	float foot = smoothstep(.015,.096,world.y);
	vec3 ceramic = vec3(.19,.247,.305)*(.72+.46*grain);
	vec3 lip = vec3(.35,.42,.49)*(1.+.72*reveal);
	ALBEDO = mix(ceramic,lip,polish)*(.47+.53*foot)*(1.-.73*groove);
	if (up > .9) { ALBEDO = vec3(.026,.02,.015)*(.65+.85*grain); }
	ROUGHNESS = .78-.39*polish;
	METALLIC = .08+.24*polish;
}
