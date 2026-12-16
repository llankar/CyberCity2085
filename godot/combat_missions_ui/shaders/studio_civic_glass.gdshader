shader_type spatial;
render_mode cull_disabled;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 street;
void vertex() {
	street = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec2 p = street.zy;
	float pane = abs(abs(p.x+11.174)-1.526);
	float shade = smoothstep(.73,.97,p.y)*(1.-smoothstep(.59,.78,pane));
	vec4 dust = texture(grain,p*vec2(1.7,.45));
	float blind = .5+.5*cos(p.y*86.);
	float strip = 1.-smoothstep(.01,.062,abs(p.y-1.64));
	float reflection = smoothstep(.42,.55,abs(dot(VIEW,NORMAL)));
	ALBEDO = vec3(.023,.078,.115)*(.69+dust.r);
	EMISSION = vec3(.115,.305,.366)*(.28+.72*shade)*(.73+.28*blind+.21*dust.r);
	EMISSION += vec3(.095,.165,.19)*strip*reflection;
	ROUGHNESS = .23+.24*dust.g;
	METALLIC = .42;
}
