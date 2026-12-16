shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	vec2 p = (UV-.5)*vec2(40.,28.);
	// West containment bank and the rail below the cutaway partition.
	vec2 q = p-vec2(-8.68,-4.32);
	float rail = .43-abs(p.x+10.04);
	float rack = min(.67-abs(p.x+10.94),2.48-abs(p.y+5.16));
	rail = max(rail,rack);
	float edge = min(1.02-abs(q.x),3.91-abs(q.y));
	bool track = edge < 0.;
	if (track && (rail < 0. || abs(p.y+6.) > 6.33)) { discard; }
	float aa = max(.001,fwidth(p.y));
	float margin = track ? rail : edge;
	float seam = abs(fract(q.y+.5)-.5);
	float groove = 1.-smoothstep(.006,.014+aa,min(margin,seam));
	float lip = 1.-smoothstep(.009,.015+aa,abs(margin-.055));
	float bolt = 1.-smoothstep(.013,.023+aa,length(vec2(margin-.105,seam-.09)));
	float lamp = (1.-smoothstep(.011,.019+aa,abs(margin-.14)))*smoothstep(.31,.36,seam);
	// Seat each tank in a recessed circular gasket at its actual centre.
	vec2 tank = p+vec2(9.064,3.5);
	tank.y -= clamp(round(tank.y/.689),-1.,1.)*.689;
	float radius = length(tank);
	float ring = 1.-smoothstep(.008,.015+aa,abs(radius-.37));
	float shade = .24+.76*smoothstep(.32,.54,radius);
	vec4 metal = texture(grain,p*1.7);
	float light = (1.-.81*groove+.42*lip-.59*ring+.32*bolt)*shade;
	ALBEDO = (track ? vec3(.055,.078,.099) : vec3(.113,.147,.18))*light*(.48+metal.r);
	EMISSION = vec3(.01,.29,.42)*lamp;
	ROUGHNESS = .32+.48*metal.g;
	METALLIC = .44;
	ALPHA = 1.;
}
