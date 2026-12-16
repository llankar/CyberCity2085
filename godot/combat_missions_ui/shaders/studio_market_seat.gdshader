shader_type spatial;
varying vec2 position;
varying float up;
uniform sampler2D art : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D wear : filter_linear_mipmap_anisotropic, repeat_enable;

void vertex() {
	position = VERTEX.xz;
	up = NORMAL.y;
}

void fragment() {
	vec2 inset = abs(fract(position*vec2(4.,1.))-.5)*vec2(.25,1.);
	vec2 uv = position/vec2(40.,28.)+.5;
	vec3 paint = texture(art,uv).rgb;
	vec4 brushed = texture(wear,position*vec2(2.6,.68));
	float screw = length(inset-vec2(.078,.445));
	float aa = max(.001,fwidth(screw));
	float socket = 1.-smoothstep(.007,.012+aa,screw);
	float stud = 1.-smoothstep(.004,.006+aa,screw);
	float ridge = 1.-smoothstep(.001,.003+aa,abs(inset.x-.098));
	vec3 metal = vec3(.14,.168,.224)*(.48+brushed.r);
	vec3 coat = mix(paint,metal,.36)*(.77+.43*brushed.b);
	ALBEDO = mix(metal*.38,coat,smoothstep(.32,.93,up))*(1.-.46*ridge-.82*socket);
	ALBEDO += metal*(1.4*stud+.51*step(.5,up)*(1.-step(.89,up)));
	ROUGHNESS = .34+.37*brushed.g;
	METALLIC = .46+.29*stud;
}
