shader_type sky;

// Long ceiling panels and a warm strip opposite the violet city signs.
// Use only for reflections. The camera keeps the city backdrop.
float panel(vec3 ray, vec3 axis, vec2 size) {
	vec3 n = normalize(axis);
	vec3 u = normalize(cross(vec3(0.,1.,0.), n));
	vec3 v = cross(n,u);
	vec2 edge = abs(vec2(dot(ray,u),dot(ray,v))) - size*dot(ray,n);
	return 1.-smoothstep(-.018,.018,max(edge.x,edge.y));
}

void sky() {
	vec3 d = EYEDIR;
	vec3 key = vec3(.82,.92,1.)*panel(d,vec3(.7,.82,.62),vec2(.51,.21));
	vec3 amber = vec3(1.,.43,.09)*panel(d,vec3(-.84,-.09,.61),vec2(.103,.57));
	vec3 rim = vec3(.52,.38,1.)*panel(d,vec3(-.36,.62,-.52),vec2(.44,.16));
	vec3 strip = vec3(.82,.92,1.)*panel(d,vec3(.16,.33,1.),vec2(.12,.52));
	vec3 gold = vec3(1.,.51,.12)*panel(d,vec3(-.73,.23,.95),vec2(.12,.34));
	COLOR = 1.55*key+2.35*amber+2.1*rim+2.95*strip+1.65*gold;
}
