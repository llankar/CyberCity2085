shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform vec4 dye : source_color;
uniform bool hair;
uniform bool plate;
uniform sampler2D surface_data : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float density = 4.0;

void fragment() {
#ifdef TACTICAL
	ALPHA = 1.0;
#endif
	float rim = pow(1.0 - abs(dot(VIEW, NORMAL)), 3.0);
	if (hair) {
		float angle = UV.x * 37.699 + sin(UV.y * 17.0);
		float fibers = cos(angle) * (1.0-smoothstep(1.0,3.0,fwidth(angle)));
		ALBEDO = dye.rgb * (.72 + .19*fibers) * (.67+.33*sin(UV.y*3.14159));
		ROUGHNESS = .56;
		SPECULAR = .095;
		EMISSION = dye.rgb*rim*.39;
	} else {
		vec4 detail = texture(surface_data, UV*density);
		float polish = plate ? .55 : .026;
		ALBEDO = mix(dye.rgb*(.39+.48*detail.r),vec3(.39,.38,.42),detail.a*polish*.66);
		ROUGHNESS = .10 + .83*detail.g;
		METALLIC = plate ? .48+.38*detail.a : 0.;
		SPECULAR = plate ? .43 : .26;
		NORMAL = studio_bump(VERTEX,NORMAL,detail.b,plate ? .00029 : .00018);
		EMISSION = dye.rgb*rim*.12;
	}
}
