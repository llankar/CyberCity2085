shader_type spatial;
uniform bool iris;
uniform bool pupil;
void fragment() {
	vec3 n = normalize(NORMAL);
	float shading = 1.0 - 0.63 * smoothstep(-0.2,0.28,n.y);
	vec3 color = vec3(0.46,0.35,0.29) * shading;
	if (iris) {
		float radial = length(n.xy);
		float fibers = sin(atan(n.y,n.x)*37.0) * 0.014;
		color = mix(vec3(0.24,0.31,0.32)+fibers,vec3(0.048,0.03,0.02),smoothstep(0.20,0.53,radial)) * shading;
	}
	if (pupil) { color = vec3(0.027,0.013,0.01); }
	ALBEDO = color * 0.65;
	float catchlight = 1.0-smoothstep(0.012,0.063,length(n.xy-vec2(-0.105,0.091)));
	EMISSION = color * 0.38 + vec3(0.69,0.80,0.90)*catchlight;
	ROUGHNESS = 0.26;
	SPECULAR = 0.09;
}
