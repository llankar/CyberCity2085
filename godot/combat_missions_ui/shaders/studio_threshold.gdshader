shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool office;
uniform bool rust;
uniform bool lobby;
uniform bool research;
uniform bool warehouse;
void fragment() {
	// West office wall and horizontal command partition after cutaway.
	vec2 p = (UV-.5)*vec2(40.,28.);
	vec2 d = office ? vec2(p.y+8.9,p.x+19.08) : vec2(p.x+15.99,p.y+6.32);
	// The two shelter entry routes expose different parts of the west wall.
	if (rust) { d = vec2(p.y+.56,p.x+18.31); }
	float width = office ? .51 : .46;
	float reach = rust ? 11.52 : (office ? 3.66 : 3.46);
	if (lobby) {
		// Mitre the two runs around the northwest seating recess.
		vec2 corner = vec2(-11.35-p.x,p.y+11.12);
		d = vec2(max(corner.x,corner.y),min(corner.x,corner.y));
		width = .63;
		reach = corner.x > corner.y ? 6.65 : 3.82;
	}
	if (research) {
		// Follow the offset partition through both bends of the airlock.
		vec2 turn = p.x < -11.12 ? vec2(p.x+12.14,p.y+1.79) : vec2(-10.22-p.x,-1.79-p.y);
		d = vec2(max(turn.x,turn.y),min(turn.x,turn.y));
		width = .49;
		reach = 6.1;
	}
	if (warehouse) {
		d = vec2(p.y+3.1,p.x+18.96);
		width = .71;
		reach = 4.2;
	}
	float side = width-abs(d.y);
	if (side < 0. || abs(d.x) > reach) { discard; }
	float edge = min(side,abs(fract(d.x+.5)-.5));
	float aa = max(.001,fwidth(edge));
	float joint = 1.-smoothstep(.005,.012+aa,edge);
	float border = 1.-smoothstep(.007,.013+aa,abs(side-.063));
	float strip = 1.-smoothstep(.012,.017+aa,abs(d.y+.128));
	if (research) { strip *= smoothstep(.08,.26,d.x); }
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
