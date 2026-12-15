shader_type spatial;
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D costume : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

#include "res://shaders/longshot_knit.gdshaderinc"

void vertex() {
	chest_position = (torso_inverse * MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

uniform bool clay = false;
void fragment() {
	if (COLOR.r > 0.5) { discard; }
	vec3 base = texture(atlas, UV).rgb;
	vec2 uv = UV2;
	vec3 cloth = texture(costume, uv).rgb;
	float neck = length((uv - vec2(0.474, 0.236)) / vec2(0.061, 0.146));
	// The portrait hides the lining in the opening pose. Reuse the visible
	// inner lapel as the head lifts, with a soft transition to the knit.
	vec2 lining_uv = vec2(0.551 + (uv.x - 0.474) * 0.12, 0.217 + (uv.y - 0.25) * 0.22);
	vec3 lining = texture(costume, lining_uv).rgb * 0.6 + vec3(0.075, 0.106, 0.135);
	float rib = 0.82 + 0.18 * cos(uv.x * 1260.0 + uv.y * 105.0);
	vec3 knit = vec3(0.105, 0.130, 0.157) * rib;
	vec3 interior = mix(lining, knit, smoothstep(0.323, 0.389, uv.y));
	cloth = mix(interior, cloth, smoothstep(1.0, 1.16, neck));
	float collar = 1.0 - smoothstep(1.24, 1.72, neck);
	cloth += vec3(0.025, 0.032, 0.040) * collar;
	// Continue the knit across the overlap with the animated neckline.
	float bib = 1.0 - smoothstep(0.032, 0.056, abs(uv.x - 0.478));
	bib *= smoothstep(0.35, 0.39, uv.y) * (1.0 - smoothstep(0.413, 0.454, uv.y));
	cloth = mix(cloth, knit, bib);
	cloth = max(cloth, knit * 0.65 * collar);
	float blend = 1.0 - smoothstep(1.0, 1.02, uv.y);
	ALBEDO = mix(base, cloth * 0.58, blend);
	EMISSION = cloth * 0.45 * blend;
	ROUGHNESS = 0.76;
	float join = smoothstep(0.28, 0.36, uv.y) * (1.0 - smoothstep(0.41, 0.44, uv.y));
	join *= 1.0 - smoothstep(0.037, 0.052, abs(uv.x - 0.478));
	vec3 shared_knit = neck_knit(chest_position);
	ALBEDO = mix(ALBEDO, shared_knit * 0.26, join);
	EMISSION = mix(EMISSION, shared_knit * 0.74, join);
	SPECULAR = 0.025;
	if (clay) {
		ALBEDO = vec3(0.42);
		EMISSION = vec3(0.0);
	}
}
