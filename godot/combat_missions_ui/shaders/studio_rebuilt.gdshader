shader_type spatial;
render_mode specular_disabled;
uniform vec3 iris_tint = vec3(1.);
#include "res://shaders/scalp.gdshaderinc"
uniform vec4 eyes;
uniform bool relaxed = false;
uniform bool hood;
uniform bool crop;
uniform bool exposed_ears;
uniform float fade;
uniform bool plaited;
uniform vec3 hair : source_color;
uniform float lid_closure = 0.0;
uniform float opening = 0.0;
#include "res://shaders/neck.gdshaderinc"

void vertex(){neck_coord=VERTEX; neck_normal=MODELVIEW_NORMAL_MATRIX*neck_axis(VERTEX);}
void fragment(){
    vec3 skin = COLOR.rgb;
    if(OUTPUT_IS_SRGB) skin=mix(skin*12.92,1.055*pow(max(skin,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),skin));
    vec2 delta = (UV*512. - eyes.xy)/eyes.zw;
    delta.x = abs(delta.x)-1.;
    float eye = (1.-smoothstep(.45,1.,length(delta*vec2(2.1,1.))))*(1.-lid_closure);
    // Front UVs overlap the occiput. Use the scan depth to isolate the eyes.
    float z=256.-UV2.y*512.;
    eye*=smoothstep(55.,90.,z);
    if(crop){
        float y=UV2.x*512.-256.;
        vec3 p=vec3(UV.x*512.-eyes.x,y,z);
        skin=mix(short_hair(skin,p,hair,fade,plaited),skin,exposed_ears?(plaited?braid_ear_window(p):ear_window(p)):0.);
    }
    ALBEDO=skin*.81;
    EMISSION=skin*(.32+.46*eye);
    if(relaxed){
        // Diffuse fill under the brow. The corneal glint follows the lid.
        vec2 iris=delta*eyes.zw;
        iris.x*=sign(UV.x*512.-eyes.x);
        float ring=smoothstep(3.,5.,length(iris))*(1.-smoothstep(9.,12.,length(iris)));
        ring*=1.-smoothstep(5.,9.,abs(iris.y));
        skin*=mix(vec3(1.),iris_tint,.74*ring*eye*smoothstep(55.,90.,z));
        float glint=(1.-smoothstep(.6,2.4,length(iris+vec2(4.,3.))))*eye;
        vec2 lower=(iris-vec2(0.,18.))/vec2(29.,13.);
        ALBEDO=skin*.72;
        EMISSION=skin*(vec3(.60,.55,.53)+.36*eye)+vec3(.68,.76,.8)*glint;
        EMISSION+=vec3(.08,.06,.05)*exp(-dot(lower,lower))*smoothstep(55.,90.,z);
    }
    if(hood){
        float shade=neck_weight(neck_coord);
        NORMAL=normalize(mix(NORMAL,neck_normal,shade));
        vec3 tone=neck_tone(neck_coord,OUTPUT_IS_SRGB);
        ALBEDO=mix(ALBEDO,tone*.75,shade);
        EMISSION=mix(EMISSION,tone*.23,shade);
    }
    ROUGHNESS=.89;
}
