shader_type spatial;
render_mode cull_disabled;
uniform vec4 dye : source_color;
uniform bool knit;
uniform bool hair;

void fragment() {
	vec2 stitch = UV*vec2(1430.0,1260.0);
	float grain = cos(stitch.x + sin(stitch.y)*1.8) * sin(stitch.y);
	float weave = knit ? 0.81 + 0.19*cos(UV.x * 1700.0) : 1.0;
	float rim = pow(1.0 - abs(dot(VIEW, NORMAL)), 3.0);
	ALBEDO = dye.rgb * (0.57 + 0.06*grain) * weave;
	if (hair) {
		float angle = UV.x * 37.699 + sin(UV.y * 17.0);
		float fibers = cos(angle) * (1.0-smoothstep(1.0,3.0,fwidth(angle)));
		ALBEDO = dye.rgb * (.72 + .19*fibers) * (.67+.33*sin(UV.y*3.14159));
	}
	ROUGHNESS = hair ? 0.56 : (knit ? 0.83 : 0.51 + grain*0.09);
	SPECULAR = hair ? 0.095 : (knit ? 0.12 : 0.29);
	EMISSION = dye.rgb * rim * (hair ? .39 : .22);
}
