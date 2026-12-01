extends SceneTree

func _initialize() -> void:
	var combat = load("res://scripts/combat_mission_ui.gd").new()
	combat.project_root = ProjectSettings.globalize_path("res://../..")
	var visual_id := "agent_diverse_12_violet_fixer"
	combat.handoff = {"squad": [
		{"name": "Violet Fixer", "visual_asset": visual_id},
		{"name": "Legacy Agent"},
	]}
	var units: Array[Dictionary] = combat._build_player_units()
	var passed: bool = (
		units[0].get("visual_asset") == visual_id
		and combat._unit_texture_key(units[0], false) == visual_id
		and units[1].get("visual_asset") == ""
	)
	if not passed:
		push_error("Squad handoff lost the explicit appearance or changed the legacy default")
	combat.free()
	quit(0 if passed else 1)
