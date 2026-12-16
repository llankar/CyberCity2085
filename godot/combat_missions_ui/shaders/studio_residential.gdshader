shader_type spatial;
render_mode cull_disabled;

uniform sampler2D concrete : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D finish : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D aggregate : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool market_seat;
uniform bool civic;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
	// The source walls stop at zero, 25 to 30 mm above the street.
	if (abs(world.y)<.001) {
		float skirt = market_seat ? .033 : .028;
		VERTEX.y -= skirt;
		world.y -= skirt;
	}
}

void fragment() {
	// Continue the precast bays around corners and across batched geometry.
	vec2 wall = vec2(world.x + world.z,world.y);
	vec2 pitch = market_seat ? vec2(1.,.7) : vec2(1.42,.84);
	vec2 panel = (wall-(market_seat ? vec2(0.) : vec2(.24,.38)))/pitch;
	vec2 edge = abs(fract(panel+.5)-.5)*pitch;
	float gap = min(edge.x,edge.y);
	float aa = max(fwidth(gap),.001);
	float joint = 1.-smoothstep(.006-aa,.008+aa,gap);
	float bevel = 1.-smoothstep(.005,.021+aa,gap);
	float socket = length(edge-vec2(.087,.071));
	float recess = 1.-smoothstep(.013,.019+aa,socket);
	float plug = 1.-smoothstep(.007,.011+aa,socket);
	vec3 stone = texture(concrete,UV).rgb;
	vec3 sand = texture(concrete,wall*.68).rgb;
	float stain = texture(concrete,wall*vec2(.87,.098)).r;
	float age = fract(sin(dot(floor(panel),vec2(4.5,73.2)))*975.17);
	vec3 base = mix(stone,sand,.36)*vec3(1.32,1.44,1.57);
	float grit = texture(aggregate,wall*1.6).b-.5;
	float drip = texture(aggregate,wall*vec2(.58,.064)).r;
	float damp = smoothstep(.47,.67,drip)*(1.-smoothstep(.0,.52,fract(panel.y)));
	base *= (1.+.49*grit)*(1.-.23*damp);
	base *= (.83+.33*age)*(.84+1.35*stain);
	base *= 1.+.45*bevel-.97*joint-.76*recess+.46*plug;
	base *= .37+.63*smoothstep(-.025,.24,world.y);
	// Recessed amber wayfinding light above the ceramic plinth.
	float rail = abs(world.y-.84);
	float band = 1.-smoothstep(.041,.046,rail);
	float line = (1.-smoothstep(.009,.015,rail))*smoothstep(.058,.072,edge.x);
	vec3 trim = vec3(.19,.21,.23)*(.73+.55*age+.71*grit);
	ALBEDO = mix(base,trim,band);
	EMISSION = vec3(1.,.51,.19)*(.87*line+.28*exp(-rail*26.));
	NORMAL_MAP = texture(relief,UV).rgb;
	NORMAL_MAP_DEPTH = .57*(1.-band);
	ROUGHNESS = mix(texture(finish,UV).g,.39,band);
	METALLIC = mix(.15,.64,band);
	if (civic) {
		// Darken the reveal underneath the two projecting west sills.
		float bay = abs(abs(world.z+11.174)-1.526);
		float shadow = (1.-smoothstep(.76,.97,bay))*exp(-abs(world.y-.71)*14.);
		ALBEDO = base*vec3(.39,.47,.51)*(1.-.78*shadow);
		EMISSION = vec3(0.);
		ROUGHNESS = .78;
		METALLIC = .05;
		NORMAL_MAP_DEPTH = .46;
	}
	if (market_seat) {
		// Dark vented bays below the original painted market seat.
		vec2 grille = abs(vec2(edge.x-.34,world.y-.31));
		float frame = 1.-smoothstep(.0,.009,max(grille.x-.112,grille.y-.096));
		float slots = frame*smoothstep(-.44,.24,cos(world.y*224.));
		float coping = smoothstep(.592,.601,world.y);
		float stripe = (1.-smoothstep(.007,.012,abs(world.y-.56)))*smoothstep(.05,.074,edge.x);
		float spill = exp(-abs(world.y-.56)*20.);
		ALBEDO = base*vec3(.132,.178,.245)*(1.-.33*frame-.52*slots);
		ALBEDO = mix(ALBEDO,trim*.55, coping);
		METALLIC = .22+.36*frame+.26*coping;
		ROUGHNESS = .64-.26*coping-.13*frame;
		EMISSION = vec3(.87,.094,.36)*(stripe+.16*spill);
	}
}
