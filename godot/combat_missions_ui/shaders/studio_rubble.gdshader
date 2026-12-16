shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D street : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grit : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool flooded;
uniform float water_time;
uniform bool wreck_shadow;
uniform mat4 wreck_frame;
varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX*vec4(VERTEX,1.)).xz;
}

void fragment() {
	// Preserve the painted street under a broken layer of dust and aggregate.
	vec2 p = flooded ? world : UV*vec2(40.,28.);
	vec3 art = texture(street,UV).rgb;
	vec4 dust = texture(grit,p*.38);
	vec4 gravel = texture(grit,p*1.52);
	float grain = texture(grit,p*3.1).b-.5;
	float chip = smoothstep(.49,.74,gravel.b+.34*(dust.r-.5));
	vec3 base = mix(art,vec3(.21,.176,.143),.24*chip);
	ALBEDO = base*(.92+.83*grain+.54*(dust.r-.5)+.46*(gravel.r-.5));
	ROUGHNESS = .69+.26*gravel.g;
	vec3 paving_normal = studio_bump(VERTEX,NORMAL,chip+.26*grain,.002);
	if (wreck_shadow) {
		vec2 car = abs((wreck_frame*vec4(world.x,0.,world.y,1.)).xz);
		vec2 edge = car-vec2(.89,.34);
		float contact = length(max(edge,vec2(0.)));
		float wheel = length((car-vec2(.72,.39))*vec2(.8,1.3));
		ALBEDO *= (1.-.69*exp(-contact*6.))*(1.-.8*exp(-wheel*11.));
	}
	if (flooded) {
		// Blend the two baked repair patches into the surrounding water.
		vec2 car = abs(world-vec2(-14.71,-5.16));
		vec2 bus = abs(world-vec2(-11.69,-1.27));
		float edge = min(max(car.x-.94,car.y-1.42),max(bus.x-1.06,bus.y-2.46));
		float pool = 1.-smoothstep(-.07,.59,edge+.72*(dust.b-.5));
		// Read coverage from the broad colour of the paving. Individual
		// flecks of aggregate must not punch holes through the water.
		vec3 bed = textureLod(street,UV,3.).rgb;
		float wet = max(pool,smoothstep(-.006,.021,bed.b-bed.r));
		vec2 drift = world+.031*vec2(sin(world.y*7.),cos(world.x*4.));
		// Move the crests independently of the stationary shoreline and shadows.
		float swell = sin(dot(drift,vec2(4.,11.))+1.6*sin(world.y*3.)-.86*water_time);
		float wave = sin(dot(drift,vec2(34.,-7.))+swell*2.+dust.b-2.85*water_time);
		float ripple = sin(dot(world,vec2(62.,16.))+1.3*wave+2.*swell-4.1*water_time);
		vec2 current = drift-vec2(.058,-.014)*water_time;
		float crest = textureLod(grit,current*vec2(.71,.13),2.).r;
		float glint = smoothstep(.58,.8,crest+.099*wave+.066*ripple+.055*swell);
		float shade = min(length(car/vec2(.61,1.26)),length(bus/vec2(.8,2.64)));
		vec3 water = vec3(.126,.184,.198)*(.95+.028*wave+.021*ripple+.16*(dust.r-.5));
		water += vec3(.085,.109,.13)*glint;
		ALBEDO = mix(ALBEDO,water,wet)*(.38+.62*smoothstep(.4,1.15,shade));
		ROUGHNESS = mix(ROUGHNESS,.43,wet);
		vec3 waves = studio_bump(VERTEX,NORMAL,.32*wave+.09*ripple,.002);
		NORMAL = normalize(mix(paving_normal,waves,wet));
	} else {
		NORMAL = paving_normal;
	}
}
