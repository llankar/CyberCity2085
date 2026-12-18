// Both pieces use imported metres in the same rig space, independent of UV layout.
uniform bool high_nape=false;
uniform bool taper_jaw=false;
uniform vec3 neck_rgb=vec3(.54,.38,.31);
varying vec3 neck_coord;
varying vec3 neck_normal;
vec3 neck_axis(vec3 p) {
    return normalize(vec3(p.x,-.012,p.z-.035));
}
float neck_weight(vec3 p){
    // Leave the chin, mandibular angle and hair intact.
    if(high_nape){
        float line=1.453-.031*smoothstep(.024,.121,p.z);
        if(taper_jaw) line-=.003+.009*smoothstep(.04,.10,p.z);
        return (1.-smoothstep(line,line+.029,p.y))*(1.-smoothstep(.090,.127,p.z));
    }
    if(taper_jaw){
        // Keep the side of the jaw textured down to the underside. Blend
        // earlier at the back where the neck joins the base of the skull.
        float line=1.443-.029*smoothstep(-.018,.101,p.z);
        return (1.-smoothstep(line,line+.030,p.y))*(1.-smoothstep(.096,.140,p.z));
    }
    float limit=1.428+.014*(1.-smoothstep(-.012,.045,p.z));
    return (1.-smoothstep(limit,limit+.027,p.y))*(1.-smoothstep(.082,.116,p.z));
}
vec3 neck_tone(vec3 p,bool srgb){
    float h=p.y;
    float x=abs(p.x);
    float shadow=mix(1.,.80,smoothstep(1.37,1.42,h));
    float tendons=smoothstep(.010,.026,x-.38*(h-1.36))*(1.-smoothstep(.030,.043,x));
    float grain=fract(sin(dot(floor(p*2200.),vec3(12.9898,78.233,42.1)))*43758.5453);
    vec3 base=neck_rgb*shadow*(.97+.045*grain+.08*tendons-.09*smoothstep(.032,.056,x));
    base=mix(vec3(.051,.077,.102),base,smoothstep(1.351,1.359,h));
    return srgb?base:pow(base,vec3(2.2));
}