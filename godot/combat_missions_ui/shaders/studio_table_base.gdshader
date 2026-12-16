shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 extent;
uniform vec2 feet;
varying vec3 local;
void vertex() {
	local = VERTEX;
}
void fragment() {
	vec2 p = local.xz;
	vec2 edge = extent-abs(p);
	float margin = min(edge.x,edge.y);
	float span = 2.*extent.y;
	float bay = span/max(1.,round(span/.72));
	float join = abs(fract((p.y+extent.y)/bay+.5)-.5)*bay;
	float aa = max(.001,fwidth(margin));
	float lip = 1.-smoothstep(.004,.012+aa,abs(margin-.033));
	float groove = (1.-smoothstep(.003,.008+aa,join))*smoothstep(.047,.06,margin);
	float bolt = 1.-smoothstep(.006,.014+aa,length(edge-vec2(.068)));
	float contact = length(max(abs(abs(p)-feet)-.05,vec2(0.)));
	float light = (.28+.72*smoothstep(0.,.19,contact))*(1.-.55*smoothstep(.03,.54,margin));
	vec4 brushed = texture(grain,p*2.15);
	vec3 enamel = mix(vec3(.132,.157,.181),vec3(.29,.305,.317),lip);
	ALBEDO = enamel*(.58+.88*brushed.r)*light*(1.-.76*groove-.71*bolt);
	EMISSION = ALBEDO*.20;
	METALLIC = .32;
	ROUGHNESS = .42+.38*brushed.g;
	NORMAL = studio_bump(VERTEX,NORMAL,brushed.b+.68*lip-groove-bolt,.002);
}
