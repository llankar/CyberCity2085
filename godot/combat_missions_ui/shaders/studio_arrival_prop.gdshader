shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D finish_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 accent : source_color = vec4(1.,.32,.052,1.);
varying vec3 local;
varying vec3 weights;
void vertex() {
	local = VERTEX;
	weights = pow(abs(NORMAL),vec3(5.));
}
void fragment() {
	vec3 w = weights / max(dot(weights,vec3(1.)),.001);
	vec3 uv = local * 6.;
	vec4 grain = texture(finish_map,uv.yz)*w.x + texture(finish_map,uv.xz)*w.y
		+ texture(finish_map,uv.xy)*w.z;
	vec3 tint = COLOR.rgb;
	// Luminous concentric badge on the forward face of the shell.
	float r = length(local.xy-vec2(0.,.073));
	float badge = step(.1819,local.z)*(1.-step(.1821,local.z));
	float rim = badge*(1.-smoothstep(.0008,.0022,abs(r-.012)));
	float inset = badge*(1.-smoothstep(.009,.011,r));
	ALBEDO = mix(tint*(.58+.79*grain.r),vec3(.51),.64*grain.a)*(1.-.86*inset);
	ROUGHNESS = clamp(.09+.79*grain.g,.24,.68);
	METALLIC = .55;
	EMISSION = accent.rgb*(.78*rim+.22*step(.91,max(tint.r,max(tint.g,tint.b))));
	NORMAL = studio_bump(VERTEX,NORMAL,grain.b,.00023);
}
