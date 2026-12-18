shader_type spatial;
render_mode specular_disabled;
uniform sampler2D yarn : filter_linear_mipmap,repeat_enable;
varying vec3 p;
void vertex(){p=VERTEX;}
void fragment(){
    vec2 uv=vec2(atan(p.x,p.z-.026)*.106,p.y);
    float ribs=pow(abs(cos(uv.x*830.)),.75);
    float fibre=texture(yarn,uv*8.).r;
    float seam=1.-smoothstep(.0005,.0017,abs(uv.y-1.383));
    float trim=1.-smoothstep(.0002,.001,abs(uv.y-1.377));
    vec3 dye=mix(vec3(.051,.077,.102),vec3(.11,.29,.34),trim*.65);
    ALBEDO=dye*(.58+.45*ribs+.48*fibre)*(1.-.6*seam);
    ROUGHNESS=.89;
}