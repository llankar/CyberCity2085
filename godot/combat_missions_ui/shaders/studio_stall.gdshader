shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D alloy : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool support;
uniform bool counter;
uniform bool tray;
uniform vec3 centre;
uniform vec3 extent;
varying vec3 local;
varying vec3 world;
varying vec3 axis;

void vertex() {
	local = VERTEX-centre;
	axis = abs(NORMAL);
	world = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	if (support && world.y < .001) {
		VERTEX.y -= .026;
		world.y -= .026;
	}
}

void fragment() {
	vec2 p = axis.y>.7 ? local.xz : vec2(local.x+local.z,local.y);
	vec2 size = axis.y>.7 ? extent.xz : vec2(max(extent.x,extent.z),extent.y);
	vec2 border = size-abs(p);
	float aa = max(.001,fwidth(p.x)+fwidth(p.y));
	float margin = min(border.x,border.y);
	float rim = 1.-smoothstep(.008,.015+aa,margin);
	vec4 metal = texture(alloy,p*1.52);
	float rust = smoothstep(.34,.72,texture(alloy,p*.57).r+.47*(metal.b-.5));
	float bolt = 1.-smoothstep(.009,.014+aa,length(border-.028));
	float relief = .32*metal.b+.65*bolt;
	vec3 base = vec3(.103,.134,.137);
	if (support) {
		float cuff = 1.-smoothstep(.084,.092+aa,world.y);
		float line = 1.-smoothstep(.003,.006+aa,abs(world.y-.072));
		base *= (.66+.53*cuff+.64*line)*smoothstep(-.06,.14,world.y);
		relief += line;
	} else if (counter) {
		float seam = 1.-smoothstep(.002,.006+aa,abs(fract(p.x/.57+.5)-.5)*.57);
		float stripe = 1.-smoothstep(.023,.026+aa,abs(border.y-.052));
		float worn = smoothstep(.31,.52,metal.r);
		base = mix(vec3(.139,.102,.069),vec3(.69,.343,.066),stripe*worn);
		base *= 1.-.73*seam;
		relief -= seam;
	} else if (tray) {
		float rail = 1.-smoothstep(.036,.045+aa,margin);
		base = mix(vec3(.039,.042,.044),vec3(.24,.278,.26),rail);
		relief += rail;
	} else {
		float slot = 1.-smoothstep(.004,.007+aa,abs(fract(p.x/.036+.5)-.5)*.036);
		slot *= smoothstep(.036,.049+aa,margin);
		base = mix(vec3(.076,.199,.208),vec3(.018),slot);
		relief -= slot;
	}
	base = mix(base,vec3(.21,.068,.021),.67*rust);
	ALBEDO = base*(.51+.91*metal.r)+vec3(.28,.245,.18)*(bolt+.24*rim);
	METALLIC = .32;
	ROUGHNESS = .49+.34*metal.g;
	NORMAL = studio_bump(VERTEX,NORMAL,relief,.003);
}
