shader_type spatial;
uniform vec4 edges[7];
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 street;
void vertex() {
	if (VERTEX.y < .001) { VERTEX.y -= .025; }
	street = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec2 p = street.xz;
	float distance_to_edge = 10.;
	for (int i=0; i<7; i++) {
		vec2 offset = p-edges[i].xy;
		vec2 span = edges[i].zw-edges[i].xy;
		float t = clamp(dot(offset,span)/max(.000001,dot(span,span)),0.,1.);
		distance_to_edge = min(distance_to_edge,length(offset-span*t));
	}
	vec4 wear = texture(grain,p*.92+street.y);
	float aa = max(.001,fwidth(distance_to_edge));
	float curb = 1.-smoothstep(.19-aa,.2+aa,distance_to_edge);
	float inset = 1.-smoothstep(.025,.034+aa,abs(distance_to_edge-.24));
	float line = 1.-smoothstep(.026,.034+aa,abs(distance_to_edge-.34));
	vec2 tile = abs(fract(p*vec2(.72,1.15))-.5);
	float joint = smoothstep(.477,.498,max(tile.x,tile.y));
	float studs = 1.-smoothstep(.013,.029,length(tile-vec2(.438)));
	vec3 steel = mix(vec3(.057,.097,.135),vec3(.11,.157,.18),wear.r);
	steel *= .54+wear.r-.37*joint+.47*studs;
	float slope = p.x*.78+p.y*.63+street.y;
	float hatch = smoothstep(.43,.5,fract(slope*1.7));
	vec3 band = mix(vec3(.018,.031,.042),vec3(.74,.298,.038),hatch);
	float lid = smoothstep(.07,.17,street.y);
	ALBEDO = mix(steel,band*(.4+wear.r)*(.42+.58*lid),curb);
	ALBEDO = mix(ALBEDO,vec3(.74,.38,.068),line*(.55+.45*wear.r));
	ALBEDO *= 1.-.85*inset;
	METALLIC = .44;
	ROUGHNESS = .33+.5*wear.g;
}
