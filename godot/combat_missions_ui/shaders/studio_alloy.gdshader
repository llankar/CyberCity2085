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
uniform float relief = .00057;
varying vec3 local;
varying vec3 weights;
void vertex() {
	local = VERTEX * 4.5;
	weights = pow(abs(NORMAL), vec3(5.0));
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
	if (satin) {
		// Broaden the specular lobe on broad panels under the map sun.
		ROUGHNESS = sqrt(.41 + .59*ROUGHNESS*ROUGHNESS);
	}
	SPECULAR = .46;
	NORMAL = studio_bump(VERTEX,NORMAL,detail.b,relief);
}
