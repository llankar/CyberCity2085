extends "res://scripts/studio_stage.gd"

const Surfaces = preload("res://scripts/studio_materials.gd")
var helmet: Node3D
var jaw: Node3D
var chassis: Node3D
var arm: Node3D
var forearm: Node3D
var palm: Node3D
var slides: Array[Node3D] = []
var thumb: Node3D
var digits: Array[Node3D] = []
var tips: Array[Node3D] = []
var lenses: Array[StandardMaterial3D] = []
var core: StandardMaterial3D
var glints: Array[OmniLight3D] = []
var spill: OmniLight3D
var caption_shade := TextureRect.new()

@export var chassis_id := "wraith"
const AMBER_CORES := ["wraith","robot01","robot02","robot03","robot04","robot05","robot06","robot07"]
const RUBY := "#ff1030"
const EMITTERS := {"robot01":"#00efff","robot02":"#f511fe","robot03":"#00ffc2",
	"robot04":"#529aff","robot05":"#ff2209","robot06":"#ffb500",
	"robot07":"#ff1168","robot08":"#00e9ff","robot09":"#52ff05",
	"robot10":"#ff1803","robot11":"#00ebff","robot12":"#ff009b","robot13":"#ffa400",
	"robot14":"#ff06fd","robot15":"#ff1803","robot16":"#ffa300",
	"robot17":"#ff009b","robot18":"#00ebff","robot19":"#42ff00"}

func _ready() -> void:
	var actor := load_actor(chassis_id+"_studio.glb")
	if not actor:
		return
	helmet = actor.find_child("Helmet",true,false)
	jaw = actor.find_child("Mandible",true,false)
	chassis = helmet.get_parent()
	arm = chassis.find_child("ArmL",true,false)
	forearm = arm.find_child("ForearmL",true,false)
	thumb = forearm.find_child("ThumbL",true,false)
	for i in 4:
		digits.append(forearm.find_child("Digit%dL"%i,true,false))
		tips.append(forearm.find_child("Tip%dL"%i,true,false))
	palm = forearm.find_child("PalmL",true,false)
	for i in 3:
		slides.append(arm.find_child("Slide%dL"%i,true,false))
	core = coat(actor,lenses,false,chassis_id)
	if core:
		# Reflect each slit in its own brow and cheek as the head turns.
		for slit: MeshInstance3D in helmet.find_children("Optic*","MeshInstance3D",true,false):
			var glow := OmniLight3D.new()
			var center := slit.get_aabb().get_center()
			glow.position = Vector3(0,0,.023) if slit.name.begins_with("Optic iris") else center+Vector3(signf(center.x)*.006,0,.026)
			glow.light_color = Color(RUBY if slit.name.begins_with("Optic ruby") else EMITTERS.get(chassis_id,"#f511c8"))
			glow.omni_range = .072
			glow.light_specular = .38
			slit.add_child(glow)
			glints.append(glow)
	var reflections: Sky
	if core:
		var panels := ShaderMaterial.new()
		panels.shader = preload("res://shaders/studio_reflections.gdshader")
		reflections = Sky.new()
		reflections.sky_material = panels
		# Follow the emitter on the chest. Keep the warm spill off the collar.
		spill = OmniLight3D.new()
		spill.position = Vector3(0,-.25,.202)
		spill.light_color = Color("#ff790d" if chassis_id in AMBER_CORES else EMITTERS[chassis_id])
		spill.omni_range = .113
		spill.light_specular = .36
		chassis.add_child(spill)
	setup_stage(Color.WHITE, -.39, reflections, 1.86)
	if core:
		# High, cool reflection on the pale side of the crown and collar.
		light(Vector3(.38,2.24,.39),Color("#c1ddff"),.44)
	# Keep the backing local to the line so the metal still reads around it.
	var shadow := GradientTexture2D.new()
	shadow.width = 512
	shadow.height = 96
	shadow.fill = GradientTexture2D.FILL_RADIAL
	shadow.fill_from = Vector2(.5,.5)
	shadow.fill_to = Vector2(1,.5)
	shadow.gradient = Gradient.new()
	shadow.gradient.offsets = PackedFloat32Array([0.,.61,1.])
	shadow.gradient.colors = PackedColorArray([Color("#090512dd"),Color("#090512bb"),Color("#09051200")])
	caption_shade.texture = shadow
	caption_shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	caption_shade.show_behind_parent = true
	caption_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caption.add_child(caption_shade)
	caption_shade.anchor_left = .19
	caption_shade.anchor_right = .81
	caption_shade.anchor_top = -.95
	caption_shade.anchor_bottom = 1.55
	caption.add_theme_constant_override("outline_size", 5)
	caption.add_theme_color_override("font_outline_color", Color("#090512"))
	print("WRAITH_READY ",lenses.size()," ",core != null)

static var core_maps := {}

static func reactor_texture(profile := "wraith") -> ImageTexture:
	# Bake once per shared studio/battle script. Mipmaps keep the hot
	# cells from sparkling when the tactical camera pulls away.
	var key := "amber" if profile in AMBER_CORES else profile
	if core_maps.has(key):
		return core_maps[key]
	var image := Image.create(128,128,false,Image.FORMAT_RGB8)
	var noise := FastNoiseLite.new()
	noise.seed = 2085
	noise.frequency = .107
	noise.fractal_octaves = 3
	for y in 128:
		for x in 128:
			var p := (Vector2(x,y)-Vector2(63.5,63.5))/64.
			var r := p.length()
			var n := noise.get_noise_2d(x,y)
			var heat := 1.-smoothstep(.09,.85,r+.34*n)
			var light := Color("#d34409").lerp(Color("#ffbe19"),heat)
			light = light.lerp(Color("#ffeb59"),smoothstep(.48,1.,heat+.55*n))
			# Interrupted ceramic lip around the hot centre.
			if key != "amber":
				var glow := Color(EMITTERS[key])
				light = glow.darkened(.78).lerp(glow,heat).lerp(Color.WHITE,.74*heat*heat)
			var rim := smoothstep(.60,.71,r)*(1.-smoothstep(.86,.95,r))
			var slots := smoothstep(.43,.88,cos(12.*p.angle()+3.*r))
			light *= 1.+.32*n-rim*(.21+.66*slots)-.48*smoothstep(.88,1.,r)
			image.set_pixel(x,y,light)
	image.generate_mipmaps()
	core_maps[key] = ImageTexture.create_from_image(image)
	return core_maps[key]

static func optic_texture(profile := "wraith", iris := false, ruby := false) -> GradientTexture2D:
	var texture := GradientTexture2D.new()
	texture.width = 128
	texture.height = 128
	texture.fill_from = Vector2(.5,0)
	texture.fill_to = Vector2(.5,1)
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0,.23,.414,.586,.77,1])
	ramp.colors = PackedColorArray([Color("#54033a"),Color("#fc0575"),Color("#ffb4eb"),
		Color("#ffb4eb"),Color("#fc0575"),Color("#54033a")])
	if profile == "robot01" or iris:
		texture.fill = GradientTexture2D.FILL_RADIAL
		texture.fill_from = Vector2(.5,.5)
		texture.fill_to = Vector2(1.,.5)
		ramp.colors = PackedColorArray([Color("#abffff"),Color("#47ffff"),Color("#00c7cb"),
			Color("#009aab"),Color("#00575b"),Color("#00191d")])
	if profile != "wraith" and profile != "robot01":
		var tint := Color(RUBY if ruby else EMITTERS[profile])
		var peak := tint.lerp(Color.WHITE,.74)
		var shade := tint.darkened(.78)
		ramp.colors = PackedColorArray([peak,peak,tint,tint,shade,shade] if iris else [
			shade,tint,peak,peak,tint,shade])
	texture.gradient = ramp
	return texture

static func coat(actor: Node3D, optics: Array[StandardMaterial3D], battlefield := false, profile := "wraith") -> StandardMaterial3D:
	var reactor: StandardMaterial3D
	var finishes := {}
	var mantle_finishes := {}
	var guard_finishes := {}
	for model: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var mat := model.mesh.surface_get_material(0) as StandardMaterial3D
		if "--clay" in OS.get_cmdline_user_args():
			var clay := StandardMaterial3D.new()
			clay.albedo_color = Color("#898989")
			clay.roughness = .96
			model.material_override = clay
		elif model.name.begins_with("Optic"):
			mat = mat.duplicate()
			model.material_override = mat
			mat.emission_enabled = true
			var ruby := model.name.begins_with("Optic ruby")
			mat.albedo_color = Color(RUBY if ruby else EMITTERS.get(profile,"#f511c8")).darkened(.72) if profile != "wraith" else Color("#48072c")
			mat.emission = Color.WHITE
			mat.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
			mat.emission_texture = optic_texture(profile,model.name.begins_with("Optic iris"),ruby)
			optics.append(mat)
		elif mat.resource_name == "Reactor":
			reactor = mat
			reactor.emission_enabled = true
			reactor.albedo_color = Color("#521302")
			reactor.emission = Color.WHITE
			reactor.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
			reactor.emission_texture = reactor_texture(profile)
		else:
			# The crown shares the same metal but has no ochre undercoat.
			var mantle := model.name.begins_with("Mantle shell") or model.name.begins_with("Mantle facing")
			var cache := mantle_finishes if mantle else finishes
			var guard := (model.name.begins_with("Guard ")
				or model.name.begins_with("Shoulder guard") or model.name.begins_with("Shoulder inset"))
			if guard:
				cache = guard_finishes
			if cache.has(mat):
				model.material_override = cache[mat]
				continue
			var shell := ShaderMaterial.new()
			cache[mat] = shell
			shell.shader = preload("res://shaders/studio_alloy.gdshader")
			shell.set_shader_parameter("mantle", mantle)
			shell.set_shader_parameter("paint", mat.albedo_color)
			shell.set_shader_parameter("metallic", mat.metallic)
			shell.set_shader_parameter("roughness", mat.roughness)
			shell.set_shader_parameter("satin", battlefield)
			shell.set_shader_parameter("guard", guard)
			shell.set_shader_parameter("machined", true)
			shell.set_shader_parameter("enamel", mat.resource_name == "Ochre enamel")
			shell.set_shader_parameter("relief", .00021)
			shell.set_shader_parameter("surface_data", Surfaces.texture_for("alloy"))
			model.material_override = shell
	return reactor

func listen(t: float) -> void:
	# Lead with the elbow. Swing the hand past the guard before bringing
	# it in towards the receiver. Reverse that sequence on release.
	var lift := smoothstep(.61,1.80,t)-smoothstep(3.13,4.4,t)
	var fold := smoothstep(.54,1.65,t)-smoothstep(3.28,4.55,t)
	var reach := smoothstep(1.05,1.80,t)-smoothstep(3.15,4.05,t)
	var brace := smoothstep(.65,1.66,t)-smoothstep(3.72,5.08,t)
	var lead := smoothstep(.84,2.1,t)-smoothstep(4.62,6.17,t)
	chassis.rotation = Vector3(.035*brace,-.095*lead,-.036*brace)
	arm.basis = Basis(Vector3.RIGHT,-1.225*lift)*Basis(Vector3.BACK,.32*lift-.025*reach)
	# Match the fingertip to the grille without shifting the wrist joint.
	var curl: float = {"robot01":.889,"robot02":.85,"robot03":.905,"robot04":.85,"robot05":.85}.get(chassis_id,.862 if chassis_id == "wraith" else .85)
	# Swing forward around the tall shields before closing on the receiver.
	var arc := 0.
	if chassis_id == "robot08":
		arc = .28*(smoothstep(1.13,1.58,t)-smoothstep(1.58,1.84,t)
			+smoothstep(3.14,3.35,t)-smoothstep(3.35,3.87,t))
	var wrist := Basis(Vector3.BACK,curl*reach)*Basis(Vector3.RIGHT,-.32-3.436*fold+arc)
	forearm.position.z = .153*fold
	for i in slides.size():
		slides[i].position.z = forearm.position.z*(i+1)/slides.size()
	forearm.basis = arm.basis.inverse()*wrist
	var touch := Basis(Vector3.UP,.623)*Basis(Vector3.RIGHT,-4.676)
	palm.basis = wrist.inverse()*wrist.slerp(touch,reach)
	for i in 4:
		var open := smoothstep(.69+.073*i,1.43+.073*i,t)-smoothstep(3.34,4.21,t)
		var angle := .34 + open*(.65 if i < 2 else .11)
		digits[i].rotation.z = angle
		tips[i].rotation.z = angle*.85
	thumb.rotation.z = -.23-.34*reach

# Onset, emphasis, release and travel for each syllable. The receiver
# falls silent between the confirmation and the quieter second clause.
const REPLY := [
	Vector4(1.95,2.06,2.22,.71), Vector4(2.15,2.29,2.48,1.),
	Vector4(2.44,2.53,2.66,.47), Vector4(2.60,2.75,2.88,.84),
	Vector4(2.83,2.96,3.10,.51), Vector4(3.30,3.38,3.53,.39),
	Vector4(3.47,3.64,3.87,.79), Vector4(3.78,4.01,4.33,.93)
]

static func signal_at(t: float) -> float:
	var energy := 0.
	for beat: Vector4 in REPLY:
		var attack := smoothstep(beat.x,beat.y,t)
		energy += beat.w*attack*(1.-smoothstep(beat.y,beat.z,t))
	return minf(1.,energy)

func pose(t: float) -> void:
	listen(t)
	var scan := smoothstep(.5,1.9,t)
	var settle := smoothstep(4.4,5.75,t)
	var push := smoothstep(0,7,t)
	var incline := smoothstep(1.38,1.87,t)-smoothstep(3.15,3.62,t)
	# Acknowledge the second clause after the fingers clear the receiver.
	var nod := smoothstep(3.83,4.18,t)-smoothstep(4.18,4.79,t)
	# Hold Null's line of sight until the arm starts to lift. Let
	# the helmet catch up with the receiver before the fingers land.
	var acquire := 1.-smoothstep(.72,1.54,t)
	helmet.rotation = Vector3(-.135 + .14*scan - .047*settle - .032*incline-.068*nod+.091*acquire,
		.36 - .44*scan + .16*settle+.21*acquire, .046 - .082*scan - .092*incline)
	var transmission := signal_at(t)
	# Mechanical travel follows the optical signal, with a damped return.
	var travel := .7*signal_at(t-.035)+.3*signal_at(t-.088)
	jaw.position.y = -.006*travel
	var pulse := 1.0 - .88*(1.0-smoothstep(.018,.11,absf(t-1.42)))
	for lens in lenses:
		lens.emission_energy_multiplier = (1.42 + .61*transmission)*pulse
	for glow in glints:
		glow.light_energy = (.51+.42*transmission)*pulse*(.32 if chassis_id != "wraith" else 1.)
	if core:
		core.emission_energy_multiplier = 1.45 + transmission + .28*sin(t*3)
		if spill:
			spill.light_energy = .62*core.emission_energy_multiplier
	# Hold the chest and hand in the frame through the transmission.
	# Move in for the reaction only once the last caption clears.
	var reaction := smoothstep(4.44,6.83,t)
	var approach := .16*push+.84*reaction
	camera.position = Vector3(.56,1.49,1.385).lerp(Vector3(.36,1.535,.95),approach)
	camera.position.x -= .25*(smoothstep(.15,2.1,t)-smoothstep(3.6,6.32,t))
	camera.look_at(Vector3(0,lerpf(1.384,1.47,approach),.045),Vector3.UP)
	caption.text = "Wraith-7  ·  Canal rétabli. Je l’entends." if t > 1.92 and t < 4.5 else ""
	caption_shade.modulate.a = smoothstep(1.76,1.92,t)-smoothstep(4.5,4.66,t)
