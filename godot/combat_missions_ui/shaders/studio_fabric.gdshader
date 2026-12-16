shader_type spatial;
#ifdef TACTICAL
render_mode depth_prepass_alpha;
#endif
render_mode cull_disabled;
#include "res://shaders/studio_bump.gdshaderinc"
uniform vec4 dye : source_color;
uniform bool hair;
uniform bool platinum;
uniform bool auburn;
uniform bool copper;
uniform bool charcoal;
uniform bool cropped;
uniform bool temple_fade;
uniform bool feathered;
uniform vec3 scalp_albedo = vec3(.45,.239,.149);
uniform vec3 scalp_bounce = vec3(.072,.03824,.02384);
uniform bool vest_hide;
uniform bool yoke;
uniform bool lapel;
uniform bool graphite_hide;
uniform bool quilt_lining;
uniform bool bottle_hide;
uniform bool bracer;
uniform bool sleeve_hide;
uniform bool webbing;
uniform bool jersey;
uniform bool ochre_tape;
uniform bool plate;
uniform bool leather;
uniform bool glove;
uniform vec4 glove_trim : source_color;
uniform bool waxed;
uniform bool oilskin;
uniform bool storm_facing;
uniform bool rank_patch;
uniform bool rubber;
uniform bool trousers;
uniform sampler2D surface_data : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float density = 4.0;
varying float distance_from_part;

void vertex() {
	// Compute before interpolation across the wrapped U seam at the brow.
	distance_from_part = min(UV.x,1.-UV.x);
}

void fragment() {
#ifdef TACTICAL
	ALPHA = 1.0;
#endif
	// At subpixel strand edges MSAA can extrapolate the interpolated
	// normal. A negative base for pow produces coloured specks.
	float rim = pow(clamp(1.0 - abs(dot(VIEW, NORMAL)), 0.0, 1.0), 3.0);
	if (cropped) {
		vec2 grain_uv = vec2(UV.x * 7.0 - UV.y*.45, UV.y*.65);
		float stubble = texture(surface_data,grain_uv).r;
		// glTF flips Blender's V. Zero is the crown, one the shaved edge.
		float fade = smoothstep(.0,.29,1.-UV.y+.12*(stubble-.5));
		vec3 roots = dye.rgb*.52;
		vec3 stubble_color = mix(roots,vec3(.23,.135,.094),.36);
		if (temple_fade) {
			// Filter the shaved roots in scalp coordinates. Avoid alpha
			// sorting against the locks when the head turns.
			float height = 1.-UV.y;
			float sides = smoothstep(.08,.22,distance_from_part);
			float edge = height / mix(.058,.184,sides);
			float follicles = texture(surface_data,grain_uv*vec2(1.75,2.)).b;
			// The frontal roots are underneath the swept fringe. Keep
			// them dark so a skin-coloured line cannot split the layers.
			float coverage = mix(1.,smoothstep(-.075,.94,edge+.91*(follicles-.5)),
					smoothstep(.04,.165,distance_from_part));
#ifndef TACTICAL
			if (auburn) {
				// Let the actual temple show between the clipped roots.
				// Use scalp coordinates so the edge travels with the head.
				float side = smoothstep(.105,.175,distance_from_part);
				float growth = texture(surface_data,grain_uv*vec2(4.,2.)).r;
				if (height < side*(.052+.11*(growth-.5))) discard;
			}
#endif
			if (feathered) {
				// The short roots on the forehead emerge through the
				// skin before the longer swept layer starts. Match their
				// density at the brow and taper into the shaved temples.
				float front = 1.-smoothstep(.085,.18,distance_from_part);
				float grain = texture(surface_data,grain_uv*vec2(4.,1.4)).r;
				float root_cover = smoothstep(.02,.94,height/.094+.62*(grain-.5)+.37*(follicles-.5));
				coverage = mix(coverage,root_cover,front);
				fade *= coverage;
			}
			// Match the adjacent skin's diffuse and indirect response
			// under the tinted lights on each side of the face.
			stubble_color = mix(scalp_albedo,roots,coverage);
			EMISSION = scalp_bounce*(1.-coverage);
			stubble = mix(.5,stubble,.24+.76*coverage);
		}
		ALBEDO = mix(stubble_color,roots,fade)*(.39+1.23*stubble);
		ROUGHNESS = .78;
		SPECULAR = .075;
	} else if (hair) {
		float angle = UV.x * 37.699 + sin(UV.y * 17.0);
		float fibers = cos(angle) * (1.0-smoothstep(1.0,3.0,fwidth(angle)));
		float exposure = sqrt(clamp(COLOR.r,.15,1.));
		ALBEDO = dye.rgb * (.72 + .19*fibers) * (.67+.33*sin(UV.y*3.14159))*exposure;
#ifdef TACTICAL
		// The map sun and the travelling light both reach the same strand.
		// Compress bright dyes without losing the depth of darker roots.
		float peak = max(dye.r,max(dye.g,dye.b));
		float silver = smoothstep(.16,.65,min(dye.r,min(dye.g,dye.b)));
		ALBEDO *= mix(vec3(1.),vec3(.92,1.05,1.19),silver) / (1.0 + .55*peak);
		ROUGHNESS = .81;
		SPECULAR = .026;
		EMISSION = dye.rgb*exposure*(.062+.09*rim+silver*vec3(.038,.085,.15));
#else
		ROUGHNESS = .56;
		SPECULAR = .095;
		EMISSION = dye.rgb*rim*.39*exposure;
		if (platinum) {
			// A broad sheen follows the bend of the fibres instead of
			// outlining every strand from root to tip.
			float root = smoothstep(.015,.32,1.-UV.y);
			vec3 along = dFdx(VERTEX)*dFdy(UV.x)-dFdy(VERTEX)*dFdx(UV.x);
			float tilt = dot(VIEW,along)/max(length(along),1e-10);
			float shine = 1.-smoothstep(.06,.48,abs(tilt));
			float lightness = smoothstep(.16,.55,dye.r);
			vec3 silver = mix(dye.rgb,vec3(.69,.61,.52),.22*lightness);
			ALBEDO = silver*(.45+.40*root+.08*fibers)*exposure;
			ROUGHNESS = .64;
			SPECULAR = .052;
			EMISSION = silver*exposure*root*(.045+.10*rim+.14*shine)*(.42+.58*lightness);
		}
#endif
		if (charcoal) {
			// A broad cool reflection crosses Oracle's swept crown.
			// Keep the narrow backlit fibres from reading as bright wires.
			vec3 axis = dFdx(VERTEX)*dFdy(UV.x)-dFdy(VERTEX)*dFdx(UV.x);
			float tilt = dot(VIEW,axis)/max(length(axis),1e-10);
			float shine = 1.-smoothstep(.055,.54,abs(tilt));
			float root = smoothstep(.02,.35,1.-UV.y);
			// Suppress the saturated glint on the short temple stubble.
			float jacobian = abs(dFdx(UV.x)*dFdy(UV.y)-dFdy(UV.x)*dFdx(UV.y));
			float sweep = smoothstep(.042,.095,length(axis)/max(jacobian,1e-10));
			vec3 coal = dye.rgb*vec3(.75,.95,1.22);
			ALBEDO = coal*(.54+.22*root+.073*fibers)*exposure;
			SPECULAR = .024+.037*sweep;
			ROUGHNESS = .62;
			EMISSION = exposure*root*(coal*.084+vec3(.048,.084,.111)*shine*(.035+.965*sweep));
#ifdef TACTICAL
			// The cold plaza light doubles the blue on the raised tips.
			ALBEDO *= vec3(1.,.98,.86);
			EMISSION *= vec3(.91,.83,.72);
			ROUGHNESS = .73;
			SPECULAR = .032;
#endif
		}
		if (auburn || copper) {
			// A soft highlight crosses a group of locks as the head turns.
			// Suppress the bright outline on every individual tube.
			vec3 axis = dFdx(VERTEX)*dFdy(UV.x)-dFdy(VERTEX)*dFdx(UV.x);
			float tilt = dot(VIEW,axis)/max(length(axis),1e-10);
			float sheen = 1.-smoothstep(.08,.51,abs(tilt));
			float root = smoothstep(.015,.39,1.-UV.y);
			vec3 chestnut = dye.rgb*vec3(.81,.86,1.08);
			if (auburn) {
				// Unify neighbouring strands under a broad copper reflection.
				// Keep the narrow glint away from both ends of each lock.
				float body = smoothstep(.04,.31,UV.y)*root;
				float glint = (1.-smoothstep(.02,.36,abs(tilt)))*body;
				chestnut = mix(chestnut,vec3(.26,.044,.012),.32)*vec3(1.04,.97,.91);
				sheen = (.62*sheen+1.54*glint)*exposure;
			}
			if (copper) {
				// Keep the shadowed roots russet and carry the warm highlight
				// across the swept crest without lighting every loose end.
				chestnut = mix(dye.rgb,vec3(.39,.066,.015),.21)*vec3(1.09,.98,.85);
				float tip = smoothstep(.0,.21,UV.y);
				float ribbon = 1.-smoothstep(.04,.31,abs(tilt));
				sheen = (.33*sheen+.95*ribbon)*tip*exposure;
				chestnut *= .70+.44*root;
			}
#ifdef TACTICAL
			chestnut *= vec3(.82,.76,.86);
#endif
			ALBEDO = chestnut*(.46+.22*root+.06*fibers)*exposure;
			ROUGHNESS = .69;
			SPECULAR = .043;
			EMISSION = chestnut*exposure*(.048+.086*root*sheen+.022*rim);
			if (auburn) {
				// Blend the tube normal with the projected fibre normal to
				// avoid alternating black and bright edges on fine strands.
				vec3 fibre = axis/max(length(axis),1e-10);
				vec3 facing = VIEW-fibre*tilt;
				NORMAL = normalize(mix(NORMAL,facing,.43));
				SPECULAR = .022;
				EMISSION += chestnut*vec3(.042,.083,.05)*exposure*sheen;
			}
			if (copper) {
				EMISSION += chestnut*vec3(.19,.32,.28)*exposure*root*sheen;
			}
		}
	} else if (ochre_tape || rank_patch) {
		// Twill ribbon. Fade the exposed shoulder more than the folded ends.
		vec4 yarn = texture(surface_data,UV*7.5);
		// Filter out the second set of fibres before sampling broad stains.
		vec4 stain = textureLod(surface_data,UV*vec2(4.,2.)+vec2(.31,.18),4.);
		float contact = clamp(COLOR.r,.25,1.);
		float crown = 1.-smoothstep(.015,.092,abs(1.-UV.y-.074));
		float wear = smoothstep(.47,.78,stain.r+.12*crown+.23*yarn.a)*contact;
		vec3 ochre = mix(dye.rgb*vec3(.78,.68,.57),vec3(.84,.6,.22),wear*.63);
		ALBEDO = ochre*contact*(.59+.69*yarn.r+.32*(stain.r-.5));
		ROUGHNESS = clamp(.41+.34*yarn.g+.16*wear,.42,.9);
		SPECULAR = .23;
		AO = contact;
		if (rank_patch) {
			// Oracle's embroidered badge, measured in metres on both shoulders.
			vec2 edge = min(vec2(UV.x,1.-UV.y),vec2(.08879-UV.x,UV.y-.8838));
			float hem = min(edge.x,edge.y);
			float aa = max(.00015,fwidth(hem));
			float binding = 1.-smoothstep(.003-aa,.003+aa,hem);
			float phase = (UV.x+UV.y)*1150.;
			float stitch = (1.-smoothstep(.00045,.00075+aa,abs(hem-.0016)))
				* smoothstep(-.4,.15,cos(phase))*(1.-smoothstep(1.,3.,fwidth(phase)));
			ALBEDO *= vec3(.71,.81,.94)*(.89+.41*(stain.r-.5)+.22*wear);
			ALBEDO = mix(ALBEDO,vec3(.058,.046,.023)*contact,binding*.92);
			ALBEDO += vec3(.34,.24,.1)*stitch*contact;
			yarn.b += stitch*1.35+.55*binding;
		}
		NORMAL = studio_bump(VERTEX,NORMAL,yarn.b,.00016);
	} else if (quilt_lining) {
		// Dark woven backing inside the collar. Keep the outer return
		// and trim on their own materials.
		vec2 bias = mat2(vec2(.8,.6),vec2(-.6,.8))*UV;
		vec4 yarn = texture(surface_data,bias*7.);
		float contact = clamp(COLOR.r,.25,1.);
		ALBEDO = dye.rgb*vec3(.91,.83,.76)*(.39+.97*yarn.r)*contact;
		AO = contact;
		ROUGHNESS = clamp(.48+.22*yarn.g+.27*(yarn.b-.5),.44,.81);
		SPECULAR = .22;
		RIM = .046;
		NORMAL = studio_bump(VERTEX,NORMAL,yarn.b,.00024);
	} else if (jersey) {
		// Fine jersey on the torso. Leave the folded neck tape in a heavier rib.
		vec4 yarn = texture(surface_data,UV*9.4);
		vec2 bias = mat2(vec2(.8,.6),vec2(-.6,.8))*UV;
		float fleck = texture(surface_data,bias*7.1).b-.5;
		float contact = clamp(COLOR.r,.25,1.);
		// Elongated variations in the dyed yarn follow the knit courses.
		// Use the packed grain independently of the repeating rib height.
		float slub = texture(surface_data,UV*vec2(.31,1.42)).a-.05;
		float weave = .27*(yarn.r-.5)+.14*fleck+1.24*slub;
		ALBEDO = dye.rgb*vec3(.69,.75,.74)*(.92+weave)*contact;
		AO = contact;
		ROUGHNESS = clamp(.72+.27*(yarn.g-.5)+.16*fleck-.94*slub,.58,.94);
		SPECULAR = .15;
		RIM = .12;
		RIM_TINT = .65;
		NORMAL = studio_bump(VERTEX,NORMAL,yarn.b+.38*fleck+1.3*slub,.000065);
	} else if (webbing) {
		// Ribbed nylon tape. The fine yarn and the heavier transverse
		// picks share measured panel coordinates and fade at distance.
		vec4 yarn = texture(surface_data, UV*6.4);
		float phase = UV.y*2840.;
		float ridge = cos(phase)*(1.-smoothstep(1.,3.,fwidth(phase)));
		float contact = clamp(COLOR.r,.25,1.);
		float weave = yarn.b-.5+.16*ridge;
		ALBEDO = dye.rgb*(.85+.56*weave)*contact;
		ROUGHNESS = clamp(.68-.16*weave,.48,.88);
		AO = contact;
		SPECULAR = .22;
		RIM = .12;
		NORMAL = studio_bump(VERTEX,NORMAL,weave,.00021);
	} else if (glove) {
		// Inherited rest UVs are in metres. Cross the two scales so that
		// finer pores stay attached through the hand's curl blend shape.
		vec2 cut = vec2(UV2.x-.0024,1.-UV2.y-.059);
		vec2 box = abs(cut)-vec2(.0214,.026);
		float border = length(max(box,vec2(0.)))+min(max(box.x,box.y),0.)-.008;
		float aa = max(fwidth(border),.00015);
		float insert = 1.-smoothstep(-aa,aa,border);
		float welt = 1.-smoothstep(.00045,.0018+aa,abs(border));
		float groove = abs(cut.y-.010-.055*cut.x);
		float fold = insert*(1.-smoothstep(.0005,.0029+aa,groove));
		float stitch = 1.-smoothstep(.00023,.00076+aa,abs(border+.0032));
		stitch *= smoothstep(-.45,.17,cos((cut.x+cut.y)*1280.))*(1.-smoothstep(.00085,.0024,aa));
		vec4 grain = mix(texture(surface_data,UV*13.),texture(surface_data,cut*13.),insert);
		vec4 pores = texture(surface_data,mat2(vec2(.6,.8),vec2(-.8,.6))*UV*26.);
		float contact = clamp(COLOR.r,.25,1.);
		float crease = 1.-smoothstep(.17,.48,grain.b);
		float wear = smoothstep(.08,.38,grain.a+.24*pores.a)*contact;
		float grain_height = grain.b+.37*(pores.b-.5)-.14*crease;
		vec3 hide = dye.rgb*(.41+.43*grain.r+.32*(pores.r-.5));
		ALBEDO = mix(hide,vec3(.17,.13,.115),.13*wear)*contact*(1.-.22*crease);
		ROUGHNESS = clamp(.50+.32*(grain.g-.44)+.28*(pores.g-.44)+.1*crease-.17*wear,.39,.87);
		SPECULAR = .29;
		AO = contact;
		vec3 trim = glove_trim.rgb;
		ALBEDO *= 1.+insert*(.26+1.23*trim)-.52*welt-.48*fold;
		ALBEDO = mix(ALBEDO,(.05+trim)*contact,.87*stitch);
		ROUGHNESS = clamp(ROUGHNESS+.08*insert+.13*fold-.10*welt,.32,.88);
		float height = .000038*grain_height+.00062*(.45*insert-welt-fold+.48*stitch);
		NORMAL = studio_bump(VERTEX,NORMAL,height,1.);
	} else if (trousers) {
		// Unrolled legs use metres. Filter out the individual strands in
		// the broad dye layer so they don't form a second, oversized weave.
		vec4 yarn = texture(surface_data, UV*density);
		vec2 worn_uv = mat2(vec2(.8,.6),vec2(-.6,.8))*UV;
		float mottling = textureLod(surface_data,worn_uv*1.72,4.).r-.5;
		float contact = clamp(COLOR.r,.25,1.);
		float knee = 1.-smoothstep(.04,.18,abs(UV.y-.552));
		float wear = clamp(.18 + .44*knee + 1.4*mottling,0.,1.)*contact;
		float shade = .64 + .53*(yarn.r-.5) + .55*mottling;
		ALBEDO = dye.rgb*shade*mix(.24,1.,contact)*mix(vec3(1.),vec3(1.38,1.29,1.18),wear);
		AO = contact;
		ROUGHNESS = clamp(yarn.g-.14*wear+.44*mottling,.45,.96);
		SPECULAR = .19;
		RIM = .12;
		RIM_TINT = .65;
		NORMAL = studio_bump(VERTEX,NORMAL,yarn.b,.00016);
		EMISSION = dye.rgb*rim*.04*contact;
	} else {
		vec4 detail = texture(surface_data, UV*density);
		float occlusion = clamp(COLOR.r, .25, 1.);
		float polish = plate ? .55 : (leather ? .072 : (waxed ? .10 : .018));
		float nap = waxed ? textureLod(surface_data, UV*1.14 + vec2(.31,.67),3.).r : texture(surface_data, UV*.82 + vec2(.31,.67)).r;
		float grain = mix(.83,1.14,nap);
		if (vest_hide) {
			// Creased hide over a roll of padding. Retain the broad
			// pressure marks while breaking the gloss into smaller pores.
			vec2 pores_uv = mat2(vec2(.8,.6),vec2(-.6,.8))*UV*10.4;
			vec4 pores = texture(surface_data,pores_uv);
			float crease = smoothstep(.10,.36,.53-detail.b);
			// Worn raised grain catches light while dye remains in the grooves.
			float rub = smoothstep(.46,.79,detail.b+.35*(pores.r-.5))*detail.a;
			grain *= 1.06+.93*(pores.r-.5)-.32*crease+.34*rub;
			detail.g += .24*crease+.57*(pores.g-.44)-.16*rub;
			detail.a += .42*rub;
			detail.b += .71*(pores.b-.5);
		}
		// Keep the coarse leather grain in the reflections and finer pores in the dye.
		float pigment = bottle_hide ? mix(.5,detail.r,.19) : detail.r;
		if (bottle_hide) {
			grain = mix(1.,grain,.31);
			polish *= .44;
		}
		ALBEDO = mix(dye.rgb*(.39+.48*pigment),vec3(.39,.38,.42),detail.a*polish*.66);
		ALBEDO *= grain * mix(.18,1.,occlusion);
		AO = occlusion;
		ROUGHNESS = clamp(.1 + .83*detail.g + (nap-.5)*.11,.18,.96);
		if (graphite_hide) {
			// Null's coated hide has a fine pebbled finish. The crests
			// catch the cyan strip, the valleys retain a darker matte dye.
			vec2 bias = mat2(vec2(.8,-.6),vec2(.6,.8))*UV;
			vec4 pores = texture(surface_data,bias*15.3);
			float grain_tip = smoothstep(.34,.72,pores.b+.34*(detail.b-.5));
			float cracked = 1.-smoothstep(.20,.42,detail.b+.23*(pores.r-.5));
			float rubbed = grain_tip*smoothstep(.04,.31,detail.a+.4*pores.a)*occlusion;
			ALBEDO *= vec3(.90,.97,.94)*(.89+.25*grain_tip-.26*cracked);
			ALBEDO = mix(ALBEDO,vec3(.16,.134,.108),.18*rubbed);
			ROUGHNESS = clamp(.49+.52*(detail.g-.5)+.57*(pores.g-.5)
					+.18*cracked-.096*grain_tip+.14*(1.-occlusion),.32,.82);
			detail.b += .71*(pores.b-.5)+.14*grain_tip-.24*cracked;
		}
		if (bottle_hide) {
			vec4 pores = texture(surface_data, mat2(vec2(.6,.8),vec2(-.8,.6))*UV*12.7);
			float worn = smoothstep(.08,.38,detail.a+.32*pores.a)*occlusion;
			// Cracked dye exposes the backing in the low grain. Break up
			// the broad neon reflection without flattening the folded hide.
			float fissure = .36*(1.-smoothstep(.19,.42,detail.b));
			// Keep broad panels evenly dyed. Put most of the variation
			// in the gloss and only expose tan backing on worn crests.
			float crest = smoothstep(.49,.72,pores.b+.19*(detail.b-.5));
			ALBEDO *= vec3(.79,1.08,.90)*(1.+.52*(pores.r-.5)-.21*fissure);
			ALBEDO = mix(ALBEDO,vec3(.17,.115,.056),.041*worn*crest);
			detail.b += .86*(pores.b-.5)-.25*fissure;
			ROUGHNESS = clamp(.56+.37*(detail.g-.5)+.57*(pores.g-.44)
					+.087*worn+.17*fissure-.065*crest,.39,.82);
			if (sleeve_hide) {
				// Turned leather seam across the biceps. Work in metres on
				// the unrolled sleeve so the thread follows both reach poses.
				float along = 1.-UV.y;
				float line = along-.139-.009*sin(35.68*UV.x+.22);
				float aa = max(fwidth(line),.0001);
				float channel = 1.-smoothstep(.0008,.0023+aa,abs(line));
				float rim_width = abs(abs(line)-.0048);
				float roll = 1.-smoothstep(.001,.006+aa,rim_width);
				float thread = 1.-smoothstep(.00042,.001+aa,rim_width);
				thread *= smoothstep(-.46,.13,cos(785.4*UV.x));
				float visible = 1.-smoothstep(.0014,.0055,max(aa,fwidth(UV.x)));
				thread *= visible;
				// Burnished high points frame a recessed, darker seam.
				ALBEDO *= 1.+(.21*roll-.59*channel)*visible;
				ALBEDO = mix(ALBEDO,vec3(.23,.27,.19)*sqrt(occlusion),.86*thread);
				ROUGHNESS = clamp(ROUGHNESS+.11*channel-.09*roll+.24*thread,.34,.92);
				detail.b += visible*(.28*roll-.46*channel+.42*thread);
			}
			if (bracer) {
				// Measured UVs in metres. Two rows of saddle stitching
				// run along the rolled edge nearest the elbow.
				float hem = 1.-UV.y;
				float edge = min(abs(hem-.009),abs(hem-.014));
				float aa = max(fwidth(hem),.0001);
				float stitch = 1.-smoothstep(.00045,.00115+aa,edge);
				stitch *= smoothstep(-.55,.18,cos(785.4*UV.x))*(1.-smoothstep(.002,.006,fwidth(UV.x)));
				ALBEDO = mix(ALBEDO,vec3(.25,.17,.078)*occlusion,stitch*.85);
				ROUGHNESS = min(.91,ROUGHNESS+.081+.16*stitch);
				detail.b += .38*stitch;
			}
		}
		if (waxed) {
			// Worn wax goes pale and matte along exposed folds. Preserve
			// the dark finish beneath the binding and shoulder webbing.
			vec4 finish = texture(surface_data, UV*1.14 + vec2(.31,.67));
			float wear = smoothstep(.055,.32,detail.a+.36*finish.a)*occlusion;
			float oil = smoothstep(.3,.55,finish.g);
			ALBEDO *= mix(vec3(.64,.74,.72),vec3(1.09,1.14,1.02),oil);
			ALBEDO = mix(ALBEDO,vec3(.22,.216,.16),.32*wear);
			ROUGHNESS = clamp(ROUGHNESS+.21*wear-.13*(1.-oil),.32,.93);
		}
		if (oilskin) {
			// Wax settles between yarns and blooms over broad stress marks.
			vec2 bias = mat2(vec2(.8,.6),vec2(-.6,.8))*UV;
			vec4 fibre = texture(surface_data,bias*8.6);
			vec4 fold = textureLod(surface_data,bias*1.65+vec2(.13,.41),3.);
			float fade = smoothstep(.40,.64,fold.r+.17*detail.a);
			float crease = smoothstep(.06,.27,abs(fold.b-.5));
			ALBEDO *= vec3(.57,.74,.96)*(.92+.67*(fibre.r-.5)+.42*fade-.24*crease);
			ALBEDO = mix(ALBEDO,vec3(.132,.14,.112)*occlusion,.31*crease);
			ROUGHNESS = clamp(ROUGHNESS+.21*fade-.18+.63*(fibre.g-.5),.34,.9);
			detail.b += .81*(fibre.b-.5)+1.62*(fold.b-.5);
			if (storm_facing) {
				// Metres from the bound edge. The facing pulls away from
				// the two snaps at different angles under the strap.
				float x = UV.x;
				float y = 1.-UV.y;
				float run = x-.021;
				float pull = smoothstep(.0,.017,x)*(1.-smoothstep(.049,.095,x));
				float bow = .003*sin(103.*x)+.003*(fold.r-.5);
				vec3 d = vec3(y-.102-.24*run-bow, y-.098+.32*run+bow,
						y-.051-.54*run-.006*sin(84.*run));
				d /= vec3(.005,.0032,.0046)+.053*max(run,0.);
				vec3 valleys = exp(-d*d);
				vec3 lip = d-1.42;
				vec3 ridges = exp(-lip*lip);
				float valley = dot(valleys,vec3(.72,.58,.77))*pull;
				float crest = dot(ridges,vec3(.72,.49,.83))*pull;
				float seam = abs(x-.0045);
				float thread = (1.-smoothstep(.00035,.00085+fwidth(x),seam))
						*smoothstep(-.46,.17,cos(1510.*y))*(1.-smoothstep(.001,.002,fwidth(y)));
				ALBEDO *= 1.-.33*valley+.23*crest+.33*thread;
				ROUGHNESS = clamp(ROUGHNESS+.12*valley-.15*crest,.39,.89);
				detail.b += 5.4*crest-8.5*valley+1.6*thread;
			}
		}
		METALLIC = plate ? .48+.38*detail.a : 0.;
		SPECULAR = plate ? .43 : (leather ? .34 : (waxed ? .29 : .18));
		if (lapel) {
			// Matte turned leather under the neon rim. Preserve the separate
			// glossy piping and pick up the grain on the exposed folds.
			ALBEDO *= vec3(.79,.76,.82);
			ROUGHNESS = clamp(.42+.49*ROUGHNESS,.51,.86);
			SPECULAR *= .48;
		}
		if (yoke) {
			// Measured UVs in metres. Below the rear webbing the padded
			// return has three oblique seams and a more matte grain.
			float back = 1.-smoothstep(.056,.097,UV.y);
			float across = UV.x-.045;
			float course = UV.y-.24*across;
			float seam = abs(mod(course+.032,.078)-.039);
			float aa = max(fwidth(course),.0001);
			float inset = 1.-smoothstep(.001,.0035+aa,seam);
			float roll = 1.-smoothstep(.003,.012+aa,seam);
			float panel = back*smoothstep(-.216,-.19,UV.y)*(1.-smoothstep(.014,.047,UV.y));
			float stitch = 1.-smoothstep(.00045,.0011+aa,abs(seam-.004));
			stitch *= smoothstep(-.55,.18,cos(785.4*UV.x))*(1.-smoothstep(.001,.004,aa));
			ALBEDO *= 1.-panel*(.46*inset+.14*roll);
			ALBEDO = mix(ALBEDO,vec3(.17,.129,.15)*occlusion,.68*stitch*panel);
			ROUGHNESS = mix(ROUGHNESS,clamp(.65+.48*(detail.g-.5)+.1*roll,.48,.89),back);
			SPECULAR *= 1.-back*(.45+.22*roll);
			detail.b += panel*(.42*stitch-1.6*inset-4.8*roll);
		}
		RIM = plate ? .0 : (leather ? .065 : (waxed ? .105 : .19));
		RIM_TINT = .65;
		if (rubber) {
			// Compression polishes the moulding without a textile rim.
			ALBEDO = dye.rgb*(.62+.63*detail.r+.29*detail.a)*occlusion;
			SPECULAR = .21;
			RIM = 0.;
		}
		NORMAL = studio_bump(VERTEX,NORMAL,detail.b,plate ? .00029 : .00018);
		EMISSION = dye.rgb*rim*.054*occlusion;
	}
}
