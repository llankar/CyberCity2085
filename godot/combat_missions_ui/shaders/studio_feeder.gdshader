shader_type spatial;
render_mode depth_draw_never, blend_mix;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec2 street;
void vertex() {
	street = (MODEL_MATRIX * vec4(VERTEX,1.)).xz;
}
void fragment() {
	// Street 08 west ramp. Fit the curve to the outer lane in the
	// original artwork, across the two overlapping deck fragments.
	float t = (street.x-street.y+14.)*.707107;
	float u = (street.x+street.y+9.)*.707107;
	float centre = ((-.00212*t+.0284)*t+.16876)*t+.1431;
	float slope = (-.00636*t+.0568)*t+.16876;
	float side = (u-centre)*inversesqrt(1.+slope*slope);
	float edge = abs(side);
	if (edge > .345 || t < -8. || t > 4.7 || street.y < -.026) { discard; }
	float aa = max(.001,fwidth(side));
	float gutter = 1.-smoothstep(.124-aa,.136+aa,edge);
	float lip = 1.-smoothstep(.012,.02+aa,abs(edge-.173));
	float stripe = 1.-smoothstep(.023,.03+aa,abs(side-.267));
	float joint = 1.-smoothstep(.004,.012+aa,abs(fract(t+.5)-.5));
	float groove = abs(fract(10.*t)-.5);
	float slot = (1.-smoothstep(.215,.27+aa*4.,groove))*(1.-smoothstep(.012,.06,fwidth(t)));
	vec4 wear = texture(grain,vec2(t,side)*1.48);
	vec3 steel = vec3(.083,.123,.16)*(.59+wear.r);
	steel *= 1.+lip*.95-.82*joint;
	steel *= 1.-gutter*(.28+.62*slot);
	ALBEDO = mix(steel,vec3(.75,.35,.035)*(.32+wear.r),stripe);
	METALLIC = .55;
	ROUGHNESS = .25+.57*wear.g;
	ALPHA = 1.-smoothstep(.314,.345,edge);
}
