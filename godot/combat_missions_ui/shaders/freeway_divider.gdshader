shader_type spatial;
// Local coordinates keep the joints aligned across the top and both sides.
uniform vec3 half_size;
uniform bool along_z;
uniform bool curved;
uniform float skirt;
varying vec3 local;
void vertex() {
	local = along_z ? VERTEX.zyx : VERTEX;
	// Bent garage guards have their pivot at street height. Their tops
	// retain the imported material on a separate surface.
	if (curved) {
		local = vec3(VERTEX.x+VERTEX.z,VERTEX.y-half_size.y,half_size.z);
	}
	if (local.y < -half_size.y+.001) {
		VERTEX.y -= skirt;
	}
}
void fragment() {
	vec2 yz = abs(local.yz / half_size.yz);
	float edge = min(yz.x,yz.y);
	float x = local.x + half_size.x;
	float section = abs(fract(x / 2.45 + .5) - .5) * 2.45;
	float aa = max(fwidth(local.x),.002);
	float joint = 1.-smoothstep(.012,.017+aa,section);
	float lip = 1.-smoothstep(.012,.021+aa,abs(section-.044));
	float rim = smoothstep(.71,.75,edge);
	float bevel = smoothstep(.89,.99,edge);
	float groove = 1.-smoothstep(.018,.056,abs(edge-.63));
	float lamp = (1.-smoothstep(.081,.091+aa,abs(section-.35))) *
			(1.-smoothstep(.18,.24,edge));
	float stripe = 1.-smoothstep(.045,.065,abs(edge-.44));
	float wear = .93+.05*sin(11.*x+edge*4.)+.02*sin(51.*x);
	vec3 steel = mix(vec3(.085,.112,.14),vec3(.22,.26,.30),rim);
	steel += vec3(.24,.25,.26)*(bevel+lip);
	steel *= (1.-.84*joint)*(1.-.74*groove)*wear;
	ALBEDO = mix(steel,vec3(.54,.235,.047),max(lamp,stripe*.43)*(1.-joint));
	EMISSION = vec3(.13,.049,.004)*lamp;
	METALLIC = .44*(1.-lamp);
	ROUGHNESS = .47+.17*joint-.16*bevel;
}
