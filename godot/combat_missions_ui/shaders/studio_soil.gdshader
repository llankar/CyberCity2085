shader_type spatial;
uniform sampler2D grain_map : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec2 bed;
void vertex() {
	bed = VERTEX.xz;
}
void fragment() {
	float fleck = texture(grain_map,bed*.94).b;
	ALBEDO = mix(vec3(.016,.012,.009),vec3(.23,.18,.12),fleck*fleck);
	ROUGHNESS = .92;
}
