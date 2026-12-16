shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform vec3 centre;
uniform vec3 extent;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 local;
varying float side;
void vertex() {
	if (VERTEX.y < centre.y-extent.y+.001) {
		VERTEX.y -= .048;
	}
	local = VERTEX-centre;
	side = step(abs(NORMAL.z),abs(NORMAL.x));
}
void fragment() {
	vec2 p = vec2(mix(local.x,local.z,side),local.y);
	vec2 gap = vec2(mix(extent.x,extent.z,side),extent.y)-abs(p);
	vec4 metal = texture(grain,p*1.6);
	float aa = max(.001,fwidth(p.y));
	float panel = smoothstep(.081,.091,gap.x)*smoothstep(.096,.107,gap.y);
	float corner = 1.-smoothstep(.052,.062,gap.x);
	float band = 1.-smoothstep(.013,.019,abs(gap.y-.065));
	float screw = 1.-smoothstep(.009,.014+aa,length(gap-vec2(.032,.065)));
	float grille = smoothstep(.132,.156,gap.x)*(1.-smoothstep(.09,.102,abs(p.y+.029)));
	float vent = grille*smoothstep(-.16,.45,cos(p.y*196.));
	float led = (1.-smoothstep(.005,.011,abs(p.y-.127)))*(1.-smoothstep(.108,.118,abs(p.x)));
	float height = .54*corner-.33*panel-.38*vent+.47*band-.16*screw+.18*metal.b;
	vec3 shell = mix(vec3(.23,.32,.41),vec3(.16,.23,.31),panel);
	shell = mix(shell,vec3(.41,.47,.54),max(corner,band));
	ALBEDO = shell*(.73+.54*metal.r)*(1.-.86*vent-.75*screw)*(.36+.64*smoothstep(-.36,-.14,p.y));
	// Blue spill from the painted floor reaches the unlit grille.
	EMISSION = ALBEDO*vec3(.51,.55,.62)+vec3(.018,.49,.79)*led;
	ROUGHNESS = .33+.38*metal.g;
	METALLIC = .44;
	NORMAL = studio_bump(VERTEX,NORMAL,height,.004);
}
