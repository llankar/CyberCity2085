shader_type spatial;
render_mode specular_disabled;
varying vec3 shape;
void vertex(){
    vec3 n=normalize((VERTEX-vec3(0.,1.54,.055))*vec3(1.34,1.,1.));
    shape=normalize(MODELVIEW_NORMAL_MATRIX*n);
}
void fragment() {
    vec3 dye=COLOR.rgb;
    if(OUTPUT_IS_SRGB) dye=mix(dye*12.92,1.055*pow(max(dye,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),dye));
    NORMAL=normalize(mix(NORMAL,shape,.42));
    ALBEDO=dye*.79;
    EMISSION=dye*.18;
    ROUGHNESS=.72;
}
void light(){
    float ndl=dot(NORMAL,LIGHT);
    float diffuse=clamp(ndl*.63+.37,0.,1.);
    DIFFUSE_LIGHT += ALBEDO*LIGHT_COLOR*ATTENUATION*diffuse/PI;
    float glint=pow(max(0.,dot(NORMAL,normalize(VIEW+LIGHT))),10.);
    SPECULAR_LIGHT += .011*LIGHT_COLOR*ATTENUATION*glint;
}