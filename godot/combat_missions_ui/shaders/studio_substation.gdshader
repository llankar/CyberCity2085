shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D steel : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	// West wall footprint and the lip around the console. Both are baked
	// into the original floor, below the removable scenery.
	vec2 p = (UV-.5)*vec2(40.,28.);
	vec2 lip = vec2(1.43,.67)-abs(p-vec2(-13.44,-4.72));
	bool panel = min(lip.x,lip.y)>0.;
	float across = p.x+18.99;
	if (!panel && (abs(across)>.51 || abs(p.y+4.)>6.)) { discard; }
	vec4 wear = texture(steel,p*1.36);
	float aa = max(.001,fwidth(p.y));
	float margin = panel ? min(lip.x,lip.y) : .51-abs(across);
	float end = abs(fract(p.y/1.2+.5)-.5)*1.2;
	float gap = panel ? margin : min(margin,end);
	float seam = 1.-smoothstep(.006,.013+aa,gap);
	float trim = 1.-smoothstep(.005,.014+aa,abs(margin-.043));
	float field = smoothstep(.102,.12,margin)*smoothstep(.051,.07,end);
	float slot = abs(fract(p.y/.075+.5)-.5)*.075;
	float vent = (1.-smoothstep(.01,.017+aa,slot))*field*smoothstep(.03,.05,abs(across));
	float stud = 1.-smoothstep(.012,.021+aa,length(vec2(margin-.073,end-.065)));
	float stripe = smoothstep(.38,.47,fract((p.y+across)*3.));
	float paint = (1.-smoothstep(.029,.033+aa,abs(margin-.069)))*stripe;
	vec3 metal = vec3(.132,.157,.18)*(.42+.82*wear.r);
	if (panel) {
		vent = 0.;
		paint = 0.;
		metal *= .9-.65*smoothstep(.03,.14,margin);
	}
	ALBEDO = mix(metal,vec3(.44,.19,.035),paint*wear.r*1.35)
		*(1.-.84*vent)*(1.-.85*seam+.5*trim+.61*stud);
	ROUGHNESS = .33+.53*wear.g;
	METALLIC = .44;
	NORMAL = studio_bump(VERTEX,NORMAL,wear.b-vent*2.7+trim+stud-seam,.002);
	ALPHA = 1.;
}
