shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"

uniform sampler2D street : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grit : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	// Match the west walkway's panel pitch and the break at the crossing.
	vec2 metres = UV*vec2(40.,28.);
	vec2 pixel = UV*vec2(7680.,4320.);
	vec2 cell = vec2((pixel.x-6.)/92.,(pixel.y-1892.)/87.);
	vec2 local = (fract(cell)-.5)*vec2(.4792,.5639);
	vec2 border = vec2(.2396,.28195)-abs(local);
	float dist = min(border.x,border.y);
	float aa = max(.0006,fwidth(dist));
	float plate = smoothstep(.002-aa,.006+aa,dist);
	float lip = 1.-smoothstep(.006,.014+aa,dist);
	float bolt = length(border-vec2(.027));
	float recess = 1.-smoothstep(.006,.009+aa,bolt);
	float cap = 1.-smoothstep(.002,.005+aa,bolt);
	// Keep the painted light pools, lane markings and inlaid services.
	vec3 art = texture(street,UV).rgb;
	vec3 pool = textureLod(street,UV,4.).rgb;
	vec4 stone = texture(grit,metres*1.35);
	vec4 scuff = texture(grit,metres*vec2(.35,2.1));
	float fleck = stone.b-.5;
	float wear = scuff.r-.5;
	float face = (1.-smoothstep(255.,286.,pixel.x))+
			smoothstep(1840.,1900.,pixel.y)*(1.-smoothstep(660.,738.,pixel.x))*smoothstep(286.,320.,pixel.x);
	float edge = (plate-.93)*face;
	vec3 base = mix(art,pool,.58*face)*(.99+.75*fleck+.34*wear);
	// Painted double line along the curb, with gaps at the crossing.
	float chip = texture(grit,metres*3.1).b;
	float yellow = 1.-smoothstep(3.,4.1,abs(pixel.x-91.+fleck));
	float blue = 1.-smoothstep(1.7,2.7,abs(pixel.x-73.+fleck));
	float paint = smoothstep(.17,.38,chip+wear*.52)*smoothstep(.15,.43,stone.r);
	base = mix(base,vec3(.39,.207,.039),yellow*paint*smoothstep(.011,.047,art.r-art.b));
	base = mix(base,vec3(.102,.25,.36),blue*paint*smoothstep(.016,.09,art.b-art.r));
	// Pressed anti-slip ribs stop short of the panel fasteners.
	vec2 ribs = abs(mod(local+vec2(.036),vec2(.072))-.036);
	float ridge = abs(ribs.x+ribs.y-.025);
	float tread = (1.-smoothstep(.001,.0026+aa,ridge))*(1.-smoothstep(.004,.012,aa))
			*smoothstep(.041,.062,dist)*face;
	base *= 1.+.29*tread;
	base *= 1.+.64*edge+face*(.28*lip-.66*recess+.69*cap);
	ALBEDO = base;
	ROUGHNESS = clamp(.58+stone.g*.16-.17*scuff.a+.18*edge,.32,.82);
	METALLIC = .13+.17*face;
	NORMAL = studio_bump(VERTEX,NORMAL,edge+face*(.21*lip-.36*recess+.32*cap)+.18*fleck+.33*tread,.002);
}
