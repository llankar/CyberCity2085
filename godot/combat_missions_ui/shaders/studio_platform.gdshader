shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D steel : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	// The north platform runs along the west ballast from x=-20 to
	// x=-9.2083. Measure the coping from its track-side edge at z=-9.8.
	vec2 p = vec2(UV.x*40.,4.2-UV.y*28.);
	if (p.x > 10.792 || p.y < -.02 || p.y > 1.) { discard; }
	vec4 wear = texture(steel,p*1.52);
	float aa = max(.001,fwidth(p.y));
	float panel = abs(fract(p.x/1.0792+.5)-.5)*1.0792;
	float gap = min(panel,min(abs(p.y-.105),abs(p.y-.912)));
	float joint = 1.-smoothstep(.004,.012+aa,gap);
	float lip = 1.-smoothstep(.008,.015+aa,abs(gap-.021));
	float bolt = 1.-smoothstep(.009,.016+aa,length(vec2(panel-.049,abs(p.y-.51)-.345)));
	float paint = 1.-smoothstep(.055,.062+aa,abs(p.y-.285));
	// Three rows of raised tactile studs, filtered at grazing angles.
	vec2 cell = (fract(p/.09+.5)-.5)*.09;
	float studs = (1.-smoothstep(.013,.022+aa,length(cell)))
		*(1.-smoothstep(.114,.129,abs(p.y-.63)))*smoothstep(.07,.091,panel);
	vec3 enamel = mix(vec3(.11,.143,.17),vec3(.39,.21,.046),paint*smoothstep(.15,.55,wear.r));
	ALBEDO = enamel*(.45+.84*wear.r)*(1.-.84*joint+.47*lip+.54*studs-.64*bolt);
	ROUGHNESS = .36+.42*wear.g;
	METALLIC = .41-.24*paint;
	NORMAL = studio_bump(VERTEX,NORMAL,wear.b+2.6*studs-1.6*joint-bolt,.002);
	ALPHA = 1.;
}
