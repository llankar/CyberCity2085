shader_type spatial;
render_mode unshaded, depth_draw_never, blend_mix;
uniform vec4 edges[12];
uniform int count;
varying vec2 street;
void vertex() {
	street = (MODEL_MATRIX * vec4(VERTEX,1.)).xz;
}
void fragment() {
	float nearest = .58;
	for (int i=0; i<count; i++) {
		vec2 offset = street-edges[i].xy;
		vec2 span = edges[i].zw-edges[i].xy;
		float t = clamp(dot(offset,span)/max(.000001,dot(span,span)),0.,1.);
		nearest = min(nearest,length(offset-span*t));
	}
	ALBEDO = vec3(.005,.008,.019);
	ALPHA = (.42*exp(-nearest*22.)+.47*exp(-nearest*5.2))*(1.-smoothstep(.31,.58,nearest));
}
