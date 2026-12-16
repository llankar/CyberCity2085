shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D steel : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool vault;

void fragment() {
	// Cover the blurred footprint of the partition only while it is hidden.
	vec2 p = (UV-.5)*vec2(40.,28.);
	float edge = vault ? -2.26 : -1.;
	float d = edge-p.y;
	float span = vault ? .96 : 1.06;
	if (d < 0. || d > span || p.x < -18. || p.x > (vault ? -8.68 : -10.)) discard;
	float side = min(d,span-d);
	vec4 wear = texture(steel,p*1.1);
	vec4 grit = texture(steel,p*4.6);
	float aa = max(.001,fwidth(d));
	float end = abs(fract(p.x+.5)-.5);
	float gap = min(end,side);
	if (vault) gap = min(gap,-8.68-p.x);
	float seam = 1.-smoothstep(.006,.011+aa,gap);
	float bevel = 1.-smoothstep(.005,.012+aa,abs(gap-.018));
	float bolt = 1.-smoothstep(.011,.018+aa,length(vec2(end-.062,side-.054)));
	float recess = 1.-smoothstep(.007,.012+aa,abs(side-.104));
	float face = smoothstep(.115,.13+aa,side);
	float rail = 1.-smoothstep(.014,.019+aa,abs(side-.075));
	float slot = abs(fract(p.x*16.)-.5)*.0625;
	float grate = (1.-smoothstep(.008,.015+aa,slot))*smoothstep(.14,.16,side)
			*(1.-smoothstep(.29,.32,side))*smoothstep(.05,.085,end);
	float paint = rail*smoothstep(.33,.69,wear.r+.61*(grit.b-.5))*(1.-bolt);
	vec3 plate = mix(vec3(.12,.115,.109),vec3(.078,.08,.086),face);
	vec3 oxide = vault ? vec3(.38,.185,.035) : vec3(.24,.215,.161);
	ALBEDO = mix(plate,oxide,paint)*(.39+.91*wear.r+.35*(grit.r-.5));
	ALBEDO *= 1.-.85*seam-.64*recess-.72*bolt-.73*grate+.58*bevel;
	ROUGHNESS = .48+.37*wear.g;
	METALLIC = .35;
	float relief = wear.b+.48*grit.b+bevel-2.*(seam+recess+bolt+grate);
	NORMAL = studio_bump(VERTEX,NORMAL,relief,.0018);
	if (!vault) {
		vec2 delta = vec2(p.x+14.92,d);
		EMISSION = vec3(.66,.071,.016)*exp(-dot(delta*vec2(28.,10.),delta))
				*(.43+.64*grit.r)*(1.-.75*grate);
	}
	ALPHA = 1.;
}
