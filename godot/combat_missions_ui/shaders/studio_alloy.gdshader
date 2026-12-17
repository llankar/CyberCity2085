shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
#include "res://shaders/studio_bump.gdshaderinc"
uniform vec4 paint : source_color;
uniform sampler2D surface_data : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float metallic = .67;
uniform float roughness = .38;
uniform bool satin;
uniform bool machined;
uniform bool enamel;
uniform bool mantle;
uniform bool guard;
uniform float relief = .00057;
varying vec3 local;
varying vec3 weights;
varying vec2 grain_direction;
void vertex() {
	local = VERTEX * 4.5;
	if (machined) {
		local += COLOR.b*vec3(3.7,5.3,1.9);
		// Different rolling directions on separately cut panels.
		float angle = COLOR.b*6.283185;
		grain_direction = vec2(cos(angle),sin(angle));
	}
	weights = pow(abs(NORMAL), vec3(5.0));
#ifdef TACTICAL
	if (dot(CUSTOM1.xyz,CUSTOM1.xyz) > .5) {
		local = CUSTOM0.xyz * 4.5 + COLOR.b*vec3(3.7,5.3,1.9);
		weights = pow(abs(CUSTOM1.xyz), vec3(5.0));
	}
#endif
}
void fragment() {
#ifdef TACTICAL
	ALPHA = 1.0;
#endif
	vec3 w = weights / max(dot(weights,vec3(1.)),.001);
	vec4 detail = texture(surface_data,local.yz)*w.x + texture(surface_data,local.xz)*w.y
	            + texture(surface_data,local.xy)*w.z;
	ALBEDO = mix(paint.rgb*(.29+1.21*detail.r),vec3(.44,.41,.49),detail.a*.73);
	METALLIC = mix(metallic,.89,detail.a);
	ROUGHNESS = clamp(roughness + detail.g - .38,.14,.95);
	if (machined) {
		// Red stores local visibility, green distinguishes actual bevel
		// faces. Keep the paint intact inside recesses.
		float contact = clamp(COLOR.r,.2,1.);
		float edge = COLOR.g*smoothstep(.55,.93,contact);
		mat2 grain = mat2(grain_direction,vec2(-grain_direction.y,grain_direction.x));
		vec3 coord = local*2.35;
		vec4 scuff = texture(surface_data,grain*coord.yz)*w.x
			+ texture(surface_data,grain*coord.xz)*w.y
			+ texture(surface_data,grain*coord.xy)*w.z;
		float rub = edge*smoothstep(.38,.64,scuff.r+.3*detail.a);
		float pit = smoothstep(.18,.62,scuff.a+.46*detail.a);
		float chip = clamp(detail.a*(.37+.52*edge)+.73*rub+.49*pit*contact,0.,1.);
		float grit = (1.-smoothstep(.42,.93,contact))*smoothstep(.32,.55,scuff.r);
		vec3 coat = paint.rgb*(.32+.71*detail.r+.38*scuff.r);
		coat = mix(coat,vec3(.039,.021,.015),.58*grit);
		ALBEDO = mix(coat,vec3(.36,.33,.41),chip)*contact;
		AO = contact;
		METALLIC = mix(metallic,.9,chip);
		ROUGHNESS = clamp(ROUGHNESS+.21*(1.-contact)+.19*grit-.13*rub+.13*pit,.17,.94);
		detail.b = .6*detail.b+.4*scuff.b-.14*pit;
		if (guard) {
			// The raised shoulder crosses the key light. Keep fine scratches
			// visible while spreading the highlight across the brushed finish.
			float nick = smoothstep(.16,.42,detail.a+.54*scuff.a+.22*rub);
			ALBEDO = mix(ALBEDO,vec3(.039,.025,.031),nick*.84);
			ROUGHNESS = sqrt(.15+.85*ROUGHNESS*ROUGHNESS);
			detail.b -= .23*nick;
		}
		if (mantle) {
			// Broad chips reveal ochre at their lips and oxidised steel below.
			float abrasion = detail.a+.29*scuff.a+.16*rub+.23*(detail.b-.5);
			float lip = smoothstep(.06,.14,abrasion);
			float exposed = smoothstep(.24,.51,abrasion);
			vec3 substrate = mix(vec3(.56,.215,.024),vec3(.029,.016,.018),exposed);
			ALBEDO = mix(coat*1.16,substrate,lip)*contact;
			METALLIC = mix(metallic,.32+.43*exposed,lip);
			ROUGHNESS = clamp(ROUGHNESS+.27*lip-.1*edge,.21,.9);
			detail.b -= .24*lip+.26*exposed;
		}
		if (enamel) {
			// Worn ochre exposes dark primer first, then polished steel
			// on the outer corners. Both layers follow the moving plate.
			float wear = scuff.a+.67*detail.a+.27*edge+.23*(detail.b-.5);
			float primer = smoothstep(.085,.29,wear);
			float steel = smoothstep(.27,.53,wear);
			vec3 chipped = mix(vec3(.073,.038,.034),vec3(.37,.33,.31),steel);
			ALBEDO = mix(coat,chipped,primer)*contact;
			METALLIC = mix(metallic,.88,steel);
			ROUGHNESS = clamp(ROUGHNESS+.19*primer-.34*steel,.24,.89);
			detail.b -= .33*primer;
		}
	}
	if (satin) {
		// Broaden the specular lobe on broad panels under the map sun.
		ROUGHNESS = sqrt(.41 + .59*ROUGHNESS*ROUGHNESS);
	}
	SPECULAR = .46;
	NORMAL = studio_bump(VERTEX,NORMAL,detail.b,relief);
}
