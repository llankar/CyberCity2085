shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D surface_data : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D insignia : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 trim : source_color;
uniform bool long_sleeves;

void fragment() {
#ifdef TACTICAL
	ALPHA = 1.;
#endif
	// Both UV sets are measured in metres before skinning.
	float x = abs(UV.x);
	float h = 1.-UV.y;
	float depth = UV2.x;
	float drop = UV2.y;
	float arm = long_sleeves ? smoothstep(.124,.197,x) : 0.;
	float along = .57*(x-.19)-.82*(h-1.34176);
	float across = .82*(x-.19)+.57*(h-1.34176);
	vec2 chest = vec2(UV.x,drop);
	vec4 yarn = texture(surface_data,chest*6.4);
	if (long_sleeves) {
		// Project in the arm's bind frame. Fade between the three grain
		// directions at the cap to avoid concentric rings on the deltoid.
		vec3 p = vec3(across,along,depth);
		vec3 weight = abs(cross(dFdx(p),dFdy(p)));
		weight *= weight;
		weight /= max(1e-14,dot(weight,vec3(1.)));
		vec4 sleeve = weight.x*texture(surface_data,p.zy*6.3)
				+weight.y*texture(surface_data,p.xz*6.3)
				+weight.z*texture(surface_data,p.xy*6.3);
		yarn = mix(yarn,sleeve,arm);
	}
	float aa = max(.0001,fwidth(drop));
	float rib = 1.-smoothstep(.012,.014+aa,drop);
	float cord = texture(surface_data,vec2(UV.x+sign(UV.x)*depth*.51,drop)*3.1).b;
	float border = 1.-smoothstep(.0006,.0013+aa,abs(drop-.011));
	float raglan = x-.064-.97*(1.365-h);
	float edge = abs(raglan);
	float line = 1.-smoothstep(.001,.0025+fwidth(edge),edge);
	float tape = 1.-smoothstep(.004,.006+fwidth(edge),edge);
	float band = abs(along-.136+.014*sin(27.*across));
	float piping = arm*(1.-smoothstep(.0007,.0015+fwidth(band),abs(band-.0035)));
	float badge = 0.;
	if (long_sleeves && UV.x < -.14) {
		vec2 motif = vec2(.5-6.9*(across-.022)+2.7*(depth-.05),(along+.036)/.168);
		badge = texture(insignia,motif).a*smoothstep(.00,.037,depth);
	}
	float grain = mix(yarn.r,cord,rib);
	vec3 base = mix(vec3(.033,.043,.059),vec3(.026,.036,.056),arm);
	base = mix(base,trim.rgb,.087+.035*arm);
	float gusset = smoothstep(.01,.025,across)*smoothstep(.136,.161,along)*arm;
	base *= (1.+.58*(grain-.5)+2.5*(yarn.a-.05))*(1.-.33*rib-.22*tape-.48*line-.24*gusset);
	base = mix(base,trim.rgb,.38*max(piping,border));
	base = mix(base,vec3(.41,.34,.39)*(.67+.7*yarn.r),.64*badge);
	float relief = grain+.65*piping+.6*border-2.8*line+1.6*badge;
	if (long_sleeves) {
		// Shape the cap seam over the crown, returning under the strap.
		// Work in the same bind frame as the printed insignia.
		float cap = arm*smoothstep(-.062,-.026,along)*(1.-smoothstep(.102,.143,along));
		float cut = across-.051+.52*along-.017*sin(28.*along+.25);
		// Keep the printed sleeve in one piece across the crest.
		float seam = UV.x > 0. ? cap : 0.;
		float gap = abs(cut);
		float width = max(.0001,fwidth(cut));
#ifdef TACTICAL
		// Subpixel thread and groove merge under the map sun. Keep
		// the broad panel visible without a sparkling broken outline.
		seam *= .26+.32*(1.-smoothstep(.00045,.0011,width));
#endif
		float channel = 1.-smoothstep(.0008,.0023+width,gap);
		float facing = smoothstep(-.002,.003,cut);
		float foot = 1.-smoothstep(.00032,.00089+width,abs(gap-.0038));
		float step_along = along+.14*depth;
		float thread = foot*smoothstep(-.65,.04,cos(step_along*1590.))
				*(1.-smoothstep(.001,.002,fwidth(step_along)));
		// Fan shallow folds out from the compressed fabric under the arm.
		float stretch = cap*(1.-smoothstep(.001,.053,across));
		float bias = .003*sin(91.*across+sign(UV.x));
		vec3 d = vec3(along-.043+.51*across-bias,along-.064+.19*across+bias,
				along-.089-.36*across-bias)/vec3(.006,.0048,.007);
		vec3 lip = d-1.42;
		float trough = dot(exp(-d*d),vec3(.83,.74,.58))*stretch;
		float ridge = dot(exp(-lip*lip),vec3(.66,.65,.52))*stretch;
		base *= 1.+seam*(.19*facing-.53*channel)-.35*trough+.22*ridge;
		base = mix(base,trim.rgb,.17*seam*thread);
		relief += seam*(1.5*thread-5.3*channel+2.7*facing)+6.1*ridge-8.6*trough;
		// A doubled binding and fine ribs across the crew neck.
		float course = UV.x-.49*sign(UV.x)*(depth-.09);
		float ribs = cos(2190.*course)*(1.-smoothstep(.0006,.0014,fwidth(course)));
		float hem = 1.-smoothstep(.00036,.00088+aa,abs(drop-.008));
		base *= 1.+rib*(.09*ribs-.35*hem);
		relief += rib*(.36*ribs-1.7*hem);
	}
	ALBEDO = base*COLOR.r;
	AO = COLOR.r;
	ROUGHNESS = clamp(.72+.24*(yarn.g-.65)-.13*tape,.48,.93);
	SPECULAR = .17;
	RIM = .12;
	RIM_TINT = .65;
	NORMAL = studio_bump(VERTEX,NORMAL,relief,.0002);
}
