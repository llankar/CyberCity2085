shader_type spatial;
// Optical coordinates on each convex shield, in the rest space of the head.
varying vec2 optic;
void vertex() {
    float h=(VERTEX.y-1.514)/.017;
    optic=vec2((abs(VERTEX.x)-.039-.005*h)/.026*sign(VERTEX.x),h);
}
void fragment() {
    vec3 r=reflect(-VIEW,normalize(NORMAL));
    float edge=smoothstep(.53,1.08,length(optic));
    float x=optic.x-.41*optic.y+.23*r.x;
    float strip=exp(-pow(abs(x+.39)*6.,2.))+.57*exp(-pow(abs(x-.09)*12.,2.));
    float glow=.58+.24*optic.y+.18*r.y;
    ALBEDO=vec3(.003,.084,.013)*glow;
    METALLIC=.3;
    ROUGHNESS=.29;
    EMISSION=(vec3(.004,.76,.042)+vec3(.115,1.15,.22)*strip)*glow*(1.-.84*edge);
}