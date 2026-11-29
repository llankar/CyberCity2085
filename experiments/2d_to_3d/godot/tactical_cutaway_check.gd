extends Node3D

const Cutaway = preload("res://source_cutaway271.gd")


func obstruction(label: String, at: Vector3) -> MeshInstance3D:
 var group := Node3D.new()
 group.name = "Occludable_" + label
 add_child(group)
 var obstacle := MeshInstance3D.new()
 obstacle.mesh = BoxMesh.new()
 group.add_child(obstacle)
 obstacle.position = at
 return obstacle


func _ready() -> void:
 var camera := Camera3D.new()
 add_child(camera)
 camera.projection = Camera3D.PROJECTION_ORTHOGONAL
 camera.size = 12
 camera.position = Vector3(0, 1, 8)
 camera.look_at(Vector3(0, 1, 0))
 camera.make_current()
 var unit := Node3D.new()
 add_child(unit)
 unit.position.x = 3
 var in_front := obstruction("front", Vector3(3, 1, 4))
 var off_ray := obstruction("off_ray", Vector3(1.5, 1, 4))
 var behind := obstruction("behind", Vector3(3, 1, -2))
 await get_tree().process_frame
 var cutaway := Cutaway.new()
 cutaway.configure(self, [unit], camera, true)
 if cutaway.update(0) != 1 or in_front.visible or not off_ray.visible or not behind.visible:
  push_error("Orthographic cutaway failed to isolate the obstruction")
  get_tree().quit(1)
  return
 cutaway.actors = []
 cutaway.update(.06)
 if in_front.visible or cutaway.update(.07) != 0 or not in_front.visible:
  push_error("Cutaway did not restore the obstruction after the delay")
  get_tree().quit(2)
  return
 if "--parking-guard" in OS.get_cmdline_user_args() and not parking_guard_cutaway(camera, unit):
  push_error("Imported Parking Garage guard did not hide and restore")
  get_tree().quit(3)
  return
 if "--downtown-floor" in OS.get_cmdline_user_args():
  if not await building_floor_cutaway(camera, unit,
    "billboard_avenues/cybercity_street_06_downtown_intersection",
    "nw_block", "Original avenue pavement", "downtown"):
   push_error("Downtown cutaway did not preserve the textured floor")
   get_tree().quit(4)
   return
 if "--tech-market-floor" in OS.get_cmdline_user_args():
  if not await building_floor_cutaway(camera, unit, "techmarket341",
    "building_nw", "Tech market source ground", "tech-market"):
   push_error("Tech Market cutaway did not preserve the textured floor")
   get_tree().quit(5)
   return
 if "--urban-floors" in OS.get_cmdline_user_args():
  for entry in [
   ["city_exterior_corporate_plaza", "west_tower_north", "corporate-plaza"],
   ["city_exterior_parking_garage", "north_roof_w", "parking-garage"],
   ["city_exterior_billboard_avenue", "north_billboard_block", "billboard-avenue"],
   ["cybercity_street_15_billboard_avenue", "nw_block", "billboard-street-15"],
  ]:
   if not await building_floor_cutaway(camera, unit, "billboard_avenues/" + entry[0],
     entry[1], "Original avenue pavement", entry[2]):
    push_error("Cutaway did not preserve the textured floor in " + entry[0])
    get_tree().quit(6)
    return
 if "--highway-roadbed" in OS.get_cmdline_user_args():
  for span in ["north_collapsed_span", "south_collapsed_ramp"]:
   if not await building_floor_cutaway(camera, unit,
     "billboard_avenues/wasteland_outdoor_03_wrecked_highway",
     span, "Original rooftop artwork", "highway-" + span,
     span + " retained roadbed"):
    push_error("Wrecked Highway cutaway did not preserve the textured roadbed: " + span)
    get_tree().quit(7)
    return
 print("TACTICAL_CUTAWAY_OK")
 get_tree().quit()


func parking_guard_cutaway(camera: Camera3D, unit: Node3D) -> bool:
 var path := "E:/CyberCity2085-3d-lab/generated/phase2/billboard_avenues/city_exterior_parking_garage/environment.glb"
 var document := GLTFDocument.new()
 var state := GLTFState.new()
 if document.append_from_file(path, state) != OK:
  return false
 var garage := document.generate_scene(state) as Node3D
 add_child(garage)
 var guards := garage.find_children("Occludable_west_guard", "Node3D", true, false)
 if guards.size() != 1:
  return false
 var meshes := guards[0].find_children("*", "MeshInstance3D", true, false)
 if meshes.size() != 1:
  return false
 var guard := meshes[0] as MeshInstance3D
 var bounds := guard.global_transform * guard.get_aabb()
 var point := bounds.get_center()
 var depth := bounds.size.z / 2.0 + 1.0
 camera.position = Vector3(point.x, .08, point.z + depth)
 unit.position = Vector3(point.x, 0, point.z - 3 * depth)
 camera.look_at(unit.position + Vector3.UP)
 camera.force_update_transform()
 unit.force_update_transform()
 var cutaway := Cutaway.new()
 cutaway.configure(garage, [unit], camera, true)
 cutaway.update(0.0)
 if guard.visible:
  return false
 cutaway.actors = []
 cutaway.update(.13)
 return guard.visible


func building_floor_cutaway(camera: Camera3D, unit: Node3D, folder: String,
  building: String, material_name: String, capture_name: String, floor_name := "") -> bool:
 var path := "E:/CyberCity2085-3d-lab/generated/phase2/%s/environment.glb" % folder
 var document := GLTFDocument.new()
 var state := GLTFState.new()
 if document.append_from_file(path, state) != OK:
  return false
 var environment := document.generate_scene(state) as Node3D
 add_child(environment)
 var block := environment.find_child("Occludable_" + building, true, false)
 if block == null:
  return false
 var walls := block.find_children("*", "MeshInstance3D", true, false)
 if walls.is_empty():
  return false
 var floor_mesh: MeshInstance3D
 for node in environment.find_children("*", "MeshInstance3D", true, false):
  if not floor_name.is_empty() and node.name != floor_name:
   continue
  var candidate := node as MeshInstance3D
  for surface in range(candidate.mesh.get_surface_count()):
   var material := candidate.get_active_material(surface) as StandardMaterial3D
   if material != null and material.resource_name == material_name and material.albedo_texture != null:
    floor_mesh = candidate
    break
  if floor_mesh != null:
   break
 if floor_mesh == null:
  return false
 var shell := walls[0] as MeshInstance3D
 var bounds := shell.global_transform * shell.get_aabb()
 var center := bounds.get_center()
 var extent := bounds.size.z + 2.0
 camera.position = center + Vector3(0, 1, extent)
 unit.position = center - Vector3(0, 0, extent)
 if not floor_name.is_empty():
  # Keep the test ray at the height of the low broken span.
  camera.position.y = center.y
  unit.position.y = center.y - 1.0
 camera.look_at(unit.position + Vector3.UP)
 camera.force_update_transform()
 unit.force_update_transform()
 var cutaway := Cutaway.new()
 cutaway.configure(environment, [unit], camera, true)
 cutaway.update(0.0)
 if walls[0].visible or not floor_mesh.visible:
  return false
 if ("--capture-%s-floor" % capture_name) in OS.get_cmdline_user_args() or "--capture-urban-floors" in OS.get_cmdline_user_args():
  var key := DirectionalLight3D.new()
  environment.add_child(key)
  key.rotation_degrees = Vector3(-65, -25, 0)
  key.light_energy = 1.4
  var target := Vector3(center.x, 0, center.z)
  camera.size = 18
  camera.position = target + Vector3(9, 15, 9)
  camera.look_at(target)
  await RenderingServer.frame_post_draw
  var capture := get_viewport().get_texture().get_image()
  if capture.save_png("E:/CyberCity2085-3d-lab/tmp/%s-floor-exposed.png" % capture_name) != OK:
   return false
 cutaway.actors = []
 cutaway.update(.13)
 var restored: bool = walls[0].visible and floor_mesh.visible
 environment.queue_free()
 await get_tree().process_frame
 return restored
