extends RefCounted

static func cloth() -> ShaderMaterial:
    var knit := ShaderMaterial.new()
    knit.shader = preload("res://shaders/studio_collar.gdshader")
    knit.set_shader_parameter("yarn",preload("res://scripts/studio_materials.gd").texture_for("knit"))
    return knit

static func dress(model: MeshInstance3D, skin: ShaderMaterial, identity: String) -> void:
    var extra: Dictionary = model.get_meta("extras",{})
    var eyes: Array = extra.get("eyes",[])
    if eyes.size()!=4:
        push_error("Missing eye landmarks "+str(model.get_meta_list()))
        return
    if identity in ["male50","male08","male10","male19","male21","male31","male32","male01","male02","male03","male05","male06","male09","male12","female23","female24","female01","female05","female13","female14","female16","female18","female19","female21","female28","female33","female39","female40","female43","female45","female46","female49"]:
        # The reconstructed upper lids already cover the upper iris.
        model.set_meta("rest_squint_gain",.38)
    model.set_meta("studio_body",identity.left(1).to_upper()+identity.substr(1)+"Body")
    skin.shader = preload("res://shaders/studio_rebuilt.gdshader")
    var relaxed := identity in ["female26","female50","female22"]
    if relaxed:
        model.set_meta("rest_squint_gain",.08)
        var tint: Array=extra.get("iris_tint",[1.,1.,1.])
        skin.set_shader_parameter("iris_tint",Vector3(tint[0],tint[1],tint[2]))
    skin.set_shader_parameter("relaxed",relaxed)
    skin.set_shader_parameter("eyes",Vector4(eyes[0],eyes[1],eyes[2],eyes[3]))
    skin.set_shader_parameter("hood",preload("res://scripts/neck.gd").apply(skin,identity))
    skin.set_shader_parameter("crop",true)
    skin.set_shader_parameter("exposed_ears",identity in ["female49","female46","female45","female43","female40","female39","female33","female28","female21","female19","female18","female16","female14","female13","female05","female01","female50","female44","female41","female35","female34","female26","female24","female23","female22","female17","female11","female02","female09","female15","female30","female31","female37","female47","male17","male24","male34","male43","male47","male50","male04","male08","male10","male19","male21","male31","male32","male01","male02","male03","male05","male06","male09","male12","female25"])
    skin.set_shader_parameter("cropped_fade",identity=="male47")
    skin.set_shader_parameter("amber_marks",identity=="female13")
    skin.set_shader_parameter("iris_stripes",identity=="female14")
    skin.set_shader_parameter("split_scar",identity=="female16")
    skin.set_shader_parameter("cheek_slash",identity=="female05")
    skin.set_shader_parameter("samurai24",identity=="male06")
    skin.set_shader_parameter("angular_temple",identity=="male32")
    skin.set_shader_parameter("swept_fade",identity in ["male43","male47","male50","male04","male08","male10","male19","male21","male31","male32","male01","male02","male03","male05","male06","male09","male12"])
    skin.set_shader_parameter("fade",15. if identity=="female23" else 16. if identity in ["male17","male24","male34","male43","male47","male50","male04","male08","male10","male19","male21","male31","male32","male01","male02","male03","male05","male06","male09","male12"] else -5.)
    skin.set_shader_parameter("plaited",identity=="female09")
    skin.set_shader_parameter("hair",Color("#102422") if identity=="male12" else Color("#682518") if identity=="male09" else Color("#261d18") if identity=="male06" else Color("#101823") if identity=="male05" else Color("#201923") if identity=="male03" else Color("#0c3231") if identity=="male02" else Color("#101b1f") if identity=="male32" else Color("#171a20") if identity=="male31" else Color("#261d19") if identity=="male21" else Color("#9a391e") if identity=="male19" else Color("#18171c") if identity=="male10" else Color("#44434a") if identity=="male08" else Color("#a44a18") if identity=="male04" else Color("#31153f") if identity=="female49" else Color("#756256") if identity=="female46" else Color("#392f2a") if identity=="female45" else Color("#540e38") if identity=="female43" else Color("#162435") if identity=="female40" else Color("#32133d") if identity=="female39" else Color("#490f25") if identity=="female33" else Color("#481824") if identity=="female28" else Color("#845938") if identity=="female21" else Color("#48174e") if identity=="female19" else Color("#750d24") if identity=="female18" else Color("#63504d") if identity=="female16" else Color("#221d16") if identity=="female14" else Color("#790f45") if identity=="female13" else Color("#44424a") if identity=="female05" else Color("#786f62") if identity=="female01" else Color("#302621") if identity=="female50" else Color("#19231e") if identity=="female44" else Color("#452639") if identity=="female41" else Color("#281c20") if identity=="female35" else Color("#141519") if identity=="female34" else Color("#846141") if identity=="female26" else Color("#29251c") if identity=="female24" else Color("#671038") if identity=="female23" else Color("#756f60") if identity=="female22" else Color("#665342") if identity=="female11" else Color("#372c34") if identity=="female02" else Color("#78351e") if identity in ["male24","male34"] else Color("#211e23"))
    model.material_override = skin
