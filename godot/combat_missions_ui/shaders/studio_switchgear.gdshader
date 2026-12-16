shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 centre;
uniform vec3 extent;
uniform bool cabinet;
varying vec3 local;
varying vec3 face;
void vertex() {
	local = VERTEX-centre;
	face = abs(NORMAL);
	if (cabinet && local.y < -extent.y+.001) {
		VERTEX.y -= .028;
	}
}
void fragment() {
	float along = face.x>.5 ? local.z : local.x;
	float span = 2.*(face.x>.5 ? extent.z : extent.x);
	float width = span/max(1.,round(span/.94));
	float x = (fract((along+.5*span)/width)-.5)*width;
	float y = local.y+extent.y;
	vec4 metal = texture(grain,vec2(along,y)*1.46);
	float edge = width*.5-abs(x);
	float aa = max(.001,fwidth(y));
	float inset = smoothstep(.042,.051,edge)*smoothstep(.085,.096,y)*(1.-smoothstep(.62,.63,y));
	float gasket = 1.-smoothstep(.005,.012+aa,edge);
	float trim = 1.-smoothstep(.014,.023+aa,abs(y-.69));
	float vent = smoothstep(.11,.12,edge)*(1.-smoothstep(.086,.098,abs(y-.26)))
		*smoothstep(-.16,.41,cos(y*178.));
	float meter = (1.-smoothstep(.064,.071,abs(x+.16)))*(1.-smoothstep(.009,.015,abs(y-.547)));
	float latch = (1.-smoothstep(.015,.021,abs(x-.24)))*(1.-smoothstep(.042,.049,abs(y-.47)));
	vec3 enamel = mix(vec3(.18,.22,.255),vec3(.11,.149,.185),inset);
	enamel *= (.79+.42*metal.r)*(1.-.84*vent)*(1.-.76*gasket);
	enamel += vec3(.145,.147,.15)*(latch+trim);
	if (face.y>.5) {
		enamel = vec3(.079,.107,.131)*(.74+.47*metal.r);
		meter = 0.;
	}
	ALBEDO = enamel*(.32+.68*smoothstep(.04,.31,y));
	EMISSION = ALBEDO*vec3(.54,.62,.73)+vec3(.08,.51,.71)*meter;
	METALLIC = .44;
	ROUGHNESS = .31+.43*metal.g;
	NORMAL = studio_bump(VERTEX,NORMAL,metal.b*.29+trim+latch-vent-gasket,.0027);
}
