shader_type spatial;
render_mode specular_disabled;
#include "res://shaders/scalp.gdshaderinc"
uniform vec4 eyes;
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
    if(hood){
        float shade=neck_weight(neck_coord);
        NORMAL=normalize(mix(NORMAL,neck_normal,shade));
        vec3 tone=neck_tone(neck_coord,OUTPUT_IS_SRGB);
        ALBEDO=mix(ALBEDO,tone*.75,shade);
        EMISSION=mix(EMISSION,tone*.23,shade);
    }
    ROUGHNESS=.89;
}
