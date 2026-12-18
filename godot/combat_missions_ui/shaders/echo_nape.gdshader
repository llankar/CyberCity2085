shader_type spatial;
render_mode specular_disabled;
#include "res://shaders/neck.gdshaderinc"
void vertex(){neck_coord=VERTEX; neck_normal=MODELVIEW_NORMAL_MATRIX*neck_axis(VERTEX);}
void fragment(){
    vec3 base=neck_tone(neck_coord,OUTPUT_IS_SRGB);
    ALBEDO=base*.75;
    EMISSION=base*.23;
    NORMAL=normalize(neck_normal);
    ROUGHNESS=.92;
}