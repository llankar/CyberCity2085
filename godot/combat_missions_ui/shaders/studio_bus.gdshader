shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D alloy : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool tyre;
uniform bool hub;
uniform bool painted;
uniform bool shutter;
varying vec3 local;
varying vec3 world;

void vertex() {
	local = VERTEX;
	world = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}

void fragment() {
	// Match the catalogue wheel axes. The hub blanks are square plates.
	float radius = length(local.xy);
	if (hub && radius > .082) { discard; }
	vec2 p = vec2(world.x+world.z,world.y);
	vec4 metal = texture(alloy,p*1.6);
	float rust = smoothstep(.34,.61,texture(alloy,p*.53).r+.36*(metal.b-.5));
	float panel = abs(fract(p.x*1.42+.5)-.5);
	float seam = 1.-smoothstep(.007,.017+fwidth(p.x),panel);
	float stripe = 1.-smoothstep(.032,.039,abs(p.y-.626));
	vec3 enamel = mix(vec3(.073,.123,.132),vec3(.65,.39,.118),stripe);
	vec3 steel = mix(painted ? enamel : vec3(.047,.048,.052),vec3(.234,.089,.03),rust);
	steel *= (.53+.83*metal.r)*(1.-.64*seam);
	float rib = 0.;
	if (shutter) {
		float roll = fract(local.y/.083);
		rib = smoothstep(.02,.18,roll)*(1.-smoothstep(.72,.99,roll));
		steel = mix(vec3(.036,.103,.155),vec3(.31,.107,.041),rust*.65);
		steel *= (.53+.73*metal.r)*(.37+.72*rib);
	} else if (tyre) {
		float ring = smoothstep(.128,.15,length(local.xz));
		steel = vec3(.014,.015,.017)*(.46+ring)*(.6+metal.r);
	} else if (hub) {
		float lip = 1.-smoothstep(.004,.012,abs(radius-.062));
		steel = vec3(.14,.125,.095)*(.32+lip+metal.r);
	}
	ALBEDO = steel*(.3+.7*smoothstep(0.,.46,p.y));
	ROUGHNESS = .65+.29*metal.g;
	NORMAL = studio_bump(VERTEX,NORMAL,metal.b-.45*seam+1.6*rib,.003);
}
