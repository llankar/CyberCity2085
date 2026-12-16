shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 local;
varying vec3 face;
void vertex() {
	local = VERTEX;
	face = NORMAL;
}

void fragment() {
	// All four housings, feet and table legs share one batched surface.
	// The importer leaves a 0.55 scale on the long axis.
	float station = round(local.x/2.71745);
	vec2 p = vec2((local.x-2.71745*station)*.55,local.y-.305);
	vec2 uv = abs(face.y)>.5 ? vec2(p.x,local.z) : (abs(face.x)>.5 ? vec2(local.z,p.y) : p);
	vec4 metal = texture(grain,uv*2.);
	float light = .81;
	float depth = .0;
	vec3 dye = vec3(.104,.145,.182);
	vec3 led = vec3(0.);
	if (local.y > .124 && local.z < -1.17 && face.z < -.9) {
		vec2 q = abs(p);
		vec2 gap = vec2(.525,.18)-q;
		float margin = min(gap.x,gap.y);
		float aa = max(.001,fwidth(p.y));
		float bevel = 1.-smoothstep(.0,.018+aa,margin);
		float seam = 1.-smoothstep(.002,.006+aa,abs(margin-.032));
		float screw = 1.-smoothstep(.005,.009+aa,length(gap-.018));
		float side = smoothstep(.126,.14,q.x)*(1.-smoothstep(.429,.444,q.x));
		float ribs = (1.-smoothstep(.004,.008+aa,abs(fract(p.y/.028+.5)-.5)*.028))
				*side*(1.-smoothstep(.083,.096,q.y));
		float hub = 1.-smoothstep(.084,.093+aa,max(q.x,q.y*.7));
		float slot = 1.-smoothstep(.006,.011+aa,abs(p.y-.116));
		float signal = slot*smoothstep(.15,.16,p.x)*(1.-smoothstep(.37,.38,p.x));
		float mark = 1.-smoothstep(.005,.011+aa,abs(q.x-.042-.38*p.y));
		mark *= 1.-smoothstep(.032,.039,q.y);
		led = vec3(.018,.70,.93)*(signal+mark*.72);
		depth = .48*bevel-.53*seam-.76*ribs+.38*hub-.44*screw;
		light = (1.+.82*bevel-.79*seam-.87*ribs+.52*screw)*(1.-.52*hub);
		dye = mix(dye,vec3(.39,.17,.047),slot*side*step(p.x,0.));
	}
	ALBEDO = dye*light*(.55+metal.r);
	// Blue spill from the neighbouring stations reaches the unlit backs.
	EMISSION = led + ALBEDO*vec3(.31,.38,.48);
	METALLIC = .49;
	ROUGHNESS = .27+.49*metal.g;
	NORMAL = studio_bump(VERTEX,NORMAL,metal.b*.23+depth,.003);
}
