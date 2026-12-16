shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D concrete : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grit : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool station;
uniform bool ramp;
varying vec3 world;
varying float top;

void vertex() {
	world = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	top = abs((MODEL_NORMAL_MATRIX*NORMAL).y);
	if (abs(world.y)<.001) {
		VERTEX.y -= .028;
		world.y -= .028;
	}
}

void fragment() {
	// Continue the pour joints around each wall return in world metres.
	vec2 p = vec2(world.x+world.z,world.y);
	if (top>.9) { p = world.xz; }
	if (ramp) {
		// x+z collapses to a constant along diagonal kerbs. Project along
		// the longer horizontal axis of each face instead.
		vec3 face = abs(cross(dFdx(world),dFdy(world)));
		p.x = face.x > face.z ? world.z : world.x;
		p.y = world.y;
	}
	vec2 pitch = station ? vec2(1.18,.38) : vec2(1.43,.68);
	vec2 cell = (p-vec2(.17,station ? .0 : .32))/pitch;
	vec2 edge = abs(fract(cell+.5)-.5)*pitch;
	vec4 chips = texture(grit,p*1.72);
	float dust = texture(grit,p*vec2(.34,.24)).r;
	float erosion = texture(grit,p*.46).b;
	float aa = max(.001,fwidth(p.y));
	float d = min(edge.x,edge.y)+.018*(chips.b-.5);
	float joint = 1.-smoothstep(.004,.012+aa,d);
	float chip = 1.-smoothstep(.01,.042+aa,d+.085*(erosion-.5));
	float tie = 1.-smoothstep(.015,.021+aa,length(edge-vec2(.095,.076)));
	float soot = smoothstep(.34,.7,dust+.22*(erosion-.5));
	vec3 stone = texture(concrete,p*.73).rgb;
	vec3 base = mix(vec3(.24,.215,.192),stone,.39)*(.62+.7*chips.r);
	base *= mix(vec3(1.),vec3(.17,.22,.29),soot*(station ? .35 : .60));
	base *= 1.-.48*chip-.35*joint-.68*tie;
	if (station) {
		float paint = 1.-smoothstep(.032,.039+aa,abs(p.y-.258));
		float stripe = smoothstep(-.1,.1,sin(18.*(p.x+p.y*.85)));
		base = mix(base,mix(vec3(.038),vec3(.78,.365,.035),stripe),
				paint*smoothstep(.22,.56,chips.b+.35*(erosion-.5))*(1.-joint));
	}
	ALBEDO = base*(.28+.72*smoothstep(-.025,.18,world.y));
	if (ramp) {
		// In the compatibility renderer the vertical return is in deep
		// shadow. Keep some diffuse sky bounce above the contact line.
		float bounce = smoothstep(-.023,.065,world.y);
		float band = 1.-smoothstep(.013,.021+aa,abs(world.y-.14));
		float worn = smoothstep(.33,.56,chips.b+.46*(dust-.5));
		vec3 kerb = mix(base,vec3(.46,.29,.089),band*worn*(1.-joint));
		EMISSION = kerb*(.17+.84*bounce);
	}
	ROUGHNESS = .65+.29*chips.g;
	NORMAL = studio_bump(VERTEX,NORMAL,.28*chips.b-.56*chip-.61*joint-.89*tie,.006);
}
