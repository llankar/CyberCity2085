shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D street : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grit : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	// Preserve the painted street under a broken layer of dust and aggregate.
	vec2 p = UV*vec2(40.,28.);
	vec3 art = texture(street,UV).rgb;
	vec4 dust = texture(grit,p*.38);
	vec4 gravel = texture(grit,p*1.52);
	float grain = texture(grit,p*3.1).b-.5;
	float chip = smoothstep(.49,.74,gravel.b+.34*(dust.r-.5));
	vec3 base = mix(art,vec3(.21,.176,.143),.24*chip);
	ALBEDO = base*(.92+.83*grain+.54*(dust.r-.5)+.46*(gravel.r-.5));
	ROUGHNESS = .69+.26*gravel.g;
	NORMAL = studio_bump(VERTEX,NORMAL,chip+.26*grain,.002);
}
