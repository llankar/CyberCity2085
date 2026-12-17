shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
#include "res://shaders/studio_bump.gdshaderinc"
uniform sampler2D portrait : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D shoulder_ink : filter_linear_mipmap_anisotropic, repeat_disable;
uniform bool has_ink;
uniform bool neck_grain;
uniform vec3 complexion = vec3(.51,.305,.212);
uniform float bounce = .11;
uniform vec3 lid_center;
uniform vec3 fit_bounds;
uniform bool guard_jaw;
uniform bool trimmed_beard;
uniform bool soft_beard;
uniform bool chin_beard;
uniform bool copper_stubble;
uniform float lid_closure;
uniform float socket_shade = 0.;
uniform float opening = 0.0;
uniform vec2 lip_center = vec2(.5,.706);
uniform vec2 lip_shadow_span = vec2(.096,.006);
uniform float portrait_width = .295;
uniform vec2 jaw_strip;
float grain(vec2 p) {
	vec3 v = fract(vec3(p.xyx)*.1031);
	v += dot(v,v.yzx+33.33);
	return fract((v.x+v.y)*v.z);
}
float skin_noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 t = smoothstep(vec2(0.),vec2(1.),fract(p));
	return mix(mix(grain(cell),grain(cell+vec2(1,0)),t.x),
		mix(grain(cell+vec2(0,1)),grain(cell+vec2(1)),t.x),t.y)-.5;
}
// Interpolate adjacent noise slices in rest space. The surface can turn
// through the field without changing projection at the shoulder ridge.
float dermis(vec3 p) {
	float z = floor(p.z);
	vec2 offset = vec2(37.,113.);
	return mix(skin_noise(p.xy+offset*z),skin_noise(p.xy+offset*(z+1.)),
		smoothstep(0.,1.,fract(p.z)));
}
uniform bool reject_gray_backdrop = false;

void fragment(){
#ifdef TACTICAL
	ALPHA = 1.0;
#endif
	vec3 photo = texture(portrait,UV).rgb;
	// Project cheek skin onto the exposed upper lid to keep the
	// portrait's brow hairs off the moving eyelid.
	if (lid_center.z > .0) {
		vec2 lid = vec2(abs(UV.x-lid_center.x)-lid_center.z,UV.y-lid_center.y);
		float span = 1.-smoothstep(.049,.084,abs(lid.x));
		float brow = smoothstep(-.095,-.049,lid.y)*(1.-smoothstep(-.022,.008,lid.y));
		float arch = trimmed_beard ? .001+.008*(1.-smoothstep(-.032,.03,lid.x)) : .012;
		photo = mix(photo,texture(portrait,UV+vec2(.0,arch*brow)).rgb,span);
		float band = smoothstep(-.039,-.026,lid.y)*(1.-smoothstep(-.018,.0,lid.y));
		vec3 fold = texture(portrait,vec2(UV.x,lid_center.y+.043-.58*lid.y)).rgb;
		photo = mix(photo,fold*.96,span*band*lid_closure);
		if (trimmed_beard || copper_stubble || chin_beard) {
			// The frontal portrait contains its own iris. Keep the brow and
			// outer lash line but let the moving globe supply the only pupil.
			vec2 local = lid / lid_center.z;
			float eye = 1.-smoothstep(.76,1.14,length(local*vec2(2.6,5.2)));
			vec3 cheek = texture(portrait,vec2(UV.x,lid_center.y+.48*lid_center.z)).rgb;
			photo = mix(photo,cheek*.74,eye);
		}
	}
	float mask = (1.0 - smoothstep(portrait_width-.095,portrait_width,abs(UV.x-lip_center.x))) * smoothstep(0.05,0.15,UV.y)*(1.0-smoothstep(0.90,0.986,UV.y))*UV2.x;
	if (fit_bounds.z > 0.) {
		float fade = .31*fit_bounds.z;
		mask = (1.-smoothstep(portrait_width-fade,portrait_width,abs(UV.x-lid_center.x)))
			* smoothstep(fit_bounds.x,fit_bounds.x+fade,UV.y)
			* (1.-smoothstep(fit_bounds.y-fade,fit_bounds.y,UV.y))*UV2.x;
	}
	if (guard_jaw) {
		// Follow the taper towards the chin before the gray backdrop.
		float lower = smoothstep(lid_center.y+.22*fit_bounds.z,lip_center.y,UV.y);
		float chin = smoothstep(lip_center.y,fit_bounds.y,UV.y);
		float limit = 1.-.27*lower-.25*chin;
		mask *= 1.-smoothstep(limit-.25,limit,abs(UV.x-lip_center.x)/fit_bounds.z);
	}
	if (reject_gray_backdrop) {
		mask *= smoothstep(.015,.062,photo.r-photo.b);
	}
	vec2 st = COLOR.rg*vec2(1.,.945);
	// The position stored in red saturates on the outer arms. The
	// portrait projection retains the unclamped horizontal coordinate.
	if (has_ink) {
		st.x = .5+(UV.x-.5)*(.18/.406);
		st *= mat2(vec2(.8,.6),vec2(-.6,.8));
	}
	// Unroll the cheek in rest space. UV2.y stores depth on the head
	// and is reserved for the tattoo on Longshot's outer arm.
	float side = smoothstep(.055,.122,abs(COLOR.r-.5))*smoothstep(.48,.60,COLOR.g);
	float depth = .744-UV2.y;
	st.x += sign(COLOR.r-.5)*side*depth;
	float footprint = length(fwidth(st));
	float pores = skin_noise(st*720.);
	float visible = 1.-smoothstep(.0008,.003,footprint);
	float freckles = mix(grain(floor(st*212.))-.5,skin_noise(st*332.),side);
	freckles *= 1.-smoothstep(.002,.006,footprint);
	float detail = .14*pores*visible+.042*freckles;
	float mottling = skin_noise(st*49.)+.55*skin_noise(st*147.);
	// Below the neck, use a coarser scale that survives the moving camera.
	// Rest-space coordinates keep the surface attached during arm swing.
	float body = (1.-smoothstep(.41,.54,COLOR.g))*(1.-mask);
	vec2 body_uv = vec2(.44335*(UV.x-.5),COLOR.g);
	float rest_z = has_ink && UV.x < -.077 ? .18*UV.y : UV2.y-.5;
	body_uv.x += sign(UV.x-.5)*smoothstep(.35,.8,abs(UV.x-.5))*rest_z*.72;
	float grain_fade = 1.-smoothstep(.003,.008,length(fwidth(body_uv)));
	float body_grain = skin_noise(body_uv*155.)*grain_fade;
	float flush = skin_noise(body_uv*23.)+.55*body_grain;
	// A frontal projection stretches sideways under the ear. Wrap the
	// grain through the neck in the same rest coordinates as the sculpt.
	if (neck_grain) {
		vec3 neck = vec3(COLOR.r-.5,(COLOR.g-.2)*(.18/.19),rest_z);
		float wrap = smoothstep(.034,.079,abs(neck.x))*(1.-smoothstep(.143,.24,abs(neck.x)));
		wrap *= smoothstep(.32,.405,COLOR.g)*(1.-smoothstep(.615,.68,COLOR.g))*(1.-mask);
		float pixel = max(length(dFdx(neck)),length(dFdy(neck)));
		float stipple = dermis(neck*513.)*(1.-smoothstep(.001,.0035,pixel));
		float fleck = dermis(neck.zxy*182.)*(1.-smoothstep(.003,.008,pixel));
		detail = mix(detail,.125*stipple+.05*fleck,wrap);
		body_grain = mix(body_grain,.65*fleck,wrap);
		flush = mix(flush,.7*dermis(neck*36.)+.31*fleck,wrap);
	}
#ifdef TACTICAL
	if (has_ink) {
		vec3 arm = vec3(.44335*(UV.x-.5),COLOR.g*(.18/.19),rest_z);
		// Compensate for longitudinal stretch where the upper arm swings
		// away from the torso. Keep the neck and forearm unchanged.
		vec2 axis = vec2(.57*sign(arm.x),-.82);
		float upper = smoothstep(.27,.37,abs(arm.x))*(1.-smoothstep(.48,.6,abs(arm.x)));
		arm.xy += axis*dot(arm.xy-vec2(.342*sign(arm.x),.171),axis)*(.48*upper);
		float pixel = max(length(dFdx(arm)),length(dFdy(arm)));
		float fine = dermis(arm*375.)*(1.-smoothstep(.0014,.0042,pixel));
		float medium = dermis(arm.zxy*157.)*(1.-smoothstep(.003,.009,pixel));
		float speckles = dermis(arm.yzx*63.);
		body_grain = .34*medium+1.08*fine;
		flush = .74*dermis(arm*23.)+.56*body_grain-.97*smoothstep(.22,.47,speckles);
		detail *= 1.-body;
	}
#endif
	vec3 base = complexion * (1.+detail);
	base *= 1.+body*(vec3(.06,.099,.12)*flush+.065*body_grain);
	float ear = side*smoothstep(.094,.16,depth)*(1.-smoothstep(.048,.081,abs(COLOR.g-.694)));
	base *= 1.+side*(.091*mottling+.04*freckles);
	base *= mix(vec3(1.),vec3(1.065,.94,.93),ear);
	vec3 skin = mix(base,photo,mask);
	float stubble_height = 0.;
	// Continue the actor's own stubble onto the side of the jaw. Sample
	// along rest depth where the front projection otherwise folds back.
	if (jaw_strip.y > 0.) {
		float along = clamp((depth-.027)/.114,0.,1.);
		float u = mix(jaw_strip.x,jaw_strip.y,along);
		float edge = .643-.082*along+.026*mottling;
		float band = smoothstep(edge,edge+.10,UV.y)*(1.-smoothstep(.799,.914,UV.y));
		float weight = band*side*smoothstep(.011,.059,depth)*(1.-smoothstep(.126,.177,depth));
		vec2 jaw_uv = vec2(lip_center.x+sign(UV.x-lip_center.x)*u,UV.y);
		// Transfer colour at low frequency, then orient the short hairs
		// down the jaw in physical coordinates instead of elongating pixels.
		vec2 comb = vec2(depth+COLOR.g*.46,COLOR.g-depth*.46);
		float tips = smoothstep(.04,.40,skin_noise(comb*vec2(870.,416.)));
		vec3 beard = textureLod(portrait,jaw_uv,3.8).rgb;
		beard *= 1.02-.183*tips*visible;
		skin = mix(skin,beard,.68*weight);
		if (has_ink) {
			stubble_height = tips*visible*weight;
		}
	}
	// Follow the copper beard in the Arcade portrait. The growth curves
	// out from the chin and avoids the moving lip seam and nostrils.
	if (has_ink || copper_stubble) {
		vec2 jaw = UV-lip_center;
		float flank = smoothstep(.105,.202,abs(jaw.x));
		float root = mix(.080,-.10,flank);
		float crop = smoothstep(root-.05,root+.045,jaw.y+.021*mottling);
		float under_lip = smoothstep(.028,.052,jaw.y)*(1.-smoothstep(.021,.052,abs(jaw.x)));
		float beard = max(crop,under_lip)*mask;
		if (copper_stubble) beard *= .60;
		// In the portrait the beard fans out over the chin and grows
		// more vertically near the ears. Bend the grain with the jaw.
		float flow = .83-1.24*flank;
		vec2 comb = vec2(jaw.x*(1.-flow*jaw.y),jaw.y);
		comb.x += .0013*skin_noise(comb*55.);
		vec2 strand = comb*vec2(545.,159.);
		float hairs = skin_noise(strand);
		float fine = 1.-smoothstep(.72,1.67,length(fwidth(strand)));
		float tips = smoothstep(-.095,.32,hairs);
		float density = mix(.36,tips,.51*fine);
		float variation = skin_noise(comb*vec2(71.,47.));
		vec3 copper = vec3(.89,.76,.68)*(1.05-.49*density+.11*variation);
		skin *= mix(vec3(1.),copper,beard);
		stubble_height = mix(stubble_height,tips*fine,beard);
	}
	if (chin_beard) {
		vec2 jaw = (UV-lip_center)/lid_center.z;
		float hairs = skin_noise(st*vec2(671.,332.));
		float line = .72-.51*smoothstep(.56,1.65,abs(jaw.x));
		float growth = smoothstep(line-.22,line+.24,jaw.y+.14*hairs);
		growth *= smoothstep(.49,.70,UV2.x)*(1.-smoothstep(1.34,1.73,jaw.y));
		skin *= 1.-growth*(.45+.32*hairs);
	}
	if (trimmed_beard) {
		// Continue the portrait's short beard down to the underside
		// of the chin, past the fade of the frontal projection.
		vec2 jaw = (UV-lip_center)/lid_center.z;
		float cheek = smoothstep(.67,1.37,abs(jaw.x));
		float edge = mix(.51,soft_beard ? -.48 : -.89,cheek);
		float growth = smoothstep(edge-.24,edge+.28,jaw.y+.14*mottling);
		growth *= smoothstep(.47,.68,UV2.x)*(1.-smoothstep(1.48,1.83,jaw.y));
		float stubble = skin_noise(st*vec2(632.,426.));
		if (soft_beard) {
			float taper = smoothstep(-1.32,.08,jaw.y+.30*stubble)*cheek;
			growth *= .64+.26*taper;
			vec3 tint = vec3(.32,.147,.079)*(.95+.22*stubble);
			skin = mix(skin,tint,.24*cheek*(1.-taper)*smoothstep(-1.65,-1.16,jaw.y)*mask);
		}
		skin *= 1.-growth*(.14+.36*(1.-mask)+.31*stubble);
	}
	float shadow = mix(COLOR.b,1.,mask);
	skin *= shadow;
	AO = shadow;
	if (has_ink) {
		float ink = texture(shoulder_ink,UV2).a * (1.-smoothstep(-.32,-.17,UV.x)) * (1.-smoothstep(.76,1.,UV.y));
		float pigment = grain(floor(st*116.))-.5;
		float speck = smoothstep(.465,.5,freckles)*(1.-smoothstep(.002,.005,length(fwidth(st))));
		vec3 tone = vec3(1.24,1.17,1.14)*(1.+.025*pigment-.066*speck);
#ifdef TACTICAL
		// The outdoor key already warms exposed skin. Match the arm
		// to the portrait without changing the face or the ink.
		tone = mix(tone,vec3(.775,.88,.94),body);
#endif
		// Match the unprojected temple and neck to the cooler portrait.
		// Sample in rest depth so the grain follows the jaw.
		float head = smoothstep(.29,.57,COLOR.g);
		tone = mix(tone,vec3(.994,1.08,1.11),head);
		vec2 temple_uv = vec2(depth,COLOR.g);
		float grain_coverage = 1.-smoothstep(.0012,.0038,length(fwidth(temple_uv)));
		float stipple = skin_noise(temple_uv*421.)*grain_coverage;
		float complexion_shift = .65*skin_noise(temple_uv*67.)+.35*skin_noise(temple_uv*123.);
		tone *= 1.+head*side*(.14*stipple+.038*complexion_shift);
		skin *= mix(tone,vec3(1.),mask);
		skin = mix(skin,vec3(.092,.113,.176)*shadow,(.77+.076*freckles)*ink);
	}
	// Soften the projected highlight at the corners of the mouth.
	float corner = length((abs(UV-lip_center)-vec2(.083,0.0))*vec2(48.,92.));
	skin *= 1.0 - .28*(1.0-smoothstep(.15,1.0,corner))*UV2.x;
	// Shield the inward-facing lip surfaces from the coloured rim lights.
	float mouth = 1.0-smoothstep(.90,1.0,length((UV-lip_center)*vec2(8.7,21.0)));
	float recess = 1.0-smoothstep(.25,.68,dot(NORMAL,VIEW));
	// Occlude the edge light under the upper lip, including the corners
	// where a closed mouth still exposes a sliver of inner skin.
	vec2 seam_edge = smoothstep(lip_shadow_span,lip_shadow_span+vec2(.030,.013),abs(UV-lip_center));
	float seam = (1.-seam_edge.x)*(1.-seam_edge.y)*UV2.x;
	float sheltered = seam*(1.-smoothstep(.26,.86,dot(NORMAL,VIEW)));
	skin *= 1.0 - mix(.12,.91,smoothstep(.04,.44,opening))*mouth*recess*UV2.x;
	ALBEDO = skin * 0.72;
	EMISSION = skin * mix(has_ink ? .18 : bounce,.28,mask);
	ROUGHNESS = mix(has_ink ? .68 : .82,.64,mask);
	SPECULAR = mix(has_ink ? .17 : .055,.16,mask);
	float temple = side*(1.-mask);
	ROUGHNESS -= temple*(.105+.065*mottling);
	SPECULAR += .093*temple;
	ALBEDO *= 1.-.94*sheltered;
	SPECULAR *= 1.-sheltered;
#ifndef TACTICAL
	// Occlusion on the inward-facing lip of the eyelid. The eyeball
	// has a separate material so the catchlight stays visible.
	if (socket_shade > 0.) {
		vec2 lid = vec2(abs(UV.x-lid_center.x)-lid_center.z,UV.y-lid_center.y);
		float waterline = (1.-smoothstep(.055,.105,abs(lid.x)))*(1.-smoothstep(.023,.055,abs(lid.y-.012)));
		float socket = socket_shade*waterline*(1.-smoothstep(.21,.76,dot(NORMAL,VIEW)));
		ALBEDO *= 1.-.64*socket;
		EMISSION *= 1.-.58*socket;
		SPECULAR *= 1.-.92*socket;
	}
#endif
#ifdef TACTICAL
	// Broaden highlights under the overhead sun, especially on the brow.
	ROUGHNESS = max(ROUGHNESS,.76);
	SPECULAR *= .50;
	ALBEDO *= .87;
	// A little diffuse bounce on exposed shoulders softens the transition
	// below the strap under the directional tactical key.
	if (has_ink) {
		// Keep the reflected light through the axillary fold as the arm
		// rotates, fading toward the elbow in bind coordinates.
		float shoulder = smoothstep(.54,.79,abs(UV.x-.5))*smoothstep(.015,.21,COLOR.g);
		EMISSION += skin * vec3(.099,.086,.073)*shoulder*body;
	}
#endif
	ROUGHNESS = clamp(ROUGHNESS+.06*body*flush,.32,.96);
	NORMAL = studio_bump(VERTEX,NORMAL,pores*visible*temple+.28*body_grain*body+.085*stubble_height,.000062);
}
