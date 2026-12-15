shader_type spatial;
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D costume : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

uniform mat4 reference_view;
varying vec3 reference;
void vertex() {
	reference = (reference_view * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	if (COLOR.r > 0.5) { discard; }
	vec3 base = texture(atlas, UV).rgb;
	vec2 uv = vec2(0.5) + reference.xy * vec2(0.5625, -1.0) / (-reference.z * 0.498656);
	vec3 cloth = texture(costume, uv).rgb;
	float neck = length((uv - vec2(0.474, 0.236)) / vec2(0.061, 0.146));
	cloth = mix(vec3(0.021, 0.024, 0.032), cloth, smoothstep(1.0, 1.11, neck));
	float blend = 1.0 - smoothstep(1.0, 1.02, uv.y);
	ALBEDO = mix(base, cloth * 0.21, blend);
	EMISSION = cloth * 0.80 * blend;
	ROUGHNESS = 0.76;
	SPECULAR = 0.025;
}
