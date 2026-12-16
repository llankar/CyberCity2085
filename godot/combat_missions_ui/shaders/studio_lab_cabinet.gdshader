shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 centre;
uniform vec3 extent;
uniform vec4 dye : source_color;
varying vec3 p;
varying vec3 face;
void vertex() {
	p = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz-centre;
	face = abs(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment() {
	bool end_panel = face.x > face.z;
	float along = end_panel ? p.z : p.x;
	float span = 2.*(end_panel ? extent.z : extent.x);
	float height = p.y+centre.y;
	vec4 wear = texture(grain,vec2(along,height)*1.32);
	float relief = wear.b;
	ALBEDO = dye.rgb*(.62+.72*wear.r);
	ROUGHNESS = .31+.43*wear.g;
	METALLIC = .42;
	if (height < .85 && face.y < .5) {
		float bay = span/(end_panel ? 2. : 3.);
		float x = abs(fract(along/bay+.5*span/bay)-.5)*bay;
		float margin = min(.5*bay-x,min(height,.84-height));
		float aa = max(.001,fwidth(margin));
		float panel = smoothstep(.032,.044+aa,margin);
		float seam = 1.-smoothstep(.004,.012+aa,abs(margin-.05));
		float edge = 1.-smoothstep(.003,.008+aa,abs(margin-.066));
		float handle = 1.-smoothstep(.016,.026+aa,length(vec2(max(0.,x-.126),height-.69)));
		float slots = (1.-smoothstep(.004,.009+aa,abs(fract(height/.032)-.5)*.032))
			*(1.-smoothstep(.138,.153,x))*smoothstep(.12,.14,height)*(1.-smoothstep(.24,.26,height));
		ALBEDO = mix(ALBEDO,vec3(.055,.107,.136)*(.46+wear.r),panel);
		ALBEDO *= (1.-.81*seam+.5*edge)*(1.-.84*handle)*(1.-.75*slots)*smoothstep(-.04,.16,height);
		EMISSION = .14*ALBEDO + vec3(.016,.36,.41)*handle*(1.-smoothstep(.002,.006+aa,abs(height-.697)));
		relief += .6*edge-1.6*seam-2.2*handle-.88*slots;
	}
	NORMAL = studio_bump(VERTEX,NORMAL,relief,.0016);
}
