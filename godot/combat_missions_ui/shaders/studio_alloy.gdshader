shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
#include "res://shaders/studio_bump.gdshaderinc"
uniform vec4 paint : source_color;
uniform sampler2D surface_data : filter_linear_mipmap_anisotropic, repeat_enable;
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
	METALLIC = .67+.22*detail.a;
	ROUGHNESS = detail.g;
	SPECULAR = .46;
	NORMAL = studio_bump(VERTEX,NORMAL,detail.b,.00057);
}
