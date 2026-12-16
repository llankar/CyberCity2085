shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool office;
uniform bool rust;
void fragment() {
	// West office wall and horizontal command partition after cutaway.
	vec2 p = (UV-.5)*vec2(40.,28.);
	vec2 d = office ? vec2(p.y+8.9,p.x+19.08) : vec2(p.x+15.99,p.y+6.32);
	// The two shelter entry routes expose different parts of the west wall.
	if (rust) { d = vec2(p.y+.56,p.x+18.31); }
	float side = (office ? .51 : .46)-abs(d.y);
	if (side < 0. || abs(d.x) > (rust ? 11.52 : (office ? 3.66 : 3.46))) { discard; }
	float edge = min(side,abs(fract(d.x+.5)-.5));
	float aa = max(.001,fwidth(edge));
	float joint = 1.-smoothstep(.005,.012+aa,edge);
	float border = 1.-smoothstep(.007,.013+aa,abs(side-.063));
	float strip = 1.-smoothstep(.012,.017+aa,abs(d.y+.128));
	vec4 metal = texture(grain,d*1.7);
	ALBEDO = vec3(.103,.134,.161)*(.51+metal.r)*(1.-.85*joint+.47*border);
	EMISSION = vec3(.012,.195,.305)*strip*smoothstep(.04,.12,edge);
	if (rust) {
		ALBEDO *= vec3(1.38,.79,.51)*(.33+1.25*metal.r);
		EMISSION = vec3(.12,.052,.016)*strip*metal.b;
	}
	ROUGHNESS = .31+.54*metal.g;
	METALLIC = .44;
	ALPHA = 1.;
}
