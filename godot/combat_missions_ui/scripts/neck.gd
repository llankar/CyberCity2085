extends RefCounted

# Medians sampled below the cheek in bake_face.py, in sRGB.
const TONES={
    "49":Vector3(.69,.514,.455),
    "46":Vector3(.698,.478,.361),
    "45":Vector3(.718,.549,.475),
    "43":Vector3(.745,.529,.439),
    "40":Vector3(.718,.561,.49),
    "39":Vector3(.659,.455,.361),
    "33":Vector3(.722,.506,.424),
    "28":Vector3(.651,.506,.439),
    "21":Vector3(.71,.514,.408),
    "19":Vector3(.733,.506,.427),
    "18":Vector3(.710,.51,.427),
    "16":Vector3(.714,.525,.431),
    "14":Vector3(.745,.541,.412),
    "13":Vector3(.773,.553,.467),
    "05":Vector3(.729,.518,.455),
    "01":Vector3(.706,.514,.427),
    "50":Vector3(.690,.514,.400),
    "44":Vector3(.784,.569,.427),
    "41":Vector3(.678,.475,.396),
    "35":Vector3(.714,.494,.396),
    "34":Vector3(.671,.467,.345),
    "26":Vector3(.702,.514,.431),
    "24":Vector3(.773,.557,.427),
    "23":Vector3(.769,.514,.431),
    "22":Vector3(.624,.443,.329),
    "02":Vector3(.678,.506,.408), "11":Vector3(.714,.549,.447), "17":Vector3(.659,.486,.392),
    "07":Vector3(.529,.373,.318), "25":Vector3(.624,.455,.396),
    "09":Vector3(.627,.404,.384), "15":Vector3(.651,.408,.314),
    "30":Vector3(.580,.416,.325), "31":Vector3(.596,.427,.337),
    "37":Vector3(.486,.353,.282), "47":Vector3(.545,.361,.275)
}

static func apply(material:ShaderMaterial, identity:String) -> bool:
    if identity in ["M12","male12"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.636,.439,.322))
        return true
    if identity in ["M09","male09"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.608,.404,.314))
        return true
    if identity in ["M06","male06"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.58,.392,.275))
        return true
    if identity in ["M05","male05"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.518,.341,.243))
        return true
    if identity in ["M03","male03"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.58,.368,.273))
        return true
    if identity in ["M02","male02"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.459,.355,.275))
        return true
    if identity in ["M01","male01"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.51,.329,.22))
    if identity in ["M32","male32"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.616,.447,.361))
    if identity in ["M31","male31"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.580,.384,.263))
    if identity in ["M21","male21"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.651,.435,.322))
    if identity in ["M19","male19"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.627,.404,.337))
    if identity in ["M10","male10"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.647,.463,.361))
    if identity in ["M08","male08"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.655,.435,.314))
        return true
    if identity in ["M04","male04"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.600,.427,.337))
        return true
    if identity in ["M50","male50"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.494,.369,.275))
        return true
    if identity in ["M47","male47"]:
        material.set_shader_parameter("high_nape",true)
        material.set_shader_parameter("neck_rgb",Vector3(.514,.372,.283))
        return true
    if identity in ["M43","male43"]:
        material.set_shader_parameter("neck_rgb",Vector3(.596,.397,.290))
        return true
    var key:=identity.right(2)
    if not identity.begins_with("F") and not identity.begins_with("female"):return false
    if key in ["02","30"]:
        material.set_shader_parameter("high_nape",true)
    if key in ["02","09","15","30","37","47"]:
        material.set_shader_parameter("taper_jaw",true)
    if not TONES.has(key):return false
    material.set_shader_parameter("neck_rgb",TONES[key])
    return true
