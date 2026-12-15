shader_type spatial;
render_mode unshaded, cull_disabled;
uniform vec4 tint : source_color = vec4(1.0);
float glow(vec2 p, float r) {
	float d = length(p)/r;
	return 0.62*(1.0-smoothstep(0.42,1.4,d)) + 0.38*exp(-d*d*.16);
}
void fragment(){
	vec2 p = (UV-0.5)*vec2(2.6,1.7);
	vec3 violet = vec3(.32,.095,.35);
	vec3 ice = vec3(.06,.48,.62);
	vec3 pink = vec3(.99,.16,.44);
	vec3 col = vec3(.043,.027,.088);
	col += violet * glow(p-vec2(-.21,-.05),.39)*.58;
	col += ice * glow(p-vec2(-.34,.16),.15)*.64;
	col += violet * glow(p-vec2(.55,-.03),.2)*.75;
	float beam = abs(p.y+.52*p.x-.21);
	col += .47*ice * exp(-beam*beam*620.0)*smoothstep(.15,.55,p.x);
	for(int i=0;i<4;i++){
		float u = float(i);
		col += pink * glow(p-vec2(-.42+.063*u,-.095+.007*u),.022)*.61;
		col += ice * glow(p-vec2(.32+.045*u,.02-.024*u),.017)*.68;
	}
	col += pink * glow(p-vec2(.45,.095),.041);
	// Defocused window uprights and distant signs against the haze.
	float pane = abs(fract((p.x+.12*p.y)*4.5)-.5);
	col += vec3(.024,.043,.09)*(1.0-smoothstep(.15,.43,pane));
	col += ice*.26*glow(p-vec2(-.61,.12),.085);
	col += pink*.24*glow(p-vec2(.62,-.08),.074);
	col += violet*.44*glow(p-vec2(.27,-.32),.14);
	col *= 1.0-.57*smoothstep(.22,.71,length(p));
	ALBEDO = mix(col, col.gbr * tint.rgb + col.r * tint.rgb, 1.0-min(tint.r,tint.b));
}
