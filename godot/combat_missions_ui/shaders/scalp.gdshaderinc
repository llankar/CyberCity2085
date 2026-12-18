uniform bool cropped_fade=false;
uniform bool swept_fade=false;
// Rest coordinates in FacialLab units. Taper around the ears before shading the temples.
vec3 short_hair(vec3 skin,vec3 p,vec3 dye,float fade,bool plaited) {
    float z=p.z;
    float y=p.y;
    float border=mix(-88.,75.,smoothstep(-109.,-8.,z))+max(z-20.,0.)*.59;
    border+=fade-14.*smoothstep(68.,108.,z);
    if(plaited) border-=12.;
    float grain=fract(sin(dot(floor(p*1.9),vec3(3.12,78.233,41.08)))*4375.5453);
    float density=smoothstep(border-29.,border+8.,y+grain*6.);
    float temple=(1.-smoothstep(79.,118.,z))*smoothstep(-128.,-12.,z);
    float stubble=mix(.63,.91,grain);
    float ear=smoothstep(100.,120.,abs(p.x))*(1.-smoothstep(.72,1.2,length(vec2((y-1.)/61.,(z+2.)/41.))));
    float alpha=max(density*mix(1.,stubble,temple),smoothstep(126.,150.,y))*(1.-ear);
    // Cropped roots show through to skin, particularly below the occipital ridge.
    // Keep the full copper/blue tint on the longer fibres above the fade.
    if (fade > 0.) {
        float rise=smoothstep(-88.,35.,z);
        float cut=mix(-66.,25.,rise);
        float length_factor=smoothstep(cut-16.,cut+64.,y+grain*9.);
        float shade=dot(dye,vec3(.30,.58,.12));
        dye=mix(vec3(shade)*.74,dye,length_factor);
        alpha*=mix(.22+.24*grain,1.,length_factor);
    }
    if(swept_fade) {
        float fringe=129.+.19*abs(p.x-24.)-6.*exp(-pow(abs(p.x-24.)/24.,2.));
        float front=smoothstep(69.,115.,z);
        float start=mix(-74.,60.,smoothstep(-143.,41.,z));
        float cut=mix(start,fringe,front);
        float ramp=mix(73.,19.,front);
        float density43=smoothstep(cut-8.,cut+ramp,y+grain*9.);
        float dark=smoothstep(50.,110.,y);
        dye=mix(vec3(.178,.152,.162),vec3(.143,.121,.149),dark);
        if(cropped_fade) {
            dye=vec3(.074,.103,.119);
            density43*=mix(.42+.19*grain,1.,smoothstep(68.,141.,y));
        }
        if(!OUTPUT_IS_SRGB) dye=pow(dye,vec3(2.2));
        alpha=density43*mix(.45+.42*grain,.97,dark);
    }
    return mix(skin,dye*(.82+.24*grain),alpha);
}
// Ear centres measured in the calibrated side views of the braid and bob.
float ear_window(vec3 p) {
    vec2 d=vec2((p.y-7.)/59.,(p.z+62.-.33*p.y)/44.);
    return smoothstep(77.,101.,abs(p.x))*(1.-smoothstep(.85,1.14,length(d)));
}
float braid_ear_window(vec3 p) {
    vec2 d=vec2((p.y+5.)/65.,(p.z+49.-.23*p.y)/43.);
    return smoothstep(85.,108.,abs(p.x))*(1.-smoothstep(.88,1.22,length(d)));
}