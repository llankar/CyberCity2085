shader_type spatial;
#include "res://shaders/studio_bump.gdshaderinc"

// Local metres keep the trim on each face aligned to the adjoining edge.
uniform sampler2D finish_map : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 extent;
uniform vec3 centre;
uniform vec4 dye : source_color;
uniform bool padded;
uniform bool rounded_pads;
uniform sampler2D artwork : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 art_rect;
uniform bool support;
uniform bool enamel;
varying vec3 point;
varying vec3 face;

void vertex() {
	point = VERTEX - centre;
	face = abs(NORMAL);
}

void fragment() {
	vec3 gap = max(extent - abs(point),vec3(0.));
	vec2 uv = face.y > .5 ? point.xz : (face.x > .5 ? point.zy : point.xy);
	vec2 edge = face.y > .5 ? gap.xz : (face.x > .5 ? gap.zy : gap.xy);
	float margin = min(edge.x,edge.y);
	float aa = max(fwidth(margin),.001);
	vec4 finish = texture(finish_map,uv*(padded ? 2.4 : 1.15));
	if (rounded_pads) {
		// Blend the three grain projections over the curved returns. A
		// hard change of UV axis caused glints in the bump derivative.
		vec3 weight = face*face;
		weight /= max(dot(weight,vec3(1.)),.001);
		finish = texture(finish_map,point.zy*2.4)*weight.x
			+ texture(finish_map,point.xz*2.4)*weight.y
			+ texture(finish_map,point.xy*2.4)*weight.z;
		// Distance to the second nearest face, continuous at each edge.
		margin = max(min(gap.x,gap.y),min(max(gap.x,gap.y),gap.z));
		aa = max(fwidth(margin),.001);
	}
	vec3 hue = dye.rgb;
	float relief = finish.b;
	if (padded) {
		// Pressure creases divide a long cushion into matching seat bays.
		float along = extent.x > extent.z ? point.x : point.z;
		float span = 2.*max(extent.x,extent.z);
		float bay = span/max(1.,round(span/1.05));
		float seam = abs(fract((along+.5*span)/bay+.5)-.5)*bay;
		float dent = 1.-smoothstep(.004,.043+aa,min(margin,seam));
		float cord = 1.-smoothstep(.001,.008+aa,abs(margin-.023));
		float tuft = 1.-smoothstep(.007,.063+aa,abs(fract(along/bay*4.)-.5)*bay*.25);
		hue *= (.47+.48*finish.r)*(1.-.55*dent+.28*cord-.10*tuft);
		relief += 2.4*cord-7.*dent-1.6*tuft;
		if (rounded_pads) {
			relief = finish.b+.46*cord-.82*dent-.48*tuft;
			if (art_rect.z > 0. && point.y>0.) {
				vec2 top = art_rect.xy+art_rect.zw*(.5+.5*point.xz/extent.xz);
				vec3 printed = texture(artwork,top).rgb;
				hue = mix(hue,printed,smoothstep(.45,.94,face.y)*.86);
			}
		}
		ROUGHNESS = .47+.34*finish.g;
	} else {
		float rim = 1.-smoothstep(.004,.012+aa,margin);
		float inset = 1.-smoothstep(.002,.005+aa,abs(margin-(support ? .019 : .035)));
		float rivet = 1.-smoothstep(.008,.015+aa,length(edge-vec2(.064)));
		hue *= (.59+.76*finish.r)*(1.-.49*inset);
		if (enamel) {
			// A pressed aluminium seat with shallow drainage grooves.
			float pitch = .088;
			float band = abs(fract(uv.y/pitch+.5)-.5)*pitch;
			float fade = 1.-smoothstep(.004,.023,fwidth(uv.y));
			float field = smoothstep(.074,.10,margin)*fade;
			float groove = (1.-smoothstep(.002,.009+aa,band))*field;
			float lip = (1.-smoothstep(.001,.005+aa,abs(band-.012)))*field;
			float wear = smoothstep(.48,.81,finish.r);
			hue *= .83+.38*wear+.31*lip-.61*groove;
			hue = mix(hue,vec3(.30,.34,.36),wear*rim);
			relief += .7*lip-2.6*groove;
		}
		if (support) {
			hue *= .62+.15*step(.06,gap.y);
		}
		hue = mix(hue,vec3(.32,.37,.40),.61*rim+.8*rivet);
		relief += .9*rim-2.*inset+1.6*rivet;
		ROUGHNESS = .29+.36*finish.g;
		METALLIC = .39;
	}
	ALBEDO = hue;
	NORMAL = studio_bump(VERTEX,NORMAL,relief,.0018);
}
