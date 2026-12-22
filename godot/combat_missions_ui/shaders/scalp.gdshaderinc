uniform bool cropped_fade=false;
uniform bool split_scar=false;
uniform bool iris_stripes=false;
uniform bool amber_marks=false;
uniform bool cheek_slash=false;
uniform bool angular_temple=false;
uniform bool samurai24=false;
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
    if(split_scar && p.x>54. && z>69.) {
        float t=clamp((-y-8.)/110.,0.,1.);
        float main_cut=abs(p.x-78.-8.*smoothstep(0.,.37,t)-7.*t);
        float spur=abs(p.x-94.-.58*(y+51.));
        float nick=abs(p.x-104.-.13*(y+73.));
        float mark=(1.-smoothstep(.7,2.1,main_cut))*smoothstep(.0,.13,min(t,1.-t));
        mark=max(mark,(1.-smoothstep(1.1,2.8,spur))*(1.-smoothstep(9.,16.,abs(y+36.))));
        mark=max(mark,(1.-smoothstep(1.,2.4,nick))*(1.-smoothstep(7.,13.,abs(y+71.))));
        vec3 pigment=vec3(.23,.092,.057);
        if(!OUTPUT_IS_SRGB) pigment=pow(pigment,vec3(2.2));
        skin=mix(skin,pigment,.92*mark);
    }
    if(iris_stripes && z>105.) {
        float ring=length(vec2(abs(p.x-3.)-63.,y+10.));
        skin*=mix(vec3(1.),vec3(.58,1.04,.74),1.-smoothstep(8.,13.,ring));
    }
    if(iris_stripes && abs(p.x)>68. && z>-28.) {
        float t=clamp((abs(p.x)-81.+(136.-z)*.62)/169.,0.,1.);
        float d=abs(y+70.-t*26.+6.*smoothstep(.72,.93,t));
        float mask=smoothstep(.0,.032,t)*(1.-smoothstep(.975,1.,t));
        vec3 ink=mix(vec3(.045,.054,.038),vec3(.43,.76,.062),1.-smoothstep(3.2,4.6,d));
        if(!OUTPUT_IS_SRGB) ink=pow(ink,vec3(2.2));
        skin=mix(skin,ink,.91*mask*(1.-smoothstep(7.,8.5,d)));
    }
    if(amber_marks && z>76.) {
        float t=clamp((y+54.)/39.,0.,1.);
        float d=abs(p.x)-mix(80.,107.,t);
        float mask=1.-smoothstep(1.2,2.4,abs(d));
        vec3 pigment=mix(vec3(.12,.052,.044),vec3(.99,.65,.23),step(.51,t));
        if(!OUTPUT_IS_SRGB) pigment=pow(pigment,vec3(2.2));
        skin=mix(skin,pigment,mask*smoothstep(0.,.07,min(t,1.-t)));
    }
    if(cheek_slash) {
        alpha*=mix(.48+.19*grain,1.,smoothstep(41.,138.,y));
        alpha*=1.-smoothstep(92.,120.,z)*(1.-smoothstep(130.,161.,y));
    }
    if(cheek_slash && p.x>55. && z>68.) {
        float t=clamp((y+47.)/51.,0.,1.);
        float d=abs(p.x-mix(93.,123.,t));
        float w=4.1*sqrt(t*(1.-t));
        vec3 pigment=vec3(.69,.045,.061);
        if(!OUTPUT_IS_SRGB) pigment=pow(pigment,vec3(2.2));
        skin=mix(skin,pigment,(1.-smoothstep(w,w+.86,d))*smoothstep(0.,.04,min(t,1.-t)));
    }
    if(angular_temple) {
        float step_edge=60.+.26*(y-62.)-39.*smoothstep(75.,80.,y)
                         +26.*smoothstep(112.,116.,y)+62.*smoothstep(125.,155.,y);
        float side=(1.-smoothstep(step_edge-2.,step_edge+2.,z))*
                   smoothstep(mix(-64.,29.,smoothstep(-128.,-20.,z)),62.,y);
        float line=140.+.39*abs(p.x)+21.*smoothstep(70.,121.,abs(p.x));
        float top=smoothstep(line-14.,line+5.,y+grain*6.);
        alpha=max(side*(.22+.35*grain),top*.96);
        float beard_edge=-151.+.0042*p.x*p.x;
        float beard=(1.-smoothstep(beard_edge-26.,beard_edge+8.,y))*
                    smoothstep(53.,110.,z+abs(p.x)*.82);
        skin*=1.-beard*(.17+.21*grain);
        // Trace the two red inlays in rest space so they follow the cheek.
        if(p.x>25. && y<15. && y>-59.) {
            float chevron=abs(z-(39.-1.14*abs(y+14.)));
            float keyline=abs(z-(106.-.19*y-6.*smoothstep(-26.,-19.,y)));
            float stroke=max((1.-smoothstep(1.,3.,chevron))*(1.-smoothstep(10.,14.,abs(y+14.))),
                             (1.-smoothstep(.7,2.4,keyline))*(1.-smoothstep(15.,25.,abs(y+30.))));
            vec3 wine=vec3(.55,.029,.061);
            if(!OUTPUT_IS_SRGB) wine=pow(wine,vec3(2.2));
            skin=mix(skin,wine,stroke*.91);
        }
        dye=vec3(.074,.115,.121);
        if(!OUTPUT_IS_SRGB) dye=pow(dye,vec3(2.2));
    }
    if(samurai24) {
        // A soft stubble bed under the individual whiskers, not across the lips.
        float edge=-128.+.0065*p.x*p.x;
        float beard=(1.-smoothstep(edge-17.,edge+23.,y))*smoothstep(-176.,-145.,y);
        beard*=smoothstep(74.,101.,z+.69*abs(p.x))*smoothstep(3.,39.,z);
        float chin=1.-smoothstep(16.,62.,abs(p.x));
        skin*=mix(vec3(1.),vec3(.49,.47,.46),beard*(.35+.38*chin+.34*grain));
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
