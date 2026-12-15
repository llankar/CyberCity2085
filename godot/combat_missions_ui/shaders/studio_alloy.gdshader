shader_type spatial;
uniform vec4 paint : source_color;
varying vec3 local;
void vertex() {local = VERTEX;}
float hash(vec3 p){
	p = fract(p*.1031);
	p += dot(p,p.yzx+33.33);
	return fract((p.x+p.y)*p.z);
}
float noise3(vec3 p){
	vec3 i = floor(p);
	vec3 u = smoothstep(vec3(0.),vec3(1.),fract(p));
	vec3 a = vec3(1.,0.,0.);
	return mix(mix(mix(hash(i),hash(i+a),u.x),mix(hash(i+a.yxz),hash(i+a+a.yxz),u.x),u.y),
		mix(mix(hash(i+a.zyx),hash(i+a+a.zyx),u.x),mix(hash(i+a.yxz+a.zyx),hash(i+1.),u.x),u.y),u.z);
}
void fragment(){
	float patina = noise3(local*250.)*.65 + noise3(local*660.)*.35;
	float wear = smoothstep(.68,.86,patina);
	float scratches = smoothstep(.77,.94,noise3(local*vec3(133.,1500.,380.)));
	vec3 metal = mix(paint.rgb*(.54+.57*patina),vec3(.31,.28,.35),wear*.33+scratches*.18);
	ALBEDO = metal;
	METALLIC = .64;
	ROUGHNESS = .25+.25*patina;
	SPECULAR = .46;
}
