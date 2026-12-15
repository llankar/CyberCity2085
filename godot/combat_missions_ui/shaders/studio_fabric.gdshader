shader_type spatial;
render_mode cull_disabled;
uniform vec4 dye : source_color;
uniform bool knit;
uniform bool hair;
varying vec3 point;

void vertex() {
	point = VERTEX;
}

void fragment() {
	float grain = cos(point.x * 1260.0) * sin(point.y * 1090.0);
	float weave = knit ? 0.86 + 0.14*cos(point.x * 1700.0) : 1.0;
	ALBEDO = dye.rgb * (0.63 + 0.045*grain) * weave;
	ROUGHNESS = 0.54 + grain*0.045;
	SPECULAR = hair ? 0.07 : 0.18;
}
