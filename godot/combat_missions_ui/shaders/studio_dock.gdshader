shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"
uniform vec3 centre;
uniform vec3 extent;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool tire;
uniform bool paint;
uniform bool hub;
uniform bool seat;
varying vec3 local;
varying vec3 axis;
void vertex() {
	local = VERTEX-centre;
	axis = abs(NORMAL);
	// Axles and body panels have different local axes. Settle the
	// entire assembly on the street in world space.
	VERTEX -= transpose(mat3(MODEL_MATRIX))*vec3(0.,.025,0.);
}
void fragment() {
	vec2 p = axis.y > .7 ? local.xz : (axis.x > .7 ? local.zy : local.xy);
	vec4 steel = texture(grain,p*2.7);
	float height = .22*steel.b;
	vec3 base = vec3(.079,.118,.165);
	float metal = .59;
	if (tire || hub) {
		float radius = length(local.xz)/extent.x;
		float angle = atan(local.z,local.x);
		if (tire) {
			float tread = smoothstep(.84,.9,radius)*smoothstep(.27,.55,cos(angle*34.+abs(local.y)*47.));
			float bead = 1.-smoothstep(.018,.048,abs(radius-.73));
			base = vec3(.091,.106,.12)*(1.-.67*tread+.53*bead);
			metal = .0;
			height += .24*bead-.75*tread;
		} else {
			float lug = 1.-smoothstep(.088,.125,length(vec2(radius-.63,.44*sin(angle*3.))));
			base = mix(vec3(.48,.185,.033),vec3(.29,.32,.36),max(lug,1.-smoothstep(.29,.36,radius)));
			height += .49*lug;
		}
	} else {
		vec3 gap = extent-abs(local)+axis;
		float d = min(gap.x,min(gap.y,gap.z));
		float edge = 1.-smoothstep(.002,.016,d+.009*(steel.b-.5));
		if (seat) {
			float seam = 1.-smoothstep(.002,.005,abs(d-.017));
			base = vec3(.169,.192,.216)*(1.-.66*seam);
			metal = .01;
			height -= .51*seam;
		} else if (paint) {
			float sill = 1.-smoothstep(.04,.053,local.y+.19);
			float seam = 1.-smoothstep(.002,.005,abs(abs(local.x)-.51));
			float bolt = 1.-smoothstep(.008,.014,length(abs(local.xy)-vec2(.46,.104)));
			base = mix(vec3(.48,.245,.039),vec3(.051,.063,.071),max(sill,max(seam,bolt)));
			height += .43*bolt-.54*seam;
			metal = .24;
		}
		base = mix(base,vec3(.31,.345,.39),edge*(.17+.63*steel.r));
		height -= .44*edge;
	}
	ALBEDO = base*(.61+.74*steel.r);
	EMISSION = ALBEDO*(tire ? .63 : (paint ? .12 : .27));
	ROUGHNESS = .37+.43*steel.g;
	METALLIC = metal;
	NORMAL = studio_bump(VERTEX,NORMAL,height,.003);
}
