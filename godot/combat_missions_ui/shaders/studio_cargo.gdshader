shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"
uniform vec3 centre;
uniform vec3 extent;
uniform vec4 dye : source_color;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 local;
varying vec3 face;

void vertex() {
	local = VERTEX-centre;
	face = abs(NORMAL);
}

void fragment() {
	vec2 p = face.y > .5 ? local.xz : (face.x > .5 ? local.zy : local.xy);
	vec2 half_size = face.y > .5 ? extent.xz : (face.x > .5 ? extent.zy : extent.xy);
	vec2 gap = half_size-abs(p);
	float margin = min(gap.x,gap.y);
	float aa = max(.001,fwidth(margin));
	vec4 metal = texture(grain,p*2.7);
	float rim = 1.-smoothstep(.009,.016+aa,margin);
	float lid = 1.-smoothstep(.003,.007+aa,abs(half_size.y-p.y-.067));
	float band = 1.-smoothstep(.014,.019+aa,abs(gap.x-.113));
	float catch_plate = (1.-smoothstep(.031,.035+aa,abs(gap.x-.113)))*
			(1.-smoothstep(.039,.043+aa,abs(p.y-.089)));
	float latch = catch_plate*(1.-smoothstep(.015,.021+aa,abs(p.y-.087)));
	float recess = 1.-smoothstep(.006,.011+aa,max(abs(p.x)-.086,abs(p.y-.014)-.019));
	float rivet = 1.-smoothstep(.005,.009+aa,length(gap-.034));
	float tape = (1.-smoothstep(.011,.015+aa,abs(p.y+.083)))*(1.-smoothstep(.093,.1+aa,abs(p.x)));
	float slash = smoothstep(-.25,.25,cos((p.x+p.y*.55)*155.));
	vec3 shell = dye.rgb*(.62+.77*metal.r);
	// Fabric straps retain the case hue. Limit bare metal to the corners.
	shell = mix(shell,.29*dye.rgb+vec3(.052,.065,.076),band);
	shell = mix(shell,vec3(.14,.155,.168),rim);
	shell = mix(shell,vec3(.22,.255,.27),catch_plate);
	shell *= 1.-.61*max(lid*(1.-catch_plate),max(recess,latch));
	shell = mix(shell,vec3(.83,.43,.075),tape*slash);
	ALBEDO = shell*(.64+.47*metal.r)+vec3(.17)*rivet;
	EMISSION = ALBEDO*(.15+.18*max(rim,catch_plate));
	ROUGHNESS = .39+.43*metal.g-.15*catch_plate;
	METALLIC = .14+.54*max(catch_plate,rim);
	float depth = .34*rim+.25*band+.47*catch_plate-.27*lid-.56*recess-.25*latch+.18*metal.b;
	NORMAL = studio_bump(VERTEX,NORMAL,depth,.006);
}
