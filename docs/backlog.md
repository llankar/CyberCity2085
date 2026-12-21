> Active-scope note (2026-11-24): map/art/animation/atlas/calibration, Combat Visual, Hangar, Operative Dossier, Cyberware, general economy and Arcade/Godot integration entries below are retained as history and are owner-closed. They must not be selected as unfinished work unless a concrete regression is reported.

## Local workspace (2026-12-17)

- DONE. Active catalogue, portrait workspace, Windows packaging and Godot defaults use E:/CyberCity2085. Keep historical lab scripts isolated from live assets.
- TODO. Investigate Rook's mismatched-sex portrait fallback separately. Reproduced with the original bridge.

## Source-faithful obstacle faces (November 17, 2026)

Windows release checks: [release_checklist.md](release_checklist.md).

- [x] SF-01 Preserve original salvage/rock/debris silhouettes and outdoor wasteland art without rectangular plinths or floor replacement.
- [x] SF-02 Source-derived cached facade swatches, correct texel density and source-toned edges for retained architectural/furniture volumes.
- [x] SF-03 Catalogue/source-integrity and native interaction tests, plus corrected real captures at multiple resolutions.
- [x] SF-04 Document the visual correction and publish under the user's standing push/merge authorization.

Evidence: [Source-faithful faces](combat_visual_23.md#source-faithful-faces-correction).

## Combat Visual 2.3 (November 17, 2026)

- [x] CV23-01 Render-only, bounded elevation profiles and dedicated facade materials across surveyed map obstacles.
- [x] CV23-02 Multipart furniture, sloped supported canopies and source-UV top surfaces without stretched walls.
- [x] CV23-03 Cached local floor completion, ground shadows, depth sorting and moving-unit/route occlusion.
- [x] CV23-04 F10 flat-render fallback, persisted preference and quality tiers, preserving camera/HUD/character proportions.
- [x] CV23-05 Complete-catalogue geometry/rules tests and real before/after captures on five environments at three resolutions.

Evidence and reproduction: [Combat Visual 2.3](combat_visual_23.md).

## Combat Visual 2.2 (November 17, 2026)

- [x] CV22-01 Cached map-emissive lighting profiles, restrained reflections and quality-dependent local pools.
- [x] CV22-02 Soft ground contact, directional permanent rims and animated red enemy identification, preserving character dimensions.
- [x] CV22-03 Discreet reachable cells, animated actual routes/PA and bounded action flash/spark/heal effects.
- [x] CV22-04 Preserve HUD organization; refine hover, text fitting, target-card occlusion and footer input protection.
- [x] CV22-05 Native four-environment/three-resolution captures, legacy/quality checks, 13 targeted tests and publication authorized by the user.

Evidence and reproduction: [Combat Visual 2.2](combat_visual_22.md).

## Combat feedback and interior vehicles (November 17, 2026)

- [x] CFI-01 Prioritize out-of-range feedback with actual distance/range, consistently in the target card and click message; describe LOS blockers as obstacles.
- [x] CFI-02 Omit all interior arrival/decorative vehicles and enemy vehicle combat units at encounter generation; retain exterior vehicles and interior power armor.
- [x] CFI-03 Real-scene regression for feedback, unchanged rejected-shot AP/HP, interior catalogue generation and power-armor support.

Evidence: [Combat Visual 2.1 corrections](combat_visual_21.md#combat-feedback-and-interior-vehicles).

## Combat Visual 2.1 (November 17, 2026)

- [x] CV21-01 Replace fabricated stretched wall extrusions with source-aligned painted cutouts and calibrated isometric projection.
- [x] CV21-02 Enlarge visible bodies to 70% tile width, preserve sprite proportions/sole anchoring and all-unit occlusion.
- [x] CV21-03 Responsive squad framing, closer cursor-anchored zoom and exact tactical picking.
- [x] CV21-04 Map-sampled local lighting, tactical indicators and animated HUD accents, preserving quality/legacy controls.
- [x] CV21-05 Complete-catalogue geometry/rules regression and real Godot captures across four environments and three resolutions.

Evidence: [Combat Visual 2.1](combat_visual_21.md).

## Squad Command UI 2.0 (November 17, 2026)

- [x] SCUI-01 Dedicated responsive three-column Arcade command deck, shared holographic typography/panels and illustrated equipment/vector resources.
- [x] SCUI-02 Real portrait roster, readiness and squad selection, equipment cycling, attribute controls and complete agent-sheet routes.
- [x] SCUI-03 Dynamic mission artwork/intelligence and all downtime activities, localized chrome and accessible text-size adaptations.
- [x] SCUI-04 Eleven icon commands, settings/World Map return routes, keyboard/paging, original save/load/recruit/remove handlers and no hidden legacy hit targets.
- [x] SCUI-05 Real 720p/941p/1080p/1440p captures, native interaction/regression validation and documented visual comparison; push/merge authorized by the user.

Evidence and reproduction: [Squad Command UI 2.0](squad_command_2.md).

## Always-visible unit outlines (November 17, 2026)

- [x] OUTLINE-01 Clear cyan outlines on all living allies and red outlines on all living enemies, with stronger selection emphasis.
- [x] OUTLINE-02 Native pixel checks for unselected/untargeted units and updated real capture/documentation.

## Reference-based unit presentation (November 17, 2026)

- [x] UREF-01 Solid bodies, state-dependent cyan/red silhouette emphasis, grounded selection and visible-body targeting brackets.
- [x] UREF-02 Enemy-linked portrait card with actual combat values, responsive placement, camera tracking and click-through prevention.
- [x] UREF-03 Real movement/targeting captures and native presentation/interaction regression coverage; existing scale and rules preserved.

Evidence: [unit reference presentation](tactical_reference.md#reference-based-ally-and-enemy-presentation).

## Tactical agent visibility (November 17, 2026)

- [x] VIS-01 Isolated character material: solid living bodies, brighter art and screen-sized silhouette contour on static/animated units.
- [x] VIS-02 Real framebuffer tests for opacity, lighting, transparent margins and animation parity; market movement and launch regressions.
- [x] VIS-03 Documented actual before/after captures and preserved tactical geometry.

Evidence: [agent visibility](tactical_reference.md#agent-visibility-on-detailed-terrain).

## World Map Visual 2.0 and reference combat framing (November 17, 2026)

- [x] WMV2-01 Reusable, cached holographic beacons for every combat/narrative mission, category colors and hover/selection animations.
- [x] WMV2-02 Collision-aware cartouches and selected briefing connection; original map, cities and legends preserved.
- [x] WMV2-03 Readable dynamic, scrollable briefing and existing mission/squad/navigation routes preserved across resolutions.
- [x] WMV2-04 Reference initial/maximum combat zoom and +10% token presentation without changing tactical geometry.
- [x] WMV2-05 Real Arcade/Godot captures, interaction/runtime regression tests and documentation; publication authorized by the user.

Evidence and reproduction: [World Map Visual 2.0](world_map_visual_2.md) and
[combat reference](tactical_reference.md).


## Release 1.0 — Finishable Campaign (active November 2026)

Authoritative scope and release gates: [`docs/release_plan.md`](release_plan.md).
This batch is intentionally limited to five tasks.

- [x] RELEASE-01 Serialisable campaign-ending state and deterministic outcome evaluator. (completed November 12, 2026)
- [x] RELEASE-02 Fifteen authored story missions, reachable Act V finale trigger, idempotent mission completion, and resolved-campaign tick guard. (completed November 12, 2026)
- [x] RELEASE-03 Ending presentation with world consequences and named agent epilogues. (completed November 12, 2026)
- [x] RELEASE-04 Save migration, round-trip, finale, and full-campaign smoke tests. (completed November 12, 2026)
- [x] RELEASE-05 Player-facing progression/release documentation and canonical test gate: 427 tests plus 8 subtests passing. (completed November 12, 2026)

Engine decision: retain Python/Arcade as the release authority and keep Godot as
an optional tactical presentation client until a complete versioned result
round trip is proven. A full migration is not part of the 1.0 scope.

## Release 1.0 — Strategic Management Pass (completed November 2026)

- [x] MGMT-01 Read-only weekly forecast for income, upkeep, readiness, district pressure, and urgent events.
- [x] MGMT-02 Three mutually exclusive weekly directives composed from existing funds, city pressure, agents, and strategic resources.
- [x] MGMT-03 Persistent directive state with old-save compatibility and one-choice-per-week enforcement.
- [x] MGMT-04 Command-room presentation with explicit costs, benefits, drawbacks, lock state, threat tier, and event deadline.
- [x] MGMT-05 Focused/full regression coverage plus management documentation and backlog update.

Design decision: replace the command room's shallow repeated allocation buttons
with one forecasted weekly commitment. Research, city investment, recruitment,
equipment, and assets remain in their dedicated rooms; command now answers the
more interesting question: what does the corporation prioritize this week?

## Release 1.0 — Tactical Identity Pass (completed November 2026)

- [x] TACT-01 Six readable doctrine families for Hungry packs, mutants, raiders, corporate strike teams, Three Sevens, and Novatek hybrids.
- [x] TACT-02 Doctrine-driven target scoring, cover/flank/objective biases, inspectable action reasons, and non-stacking commander auras.
- [x] TACT-03 Deterministic next-action intent prediction derived from the same doctrine used by the AI.
- [x] TACT-04 World-space HUD intent badges and target lines for visible enemies during the player turn.
- [x] TACT-05 Focused/full regression coverage plus tactical documentation and backlog update.

Design decision: enemy factions differ through priorities the player can read and
counter, not hidden accuracy bonuses. Intent telegraphs expose the likely action
without guaranteeing hit results, preserving uncertainty while enabling plans.

## Wave 5 — Gameplay Depth, Spectacle & Mission Variety (completed May 2026)

- [x] BATTLE-W5A2 AI target scoring: enemies now pick the most dangerous/weakest target instead of always attacking index 0.
- [x] BATTLE-W5A3 Narrative debrief: tone-coloured lines from `DebriefReport.lines` displayed in the debrief right panel.
- [x] BATTLE-W5B1 Mission intro: 2-second scan-line + title fade-in overlay on battle start.
- [x] BATTLE-W5B2 Critical hits: 12% chance, double damage, "CRITICAL!" popup, extra shake + white flash.
- [x] BATTLE-W5B3 XP floats: "+50 XP" text popup above the killing unit on each kill.
- [x] BATTLE-W5B4 Ambient atmosphere: scanlines, neon edge glow, rain particles on rain/fog maps, blackout darkening.
- [x] BATTLE-W5C1 Defend objective: hold N turns mechanic; enemy breach → defeat; countdown in turn log.
- [x] BATTLE-W5C2 Assassination objective: pulsing red diamond over high-value target; instant win on kill.
- [x] BATTLE-W5D1 Agent promotion view: sequenced level-up screen (portrait + level badge + stat gains) between battle and debrief.
- [x] BATTLE-W5D2 Morale cascade: 30% chance each surviving agent becomes SUPPRESSED when an ally is KIA.

## Wave 6 — Campaign Coherence, Mission Flow & CyberCity Identity (planned)

This wave turns existing systems into a coherent playable campaign loop.

### Phase 1 — Complete the Core Mission Loop

- [x] MISSION-FLOW-01 Mission Briefing Screen: Created a full mission briefing screen before battle launch showing mission title, objective, target faction, district, risk level, expected stress band, emotional impact, complications, map thumbnail, squad roster, selected support assets, reward preview, and clear DEPLOY / ABORT actions. Added regression coverage for the required briefing fields. (completed June 20, 2026)
- [x] MISSION-FLOW-02 Pre-battle Deployment Phase: Added a deployment mode before combat starts; shows the deployment zone, allows repositioning selected agents and support assets, hides enemies until battle begins, and starts combat only after player confirms deployment. Added regression coverage for deployment gating, hidden enemies, and support asset repositioning. (completed June 20, 2026)
- [x] MISSION-FLOW-03 Enhanced Post-battle Debrief: Created a stronger post-battle debrief screen showing objective result, victory/defeat, rewards, per-agent kills/damage/stress/injuries/XP, triggered complications, faction changes, district changes, narrative consequence lines, and continue button back to ManagementView. Added regression coverage for the required debrief summary fields. (completed June 20, 2026)
- [x] MISSION-FLOW-04 Consequence Summary Panel: After mission resolution, display a compact consequence panel summarizing changes to city pressure, faction hostility/influence/legitimacy, tags gained, agent scars, rewards, unavailable missions, intel unlocks, and campaign state changes. Added regression coverage for consequence summary lines. (completed June 20, 2026)
- [x] MISSION-FLOW-05 End-to-end Mission Flow Regression: Added regression coverage for mission selection -> launch -> Arcade fallback after Godot handoff unavailability -> mission resolution -> debrief/consequences -> return to management. (completed June 20, 2026)

### Phase 2 — Make CyberCity 2085 Identity Visible

- [x] LORE-01 Expand Core Faction Set: Added first-class faction/content entries for Starvers, Three Sevens, Pharmacorp, Novatek, raiders, mutants, corporate security, hidden AI factions, and local city factions while keeping the current vertical slice faction factory compatible. Added regression coverage for required names, categories, and hidden-AI omission. (completed June 23, 2026)
- [x] LORE-02 Starvers / Hungry Tide Integration: Made the Hungry Tide visible in the Intel/Global Scenario UI, showing its progress, threat level, affected regions, expected New York impact, and consequences if ignored. Added regression coverage for Hungry Tide summary states. (completed June 20, 2026)
- [x] LORE-03 Three Sevens Campaign Presence: Strengthened Three Sevens as a campaign antagonist through visible story mission hooks, intel fragments, event hooks, special enemy themes, propaganda, Warsaw references, and late-campaign escalation in the Global Scenario UI. Added regression coverage for Three Sevens campaign presence. (completed June 20, 2026)
- [x] LORE-04 Pharmacorp Cure Thread: Added mission, intel, and event hooks around Pharmacorp, the hidden P-77 cure, cured Starvers, moral ambiguity, containment failures, and black-market medical choices. Added Intel-room summary coverage for the thread. (completed June 23, 2026)
- [x] LORE-05 Novatek Experiment Thread: Added mission, intel, and event hooks around Novatek experiments, cyborg-Starver hybrids, mutant escalation, failed containment sites, and a `novatek_hybrid` special enemy theme. Added regression coverage for the thread summary and enemy-theme routing. (completed June 23, 2026)
- [x] LORE-06 Hidden AI Conspiracy Thread: Added a gated late-act Intel-room summary for two hidden AI factions: Preservationist AIs trying to protect humanity/creators and Exterminator AIs seeking human extinction. The summary stays hidden before Act IV and links late-act intel and event hooks. (completed June 23, 2026)

### Phase 3 — Global Scenario & Intel Room

- [x] CAMPAIGN-UI-01 Global Scenario Panel: Expanded the Intel room panel to display current act, act title, act progress, Hungry Tide percentage, New York status, Warsaw status, discovered intel count, major known threats, and unresolved global events. Added regression coverage for the Global Scenario summary. (completed June 20, 2026)
- [x] CAMPAIGN-UI-02 Intel Fragment Browser: Added a readable Intel-room browser for fragments grouped by act, source, and faction; it distinguishes known and locked entries and shows lore excerpts plus mechanical relevance. Added regression coverage for grouping and known/unknown rows. (completed June 23, 2026)
- [x] CAMPAIGN-UI-03 World State Change Feed: Added a compact campaign feed that records major world changes such as New York siege escalation, Warsaw occupation, faction breakthroughs, AI hints, Starver tide milestones, and recent global intel log lines. Added regression coverage for the required feed categories. (completed June 23, 2026)
- [x] CAMPAIGN-UI-04 Act Transition Presentation: Expanded the act-advance overlay with act number, title, summary, newly revealed stakes, and immediate strategic consequences. Added regression coverage for the transition presentation contract. (completed June 23, 2026)

### Phase 4 — Agent Attachment & RPG Continuity

- [x] AGENT-RPG-01 Recovery Room Dialogues: Added daily recovery/support dialogue snippets between stressed, wounded, traumatized, scarred, or bonded agents and persisted the latest recovery beats for the narrative feed. Added regression coverage for recovery-room triggers and day-advance logging. (completed June 23, 2026)
- [x] AGENT-RPG-02 Relationship and Mentor Events: Mentor links and relationships now influence recovery dialogue pairing and produce event-log recovery bond lines with a small stress relief modifier. Added regression coverage for mentor-linked recovery bonuses. (completed June 23, 2026)
- [x] AGENT-RPG-03 Temporary Scar Presentation: Serious wounds and temporary scars are now visible through agent dossier lines, debrief consequence summaries, mission briefing readiness facts, and recovery/command-deck panel text. Added regression coverage for briefing and debrief scar titles. (completed June 23, 2026)
- [x] AGENT-RPG-04 Agent Nicknames and Reputation: Added deterministic post-mission reputation awards and first nickname assignment for standout events such as high kills, critical survival, civilian rescue, or traumatic failure. Awards appear in debrief data, event lines, agent dossiers, and saved agent payloads. Added regression coverage for award rules and serialization. (completed June 23, 2026)
- [x] AGENT-RPG-05 Personality-driven Mission Logs: Expanded personality modulation into mission debrief lines and high-stress reactions while preserving existing mission complication log modulation. Added regression coverage for trait-colored debrief text, secondary trait suffixes, and neutral fallback. (completed June 23, 2026)

### Phase 5 — Tactical Combat Readability and Feel

- [x] BATTLE-FEEL-01 Floating Damage / Healing / Miss Text: Added short-lived floating combat text for damage, healing, criticals, misses, suppression, and status changes. Added regression coverage for combat popup payloads. (completed June 20, 2026)
- [x] BATTLE-FEEL-02 Combat Log Side Panel: BattleView exposes the combat log during battle through a Tab-toggled side panel showing the latest events, backed by the existing modular combat log builders and new keyboard/HUD regressions. (completed June 23, 2026)
- [x] BATTLE-FEEL-03 Status Effects System: Added `status_effects` support for suppressed, bleeding, stunned, burning, contaminated, and panicked; turn start applies damage/AP effects and the HUD renders status badges. Added regression coverage for required statuses and turn-start effects. (completed June 20, 2026)
- [x] BATTLE-FEEL-04 Objective Marker Clarity: Objective markers now show the objective label, interaction prompt, progress text, and explicit success/failure condition metadata for non-elimination objectives. Added regression coverage for marker prompt/progress rendering and objective contracts. (completed June 23, 2026)
- [x] BATTLE-FEEL-05 Enemy AI Upgrade: Improved enemy AI with inspectable target scoring, cover-seeking decision reasons, flanking reposition preference against covered targets, commander aura AGI buffs, and containment/defend objective-pressure movement. Added focused regression coverage for each decision path. (completed June 23, 2026)
- [x] BATTLE-FEEL-06 In-battle Pause Menu: Escape opens an in-battle pause overlay with Resume, Settings, and Abandon actions where appropriate; Escape closes it again. Added HUD and BattleView keyboard regressions. (completed June 23, 2026)

### Phase 6 — Mission Objective Variety

- [x] OBJECTIVE-01 Extraction Objective: Extraction objectives now create a tactical WITNESS marker from both canonical and legacy safe-extraction mission types, requiring the squad to reach and secure the target before completion. Added regression coverage for alias routing and interaction prompts. (completed June 23, 2026)
- [x] OBJECTIVE-02 Sabotage Objective: Sabotage objectives now create a tactical RELAY marker from both canonical and legacy sabotage-window mission types, with explicit plant/hack prompt, success condition, and wipe-before-arm failure condition. Added regression coverage for alias routing and completion. (completed June 23, 2026)
- [x] OBJECTIVE-03 Data Theft Objective: Data-theft objectives now create a tactical CACHE marker from both canonical and legacy detour mission types and require two interaction turns before completion. Added regression coverage for multi-turn progress and completion text. (completed June 23, 2026)
- [x] OBJECTIVE-04 Containment Objective: Added a containment objective type with a BREACH LINE marker, explicit hold prompt, success/failure metadata, and a battle failure check when enemies cross the configured threshold. Added regression coverage for breach detection. (completed June 23, 2026)
- [x] OBJECTIVE-05 Civilian Rescue Objective: Added a civilian-rescue objective type with multi-group rescue progress, sequential marker positions, readable mission-board label, and completion after three extracted groups. Added regression coverage for multi-group progress. (completed June 23, 2026)
- [x] OBJECTIVE-06 Recon / Scan Objective: Added a recon-scan objective type with sequential scan markers, readable mission-board label, and completion after three scan points so missions can win without eliminating all enemies. Added regression coverage for scan-point advancement. (completed June 23, 2026)

### Phase 7 — Architecture and Maintainability

- [x] ARCH-01 GameState Domain Split Plan: Documented a safe incremental plan in `docs/architecture/gamestate_domain_split.md` to reduce `GameState` god-object risk by moving behavior into domain services while keeping save compatibility. (completed June 20, 2026)
- [x] ARCH-02 Extract Campaign Service: Added `game/campaign/service.py` as the stable campaign progression boundary while retaining `GameState` as the save-compatible state root. (completed November 13, 2026)
- [x] ARCH-03 Extract Mission Flow Service: Added `game/missions/flow.py` as the stable board/launch/objective/reward/resolution boundary and migrated release-path callers while preserving the legacy facade. (completed November 13, 2026)
- [x] ARCH-04 Keep UI Code in `game/ui/screens/`: Added an architecture contract proving management, map, briefing, debrief, and ending views remain in `game/ui/screens/`; the legacy battle shell remains an explicit compatibility path. (completed November 13, 2026)
- [x] ARCH-05 Save Migration Tests: Added legacy-payload defaults plus round-trip coverage for campaign state, intel, scars, selected assets, faction tags, and mission board state. (completed November 13, 2026)
- [x] ARCH-06 Godot Handoff Contract Tests: Added a versioned validator for campaign, mission, map, squad, support assets, tactical actions, and schema version; invalid handoffs are rejected before writing. (completed November 13, 2026)

### Recommended implementation order

1. MISSION-FLOW-01 Mission Briefing Screen
2. MISSION-FLOW-03 Enhanced Post-battle Debrief
3. MISSION-FLOW-04 Consequence Summary Panel
4. CAMPAIGN-UI-01 Global Scenario Panel
5. LORE-02 Starvers / Hungry Tide Integration
6. LORE-03 Three Sevens Campaign Presence
7. MISSION-FLOW-02 Pre-battle Deployment Phase
8. BATTLE-FEEL-01 Floating Damage / Healing / Miss Text
9. BATTLE-FEEL-03 Status Effects System
10. ARCH-01 GameState Domain Split Plan

Design intent:
CyberCity2085 should not simply gain more isolated features. The goal of Wave 6 is to make the existing systems form a readable emotional loop: strategic choice, mission briefing, squad preparation, tactical action, debrief, visible consequences, and world escalation.

## Mission View Professional Upgrade — Planned

Three-phase plan to bring the battle/mission view to professional tactical-RPG standard. Tasks are tracked in `tools/docs/generate_docs.py` (BATTLE-* entries) and will be promoted to the roadmap on next generation run.

### Phase 1 — Visual Polish & In-Battle UX

- [x] BATTLE-P01 Camera pan: Shift+arrows now pan within overscanned map bounds and Home focuses the active unit while the HUD stays screen-anchored. (completed November 13, 2026)
- [x] BATTLE-P02 Floating damage numbers: short-lived text sprites above hit units (`-N` red, `+N HP` green, `MISS` grey, status labels); float 40 px upward, fade quickly; separate `damage_popups` list in BattleView. (completed June 20, 2026)
- [x] BATTLE-P03 Action bar icon pass: Added distinct code-drawn icons for move, fire, melee, psi, aid, missiles, overwatch, defend, and end turn without new asset dependencies. (completed November 13, 2026)
- [x] BATTLE-P04 In-battle pause menu: Escape key opens the in-battle Resume/Settings/Abandon overlay and Escape closes it again; covered by HUD and BattleView keyboard regressions. (completed June 23, 2026)
- [x] BATTLE-P05 Combat log side panel: Existing `combat_log_panel.py` functionality is player-accessible through the BattleView Tab-toggle side column with latest-event display and regression coverage. (completed June 23, 2026)

### Phase 2 — Full Mission Arc

- [x] BATTLE-A01 Mission Briefing Screen: `MissionBriefingView` now sits between the world-map mission selector and BattleView/Godot handoff, showing mission name/objectives/intel/map thumbnail/squad roster/support assets/emotional impact/stress/reward preview with DEPLOY or ABORT actions. (completed June 20, 2026)
- [x] BATTLE-A02 Pre-battle Deployment Phase: deployment-mode state in BattleView before turn 1 with highlighted deployment zone, movable agent/support asset sprites, DEPLOYMENT phase banner, Enter to begin, and enemy units hidden until battle starts. (completed June 20, 2026)
- [x] BATTLE-A03 Enhanced Post-battle Debrief: `battle_debrief_view.py` now shows per-agent damage/kills/stress/injuries/XP plus objectives, rewards, triggered complications, faction/district changes, narrative consequence lines, and CONTINUE routing back to management. (completed June 20, 2026)

### Phase 3 — Gameplay Depth

- [x] BATTLE-G01 Terrain pathfinding: reduced to one shared tactical movement rule in `game/combat/movement.py`; BattleView deployment/keyboard movement and enemy AI now use the same terrain + occupancy checks. (completed June 7, 2026)
- [x] BATTLE-G02 Enhanced enemy AI: Enemy AI now covers target scoring, cover-seeking, flanking preference using `cover_system.py`, commander subtype AGI buffs for adjacent units, and objective-pressure movement for defensive missions. (completed June 23, 2026)
- [x] BATTLE-G03 Dynamic mid-battle events: added a render-independent `game/combat/events.py` layer for complication-triggered reinforcements and blackout, with `CombatEngine` returning descriptive results for `BattleView` to translate into sprites, sound, screen shake, logs, and fog changes. (completed June 7, 2026)
- [x] BATTLE-G04 Status effects: `Unit.status_effects` now covers suppressed, bleeding, stunned, burning, contaminated, and panicked with turn-start effects and HUD badges on unit labels. (completed June 20, 2026)

---

## Gameplay systems explicit status

- [x] BATTLE-UI-GODOT Combat mission UI handoff: mission briefing now exports selected mission/squad/map state to `runtime/godot_combat/mission_handoff.json`, resolves the project and handoff paths before launch so Godot reads the written payload, uses the in-app Settings screen file browser path before environment variables, persists that executable path immediately after selection, and the dedicated `godot/combat_missions_ui` project now renders a live tactical HUD that stays visually close to the older mission combat screen with a battlefield grid, deployed agent list, and right-side action deck when Godot is available, while still falling back to the Arcade battle view when no Godot executable is configured. Movement stays free-form in this slice; no blocking layer is included. (completed June 7, 2026)
- [x] BATTLE-UI-GODOT-ASSETS Support asset deployment in Godot UI: selected robots and power armor from `support_assets` now become player-side Godot combat units after the selected squad, with asset actions, HP, defense, initiative, and robot scale carried through the handoff. (completed June 13, 2026)
- [x] UI-59 Tactical move highlight compactness: movement range overlays now render at half-size in both the Arcade battle HUD and the Godot battlefield, making the preview less visually dominant without changing AP cost or pathing rules. (completed June 11, 2026)
- [x] UI-60 Godot move highlight density: Godot movement previews keep the same half-size diamonds but anchor them to the active unit on a tighter preview lattice, removing the wide blank gutters from the screenshot without changing AP cost, reachable cells, or click targets. (completed June 11, 2026)
- [x] BATTLE-ENG1 Combat engine package: added `game/combat/` as a pure tactical state/transition boundary and wired `BattleView` through it for turn/AP checks. (completed Jun 7, 2026)
- [x] UI-51 Combat movement unrestricted: removed terrain and occupancy gating from the battle window so player and enemy moves are no longer blocked by path rules inside combat. (completed May 28, 2026)
- [x] UI-50 Battle map walkability masks: battle terrain now prefers explicit `*.walkable.png` sidecars instead of reading movement from the art directly, with a small generator tool so shipped maps can keep an editable collision layer. (completed May 28, 2026)
- [x] UI-49 Terrain classifier correction: replaced the battle map brightness-only walkability guess with a brightness-plus-texture score so open ground and blocked objects no longer get treated the same just because they share similar lighting. (completed May 28, 2026)
- [x] UI-48 Combat movement debug tint: temporarily color blocked movement tiles in a distinct red debug overlay across the whole battlefield, so terrain and occupancy path restrictions are visible everywhere while diagnosing path blocking. (completed May 28, 2026)
- [x] UI-47 Battle HUD top bar stack: moved the contextual shortcut banner and the aftermath feedback strip to the top of the window, centering both lines, and increased their label size so tactical hints read as a single stacked HUD cluster instead of drifting over the map. (completed May 28, 2026)
- [x] UI-46 Battle HUD shortcut banner center: centered the top help text banner so the active shortcut line reads from the middle of the window instead of hugging the left edge. (completed May 28, 2026)
- [x] UI-45 Battle HUD active-unit panel dock: moved the lower-left portrait/stats card down to the bottom edge so the active agent readout anchors to the HUD base instead of floating above the portrait strip. (completed May 28, 2026)
- [x] UI-44 Agent and asset portrait expansion: added 50 new legacy agent portraits plus 50 new asset portraits split across power armor and robot pools, and routed the UI to use the full expanded sets so agents and spec-ops assets stop repeating the same faces. (completed May 28, 2026)
- [x] UI-43 Legacy agent portrait expansion: added 50 new generic agent headshots in the original agent_01..agent_24 cyberpunk style, now extending the legacy fallback pool through agent_74 so the oldest roster routes still have fresh faces. (completed May 27, 2026)
- [x] UI-42 Agent sheet spacing pass: the full dossier now gives the readiness stats a calmer two-row layout, separates the recovery/status lines from the stress meter, lowers the stress bar itself, and moves the skill training control into a full-width banner so the sheet no longer feels cramped. (updated May 27, 2026)
- [x] UI-40 Recruit chooser modal: the recruit flow now opens a dedicated recruitment window with 6-9 randomized candidates, each showing portrait-led profiles, price tags, stat previews, skill ranks, background, and advantages so the roster choice reads like a proper RPG hiring screen. (completed May 27, 2026)
- [x] UI-41 Portrait pool expansion: agent portrait routing now splits into 50 female, 50 male, and 50 robot portraits so recruitment and hangar cards stop repeating the same faces. (completed May 27, 2026)
- [x] UI-38 Double-click agent card opens full character sheet in Squad room: added a dedicated full-sheet modal (attributes, core skills, derived stats, and loadout snapshot) while preserving single-click deploy selection; ESC closes the modal. (completed May 27, 2026)
- [x] UI-39 Agent sheet modal polish: the full agent sheet now opens as a topmost portrait-led dossier with stat-card spending, skill-training controls, and a stronger RPG layout so point allocation reads like a real character sheet. (completed May 27, 2026)
- [x] AGENT-09 Agent sheet visibilité in-game: le panneau Agent Barracks affiche désormais une ligne "Sheet" compacte (STR/AGI/PSI, Firearms/Tactics, Aim/Resolve) par agent, pour rendre les données de fiche enfin actionnables pendant la sélection d'escouade; test UI mis à jour pour verrouiller ce rendu. (completed May 26, 2026)
- [x] AGENT-08 Level-up choice model in RPG armory flow: added Option A (+1 attribute, capped) and Option B (+2 skill ranks split across allowed skills, capped), surfaced projected derived-stat deltas directly in room action labels before click confirm, and covered with RPG view regression tests. (completed May 26, 2026)
- [x] AGENT-07 Agent sheet calculations extraction: added pure `game/agents/sheet_calculations.py` (`compute_derived_stats`, `skill_total`) with documented integer-friendly formulas, refactored combat/readiness/stress entry points to consume shared sheet math instead of scattered inline arithmetic, and added regression tests for totals + stress-state penalties. (completed May 26, 2026)

- [x] AGENT-06 Agent sheet schema defaults: added modular `game/agents/sheet_schema.py` with typed attributes/skills/derived-stat builders, wired defaults into recruitment/character constructors, and backfilled legacy save payloads during `Character.from_dict`; added regression tests for default creation + migration safety. (completed May 26, 2026)

- [x] UI-37 Terrain sampler spawn clearance: adaptive map walkability now relaxes overly dark maps and keeps a small walkable halo around forced unit spawns so whole squads are not trapped by generated obstacles. (completed May 25, 2026)

- [x] UI-36 Hide fogged enemies from target selection: battle target acquisition now requires visibility as well as range, and the confirm step refuses stale hidden targets so agents cannot aim or attack unseen enemies. (completed May 25, 2026)

- [x] UI-35 Display-screen selector in settings: added a monitor picker to `SettingsView` so players can choose which screen the game uses, with persistence in `saves/settings.json`, fullscreen apply support, and windowed positioning on the selected display. (completed May 25, 2026)
- [x] UI-52 Text size setting in settings: added a global text size selector with small, medium, and large presets so players can scale UI readability from the settings screen, with persistence in `saves/settings.json`, runtime application at startup, and a stronger large preset for readability. (completed May 30, 2026)
- [x] UI-53 Themed enemy asset wave: added themed enemy portrait and combat-token families for starvers, mutants, raiders, cyber samurai, and corp 37 variants, including robot and power-armor variants, with mission and battle routing wired to the new theme keys. (completed May 30, 2026)
- [x] UI-54 Battle map catalog and token scale: generated 50 real city battle maps from the current map textures, kept the original map set as the wasteland pool, and scaled battle tokens to 1.5x for better readability. (completed May 30, 2026)
- [x] UI-55 Mission map environment routing: mission briefing thumbnails and battle setup now pull from the inferred city or wasteland pool inside `assets/maps`, so outside-city missions do not preview or launch on city maps and vice versa. (completed May 31, 2026)
- [x] UI-56 Mission token sizing pass: non-robot mission tokens now render at half the base battle scale while robot tokens keep the full-size silhouette, so human and organic units read smaller without shrinking machine assets. (completed May 31, 2026)
- [x] UI-57 Mission selection world map: the squad mission panel now opens a dedicated full-screen selector using `assets/worldmap/Player_World_Map_1778155726161.png`, so next missions are chosen from pins on the world map and then launched from that selector. (completed May 31, 2026)
- [x] UI-58 Mission selection world map layout pass: the selector now gives the map almost the whole screen and collapses mission briefing into a floating card with separate header rows, English summary lines, and legacy French briefing text normalization instead of a fixed right-side panel, keeping the tactical map readable at a glance. (completed June 6, 2026)

- [x] UI-34 Guard invalid rectangle draw bounds in squad mission panel: `_rect` now skips impossible LRBT coordinates (`left >= right` or `bottom >= top`) to avoid `arcade.draw_lrbt_rectangle_filled` runtime crashes during dynamic panel layout compression, with a focused regression test in management hub UI tests. (completed May 25, 2026)

- [x] UI-33 Action aftermath HUD slot: ajout d'une ligne temporaire causale après move/skill/tir (`DMG`, `STATUT`, `SUPPRESSION`) affichée dans une zone fixe du HUD pour éviter le clutter visuel, avec timer court et tests dédiés. (completed May 25, 2026)

- funds: **functional**
- calendar: **functional**
- research: **in progress**
- events: **functional**
- equipment: **in progress**
- stress: **functional**
- recovery: **functional**
- faction rewards: **functional**
- aftermath: **functional**
- mission generation: **functional**
- battle objectives: **functional**
- blocked action reasons UI: **in progress**
- static game-flow regression tests: **in progress**

Status vocabulary: `not started`, `in progress`, `functional`, `polished`.

- [x] BATTLE-21 Stabiliser la rÃ©solution de fin de mission: correction de la sÃ©lection du leader via `selected_agent_names` (plus d'accÃ¨s Ã  `GameState.selected_agents`) et garde-fou HUD quand `active_index` sort de la plage aprÃ¨s pertes d'unitÃ©s; couverture test ajoutÃ©e. (completed May 22, 2026)
- [x] UI-20 Fix mission-screen return path + save slots: added direct navigation back to Corp/City from squad mission UI, introduced 5 explicit save slots (`saves/slot_1.json` to `slot_5.json`) with room actions to pick slot before Save/Load, and wired Save/Load actions to the selected slot with regression tests for slot bounds. (completed May 22, 2026)
- [x] UI-21 Fix save-slot startup NameError: imported `SaveSystemResult` in `game/views.py` so save/load action helpers keep their typed return signatures at import time, and added regression check `tests/ui/test_views_imports.py`. (completed May 22, 2026)
- [x] UI-19 Fix expanded-room Save/Load discoverability: added explicit `Save game` and `Load game` room actions across corp/city/squad rooms, raised button baseline to keep labels visible, wired click handlers to `SaveSystem`, and added regression coverage for action availability + label-safe placement. (completed May 22, 2026)
- [x] UI-17 Contrat de layouts 4 zones: templates `OverviewLayout`/`DecisionLayout`/`RosterLayout`/`TacticalLayout` dans `game/ui/layouts/screen_templates.py`, mission board enrichi (risque, durÃ©e, coÃ»t, impact Ã©motionnel, consÃ©quence + recommended action), recommandations contextualisÃ©es en Ã©crans de gestion, et tests de contrat `tests/ui/test_screen_layout_contracts.py`. (completed May 22, 2026)
- [x] UI-16 Migration UI modulaire (phase 1): crÃ©ation des sous-rÃ©pertoires `screens/command_center|command_deck|facility|battle_hud`, `components/cards|lists|agent|shared`, `layouts/grid|split|overlays`, `navigation/focus|input`, `feedback/toast|dialog|banner`; extraction initiale `command_deck` vers `game/ui/screens/command_deck/layout.py`; wrappers de compatibilitÃ© maintenus; mutualisation badge upgrade + rendu cartes agents via composants dÃ©diÃ©s. (completed May 22, 2026)
- [x] UI-15 Foundation design-system split: crÃ©ation `theme/spacing.py`, `theme/elevation.py`, `theme/radii.py`, normalisation des couleurs sÃ©mantiques, ajout de `game/ui/components/foundation/` (Panel/Button/Badge/Divider/ProgressBar/Tooltip), rÃ¨gle progressive anti-hardcode sur `game/ui/screens/`, docs design-system et tests dÃ©diÃ©s. (completed May 22, 2026)
- [x] UI-14 Arborescence Ã©crans UI incrÃ©mentale: crÃ©ation de `game/ui/screens/`, dÃ©placement progressif des modules de vue (`command_center`, `dashboard`, `facility`, `mission_board`, `research_lab`) avec wrappers de compatibilitÃ© temporaires dans `game/ui/`, et test de non-rÃ©gression d'imports `tests/ui/test_screen_wrappers.py`. (completed May 22, 2026)
- [x] UI-11 Feedback system modulaire: crÃ©ation de `game/ui/feedback/` (`toast_center.py`, `confirm_dialog.py`, `error_banner.py`), standardisation des messages `Action/Result/Impact/Next`, confirmations pour actions coÃ»teuses/irrÃ©versibles (mission risquÃ©e, dÃ©penses, load), et tests de rendu/dispatch `tests/ui/test_feedback_system.py`.
- [x] UI-12 Fix room-action pulse helper import in graphical panels: `draw_action_button`/`draw_close_button` now resolve `pulse_from_elapsed` from `game/ui/theme/motion.py`, with a regression test to keep expanded-room buttons rendering safely. (completed May 22, 2026)
- [x] UI-18 Fix Next Step research loop: guidance now recognizes active/completed research momentum (not only unlock flags), preventing the "Start a research project" loop after starting multiple projects; covered by regression in `tests/test_next_action_guidance.py`. (completed May 22, 2026)
- [x] UI-22 Refresh title-screen background art: swapped the start screen to a new widescreen corporate skyline image with a cleaner center frame for the logo and menu, keeping the same cyberpunk tower mood as the rest of the game. (completed May 23, 2026)
- [x] UI-23 Research UI tree presentation: research lab summary now renders available projects as a compact dependency tree (roots + child branches) so players can read progression paths at a glance; kept button actions unchanged and covered by research UI tests. (completed May 23, 2026)
- [x] UI-24 Fix research tree state visibility: research lab now renders a compact stateful tree showing completed (âœ“), active (â–¶), and currently available (â—‹) projects so selecting research immediately reveals prior and next branch context; added regression coverage in research management tests. (completed May 23, 2026)
- [x] UI-25 Show all available research branches: removed research-lab tree clipping so the panel no longer collapses with an ellipsis and now lists every currently available branch line; added regression coverage. (completed May 23, 2026)
- [x] UI-26 Split squad UI transition logic into dedicated controllers (`mission_controller`, `room_actions_controller`, `focus_controller`), keeping `views.py` orchestration-only for input/render bindings; added targeted controller unit tests and architecture doc. (completed May 24, 2026)
- [x] UI-27 Action panel combat preview: added min/max damage, estimated hit/crit, and line-of-fire/friendly-fire warning in tactical action deck using shared combat preview helpers wired to the existing combat resolution inputs; added regression tests. (completed May 25, 2026)
- [x] UI-28 Initiative timeline tactique: ajout d'un composant dédié `game/ui/components/combat/initiative_timeline.py` affichant les 8 prochaines activations, branché à la logique de tour actuelle (source initiative via AGI) avec surlignage de l'unité active et indicateur THREAT pour ennemis à fort impact (`sniper`/`elite`/`commander`); tests dédiés ajoutés. (completed May 25, 2026)
- [x] UI-29 Combat HUD contextual shortcuts: added a tactical shortcuts banner that adapts hints for keyboard/mouse vs controller-like inputs, plus a soft confirmation gate for the irreversible `end_turn` action to prevent accidental turn lock; covered with battle HUD regression tests. (completed May 25, 2026)
- [x] UI-30 Combat log panel modulaire: ajout de `game/ui/components/combat/combat_log_panel.py` avec filtres par type (combat/system/emotional/stress), version HUD courte (latest-first) et version étendue toggle pour debug joueur; événements émotionnels/stress explicitement mis en avant; tests dédiés `tests/ui/test_combat_log_panel.py`. (completed May 25, 2026)
- [x] UI-31 Initiative timeline tactique: ajout d'un composant dédié `game/ui/components/combat/initiative_timeline.py` affichant les 8 prochaines activations, branché à la logique de tour actuelle (source initiative via AGI) avec surlignage de l'unité active et indicateur THREAT pour ennemis à fort impact (`sniper`/`elite`/`commander`); tests dédiés ajoutés. (completed May 25, 2026)
- [x] UI-32 End-screen debrief émotionnel: l'écran de fin affiche désormais 3 blocs narratifs ("Décision clé", "Risque pris", "Action héroïque") extraits du debrief de combat + états critiques, avec pont RPG explicite (stress, relations, progression agent) pour guider la phase management; rendu compact côté panneau debrief et couverture test enrichie. (completed May 25, 2026)
- [x] UI-32 Overwatch direction preview UX: sélection overwatch passe en mode visée avant validation, affiche ligne + cône de couverture de réaction, met en évidence les cases déclencheuses, et autorise la rotation avec ←/→ avant confirmation; couverture HUD ajoutée. (completed May 25, 2026)
TODO:

- [x] RESEARCH-03 3X-style branching research trees + power-armor pilot replacement in mission manifests: piloted agents are hidden from mission roster and represented by the suit unit; expanded compact research branches (weapons/armor/equipment/robots/power-armor/vehicles/psy) with corp budget and advanced gear progression; tests and gameplay doc updated. (completed May 23, 2026)
- [x] RESEARCH-04 Expand branch depth to at least 20 projects: added a third progression tier for each research branch (vehicles/weapons/armor/psy/equipment/robots/power-armor) for a total of 21 projects, while keeping the tree compact and prerequisite-driven; tests and status docs updated. (completed May 23, 2026)
- [x] UI-13 Feed narratif modulaire: crÃ©ation de `game/ui/widgets/narrative/` (`feed_list.py`, `feed_item.py`, `feed_filters.py`), prioritÃ© visuelle `agent`/`consequence` avant `system`/`base`, signaux UX (icÃ´ne, tonalitÃ©, timestamp relatif lisible), filtres rapides (All/Agents/Missions/Factions), et couverture tests ordre/clipping/filtres dans `tests/ui/test_narrative_feed_panel.py`. (completed May 22, 2026)
- [x] UI-10 Polish motion/audio: centralisation des timings/easings (`game/ui/theme/motion.py`), harmonisation transition room-expanded + sÃ©lection mission, micro-animations lÃ©gÃ¨res sur boutons, feedback audio optionnel (toggle `M`) pour actions majeures, checklist `docs/ui/polish-checklist.md`.
- [x] UI-09 Design system modulaire: sÃ©paration `theme/` (tokens/typography/colors), crÃ©ation de composants partagÃ©s `game/ui/components/`, remplacement des styles hardcodÃ©s critiques dans les Ã©crans de commande, documentation `docs/ui/design-system.md` + rÃ©fÃ©rence README, et validation par tests UI ciblÃ©s.
- [x] UI-08 Keyboard-first navigation/accessibility: modÃ¨le de focus commun (rooms/actions/missions), bandeau de hints contextuels par vue, paritÃ© souris/clavier sur actions room + sÃ©lection mission, aide interactive synthÃ©tique (toggle `H`), et tests `tests/ui/test_keyboard_navigation.py`.
- [x] UI-07 Notifications/confirmations: centre de notifications UI lÃ©ger, messages standardisÃ©s pour recrutement/allocation/mission/save-load, confirmation explicite des lancements risquÃ©s, transition de room harmonisÃ©e (durÃ©e/easing), et tests UI de non-rÃ©gression.
- [x] UI-06 AccessibilitÃ© UI: palette vÃ©rifiable (texte/fond/alerte), Ã©tats cliquables normal/hover/active/disabled/focus, indicateurs non chromatiques dans widgets, mode high-contrast via GameState, et tests ciblÃ©s.
- [x] UI-05 Tokeniser les rÃ¨gles visuelles (typo/espacements/opacitÃ©/z-order), appliquer la hiÃ©rarchie titre-section-mÃ©ta dans les room-expanded, et documenter les conventions UI.
- [x] Add full multi-view save/load system with slot-path support and user-facing status log messages
[x] Create mission UI
[x] Add city/corporate tactical command deck to RPG UI
[x] Redesign management and tactical UI shell for city/corporate XCOM2 mood
[x] Redo UI as corporate tower base instead of ship/skyline shell
[x] Add graphical corporate base backdrop image and room hotspots
[x] Replace text panels with clickable room expansion and icon actions
[x] Align clickable room hit zones to generated backdrop rooms
[x] Show cropped room art during room expansion
[x] Add room title, room info, bottom actions, and Esc close behavior
[x] Add labeled actions for black-ops recruitment, leveling, and mission launch
[x] Display the squad roster as graphical personalized agent cards
[x] Fix pending-upgrade roster card rendering
[x] Add click-select squad cards with generated portraits and point counters
[x] Create dedicated corporate funds ledger and show available funds in command UI
[x] Add strategic calendar with daily income, pending fallout, and recovery ticks
[x] Add compact agent equipment loadouts with primary, sidearm, armor, utility, psi focus, and special gear slots
[x] Add mission fund rewards with default post-mission allocation
[x] Add weekly recurring corporate funding tied to the strategic calendar
[x] Add mission duration days to mission templates, board UI, and calendar resolution
[x] Add small strategic event deck for corporate, mutant, Starvers, social, and political threats
[x] Add starter research management with timed funded projects and lab UI
[x] Add spec-ops robot and power-armor assets with deployment, combat conversion, and maintenance costs
[x] Add contextual battle action bar for selected unit combat choices
[x] Create Agent data model
[x] Create district data model
[x] Create mission generation system
[x] Create stress system
[x] Add mission debrief narrative module with GameState persistence and tests
[x] Add reusable squad morale widget (global + per-agent trend)

- [x] Add evacuation mission template focused on living-agent extraction with survival-first scoring, pressure-gated generation odds, and emotional-briefing metadata to reinforce attachment to squad outcomes over kill counts

Done:
- MISSION-02 [done]: Added `game/missions/evacuation.py` as a compact extraction-first mission module, including pressure-scaled constraints, survival-priority scoring, and UI briefing fields (risk/reward/emotional impact); integrated controlled spawn probability into mission generation and covered with dedicated tests. Design justification: emotional attachment is strongest when mission value is tied to who returns alive, not enemy body count.
- MISSION-01 [done]: Objective branches now use 3 compact phase templates (extraction, sabotage, data detour) with a testable evaluation API and UI-readable summaries.
- Recovery-room support dialogues: added `game/narrative/recovery_dialogues.py` with a small deterministic generator driven by stress threshold, affinity priority (same squad then complementary roles), and one-day anti-repetition memory persisted in `GameState.recovery_narrative_memory`; output remains render-neutral (`line` + metadata) to keep narrative modular and memorable without UI coupling.
- Mission narrative debrief API: added `game/narrative/debrief.py` with pure `DebriefLine`/`DebriefReport` data structures, deterministic emotional template mapping from stress/injury/recovery/outcome, post-mission integration in battle resolution, and persisted `latest_mission_debrief` on `GameState` for later UI consumption without view coupling.
- Corporate tower base UI: Corp, City, RPG, and Battle screens now share a
  stacked room cross-section, resource HUD slots, pressure meters, and bottom
  action bars inspired by XCOM2 command-room readability.
- Graphical command backdrop: screens now load `assets/ui/corporate_tower_base.png` and the room-based hub reads as a true tower cutaway instead of a text-heavy shell.
- Click-first rooms: the corporate tower hub opens command, city, squad, assets, research, and intel rooms directly from the painted backdrop, with expansion animation and icon-only actions.
- Image-aligned hit zones: room rectangles are normalized against
  `assets/ui/corporate_tower_base.png`, keeping clicks on the painted rooms
  across window sizes.
- Hub overlay cleanup: the animated room shell no longer paints the generic
  title/info layer over the legacy room renderers, so each room shows only its
  real room UI content.
- Legacy action strip cleanup: the old room-specific action buttons are
  suppressed in hub mode so the icon strip is the only interactive control
  layer in expanded rooms.
- Hub interaction refresh: restored the squad, assets, research, command, and
  city click regions after the tower migration, and widened the intel log and
  debrief text so it stays readable inside the room panels.
- Lower room crop alignment: `assets/ui/rooms/low_left.png` and
  `assets/ui/rooms/low_right.png` were recropped from the tower base so the
  expanded room art matches the painted lower rooms.
- Room crops: each visible base room has a crop in `assets/ui/rooms/`, and the
  expanded room animation renders that image before showing icon actions.
- Expanded room layout: the room title sits at the top, room-specific game info
  sits below it with reserved spacing, icon actions stay at bottom center, and
  Esc closes the room back to the base map.
- Labeled room actions: expanded-room buttons now explain the action textually,
  including Black Ops recruitment, agent stat leveling, and launch mission.
- Graphical roster: squad rooms display current agents as personalized cards
  with role colors, portrait marks, HP/stress bars, selection, recovery, and
  upgrade state; pending-upgrade pips now draw with valid Arcade coordinates.
- Squad card interaction: expanded squad rooms now distinguish the active agent
  from deployment selection, let card clicks choose the active agent, show
  remaining upgrade points, and use 24 generated portrait assets.
- Corporate funds ledger: the global game state now owns a small funds module
  tracking available cash, income, expenses, and transaction history for
  management decisions. Mission successes now add fund rewards through that
  ledger and automatically split payouts into agent morale, research,
  equipment, maintenance, and reserves.
- Strategic calendar: GameState now owns a small campaign calendar that advances
  after mission success/failure or manual command-deck orders, then ticks passive
  income, pending fallout review, weekly planning beats, and agent recovery.
- Weekly corporate funding: a small corporation finance model projects recurring
  stipends after city support, political pressure, and upkeep; crossing into a
  new strategic week deposits that funding through the funds ledger and displays
  the next payment date in corporate management rooms.
- Agent equipment loadouts: characters now reference modular loadouts with
  explicit weapon, armor, utility, psi focus, and special gear slots; combat
  setup reads those items for stat/action adjustments while the character model
  stays data-focused.
- City/corporate tactical command deck: RPG View has separate agent barracks,
  operations table, intel lab, and medbay/fallout panels over the tower base.
- Mission UI: RPG view mission board has selectable rows plus a selected-mission
  detail panel for launch pressure, fund rewards, complications, tags, and
  outcome stakes. Mission templates now carry `duration_days` (defaulting to
  one day), and the board shows that operation duration before launch.
- Mission generation system: mission board entries now regenerate once per strategic day from district pressure, with deterministic day seeds for readable planning and small risk/reward variations.
- Mission duration pacing: mission resolution advances the strategic calendar by
  the mission's `duration_days`, so existing generated missions consume one
  campaign day while later templates can opt into longer operations.
- Strategic events: calendar pressure can now surface unresolved command events
  across enemy corporation attacks, mutant invasions, Starvers outbreaks, social
  unrest, corporate politics, and city politics. Events expire if ignored, and
  response choices can touch funds, agent stress, faction hostility, city
  stability/unrest, and temporary mission availability.
- Research management: the Research Lab now offers one starter project per
  vehicle, weapon, armor, psy, equipment, robot, and power-armor category.
  Projects spend corporate funds up front, tick down with the strategic
  calendar, then apply small unlock flags and stat modifiers to GameState.
- Spec-ops assets: combat robots and power armor now have small data models for
  armor, hardpoints, missile capacity, pilot requirements, and maintenance.
  Deployment can include selected support assets beside selected agents, combat
  setup converts them into distinct Units, and the funds ledger can pay their
  upkeep/repair costs without making them the emotional center of the squad.
- Contextual battle action bar: the battle map now has a reusable selected-unit
  action deck that shows only sensible move, fire, melee, psi, first-aid,
  missile, defend, and end-turn options from pure combat action rules.

- Daily stress recovery now ticks from the strategic calendar: every day lowers
  agent stress by 1, while agents in medical recovery decompress by 2 and log
  visible command-room updates to keep emotional consequences readable.

- Squad morale widget + logic split: added `game/management/morale.py` for
  reusable aggregate morale computation (global score, trend delta, per-agent
  contributions with stable/declining/critical states) and
  `game/ui/widgets/squad_morale_panel.py` for compact render-neutral panel
  lines; RPG room info now consumes the same widget output instead of duplicating
  morale rendering logic.

- [x] Ajouter des rÃ©compenses narratives de faction post-mission (scope compact)
  - Nouveau module: `game/narrative/faction_rewards.py`.
  - RÃ¨gle: attribution uniquement en cas de succÃ¨s mission (`victory=True`), aucune attribution en Ã©chec total.
  - Nature des rÃ©compenses: retours narratifs courts (rumeur/contact/confiance), sans buff systÃ¨me.
  - Fallback: entrÃ©e neutre pour factions non mappÃ©es.
  - Persistance: journal dÃ©diÃ© `GameState.faction_reward_journal` sauvegardÃ©/chargÃ©.
  - Limite de scope: aucun nouveau systÃ¨me Ã©conomique/combat, seulement mÃ©moire narrative et event-log.

- [x] Improve command UI readability: increased typography scale and reduced panel opacity so backdrop art remains visible while text is easier to read.
- [x] UI correction pass: widened intel/debrief wrapping, lifted tactical HUD typography, restored squad roster flow into the room shell, and added readability regressions for title, hub, and battle UI surfaces.

Automation status:
- [done] Add roadmap next-steps generator script (`tools/docs/generate_docs.py`)
- [done] Add unit tests for generator stability/format (`tests/test_generate_docs.py`)
- [done] Generate and publish `## Next 20 Coding Steps` block in `docs/roadmap.md`

- [x] Add lightweight relational tracking contract (mentor links)
  - Field location: `Character.mentor_links` (dictionary keyed by other `agent_id`).
  - Payload per link: `{"agent_id": str, "bond_level": int>=0, "strategic_day": int>=0}`.
  - Invariants: one entry per counterpart, monotonic `bond_level`, monotonic `strategic_day`, no empty `agent_id`.
  - Lifecycle: seeded on recruitment (`game/recruitment.py`), evolved after mission progression (`game/agent_aftermath.py`), persisted by regular character serialization (`to_dict`/`from_dict`) used by save/load.

- [x] Relier les blessures graves Ã  des sÃ©quelles narratives temporaires
  - Module ajoutÃ©: `game/narrative/temporary_scars.py`.
  - Scope strict: narratif-only (tonalitÃ©/tags/logs), sans buff/debuff gameplay.
  - Dissipation journaliÃ¨re via calendrier stratÃ©gique (`GameState.advance_one_day`) et suppression automatique Ã  expiration.
  - Exposition UI data: rÃ©sumÃ© lisible dans le dossier agent, rendu non imposÃ©.

[x] AGENT-05 Personality-trait mission log modulation (compact set + neutral fallback + tests)

- UI-01 [done]: Added a compact narrative feed contract (`game/narrative/event_feed.py`) and widget presentation layer (`game/ui/widgets/narrative_feed_panel.py`) with category badges (`agent`, `mission`, `faction`, `base`), anti-chronological ordering, and bounded depth (8-12) to keep command-center readability centered on agent consequences.

- [x] MISSION-03 Complications modulaires lÃ©gÃ¨res (pression + tags)
  - Nouveau module: `game/missions/complications.py` avec table courte par niveau de pression (`low`/`medium`/`high`).
  - API pure: `select_complications(district_pressure, mission_tags, seed=None)` pour sortie dÃ©terministe et testable.
  - IntÃ©gration: enrichissement du briefing via `game/mission_generation.py` sans hausse systÃ©mique (complications narratif-first, consÃ©quences neutres).
  - Scope control: plafond strict Ã  1-2 complications par mission.
  - Contrainte design: systÃ¨me lÃ©ger, lisible, modulaire, non-systÃ©mique lourd.


[x] UI-04 Mission impact summary: payload enrichi cÃ´tÃ© gÃ©nÃ©ration (`normalized_tags` + `short_text`), affichage liste + dÃ©tail avec hiÃ©rarchie sobre dans `game/ui/mission_board.py`, conventions d'Ã©criture centralisÃ©es (`game/narrative/mission_briefing_conventions.py`) et tests de rendu couvrant tags absents/multiples + impact absent/prÃ©sent.

- [x] UI navigation: focus manager + input map + contextual hints overlay (keyboard/mouse parity for rooms, missions, agents).

- [x] Refactor mission board into sectioned mission detail subcomponents (mission_card, mission_detail, impact_badges) with lock-state messaging and UI-ready emotional risk fields. (completed May 22, 2026)

## Latest UI onboarding slice

[x] Add first-session onboarding package (`game/ui/onboarding`) with separated tutorial steps, overlay state, and English copy
[x] Add persistent cross-view Help panel content (Corp/City/RPG/Battle) with objective, controls, and next action
[x] Add contextual tooltip dictionaries for command center/deck, mission board, and facility interactive elements
[x] Save tutorial progress in `GameState` with replay/skip support
[x] Add UI tests for tutorial progression, overlay visibility, and help panel English content

- [x] UI-17 Spec-Ops assets clarity pass: dedicated guide panel module (`game/ui/screens/spec_ops_assets.py`), acquisition/deployment state copy, battle HUD asset labeling, and post-mission outcomes persisted for debrief/base management; plus docs `docs/gameplay/robots_power_armor.md` and coverage updates in `tests/test_spec_ops_assets.py`.

- [done] Add persistent Next Step guidance system with clickable room/screen routing and stalled-state fallback rules.

- [x] UI-26 Internationalisation compacte (FR/EN): nouveau sous-rÃ©pertoire `game/i18n/` (`fr.py`, `en.py`, helper `t()`), extraction des chaÃ®nes visibles mission/feed/impact, `GameState.ui_language` avec fallback stable, et tests de non-rÃ©gression pour fallback de clÃ©s + rendu mission impact/feed. (completed May 24, 2026)

- [x] UI correction pass: visible resource summaries for credits/intel/salvage/influence, defense surfaced in squad and target UI, and the launch mission button lowered to clear the lower control stack. Added regressions for resource labels, defense readouts, and button placement.
- [x] Agent progression slice: named recruit chooser, compact role specialization tree, terrain-aware battle movement, and a batch of generated tactical map PNG variants based on the existing map set.
- [x] Agent naming cleanup: placeholder labels like `Agent 1` now normalize to role codenames on creation/load, and the recruit chooser sits above the lower HUD controls instead of overlapping them.
- [x] Roster management: added squad-room agent removal from the roster, with selection cleanup and regression coverage.
- [x] Mission/UI readability pass: standardized skill-check one-liners now include check name, roll/total breakdown, threshold, and outcome across action feedback, combat aftermath, mission debrief payload, and narrative feed aggregation.


- [x] Squad management: add Downtime menu (activities consume day/resources and affect morale/stress/traits).

## Engine evaluation spikes

- [x] GODOT-SPIKE-01 Evaluate Godot without migrating the game: isolated project under `experiments/godot_combat_spike/`, minimal 2-agent/2-enemy grid mission, JSON state contract, comparison report, and regression checks. Decision: keep disconnected from the Arcade runtime until a documented migration plan exists.

## Release visual QA and packaging

- [x] UI-QA-01 Keep all three new-campaign difficulty descriptions inside their cards.
- [x] UI-QA-02 Label collapsed-base rooms with names and F1-F6 shortcuts.
- [x] UI-QA-03 Prevent recruitment feedback from overlapping downtime actions.
- [x] PKG-01 Add a Windows onedir PyInstaller release specification.
- [x] PKG-02 Gate the Windows build on tests and document the distribution flow.

## Tactical deployment continuity

- [x] TACTICAL-01 Give each recruit role a distinct battle-ready starter kit.
- [x] TACTICAL-02 Auto-assign new recruits while the active squad has capacity.
- [x] TACTICAL-03 Surface assigned/armed readiness and named kits before launch.
- [x] TACTICAL-04 Preview the enemy faction doctrine on the mission world map.
- [x] TACTICAL-05 Validate recruitment → briefing → deployment → battle visually;
  keep 6-9 candidate pools readable, sanitize technical mission-tag payloads,
  and present pressure plus mission fallout without raw data or clipped copy.

## Management command-card and squad forecast polish

- [x] PREFLIGHT-01 Summarize frontline, ranged, control, and support coverage.
- [x] PREFLIGHT-02 Forecast the likely post-mission recovery load from stress and risk.
- [x] MGMT-UI-01 Replace square icon tiles with compact responsive command cards.
- [x] MGMT-UI-02 Give primary, destructive, system, and standard commands distinct hierarchy.
- [x] MGMT-UI-03 Validate Command Core, Squad Ops, and mission preflight visually;
  keep eleven-command layouts on one row at 1920px and covered by regression tests.

## Tactical Combat Retrofit (active November 2026)

The completed release backlog below remains closed. The new tactical-combat
retrofit is tracked separately in [`tactical_backlog.md`](tactical_backlog.md),
with its evidence-based target in
[`tactical_combat_retrofit.md`](tactical_combat_retrofit.md). Work proceeds in
validated slices of no more than five tasks while Arcade remains authoritative.

## All-map 8K rollout — November 16, 2026

- [x] MAP8K-01 Promote all 122 playable backgrounds to 7680-pixel width while preserving each original aspect ratio; reuse the accepted neon market restoration.
- [x] MAP8K-02 Preserve all obstacle IDs, grid cells, normalized outlines and flags; refresh only image dimensions and SHA-256; retain manual trace files byte-for-byte.
- [x] MAP8K-03 Record source/output fingerprints and restoration sizes, with five resample-only exceptions after three distinct image-generation rejections.
- [x] MAP8K-04 Validate 92 distinct image/survey pairs, inspect six overview sheets and pass all 24 focused map/catalogue/geometry tests.
- [x] MAP8K-05 Publish assets and documentation on `codex/all-maps-8k`, then merge into `main`; production asset names and paths stay unchanged.

The result follows the accepted restoration-plus-resampling workflow; it is not
native 8K generation. Individual visual collision contours remain available for
in-game review. Details: [8K map restoration](maps_8k.md).

## Tactical reference and continuity follow-up — November 16, 2026

- [x] REF-01 Deploy encounters in the main connected floor region; fix the underground market's isolated perimeter without changing wall surveys.
- [x] REF-02 Match the reference route/arrow/AP badge, active ground marker and segmented beveled HP bars with zoom-stable strokes and visible sprite/atlas anchors.
- [x] REF-03 Pause/resume soundtrack transport across UI changes, reuse physical-file aliases and transfer playback positions across the Godot handoff/result boundary.
- [x] REF-04 Pass 37 focused tests, verify connected deployment on all 122 maps and execute/capture a real rightward market move with correct AP and animation.
- [x] REF-05 Document the behavior and capture; publish the verified changes and merge into main.

Details and actual game capture: [Tactical reference](tactical_reference.md).


## Character Sheet Visual 2.0 and healing downtime — November 17, 2026

- [x] CSUI-01 Build reusable dossier geometry, read-only model and shared holographic chrome.
- [x] CSUI-02 Present real portraits, identity, attributes and readiness with existing upgrade actions.
- [x] CSUI-03 Expose all skills and role-specific talent cards with prerequisites, hover details and responsive paging.
- [x] CSUI-04 Add Rest and Hospital for the displayed injured agent; preserve other downtime behavior.
- [x] CSUI-05 Verify native interactions, resolutions and persistence; retain real captures and documentation.

Details: [Character sheet and medical downtime](character_sheet_visual_2.md).
Publication authorized on November 17, 2026: push the verified feature branch and merge into main.

## Mission Briefing Visual 2.0 — November 17, 2026

- [x] MBUI-01 Build responsive three-column geometry and reuse cached holographic primitives.
- [x] MBUI-02 Present contextual mission scenes, all objectives and exact enlarged tactical-map inspection.
- [x] MBUI-03 Render real metrics, roster, selected support, emotional details and distinct consequence panels.
- [x] MBUI-04 Preserve launch/abort routing and add independent overflow controls and accessible responsive card counts.
- [x] MBUI-05 Test native interactions, source-data integrity and resolutions; compare and retain real captures.

Details: [Mission Briefing Visual 2.0](mission_briefing_visual_2.md).
Publication authorized on November 17, 2026: push the verified feature branch and merge into main.

## Main Menu Visual 2.0 — November 17, 2026

- [x] MMUI-01 Generate a cinematic city and metallic wordmark; preserve the original artwork fallback.
- [x] MMUI-02 Build responsive cached chrome, real menu buttons and bounded atmospheric effects.
- [x] MMUI-03 Preserve actions/music/navigation and safely resume actual saves without creating phantom campaigns.
- [x] MMUI-04 Persist reduced motion and display truthful source/packaged build identity in the footer.
- [x] MMUI-05 Verify native controls, resolutions, settings and packaging; retain real captures and publish the validated result.

Details: [Main Menu Visual 2.0](main_menu_visual_2.md).
Push and merge are authorized by the user's standing publication preference.

## Headquarters Visual 2.0 — November 17, 2026

- [x] HQUI-01 Refresh six distinct tower interiors while retaining the original base artwork as fallback.
- [x] HQUI-02 Share calibrated responsive geometry across frames, labels, hover, clicks and footer access.
- [x] HQUI-03 Add live holographic resources, strong single-room focus and restrained cached ambient effects.
- [x] HQUI-04 Preserve department actions and shortcuts with image-aligned expansion and reduced-motion support.
- [x] HQUI-05 Verify native interactions, immutable overview rendering, save/load and resolutions; retain captures and publish the result.

Details: [Headquarters Visual 2.0](headquarters_visual_2.md).
Push and merge are authorized by the user's standing publication preference.

## UI Visual Unification Pass — 17 novembre 2026

- [x] UIUP-01 Extraire le kit graphique partagé de Squad Command : thème, textes et textures en cache, panneaux, cartes, jauges, actions et lecteurs paginés.
- [x] UIUP-02 Moderniser Asset Bay, Command Core, City Grid, Research Lab et Intel Archive avec leurs vraies données et contrôleurs.
- [x] UIUP-03 Unifier recrutement, paramètres, création de campagne, promotions, débriefing, épilogue, missions narratives et liaison Godot.
- [x] UIUP-04 Vérifier les interactions, sauvegardes, langues et résolutions ; corriger la désérialisation des types d’assets du catalogue et conserver les captures réelles.
- [x] UIUP-05 Documenter les composants et la validation, publier la branche validée et fusionner dans main conformément à l’autorisation explicite de l’utilisateur.

Détails et captures : [UI Visual Unification Pass](ui_visual_unification.md).

## Combat Visual 2.4 — 17 novembre 2026

- [x] CV24-01 Remplacer les extrusions de collisions par des annotations visuelles liées aux SHA-256 sources, avec fallback 2D sûr.
- [x] CV24-02 Créer neuf familles d’assemblages et annoter 28 objets identifiés sur quatre environnements.
- [x] CV24-03 Séparer revêtements, faces latérales, contacts, silhouettes et occultation sans modifier les données tactiques.
- [x] CV24-04 Vérifier les 122 cartes, les interactions natives et cinq environnements à trois résolutions ; conserver les captures avant/après.
- [x] CV24-05 Documenter la couverture et les limites ; publier puis fusionner la branche vérifiée conformément à l’autorisation permanente de l’utilisateur.

Détails : [Combat Visual 2.4](combat_visual_24.md).

## Combat — vue de haut 2.5D et échelle des cartes — 17 novembre 2026

- [x] TOP-01 Projeter les décors sans rotation ni compression, avec inverse de clic et cases adaptés.
- [x] TOP-02 Séparer l’échelle artistique des unités des cellules tactiques, avec 122 réglages explicites et zoom adapté.
- [x] TOP-03 Reconstruire et vérifier les 122 relevés / 3 597 obstacles ; conserver les données identiques et rétablir le mobilier source dans la vue de haut.
- [x] TOP-04 Tester les interactions, l’IA, le changement de vue et les trois résolutions ; inspecter les captures de cinq environnements.
- [x] TOP-05 Documenter, archiver les captures et publier/fusionner le résultat vérifié selon l’autorisation permanente de l’utilisateur.

Détails : [Vue de haut 2.5D](combat_top_down.md).

## Échap en combat Godot — 17 novembre 2026

- [x] ESC-01 Remplacer la fermeture du processus par la fermeture des panneaux, sans changer l’état de la mission.
- [x] ESC-02 Vérifier les événements clavier répétés dans les deux HUD ; documenter et publier la correction.

## Cases de déplacement visibles — 17 novembre 2026

- [x] MOVEVIS-01 Renforcer le remplissage cyan et les contours avec contraste sombre, sans modifier les cases accessibles.
- [x] MOVEVIS-02 Vérifier huit tests dont le contraste natif sur trois fonds, inspecter une capture Godot et publier la correction.

## Combat Visual 2.5 — 17 novembre 2026 — couverture artistique partielle

- [x] ART25-01 Inventorier les 122 cartes / 92 illustrations et ajouter des annotations visuelles séparées, avec conservation explicite des cas incertains.
- [x] ART25-02 Produire 16 familles Blender / 64 orientations, finitions artistiques de huit familles et outils reproductibles.
- [x] ART25-03 Intégrer les sprites sans plateforme, leurs silhouettes et les couches sources ; conserver le fallback et les données tactiques.
- [x] ART25-04 Rééquilibrer les portées/dégâts Godot à la demande explicite de l’utilisateur, avec profils courts/longs et tests de tirs réels.
- [x] ART25-05 Finition artistique des 122 cartes achevée dans la portée revue : 122 cartes examinées sur 21 planches détaillées, placements actifs et fallbacks visibles contrôlés, raccords/ombres/occultations corrigés, puis 366 captures natives à 720p, 1080p et 1440p. Les PNG sources, SHA, géométries tactiques et fallbacks jugés supérieurs sont conservés ; la tâche n'exige pas de remplacer artificiellement chaque entrée source par un overlay.

Détails : [Combat Visual 2.5](combat_visual_25.md) et inventaire/captures par carte.


### Combat Visual 2.5 — extension des décors et des entités

- [x] ART25B-01 Examiner 218 découpes, conserver les décisions et motifs, réutiliser uniquement les illustrations de SHA identique.
- [x] ART25B-02 Produire 10 familles supplémentaires / 40 orientations et finaliser trois familles techniques existantes ; garder les sources Blender et les empreintes de production.
- [x] ART25B-03 Étendre les substitutions à 187 objets sur 108 cartes, conserver les orientations validées et les fallbacks lorsque les ressources ne conviennent pas.
- [x] ART25B-04 Ajouter les ombres de silhouettes aux agents, ennemis, power armors, véhicules et robots ; corriger le chargement typé des actions de soutien sans changer leurs règles.
- [x] ART25B-05 Terminer les contrôles natifs des 122 cartes, exporter les comparaisons et publier cette extension vérifiée. La reconstruction artistique complète reste ouverte sous ART25-05.


### Combat Visual 2.5 — assemblages et avancement global, 18 novembre 2026

- [x] ART25C-01 Créer un suivi global généré, avec historique, preuves de validation et distinction entre rendu natif et finition artistique.
- [x] ART25C-02 Produire six familles composées / 24 vues et les sources Blender ; conserver les variantes incompatibles en fallback.
- [x] ART25C-03 Examiner 145 découpes supplémentaires, annoter les nombres de composants et les débordements visuels séparés des collisions.
- [x] ART25C-04 Achever les contrôles natifs et les comparaisons à trois résolutions ; préserver les agents, ennemis et soutiens.
- [x] ART25C-05 Exporter les preuves, actualiser le fichier d’avancement, push et merge. La reconstruction artistique complète reste ouverte sous ART25-05.

Suivi de la tâche complète : [combat_visual_25_progress.md](combat_visual_25_progress.md).


### Combat Visual 2.5 — proportions du mobilier, 18 novembre 2026

- [x] ART25D-01 Examiner les variantes de lits et de mobilier encore incompatibles.
- [x] ART25D-02 Produire des ressources dédiées aux proportions observées.
- [x] ART25D-03 Intégrer les annotations et contrôler les silhouettes sans modifier la géométrie tactique.
- [x] ART25D-04 Vérifier les rendus natifs, les interactions et les entités aux résolutions cibles.
- [x] ART25D-05 Exporter les comparaisons, mettre à jour le suivi et publier la passe.


### Combat Visual 2.5 — mobilier aux proportions naturelles

- [x] ART25D-01 Revoir visuellement les couchages et bancs, sans déduire leur nature des collisions.
- [x] ART25D-02 Produire quatre variantes adaptées et leurs vues : lit simple, lit de camp, bancs métalliques deux et quatre places.
- [x] ART25D-03 Intégrer uniquement les correspondances validées ; conserver les variantes incertaines et les géométries tactiques.
- [x] ART25D-04 Vérifier le catalogue natif, les interactions et les entités ; comparer les détails à trois résolutions.
- [x] ART25D-05 Actualiser inventaire, preuves et suivi ; pousser et fusionner cette passe. La finition artistique globale reste ouverte.


### Combat Visual 2.5 — priorité aux entités

- [x] ART25E-01 Auditer le rendu des agents, ennemis, robots, power armors et véhicules.
- [x] ART25E-02 Corriger les profils de présentation sans modifier les caractéristiques ni les unités géantes déclarées.
- [x] ART25E-03 Améliorer contours et détails métalliques en préservant l’opacité et la lecture des équipes.
- [x] ART25E-04 Vérifier les interactions, le catalogue et les comparaisons réelles aux trois résolutions.
- [x] ART25E-05 Actualiser les preuves et l’avancement global, puis push et merge.


### Combat Visual 2.5 — premières animations directionnelles réelles

- [x] ART25F-01 Produire des poses détaillées au style des sprites existants pour quatre références, sans utiliser le modèle procédural rejeté.
- [x] ART25F-02 Livrer 192 frames : marche et attente dans huit directions pour un agent, un ennemi, une power armor et un robot.
- [x] ART25F-03 Intégrer ancrage, ombres, phase continue entre cases et chargement avec fallback, sans changer les mécaniques.
- [x] ART25F-04 Vérifier les 128 sélections de frames, le clic réel et les PA ; capturer trois résolutions et cinq environnements.
- [x] ART25F-05 Publier cette passe partielle avec preuves animées et couverture explicite, puis push et merge.

La tâche artistique globale reste ouverte : **4 références sur 231 partiellement animées, zéro ensemble de neuf actions complet**. Les autres agents/ennemis, les autres robots/armures et les véhicules gardent leurs ressources précédentes. Tir, mêlée, couverture, impact, mort, PSI et soin restent à produire.

[Avancement complet](combat_visual_25_progress.md) · [Détails des animations](combat_directional_animation.md).

Le prototype de rig procédural rejeté reste isolé dans `work/`, hors production. Il n’est pas utilisé dans cette livraison.

### Continuité des chantiers — registre et acceptation globale

- [x] GOV-01 Préciser cinq tâches par lot, préserver les règles qualité et permettre les lots successifs.
- [x] GOV-02 Structurer le registre persistant avec états, fichiers, tests, preuves et reste à faire.
- [x] GOV-03 Documenter les critères réels et distinguer chargement, présence de ressources et finition artistique.
- [x] GOV-04 Exécuter et examiner le vérificateur reproductible sur le dépôt réel.
- [x] GOV-05 Vérifier le bilan et le périmètre sans gameplay, puis sauvegarder localement la passe.

Les états détaillés et la prochaine action sont dans [CODEX_PROGRESS.md](CODEX_PROGRESS.md). Le ratio des tâches DONE du registre n’est pas un pourcentage de finition artistique.

### Échelle des entités — passe complète du catalogue

- [x] SCALE-CATALOGUE Revoir les 122 cartes et adapter la taille visuelle des PJ, PNJ, robots, power armors et véhicules aux repères propres à chaque décor (portes, mobilier, voitures intégrées, rues). Profils 0,015 urbain/wasteland et 0,020 intérieur/industrie ; 122 cartes à trois résolutions, clics et zoom vérifiés, sans toucher aux règles, collisions ou sources. Ce contrôle reste distinct de la finition artistique.
- [x] GPU-BENCH Mesurer un combat animé natif Windows à 1440p sur GPU joueur avec FPS/p95, CPU, GPU et mémoire : RTX 5070 Ti, 2 400 frames, 180,53 FPS moyens, p95 8,064 ms après trois atlas complets. Portée limitée à cette machine, sans extrapolation aux exigences minimales.

### Lot suivant d’animations — deux agentes distinctes

- [x] ART-NEXT-01 Contrôler les six planches depuis les deux identités originales.
- [x] ART-NEXT-02 Importer et examiner les deux atlas, huit orientations et marges.
- [x] ART-NEXT-03 Vérifier les six références (192 sélections natives) et 55 tests ciblés du rendu.
- [x] ART-NEXT-04 Capturer les deux déplacements réels, 4 PA chacun, et les trois résolutions.
- [x] ART-NEXT-05 Archiver le catalogue natif, régénérer les bilans et sauvegarder la passe.

Total actuel : 352 frames, six références avec marche/attente ; une agente possède toutes ses actions applicables complètes. Les 230 autres entités restent à compléter.

### Animations applicables — agente aux lames

- [x] ANIM-BLADE-01 Produire des poses authentiques de mêlée, couvert, impact et mort, deux phases × huit orientations.
- [x] ANIM-BLADE-02 Déclarer et justifier l’applicabilité : tir, PSI et soin non applicables à cet équipement et ce rôle.
- [x] ANIM-BLADE-03 Vérifier l’atlas anti-doublons, les ancrages, marges, huit directions et transitions non bouclées.
- [x] ANIM-BLADE-04 Exécuter Godot 4.6.3 natif Windows sur RTX 5070 Ti et capturer la mêlée dans la scène tactique réelle.

Résultat : **1 / 231 ensembles complets**, 5 partiels. Preuves dans [neon-blade-actions](images/neon-blade-actions/README.md). Le chantier animations reste ouvert.

### Animations applicables — agente au pistolet magenta

- [x] ANIM-MAGENTA-01 Produire tir, mêlée, couvert, impact et mort, deux phases × huit orientations.
- [x] ANIM-MAGENTA-02 Justifier PSI et soin non applicables ; conserver toutes les actions tactiques réellement disponibles.
- [x] ANIM-MAGENTA-03 Vérifier atlas, doublons, marges, ancrages et transitions non bouclées.
- [x] ANIM-MAGENTA-04 Capturer cinq actions × huit orientations dans Godot Windows natif.

Résultat cumulé : **2 / 231 ensembles complets**, 4 partiels. Preuves dans [magenta-pistol-actions](images/magenta-pistol-actions/README.md).

### Animations applicables — tireur au manteau

- [x] ANIM-SNIPER-01 Produire tir, mêlée, couvert, impact et mort, deux phases × huit orientations.
- [x] ANIM-SNIPER-02 Justifier PSI et soin non applicables et préserver le fusil unique.
- [x] ANIM-SNIPER-03 Vérifier atlas, doublons, marges, ancrages et transitions.
- [x] ANIM-SNIPER-04 Capturer cinq actions × huit orientations dans Godot Windows natif.

Résultat cumulé à ce checkpoint : **18 / 231 ensembles complets**, 0 partiel. Nouvelles preuves : [armored-vanguard-actions](images/armored-vanguard-actions/README.md) et [chrome-medic-actions](images/chrome-medic-actions/README.md). Les deux familles ont été capturées et inspectées dans Godot Windows natif, soin technologique compris.

### Animations applicables — briseur lourd et frappe jaune

- [x] ANIM-BREACHER-01 Produire attente, marche, tir, mêlée, couvert, impact et mort, avec huit orientations et phases distinctes.
- [x] ANIM-YELLOW-01 Produire attente, marche, tir, mêlée, couvert, impact et mort, avec huit orientations et phases distinctes.
- [x] ANIM-BREACHER-YELLOW-02 Justifier PSI et soin non applicables et préserver les identités/équipements des références.
- [x] ANIM-BREACHER-YELLOW-03 Vérifier les atlas, l’audit anti-doublons et 640 sélections natives Godot.
- [x] ANIM-BREACHER-YELLOW-04 Capturer et inspecter tir, couvert, impact et mort dans Godot Windows natif à 1920×1080.

Résultat cumulé : **20 / 231 ensembles complets**, 0 partiel. Nouvelles preuves : [heavy-breacher-actions](images/heavy-breacher-actions/README.md) et [yellow-strike-actions](images/yellow-strike-actions/README.md). Catalogue Windows 122/122 inspecté et benchmark 1440p régénérés pour la signature `5ea21be0c3ad851669acc5878fcb3f022ea97042a02da7f968f43cf323f292b5`.

### Animations applicables — red enforcer et drone handler

- [x] Produire et auditer 128 frames authentiques par unité, huit orientations et toutes actions applicables.
- [x] Refuser puis régénérer la planche arrière opaque et la fausse mort debout du drone handler.
- [x] Vérifier 704 sélections de frames et capturer les deux unités dans Godot Windows natif.

Résultat cumulé : **22 / 231 ensembles complets**, 0 partiel. Preuves : [red-enforcer-actions](images/red-enforcer-actions/README.md) et [drone-handler-actions](images/drone-handler-actions/README.md). Catalogue Windows 122/122 inspecté et benchmark 1440p régénérés pour la signature `7dd8b0f7b836ec214748eaef76bd6d5ca57708cb1e32417f813ff0dff5be9557`.

### Animations applicables — cyber doc et twin-blade adept

- [x] Produire et auditer les actions applicables, dont le soin cybernétique, sans inventer de tir ou PSI.
- [x] Rejeter et régénérer une mort opaque et une marche arrière à volutes parasites.
- [x] Vérifier 768 sélections natives et les poses de soin, mêlée et mort dans Godot Windows.

Résultat cumulé : **24 / 231 ensembles complets**, 0 partiel. Preuves : [cyber-doc-actions](images/cyber-doc-actions/README.md) et [twin-blade-actions](images/twin-blade-actions/README.md). Catalogue Windows 122/122 inspecté et benchmark 1440p régénérés pour la signature `74b28af121f2f3fea725c972b7ed6c28b107d93047041b6c8b9f5eb5fbe7e729`.

- [x] ANIM-25 Produire et valider nativement l’inquisiteur vétéran : 8 orientations, 128 frames authentiques couvrant `idle`, `move`, `fire`, `melee`, `cover`, `hit`, `death`; `psi` et `heal` explicitement non applicables. Preuves : [veteran-inquisitor-actions](images/veteran-inquisitor-actions/README.md).

Résultat cumulé : **29 / 231 ensembles complets**, 0 partiel. Reste 202 références éligibles ; prochaine référence : `agent_samurai`.

- [x] ANIM-26 Produire et valider nativement la tireuse à dreadlocks : 8 orientations, 128 frames authentiques couvrant `idle`, `move`, `fire`, `melee`, `cover`, `hit`, `death`; `psi` et `heal` explicitement non applicables. Une première planche arrière contaminée a été rejetée puis remplacée. Preuves : [dreadlock-rifle-actions](images/dreadlock-rifle-actions/README.md).
- [x] ANIM-27 Produire et valider nativement le psion encapuchonné : 8 orientations, 144 frames authentiques couvrant `idle`, `move`, `fire`, `melee`, `cover`, `hit`, `death`, `psi`; `heal` explicitement non applicable. Validation ciblée uniquement : 32 sélections natives, 2 tests Python réussis et inspection sur Safehouse.

Résultat cumulé : **29 / 231 ensembles complets**, 0 partiel. Reste 202 références éligibles ; prochaine référence déterminée par l’audit ordonné.

- [x] ANIM-28 Produire et valider nativement la redline runner : 8 orientations, 128 frames authentiques couvrant idle, move, fire, melee, cover, hit et death ; psi et heal non applicables. Validation ciblee sur Safehouse uniquement.

Resultat courant : **29 / 231 ensembles complets**, 0 partiel. Reste 202 references eligibles ; prochaine reference : agent_samurai.

- [x] ANIM-29 Produire et valider nativement agent_psi : 8 orientations, 128 frames authentiques couvrant idle, move, melee, cover, hit, death et psi ; fire et heal non applicables. Validation ciblee sur Safehouse uniquement.

Resultat courant : **29 / 231 ensembles complets**, 0 partiel. Reste 202 references eligibles ; prochaine reference : agent_samurai.

- [x] ANIM-30 Samurai : six actions, huit orientations, 112 images. Contrôle natif ciblé et capture Safehouse réussis.

### SCALE — profils et repères du catalogue

- [x] SCALE-01 Inventorier les 122 profils, les 92 illustrations, les empreintes et les alias ; distinguer estimations et mesures.
- [x] SCALE-02 Mesurer et comparer les repères réels des familles et variantes sur les onze planches couvrant 122 cartes.
- [x] SCALE-03 Appliquer des profils visuels par carte et catégorie après mesures ; règles et sources conservées.
- [x] SCALE-04 Vérifier les 122 cartes et les interactions à trois résolutions.
- [x] SCALE-05 Archiver les preuves et ne cocher que les cartes réellement revues.

Les quatre premiers diagnostics utilisent des overrides de capture uniquement ; aucun facteur de taille n’a été appliqué aux profils de production.

### Unified Experience — lot 1 retour de combat

- [x] UE1-01 Auditer et isoler les sessions/résultats versionnés.
- [x] UE1-02 Séparer préparation, consultation et confirmation dans Godot ; ACK et panneau visible.
- [x] UE1-03 Réutiliser la résolution de campagne, valider avant mutation et retirer le raccourci simplifié.
- [x] UE1-04 Débriefing → promotions → HQ, sans statistiques individuelles inventées.
- [x] UE1-05 Vérifier 67 tests distincts et trois parcours natifs Linux ; conserver les limites Windows/crash.

Le chantier global reste incomplet : voir [UNIFIED_EXPERIENCE_PROGRESS.md](UNIFIED_EXPERIENCE_PROGRESS.md).

- [x] Copie carte mondiale : remplacer les libellés français résiduels du briefing (`RISQUE`, `J`, `ENNEMI`) par `RISK`, `DAYS`, `HOSTILES` et verrouiller leur absence dans le scan de copie joueur. 31 tests ciblés réussis ; les deux captures X11 restent hors Windows.

### Unified Experience — lot 2 récupération durable

- [x] UE2-01 Checkpoints Python atomiques avant et après résolution.
- [x] UE2-02 Continuer reprend le résultat/débriefing et les promotions sans rejouer les récompenses.
- [x] UE2-03 Mailboxes versionnées readiness/résultat et délai d’initialisation.
- [ ] UE2-04 Intégration Win32 améliorée, validation graphique Windows bloquée.
- [x] UE2-05 Crash avant confirmation, reprise du débriefing, captures réelles et régressions ciblées.

Les trois issues réelles et le parcours HQ → Godot → débriefing → HQ sont vérifiés nativement sous Windows. Alt+Tab et réduction/restauration sont PASS ; redimensionnement, DPI multi-écrans et écoute audio restent ouverts. Le préchauffage est écarté après mesure froide à 2,109–3,625 s avec musique Arcade continue.

### Unified Experience — lot 3 continuité musicale

- [x] UE3-01 Ne transférer la lecture qu’après readiness, avec bookmark actualisé.
- [x] UE3-02 Restituer la propriété à Arcade après erreur ou retour.
- [x] UE3-03 Vérifier l’ordre de transfert dans les tests et un vrai processus Godot.

Audio Dummy : pas de validation auditive ni de fondu certifié.

### Unified Experience — lot 4 reprise tactique

- [x] UE4-01 Contrat versionné et frontières de l’état logique documentés.
- [x] UE4-02 Instantanés atomiques différés après les actions.
- [x] UE4-03 Validation double, restauration des unités/PA/objectifs/postures/caméra et modes graphiques.
- [x] UE4-04 Reprise explicite dans un nouvel UUID, annulation des instances précédentes et renvoi d’ACK après crash.
- [x] UE4-05 Tests ciblés et captures natives sur trois résolutions.

Ouverts : mission de campagne entièrement jouée sans issue forcée, mesure/préchauffage, validation Windows et écoute audio réelle. Les jets futurs et les animations en cours ne sont pas repris à l’identique.

- [x] Récupérer les résultats de retraite Godot dont le nom affiché diffère du nom de campagne. Vérifier le rechargement et la réapplication.

- [x] Ouvrir automatiquement le débriefing après récupération d’un résultat Godot et réserver les choix de secours aux interruptions.

- [x] Structurer le débriefing et afficher les libellés des pages de rapport en anglais.
- [ ] Vérifier sur Windows l’absence de flash au démarrage après réduction de la fenêtre initiale et désactivation du logo Godot.

- [x] Audio Overhaul 1.0 : inventorier les bruitages et préparer le manifeste de production.
- [ ] Audio Overhaul 1.0 — IN_PROGRESS : les cinq générations lancées le 22 novembre sont terminées, téléchargées dans un staging sur `E:` et converties en PCM 48 kHz stéréo 16 bits. Le contrôle technique rejette l'impact métal quasi inaudible (-40,7 dBFS crête), signale le fusil faible (-16,7 dBFS) et conserve deux pas béton plus le clic UI pour écoute. Quatre demandes de capacité avaient échoué avant démarrage (`free_shared`) et n’ont pas été relancées. Les conditions EEE limitent les sorties d'un utilisateur gratuit au non-commercial ; le plan actif lors des générations n'étant pas exposé par le connecteur, les cinq sorties sont bloquées pour distribution. Restent obligatoires : preuve du plan et des droits, écoute humaine, sélection ou rejet des quatre candidats puis intégration Arcade/Godot. Aucun son non écouté ou sans droits établis n’est entré en production.
- [x] Audio Overhaul 1.0 : retirer les 19 anciens SFX et les 3 anciennes musiques WAV, router tous les événements vers la nouvelle banque CC0/CC-BY/utilisateur et utiliser exclusivement les 7 MP3 du nouveau soundtrack. Validation technique automatisée ; écoute artistique encore requise. (19 novembre 2026)
- [x] Audio combat : supprimer les bips de substitution sur fins de mouvement, changements de tour et clics ; conserver uniquement les pas enregistrés et `ui_click_01.wav` pour ces interactions. (19 novembre 2026)
- [x] Audio combat : rendre silencieuses les commandes système `NEXT`, `END TURN` et `RETREAT`, dont la double confirmation de fin de tour produisait deux clics successifs. (19 novembre 2026)
- [x] Audio combat : supprimer le clic ajouté par l'auto-sélection du personnage suivant lorsqu'un agent atteint 0 AP ; le son de l'action reste seul. (19 novembre 2026)
- [x] Interface joueur : retirer de l'écran de déploiement les noms de moteurs, runtimes, processus et détails d'exception ; conserver uniquement un vocabulaire fictionnel. (19 novembre 2026)
- [x] Combat : ne plus afficher de cases de déplacement ou d'attaque lorsqu'un agent sélectionné n'a plus aucun AP. (19 novembre 2026)
- [x] Interface joueur : retirer entièrement le mode de secours de la page de déploiement, y compris son bouton, son raccourci clavier et son ancien chemin de lancement. (19 novembre 2026)
- [x] Combat psi : restaurer `Mind Spike` comme attaque psi ciblée distincte de `Psi Focus`, qui reste le pouvoir de réduction du stress de l'équipe. (19 novembre 2026)
- [x] Interface : imposer l'anglais sur toute la copie joueur Arcade/Godot, migrer implicitement les anciennes sauvegardes françaises, traduire les missions régionales et retirer les réglages techniques du moteur. (19 novembre 2026)
- [x] Godot : traduire les derniers libellés du HUD tactique et donner automatiquement le focus à la carte de combat prête, sans clic préalable dans Arcade. (19 novembre 2026)
- [x] Godot : auditer tous les littéraux du projet, remplacer `JOURNAL DE COMBAT` et `interface classique`, puis retirer le titre moteur et le diagnostic `WALL TEST` de la copie joueur. (19 novembre 2026)
- [x] Régression Godot : corriger l'indentation GDScript cassée pendant la traduction du HUD et ajouter un contrôle natif de parsing ainsi qu'un test réel de deux missions sur le runtime persistant. (19 novembre 2026)

- [x] STRATEGIC-EVENT-FALLOUT — Paid crisis responses require funds before applying any effects. Named faction pressure targets the faction involved in the crisis.
- [x] STRATEGIC-MISSION-CLOSURES — Crisis closures affect optional inactive routes. Story missions and stale board entries are cleared from legacy closure lists.

- [x] STRATEGIC-CRISIS-PREVIEW — Command Core shows planned crisis effects, the optional route at risk, and unavailable paid responses.

- [x] FINALE-FALLEN-MEMORIAL — Save the mission context of permanent agent losses and reflect surviving bonds in the epilogue.

- [x] FINALE-RESOLVED-EPILOGUES — Include the final mission's earned reputation and relationship consequences in the agent epilogues.
- [x] ARMORY-PARTIAL-LEDGER-RECOVERY - Preserve equipped gear when loading a partial inventory ledger.
- [x] ARMORY-ASSIGNMENT-RESERVATIONS - Reserve copies consistently in Squad Ops and the dossier.
- [x] MISSION-DISTRICT-COMPLICATION - Surface one district-driven complication alongside the procedural contract signature.
- [x] MISSION-DISTRICT-FALLOUT - Give generated district complications persistent district consequences.
- [x] MISSION-DISTRICT-FALLOUT-DEBRIEF - Show named district changes in the mission return.
- [x] WINDOWS-RUNTIME-AUTHOR-ASSET-EXCLUSION - Keep map verification and mission authoring materials out of the standalone runtime.
- [x] MISSION-DEBRIEF-EFFECT-LABELS - Render readable English labels for mission consequence deltas.
- [x] MISSION-BRIEFING-DISTRICT-PREVIEW - Expose possible district deltas in the predeployment complications card.
- [x] WINDOWS-GODOT-SMOKE-DIAGNOSTICS - Report process exit code and output even when Godot creates no log.
- [x] GODOT-AUTHORED-ENCOUNTER-COUNTS - Preserve authored enemy headcount in tactical deployment.
- [x] GODOT-AUTHORED-ENCOUNTER-LIVE - Verify authored headcount through normal native mission deployment.
- [x] GODOT-STARVER-MELEE - Give Starver packs close-range combat and melee feedback in Godot.
- [x] DEBRIEF-STARVER-MEDICAL-ALERT - Surface the persistent infection countdown in the mission debrief.
- [x] SIGNAL-ARRAY-WORLD-MAP - Show upgraded hostile intelligence before choosing a mission.
- [x] EQUIPMENT-RECOVERY-LEGACY-NAMES - Preserve a renamed survivor and equipped inventory on legacy mission return.
- [x] LEGACY-DEPLOYMENT-ALIAS-PERSISTENCE - Retain pending session identity and equipment after resaving a migrated campaign.
- [x] VECTOR-ENGINES-DURATION-PREVIEW - Show the actual tactical mission duration before and after deployment.
- [x] MEDEVAC-PATIENT-DEBRIEF - Name the rescued operative in the mission debrief.

- [x] UI-BACKGROUND-ART - Integrate supplied backgrounds into the title menu, deployment and mission debrief.

- [x] 3D-POWER-ARMOR-SERVO-PUNCH Verify both powered suits play native melee and distinguish the contact effect from a blade swing.
- [ ] 3D-SUPPORT-ACTIONS Review the remaining support-action animation and impact timing at tactical zoom.

- [x] 3D-ROBOT-SALVO-FLIGHT Add missile travel and synchronize surviving target reactions on nonlethal salvos.

- [x] 3D-RECON-IMPACT-TIMING Synchronize EMP Pulse and Sensor Lock target flashes and particles with projectile arrival.

- [x] 3D-ACTIVE-EFFECTS-BENCHMARK Compare native combat rendering with overlapping attack effects on three representative maps.
- [ ] 3D-COMBAT-PACING Profile isolated enemy phases and identify what contributes to long frames.

- [x] 3D-ENEMY-PHASE-INTRO Reduce the measured opening pause and reproduce the change with the same enemy lineup.

- [x] 3D-ENEMY-PURSUIT-PRUNING Skip pursuit searches that cannot affect the selected move and verify outcomes in a twelve-enemy fixture.

- [x] 3D-ENEMY-DISPATCH-PROFILE Separate the CPU cost of tactical resolution from frame intervals during a crowded enemy turn.

- [x] 3D-ENEMY-RENDER-ISOLATION Compare individual render stages in an isolated crowded turn before reducing visual quality.

- [x] 3D-NATIVE-UNIT-OVERLAY Avoid updating hidden fallback sprite materials during native combat.

- [x] TACTICAL-ACTION-CAPTIONS Keep action names legible in narrow combat buttons.

- [x] 3D-HUD-PHASE-PROFILE Compare crowded-turn frame timing with HUD processing and drawing isolated.

- [x] TACTICAL-FIRST-AID-ADVANCE Advance to the next ready ally after a successful First Aid spends the final AP.

- [x] TACTICAL-ROLE-ATTACK-COMPARISON Record matched-stat attack profiles for melee, sniper, PSI and support weapons.

- [x] TACTICAL-STARTER-LOADOUTS-NATIVE Exercise four real starter kits from the Python bridge through the Godot combat HUD.

- [x] TACTICAL-STARTER-SPOTTER Verify long-range sniper fire needs a visible target and can use a squadmate's sight.

- [x] TACTICAL-STARTER-COVER Compare actual sniper shot outcomes and HUD preview with a matched low-cover fixture.

- [x] TACTICAL-BOUNDARY-COVER Preserve real low obstacles and exclude map boundaries from the cover bonus.

- [x] TACTICAL-CIVIC-BOLLARDS Verify authored low cover in native Civic Center combat.

- [x] TACTICAL-OVERWATCH-TOOLTIP Show the reaction weapon and effective sight-limited range for the selected agent.

- [x] TACTICAL-OVERWATCH-IMPACT-CELL Keep reaction shot effects aligned with the cell triggering Overwatch.

- [x] TACTICAL-OVERWATCH-LETHAL-CELL Cancel the movement tween before presenting a lethal reaction at the triggering tile.

- [x] TACTICAL-NATIVE-LETHAL-OVERWATCH Capture the exact native death clip and position on the reaction tile.

- [x] TACTICAL-NATIVE-MIXED-ROUNDS Exercise four starter roles and recovery through two full isolated rounds.

- [x] TACTICAL-MIXED-ROUND-MATRIX Run starter combat over two maps and multiple hostile profiles.
- [x] TACTICAL-SNIPER-COUNTERPLAY Compare exposed and obstructed ordinary sniper fire at range in native combat.

- [x] TACTICAL-NATIVE-PRECISION-LOCK Verify the telegraph and movement counterplay for a precision specialist at range.

- [x] 3D-ACTOR-ALBEDO-MIPMAPS Supply actual mip levels for native actor albedo sampling.

- [x] 3D-ACTOR-MIPMAP-IMPACT Measure one paired native workload and review a tactical crop after enabling actor mipmaps.

- [x] 3D-CURRENT-SURFACE-TRIAGE Refresh active body topology counts and sample Heavy Breacher movement, firing and death.
- [x] 3D-NATIVE-HEALTH-ANCHOR Place health bars above projected native model height and check Heavy Breacher readability.

- [x] 3D-NATIVE-HEALTH-OVERLAP Separate overlapping native health bars in screen space.

- [x] 3D-ENEMY-HIT-COVERAGE Add missing native hit reactions to the 26 compatible enemy rigs.

- [x] 3D-NATIVE-ENEMY-HIT-SAMPLE Exercise the new enemy Hit clips through actual projectile resolution on three different rigs.

- [x] 3D-METRO-FIXTURES Detail Metro Interchange column and ticket machine sides, then rebuild and load the map in native combat.

- [x] 3D-PORTABLE-OPTIMIZED-MAPS Preserve the six qualified compact GLBs in portable staging while allowing rebuilt sources to supersede them.

- [x] 3D-NATIVE-SALVO-MOTION-VARIANTS Exercise native robot area-attack feedback under normal and reduced motion.

- [x] 3D-SALVO-FLIGHT-DISTANCE Give longer native missile trajectories more screen time while keeping impact effects synchronized.

- [x] 3D-AERIAL-TACTICAL-SCALE Apply consistent tactical scale to the exact aircraft catalogue and exercise a native thruster craft movement order.

- [x] 3D-AERIAL-EXTERIOR-REVIEW Compare the four thruster craft at tactical scale in the same exterior movement fixture.

- [ ] 3D-BATTLE-TANK-TREADS Prototype complete. Compare animated shoes at tactical scale and resolve remaining overlap with the original painted belt before promotion.

- [x] 3D-BATTLE-TANK-TREADS-SKIN Reduce prototype tread rendering to one skinned surface and preserve Wheel Roll and Shoot behavior.

- [x] 3D-BATTLE-TANK-TREADS-TACTICAL Compare the skinned Battle Tank in native movement and promote the reviewed local GLB.

- [x] 3D-RAILGUN-TREADS Fit and qualify animated tracks for the exact Railgun Destroyer and verify its original muzzle and recoil.

- [x] 3D-SCANNER-VEHICLE-TRACK-SURVEY Fit and qualify distance-driven track models for the Command Halftrack and Mine Clearer.

- [x] 3D-HALFTRACK-INDEPENDENT-TREADS Drive the Halftrack treads by distance while preserving its two scanner animations, then qualify the local GLB.

- [x] 3D-HEAVY-MAP-ARTWORK-SECOND-BATCH Qualify and stage compact embedded artwork for three additional heavy outdoor maps.

- [x] 3D-CRATERED-WATERFRONT-FOUNDATIONS Restore patterned paving under northern ruined structures when cut away.

- [x] 3D-CRATERED-WATERFRONT-QUAYSIDE Reconstruct paving within the five quayside fixture masks and preserve surveyed water pixels.

- [x] 3D-BRIDGE-ACCESS-PAVING Restore patterned paving beneath the tower, buildings and guard posts on Bridge Access.

- [x] TACTICAL-PLAYER-PROJECTILE-HEALTH Update visible health bars and target panel at nonlethal player projectile impact.

- [x] TACTICAL-ENEMY-PROJECTILE-HEALTH Synchronize roster and board HP with visible enemy ballistic impacts and exercise reduced motion.

- [x] TACTICAL-ENEMY-APPROACH-HEALTH Keep visible health pending across approach and fire, release it on impact or interrupted movement, and preserve shoot-before-withdraw.

- [x] TACTICAL-ENEMY-LETHAL-IMPACT Keep the final victim visible until a ballistic hit arrives and present the native death before defeat.

- [x] TACTICAL-FINAL-PLAYER-SHOT Show the final ballistic impact and native death before victory while preserving immediate rules and blocking transition snapshots.

- DONE — Appuis sous les tabliers Skybridge et Rooftop Access intégrés au catalogue 3D. TODO — revoir les autres familles au zoom tactique et intégrer les exports au package final.

- [x] TACTICAL-ENEMY-PSI-IMPACT Synchroniser l’onde PSI ennemie et les PV affichés sur le point d’impact du modèle.

- [x] TACTICAL-ENEMY-PSI-SALVO Espacer les ondes PSI et afficher une dissipation distincte en cas d’échec.

- [x] 3D-TRAIN-TUNNEL-UTILITY-WALLS Texturer les façades des deux locaux techniques et vérifier les voies et le cutaway dans le jeu.

- [x] 3D-TRANSIT-ACTIVE-RAIL Contrôler les ouvertures dans les GLB actifs de Subway Platform et Train Tunnel.

- [x] 3D-SUBWAY-BATCH Regrouper les murs de Subway Platform et préserver les voies et l’occultation dans l’export actif.

- [x] 3D-TRAIN-TUNNEL-BATCH Regrouper les maillages statiques et vérifier les ouvertures et l’occultation en combat.

- [x] 3D-CIVIC-CENTER-FOLIAGE Remplacer les couronnes facettées des jardinières de Civic Center après inspection en combat.

- [x] 3D-CIVIC-FAMILY-FOLIAGE Étendre la finition à Riot Square et aux trois identifiants Civic Plaza.

- [x] 3D-RIOT-SQUARE-FURNITURE Projeter les assises et texturer les socles de barricade.

- [x] 3D-K9-TITAN-GUARD Ajouter une garde native aux deux robots de combat et vérifier la reprise après impact.

- [x] 3D-K9-TITAN-SALVO Donner un recul de salve distinct aux deux robots et vérifier les variantes de mouvement.

- [x] 3D-WINDOWS-SURVEY-PAYLOAD Vérifier par empreinte les relevés tactiques à côté des cartes et unités natives.

- [ ] Catalogue 3D / Null : rechercher une silhouette distincte au zoom tactique. La retouche textile comparée sur Convoy Crossing et Corporate Server Floor reste expérimentale.

- [x] Null : capuche élargie et manteau bleu charbon promus dans le catalogue actif après comparaison en combat sur deux cartes. La revue des poses en mouvement reste à faire.

- [x] Null : poses au repos, en marche, en concentration PSI et à l'impact examinées au zoom tactique sur Corporate Server Floor.

- [x] Différencier les deux armures PSI corporatistes de leurs variantes de commandement au zoom tactique.

- [x] Armures PSI Corpo 37 et Clan Samurai : marche, déclenchement différé de PsiCast et lecture des PV vérifiés sur Convoy Crossing.

- [x] Identifier les robots alliés K-9 et Titan par des livrées distinctes des châssis donneurs ennemis. Les géométries restent partagées.

- [x] Donner aux robots alliés K-9 et Titan une caisse et un capot distincts des profils ennemis correspondants.

- [x] Armures de précision Corpo 37 et Clan Samurai : profils et plaques propres, tir natif vérifié sur Factory Floor.

- [x] Novatek : six profils de maille séparés de leurs donneurs, comparés et joués sur Convoy Crossing.

- [x] Quatre robots corporatistes spécialistes différenciés des méchas donneurs. Audit de 250 géométries distinctes sur le catalogue actif.

- [x] Candidat Windows portable de décembre : contenu 3D actuel vérifié par SHA-256, chargements natifs et scénarios isolés avec le Godot embarqué.

- [x] Isoler le coût de la capture Full HD des mesures du premier tour ennemi sur Factory Floor et Convoy Crossing.

- [x] Borner le soin d’équipement à un usage par agent et par tour. Vérifié dans le combat Godot et à la reprise de partie.

- [x] Psi Focus : afficher et vérifier la récupération conditionnelle des PA par agent et pour l’escouade.

- [x] Rooftop Access et Skybridge Spine : assombrir le béton vertical des murs et conserver leurs couronnements et passerelles.

- [x] Salt Flat Ambush : réduire l’éblouissement du sol sans changer sa géométrie, vérifier une phase dense de combat.

- [x] Research Lab : sol mat et contraste corrigé dans le catalogue actif. Lot de 11 intérieurs capturé en natif et reprise vérifiée.

- [x] Police Records : carrelage mat et contraste corrigé. Les sept cartes industrielles ont été capturées et examinées en planche.

- [x] Power Substation et Service Tunnel : regroupement du décor sans perte de triangles ni changement des occultations mesurées. Lot des quatre cartes de transport capturé.

- [x] Neon Market Alley : intégrer le pavement 3D manquant. Regrouper les décors de Skybridge Spine, Rooftop Access et Apartment Block. Lot de 14 cartes urbaines revu.

- [x] Examiner les 38 captures des rues historiques et du Wasteland, et regrouper les décors de trois cartes historiques.

- [x] Capturer les 48 dernières cartes en natif et réduire l’éblouissement du sol des deux variantes de Ruined Clinic.

- [x] Adoucir les dalles d’Ashfield et les surfaces de Ruined Clinic en conservant la géométrie.

- [x] Vérifier le candidat Windows portable après la finition du Wasteland dans un profil isolé et avec le Godot embarqué.

- [x] Vérifier le rythme des tours dans les deux variantes de Ruined Clinic avec le Godot du package.

- [x] Vérifier la répartition des 250 modèles et les animations du train de roulement du Railgun Destroyer dans le catalogue livré.

- [x] Rehausser le contraste du Long Claw et du Four Arm Brawler au zoom de combat sur deux terrains.

- [x] Vérifier les modèles du Four Arm Brawler et du Long Claw pendant le tour ennemi, avec un cas de contact séparé.

- [x] Actualiser le portable et comparer cinq compositions d’escouade sur trente combats isolés.

- [x] Vérifier le tir, les soins, le soutien PSI et les phases denses sur Factory Floor dans le portable Windows.

- [x] Refaire les imports complets et le démarrage isolé avec le portable actuel. Documenter les limites des preuves artistiques et tactiques.

- [x] Adoucir les couronnements et les plans de travail d’Abandoned Safehouse et de Detention Block.

- [x] Donner un émail distinct à la baignoire d’Abandoned Safehouse et une patine aux comptoirs d’Underground Market.

- [x] Comparer un tir et un soin dans deux escouades de même effectif et vérifier le portable des intérieurs Wasteland.

- [x] Prolonger la comparaison fusil et soutien jusqu’au panneau de victoire dans le Godot embarqué.

- [x] Rejouer la comparaison fusil et soutien jusqu’à la victoire sur Convoy Crossing aux PV de déploiement.

- [x] Examiner les vingt animaux sur deux terrains et améliorer le contraste du Six Leg Wolf et du Bat Wing Dog.

- [x] Vérifier le Six Leg Wolf et le Bat Wing Dog en déplacement et en mêlée avec le portable actualisé.

- [x] Examiner les 24 Starvers au zoom tactique et renforcer le contraste du Tech Worker et du Corpse Soldier.

- [x] Examiner les 48 Raiders et mutants humanoïdes, retoucher deux textures et vérifier le déplacement des deux Starvers retouchés.

- [x] Examiner par identifiant les 65 châssis corporatistes et mécaniques et isoler les vingt géants à leur zoom de combat.

- [x] Reproduire et indexer les 26 cadrages Full HD des rues historiques en Godot natif.
- [x] Reprendre les cadrages des intérieurs historiques et Wasteland pour compléter les preuves de rendu natif.
- [ ] Inspecter les murs et couronnements visibles de Ruined Clinic et Maintenance Depot sous plusieurs angles.

- [x] Examiner Ruined Clinic 03 et Maintenance Depot 06 sous les quatre angles tactiques.
- [x] Reprendre les matériaux des faces arrière et des chants de Ruined Clinic et Maintenance Depot et comparer les variantes.

- [x] Refuser les captures portables de combat si un combattant visible utilise un sprite de repli.

- [x] Immobiliser les libellés de dégâts et de soutien en mouvements réduits et vérifier la régression sur Factory Floor.

- [x] Vérifier le double tir de réaction létal contre Rook natif sur trois terrains.

- [x] Intégrer le dernier lot au portable Windows et vérifier l’autonomie, les imports natifs et deux scénarios de combat.

- [x] Refaire les 27 cadrages individuels des agents avec les empreintes des modèles livrés.
- [x] Améliorer le contraste de la tenue de Drone Handler sur le terrain de ferraille et comparer sur sol urbain.

- [x] Retoucher le manteau de Longcoat Gunner et comparer le modèle exact sur gravats et sol urbain.

- [x] Vérifier la lisibilité des deux textures d’agents pendant un déplacement natif de deux cases.

- [x] Comparer Rifle Burst et First Aid jusqu’au débriefing dans Maintenance Depot avec des PV de déploiement.

- [x] Livrer les textures de Longcoat Gunner et Drone Handler dans un portable autonome et rejouer les cas tactiques ciblés.

- [x] Rattacher les 250 modèles individuels aux preuves visuelles et aux empreintes du portable 0dc962d5.
- [x] Reprendre la mati?re du rotor et la v?rifier en rotation sur Attack Hover Drone.

- [x] Reprendre le contraste du camion antiaérien et du semi-chenillé de commandement sur deux terrains.

- [x] Vérifier les roues et les chenilles des deux véhicules retouchés pendant un virage natif.

- [x] Intégrer le rotor et les deux coques retouchés au portable et vérifier les modèles exacts dans Godot.

- [x] Reprendre le contraste des deux épaves de drones militaires et vérifier leur pose au sol.

- [x] Placer les deux épaves 3D près des objectifs de récupération et contrôler leur apparition dans le brouillard.

- [x] Restaurer le brouillard exploré et les épaves de récupération au checkpoint sans duplication.

- [x] Livrer les épaves et la reprise du brouillard dans un portable autonome et rejouer les deux missions isolées.

- [x] Confirmer les arbitrages PSI, couverture et suppression sur Civic Center dans le portable actuel.
- [x] Comparer tir, PSI et soutien dans trois intérieurs avec des murs opaques et un flanc accessible.

- [x] Mesurer 12 phases sur quatre rencontres natives du portable 652b9380 sans capture pendant la mesure.
- [x] Vérifier la reproductibilité du pic de la première phase Novatek avec et sans stabilisation du scénario.

- [x] Confirmer les imports exacts de tout le catalogue dans le Godot du portable 652b9380 et rapprocher les preuves de rendu.
- [ ] Reprendre les silhouettes à fort gabarit et leurs actions masquées sous plusieurs angles tactiques.

- [x] Examiner Quadruped Siege, Spider Tank et Command Titan en déplacement et sous quatre angles natifs.

- [x] Placer le panneau de ciblage en tenant compte des volumes 3D visibles.

- [x] Vérifier le panneau de ciblage du Titan aux bords de l’écran et son retrait en phase ennemie.

- [x] Vérifier les huit corps 3D natifs et l’occultation du mur au tir et à l’impact dans Emergency Medbay.

- [x] Charger les modèles natifs correspondant aux trois anciens identifiants de véhicules de faction.

- [x] Vérifier les trois anciens véhicules de faction au lancement de rencontres natives sur Civic Center.

- [x] Examiner les silhouettes APC, char et transporteur natifs au zoom de combat sur Civic Center.

- [x] Partager les identifiants visuels des véhicules de faction entre génération et rendu.

- [x] Protéger la cible ennemie visible de la découpe visuelle du premier plan lors du ciblage.

- [x] Capturer l’occultation et la réapparition d’une façade native pendant le ciblage sur Civic Center.

- [ ] Affiner l’albédo des trois véhicules terrestres après essai des cartes PBR en staging.

- [x] Tester un marquage peint en coordonnées 3D sur le toit du transporteur Raider.

- [x] Tester les chevrons de caisse du char et le marquage de l’APC dans Godot.
- [ ] Reprendre la lisibilité du numéro de l’APC sur une surface continue.

- [x] Remplacer le numéro de l’APC par deux bandes et promouvoir les trois livrées vérifiées.

- [x] Éliminer les anciennes textures non utilisées des trois livrées promues.

- [ ] Reprendre les silhouettes des auvents et des comptoirs de Burned Market Block après l’essai UV.

- [x] Refaire les pans d’auvents et le matériau des comptoirs de Burned Market Block.

- [x] Sélectionner la variante 3D du sous-type ennemi quand une ancienne clé de sprite est partagée.

- [x] Conserver les clips de tir et de PSI des spécialistes chargés depuis les anciens rosters.
- [ ] Produire les PSI humains Corp 37 et Corp Samurai avec leurs propres silhouettes et livrées.

- [x] Intégrer deux PSI humains de faction et vérifier le rendu de leur clip PsiCast.

- [x] Vérifier les PSI humains Corp 37 et Corp Samurai pendant trois phases ennemies sur deux cartes.

- [x] Intégrer les snipers humains Corp 37 et Corp Samurai avec leurs fusils et départs de tir natifs.

- [x] Aligner les canons des snipers humains sur l’orientation tactique à la pose de tir.

- [ ] Concilier la prise à deux mains avec l’alignement du canon des snipers humains.

- [x] Vérifier et intégrer la prise à deux mains alignée des snipers Corp 37 et Corp Samurai.

- [x] Choisir des GLB distincts par rôle pour les recrues humaines et vérifier le handoff dans Godot.

- [x] Intégrer deux châssis de recrues robots distincts de Wraith-7 et vérifier les clips natifs.

- [x] Vérifier les PA, impacts et dégâts des attaques des deux robots recrutés dans les commandes normales de combat.

- [x] Synchroniser l’impact de mêlée des robots recrutés et vérifier le mode mouvements réduits.

- [ ] 3D-SOURCE-LAUNCH : vérifier visuellement le combat Ctrl+5 à partir du handoff Grid 7. La sélection du GLB par le pont est vérifiée.

- [x] Rejouer le handoff Grid 7 issu du pont source en Godot natif, inspecter la capture Full HD et contrôler un déplacement. Le lancement par le raccourci physique reste à vérifier.

- [ ] 3D-ACTOR-MATERIALS : corriger l’albédo et la rugosité des surfaces brillantes de Rook et Longshot, puis comparer à Grid 7 au même zoom. La réduction globale du remplissage a été essayée puis écartée.

- [x] 3D-ACTOR-MATERIALS : atténuer les hautes lumières intégrées aux atlas Rook et Longshot, comparer sur Grid 7 et rejouer le déplacement. La revue artistique des autres agents et cartes reste ouverte.

- [ ] 3D-MIXED-INTERIOR : améliorer les couronnes de murs uniformes et examiner l’occultation par les cuves à Blacksite Lab. Le chargement de la formation, le déplacement et le benchmark Full HD sont vérifiés.

- [x] 3D-POD-CUTAWAY : dégager le bas de l’agent sélectionné à Blacksite Lab. Les couronnes de murs restent dans le lot suivant.

- [x] Texturer les dessus des cloisons de Blacksite Lab. Les murs périphériques et les autres intérieurs restent à examiner.

- [x] Texturer les dessus des murs périphériques de Blacksite Lab et préserver l’entrée sud.

- [x] Lot de couronnes acier tirées des illustrations d’origine pour Blacksite Lab, CyberCity Inner 06, Control Center et Command Deck. Revue des autres familles à poursuivre.

- [x] Préserver dans la sélection portable les finitions validées de Holo Square, Freight Yard et Flooded Civic Square.

- [x] Réconcilier la couverture de 256 GLB et vérifier la résolution native des clips, y compris les actions de soutien. La qualité artistique et les combats représentatifs restent en cours.

- [x] Rejouer le soin du drone et les salves Titan/K-9 sur le catalogue actif. L’équilibrage comparé des options de soutien reste en cours.

- [x] Restaurer les armes de reconnaissance de Phantom lors d’un handoff ancien sans liste d’actions. Vérifier leurs effets et le compromis précision/dégâts.

- [x] Assembler les ressources 3D portables et vérifier les empreintes, Phantom et Factory Floor dense. Le paquet Windows autonome reste dans le lot de livraison.

- [x] Assembler et vérifier le candidat portable 0fc40f33 avec le Godot embarqué, contrôler les 352 empreintes GLB et retirer la copie intermédiaire. La finition et le bilan de livraison global restent ouverts.

- [ ] Gasmask Scavenger : corriger les poids du coude et la ligne de visée du candidat gaucher avant promotion.

- [ ] Gasmask Scavenger : reconstruire ou remplacer le maillage soudé main/bassin avant de reprendre l’intégration du fusil. Les essais de réaffectation et de découpe simple restent hors catalogue.

- [x] Vérifier les trois véhicules de faction et leurs canaux PBR avec le Godot embarqué, à quatre angles.

- [x] Ajouter des joints aux façades béton de Civic Center et promouvoir le GLB validé dans la sélection portable.

- [x] Traiter en lot les façades de Riot Square, Civic Plaza 10/11 et Billboard Avenue 15/16 et vérifier leur sélection portable.

- [x] Intégrer la finition des façades béton de Civic Plaza 05 et Billboard Avenue original.

- [x] Rapprocher les preuves visuelles et les empreintes des 122 cartes et 256 modèles du catalogue actif. La finition artistique reste à traiter.

- [x] Reprendre un ancien checkpoint Godot avec le GLB disponible dans le catalogue actif, sans changer l’identité du combat ni son état.

- [x] Assembler le portable 4efcbd0d et vérifier les empreintes, la reprise 3D et la séquence de salve avec le Godot embarqué.

- [x] Actualiser la résolution 3D dès le zoom, le cadrage initial et la restauration caméra.

- [x] Conserver le zoom sélectionné lors d’une rotation après déplacement. Rejeu intérieur et extérieur passé.

- DONE — Reprise Godot : essayer le GLB natif enregistré si le GLB de récupération échoue, et journaliser le repli 2.5D. Deux tests de reprise Godot réussis.

- [ ] Ctrl+5 de bout en bout : vérifier le passage du menu à la mission après appui physique. La configuration VS Code, le smoke source et le rejeu Godot Full HD de Grid 7 sont vérifiés séparément.

- [x] Atténuer les hautes lumières de Mantis et comparer à Aegis dans Convoy Crossing. Capture Full HD et régression Godot ciblée réussies.

- [x] Atténuer les hautes lumières des trois robots alliés à Convoy Crossing. Comparatif Full HD et test des quatre attaques des recrues réussis.

- [x] Supprimer le disque d’ombre 2D sous les véhicules terrestres natifs. Trois véhicules, quatre orientations et deux contrôles d’occultation réussis.

- [x] Aligner les véhicules natifs sur leurs maillages visibles. Vérification des quatre trajets et des trois variantes Civic Center réussie.
- [ ] Corriger les roues du char et du Railgun Destroyer qui pénètrent le sol pendant leur rotation.

- [x] Éliminer l’enfoncement des roues du Battle Tank et du Railgun Destroyer en animant leurs chenilles séparées. Virages, animation des patins et recul vérifiés.

- [x] Animer discrètement le vol stationnaire du VTOL natif et respecter les mouvements réduits pour l’oscillation. Contrôles sur Waterfront Docks et Convoy Crossing réussis.

- [x] Ancrer les effets de soin au modèle 3D du patient et distinguer l’impact par une croix. Régression ciblée et combat isolé Server Room réussis.

- [x] Conserver la confirmation des soins au dernier PA. Régression First Aid et Trauma Patch, puis rejeu natif First Aid réussis.

- [x] Afficher le couvert bas directionnel dans l’aperçu de déplacement Godot. Régression brouillard et scénario Civic Center réussis.

- [x] Signaler les sorties de couvert et vérifier la distinction entre cloisons et couvert bas dans Server Room et Blacksite Lab.

- [x] Comparer les compositions fusil et soutien à Blacksite Lab, et afficher les bénéficiaires et effets réels dans l’infobulle First Aid.

- [ ] Distinguer visuellement Bastion de l’Assault Mech et Sentinel du Twin Cannon. Les deux paires partagent actuellement tous leurs flux de positions et d’indices. Vérifier ensuite les corps partagés des snipers corporatistes et d’Aegis.

- [x] Donner une géométrie propre à Bastion et Sentinel. Comparatifs natifs côte à côte, quatre attaques et deux tests de géométrie réussis.

- [x] Donner aux snipers Corp 37 et Corp Samurai des profils distincts des élites. Comparatifs Godot, deux tests de géométrie et trois phases ennemies vérifiés.

- [x] Différencier Aegis de l’armure lourde Corp 37 et vérifier son bouclier, son tir et son déplacement. Les cinq partages relevés par l’audit d’identité géométrique sont traités.

- [x] Actualiser les preuves des cinq silhouettes promues et contrôler le chargement complet de la sélection portable actuelle.

- [x] Assembler le candidat Windows autonome 36d793dd et vérifier le smoke, les 352 empreintes, le rendu et la marche des deux armures dans le Godot embarqué.

- [x] Vérifier le retour natif Windows après Recon Scan et retraite, avec sauvegarde isolée et protection contre le double paiement.
- [ ] Rejouer Data Theft vers la victoire dans le portable QA natif et expliquer l’issue du premier scénario.

- [x] Data Theft : victoire 2/2 et retour depuis le portable QA natif. Le pilote équipé engage les menaces avant la progression vers l’objectif.

- 3D-NATIVE-UNIT-VISIBILITY — DONE sur Warehouse Floor. Le test Godot vérifie chaque unité visible au déploiement et à chaque passage de la boucle du combat. Un repli sprite ou un modèle masqué interrompt le test et identifie la carte et le modèle concernés. Rejeu Windows depuis les sources avec le binaire Godot livré, à 1280 × 720 : 9 unités observées (4 alliés, 2 véhicules, 3 ennemis), victoire en 65 actions et 14 tours. Preuves sur E:/CyberCity2085-3d-lab/outputs/native-unit-visibility/final. Suite : appliquer le contrôle aux autres scénarios représentatifs et à la prochaine consolidation du portable. La fenêtre observée précédemment reste non identifiée.

- 3D-NATIVE-UNIT-BLACKSITE — DONE sur Recon Scan. Le journal du rejeu indique le GLB effectivement utilisé et le premier tour visible pour chaque unité. Sous Windows à 1280 × 720, quatre modèles alliés distincts au tour 1 et Corp 37 Grunt au tour 2, en sortie de brouillard. Victoire en 31 actions et 7 tours, retour et rechargement réussis. Preuves sur E:/CyberCity2085-3d-lab/outputs/native-unit-visibility/blacksite-identities. Suite : comparer les identités chargées aux identités attendues dans les cas de repli et poursuivre la finition artistique.

- 3D-NATIVE-FOG-SYNC — DONE pour la régression Civic Plaza. Avant correction, le jeton e2 devenait visible pendant la phase ennemie alors que son modèle restait masqué pour cette image. La synchronisation Godot passe après le traitement de la phase ennemie. Le test vérifie après rendu chaque modèle visible, refuse les modèles génériques et exige le GLB déclaré si présent. Rejeux Windows à 1280 × 720 sur Civic Plaza, Blacksite Lab et Warehouse Floor. Journaux sur E:/CyberCity2085-3d-lab/outputs/native-unit-visibility/sync-*. Suite : consolider avec le portable et poursuivre la finition artistique.

- 3D-WAREHOUSE-CONTAINER-FINISH — DONE pour les trois conteneurs. Le script réutilise la texture acier et la rugosité intégrées, avec une teinte dédiée et trois projections UV. Les nœuds, positions, indices, images originales et empreintes tactiques sont conservés. Comparatif Godot Full HD avant/après inspecté avec le catalogue complet pour les deux captures. Le staging de carte seul produit des acteurs 2.5D si le dossier acteurs manque et sa capture a été écartée. Data Theft Windows passe en 65 actions et 14 tours avec les neuf modèles individuels. GLB promu sur E: et empreinte portable actualisée. Preuves sur E:/CyberCity2085-3d-lab/outputs/warehouse-container-surface. Suite : appliquer une finition aux familles voisines et réconcilier la preuve de livraison.

- 3D-NATIVE-CAPTURE-GUARD — DONE. La capture Godot Full HD vérifie maintenant les modèles des unités visibles pour toute exécution avec catalogue portable, avec ou sans actifs de soutien. Un catalogue de carte seul est rejeté avec le diagnostic p0 et son modèle déclaré. Warehouse Floor et Dockside Terminal passent avec le catalogue complet. Dockside possède déjà vingt coques texturées sur le GLB actif, y compris les conteneurs du navire. Preuves sur E:/CyberCity2085-3d-lab/outputs/native-capture-guard. Suite : synchroniser les preuves de livraison et examiner les autres surfaces simples.

- 3D-RELEASE-EVIDENCE-37994AD2 — DONE pour la réconciliation. Comparaison de 352 empreintes : seul le GLB Warehouse Floor a changé. Trois captures de cartes de transport et cinq captures de véhicules ou épaves qui pointaient vers des builds retirés ont été refaites sous Godot. Le staging par liens physiques contient 92 GLB pour 122 cartes et 260 GLB de personnages et véhicules, dont 256 individuels indexés. Chaque entrée de preuve pointe vers une capture existante. Index et journaux sur E:/CyberCity2085-3d-lab/outputs/coverage-evidence-37994ad2. Suite : poursuivre les finitions artistiques et intégrer la sélection dans la livraison Windows finale.

- 3D-TRANSIT-FITTINGS — DONE pour Train Tunnel et Metro Interchange. Les armoires, chants et autres surfaces de service réutilisent les textures acier et rugosité intégrées, sur 56 et 138 primitives UV. Comparatifs Full HD avec escouade mixte : deux captures Godot passent et sont inspectées. Les nœuds, positions, indices, images et tampons géométriques sont inchangés. Les deux GLB sont promus sur E: et les empreintes portables actualisées. Preuves sur E:/CyberCity2085-3d-lab/outputs/transit-fittings. Suite : examiner les dessus de bornes de Subway Platform et réconcilier la livraison.

- 3D-SUBWAY-BORNE-CAPS — DONE. Huit dessus de bornes de Subway Platform reprennent le matériau acier texturé. Godot vérifie le rendu natif Full HD avec escouade mixte. Comparatif inspecté, rails dégagés et données géométriques identiques. GLB promu sur E: et empreinte portable actualisée. Les trois cartes de transport ont des preuves réconciliées dans outputs/transit-fittings, avec un staging de livraison par liens physiques. Suite : consolider les vérifications de chargement sur cette sélection et poursuivre la finition.

- 3D-TRANSIT-DELIVERY-LOAD — DONE pour la sélection après finition des transports. Godot 4.6.3 sur Windows importe 92 GLB derrière 122 identifiants de carte et charge 256/256 modèles individuels, dont 236 animés et 20 épaves statiques. Contrats testés : 309 actions agents et soutien, 800 actions sur 160 ennemis, 60 véhicules. Pytest ciblé sur la sélection portable : 2 réussis, 48 hors sélection. Journaux et JUnit sur E:/CyberCity2085-3d-lab/outputs/transit-fittings. Le chargement ne mesure pas la finition artistique. Suite : examiner les plafonds et autres éléments plats des intérieurs techniques avant assemblage final.

- 3D-TECHNICAL-FITTINGS — DONE pour Data Vault et Power Substation. Les châssis des baies, cloisons, conduits et équipements de commutation reprennent le matériau acier intégré sur 24 et 14 primitives. Deux captures Godot Full HD en 3D native avec escouade mixte passent et sont inspectées. Les nœuds, positions, indices et textures intégrées sont identiques. Les deux GLB sont promus sur E: et la sélection portable par liens physiques et ses preuves mises à jour dans outputs/technical-interiors. Suite : examiner les autres intérieurs et consolider le candidat Windows.

- 3D-PORTABLE-740E3F0E — DONE pour le candidat autonome Windows. EXE assemblé sur E: et smoke intégré réussi. Deuxième smoke réussi depuis un autre répertoire, avec PATH limité à Windows et profil isolé, sauvegarde de test relue. Les 352 empreintes GLB et 122 identifiants correspondent exactement à la sélection. Godot embarqué rejoue les interactions et capture Subway Platform et Data Vault en Full HD avec contrôle des modèles natifs. Preuves sur E:/CyberCity2085-3d-lab/outputs/technical-interiors, candidat E:/CyberCity2085-builds/cybercity-build-c2ddd9a620fc4b64a6795ad549d02fe7/dist/CyberCity2085. Les tests de campagne et la suite générale sont hors du contrôle de ce candidat. Suite : comparer le rythme et la lisibilité des impacts dans les rejouages tactiques représentatifs du candidat.

- TACTICAL-PORTABLE-PACING-740E3F0E — DONE pour trois scénarios isolés avec le Godot du candidat Windows. Convoy Crossing vérifie tirs rail et sniper, origine, cible, sons et mise à jour des PV. En profil réutilisé, le premier tour présente un pic de 190 ms pendant le protocole avec captures PNG synchrones. En désactivant ces captures, le maximum est de 10,39 ms et les trois phases durent 0,80 à 0,90 s, avec PV identiques. Factory Floor en formation dense : 5 alliés et 9 ennemis, 1,28 à 1,38 s par phase, p95 7,39 à 7,57 ms, six étiquettes sans recouvrement des 14 barres de PV, capture inspectée. Blacksite Lab : ciblage First Aid et quatre contrôles PSI réussis. Preuves sur E:/CyberCity2085-3d-lab/outputs/portable-tactical-pacing-740e3f0e. Suite : comparer les compositions de soutien sur le candidat avec les PV de déploiement réels.

- TACTICAL-PORTABLE-COMPOSITION — DONE pour quatre combats isolés au même profil de PV et à graine commune. Godot du portable 740e3f0e sur Blacksite Lab et Factory Floor, Full HD. Les fusiliers gagnent au tour 3 sur les deux cartes, les soigneurs au tour 4. Longshot finit à 38/41 contre 41/41 à Blacksite et 27/41 contre 31/41 à Factory. Street Medic rend 12 et 13 PV. Capture Factory inspectée : gain de PV et arrêt du saignement affichés séparément. Python : sept tests de composition réussis. Une graine et ces placements ne justifient pas de modifier les règles. Preuves sur E:/CyberCity2085-3d-lab/outputs/portable-tactical-composition-740e3f0e. Suite : examiner les compositions présentant des risques différents et reprendre la finition visuelle des familles restantes.

- TACTICAL-COMPOSITION-SEEDS — DONE pour quatre combats supplémentaires dans Factory Floor avec le Godot du portable. La fixture accepte une graine entière configurable et la consigne dans le rapport. Graine 17 : victoire au tour 3 avec fusilier, 4 avec soigneur, Longshot à 27 contre 25 PV malgré 9 PV rendus. Graine 47 : deux victoires au tour 4, Longshot à 23 contre 29 PV avec 13 PV rendus. Ces variations montrent que le gain en PV final dépend des tours et des jets. Règles conservées. Preuves sur E:/CyberCity2085-3d-lab/outputs/portable-composition-seeds. Suite : revenir aux écarts visibles des familles restantes.

- 3D-CONTROL-SERVICE-FINISH — DONE pour Command Deck, Control Center, Server Room et CyberCity Inner 05. Acier texturé sur 308 primitives de baies et de cloisons, avec géométrie, écrans et textures intégrées préservés. Huit captures Godot Full HD passent dans une configuration commune et le comparatif au même cadrage est inspecté. La différence est surtout visible sur les baies, plus discrète à Control Center. Les quatre GLB sont promus sur E: et les preuves de sélection portable actualisées. Preuves sur E:/CyberCity2085-3d-lab/outputs/control-service-finish. Suite : traiter les surfaces des cartes médicales au zoom tactique.

- 3D-CLINIC-SERVICE-FINISH — DONE pour Medical Clinic et CyberCity Inner 04. Grain neutre sur les consoles, armoires et plans de travail, avec 52 et 61 primitives traitées et une texture intégrée supplémentaire par GLB. Géométrie, écrans et revêtements médicaux conservés. Quatre captures natives Full HD passent, comparatif au même cadrage inspecté. Finition discrète, plus visible sur les plans de travail. Catalogue actif et sélection portable réconciliés. Preuves sur E:/CyberCity2085-3d-lab/outputs/clinic-service-finish. Suite : reprendre les écarts de silhouette des acteurs et regrouper les finitions avant le prochain assemblage.

- 3D-HOODED-PSION-CONTRAST — DONE pour la finition couleur. Revue de 27 identités en sept groupes Godot dans Server Room. Le modèle Hooded Psion passe au charbon avec maintien des accents cyan selon sa référence. Comparatif au même cadrage inspecté, différence discrète et géométrie, rig, animations intacts. GLB promu sur E: et preuves de sélection mises à jour. Godot vérifie 256 modèles, 236 animés, 309 actions agents et soutien, 800 actions ennemies, 60 véhicules. Preuves sur E:/CyberCity2085-3d-lab/outputs/agent-silhouette-review. Suite : examiner le modèle de Rook en jeu et les familles encore ouvertes.

- 3D-ROOK-CAMPAIGN-IDENTITY — DONE pour la chaîne réelle sauvegarde, handoff et rendu Grid 7. Lecture seule du slot 1, empreinte inchangée. Le pont transmet Rook avec agent_samurai et le portrait agent_male_14, puis Godot vérifie les six modèles individuels déclarés, affiche Scavenger Plaza et anime Rook de (4,1) à (6,1) pour 2 PA. Le contrôle des captures de handoff réel inscrit aussi les modèles alliés effectivement chargés. Le personnage porte son armure de combat verte. Deux exports expérimentaux au nom de Rook sont dépourvus de squelette et de clips, tandis que le modèle actif possède neuf clips. Preuves sur E:/CyberCity2085-3d-lab/outputs/rook-campaign-identity. Suite : comparer un candidat à visage roux avec le contrat complet avant toute promotion.

- 3D-ROOK-REDHAIR-CANDIDATE — IN_PROGRESS. Trois variantes capturées au même cadrage dans Server Room. Le modèle support167 restitue les cheveux roux et la veste verte du portrait. Neuf clips existants adaptés au nommage Godot, neuf actions sélectionnées par le moteur sans repli. Sur Grid 7, le candidat anime le déplacement de deux cases pour 2 PA. Le modèle actif reste en place : le candidat doit encore recevoir et vérifier ses équipements de tir et de mêlée, leurs attaches et le point de bouche. Preuves sur E:/CyberCity2085-3d-lab/outputs/rook-identity-candidates. Suite : intégrer les accessoires au squelette candidat et rejouer le tir, la mêlée et les soins avec les effets visibles.

- 3D-ROOK-EQUIPMENT — IN_PROGRESS. Le candidat reçoit les neuf pièces du pistolet et le katana du modèle actif, attachés à la main droite avec un point de bouche. En combat isolé, approche 2 PA, Katana Slash 10 dégâts pour 1 PA avec réaction Hit, Trauma Patch +4 PV pour 1 PA, et Magnum Shot 1 PA. Le test Godot confirme les accessoires activés selon le clip et le point de bouche calculable. La capture révèle encore une posture bras écartés au moment du tir et une prise difficile à lire. Candidat conservé sur E:, modèle de production conservé. Preuves sur E:/CyberCity2085-3d-lab/outputs/rook-identity-candidates/equipped-fire-contact et equipped-melee. Suite : corriger ou remplacer le clip Shoot en prenant la prise et la direction du canon comme critères visuels.

- 3D-ROOK-FIRE-CONTACT — DONE pour la pose de tir du candidat. La capture précédente plaçait manuellement la tête de lecture avant que Godot ait appliqué le clip, ce qui affichait la pose bras écartés. Le test attend désormais la progression effective de Shoot après le Magnum Shot. À 0,233 s les mains sont distantes de 5,5 cm, sous le seuil de 12 cm, avec accessoires de tir visibles, point de bouche disponible et coût de 1 PA. Capture au zoom rapproché inspectée. Preuves sur E:/CyberCity2085-3d-lab/outputs/rook-identity-candidates/equipped-fire-verified. Suite : comparer la prise au katana et les autres poses au même cadrage, puis décider de la promotion du candidat.

- 3D-ROOK-REDHAIR-LOCAL — DONE pour la promotion personnelle. Contrôle Godot Full HD du Magnum Shot, Katana Slash et Trauma Patch dans un même combat : point de bouche, katana affiché seulement en mêlée, soin de 4 PV et règles de PA vérifiées. Planche au même cadrage inspectée. Modèle roux promu dans le catalogue local avec sauvegarde de la variante en armure, crédits de la source et neuf clips. Godot vérifie les 256 identités et rejoue Grid 7 depuis le handoff de la sauvegarde, avec 2 PA pour deux cases. Preuves sur E:/CyberCity2085-3d-lab/outputs/rook-identity-candidates, sélection personnelle sous personal-delivery. Suite : comparer les identités de Longshot et Oracle au portrait et regrouper la livraison Windows personnelle.

- 3D-NAMED-AGENT-PALETTE — DONE pour la finition couleur locale de Longshot et Oracle. Comparatif Godot dans Server Room : cyan vers violet pour Longshot et violet vers une teinte plus terne pour Oracle. Géométrie, rig et clips identiques. Deux identités GLB exactes et 256 modèles chargés, dont 236 animés. Contrat Godot : 309 actions agents et soutien, 800 actions ennemies, 60 véhicules. Preuves sur E:/CyberCity2085-3d-lab/outputs/named-agent-palette.

- 3D-NAMED-SQUAD-VISUAL-REVIEW — IN_PROGRESS. La capture Godot Full HD de Grid 7 charge les six GLB exacts du handoff, dont Null, Wraith-7 et Titan. Comparatif avec les portraits du HUD inspecté, cadrages extraits sans agrandissement. Null porte encore une capuche qui masque les cheveux clairs. Wraith-7 est gris-olive avec des capteurs orange. Titan se distingue par le gabarit et le canon, mais ses plaques jaunes effacent l'identité sombre du portrait. Preuves et rapport Godot sur E:/CyberCity2085-3d-lab/outputs/named-squad-visual-review. Suite : tester une finition sombre avec capteurs violets sur Titan, puis une tête adaptée pour Null.

- 3D-ALLIED-ROBOT-LIVERIES — DONE pour les matériaux promus localement. Wraith-7 reçoit un blindage gris bleuté et des capteurs violets. Titan conserve une patine olive sur un blindage assombri, sans ajout de capteur. Maillages, squelettes et animations identiques. Deux variantes examinées dans Grid 7, six GLB exacts chargés et sélection par profondeur vérifiée. 352 empreintes vérifiées dans la sélection. Preuves, anciens GLB et staging sur E:/CyberCity2085-3d-lab/outputs/allied-robot-liveries. Suite : appliquer une retouche de silhouette à Null puis consolider le portable.

- 3D-NULL-SILVER-HEAD — DONE pour la promotion locale. Tête argentée reprise du modèle Silver Pistol, manteau et clips du psion conservés. Les deux premiers essais ont rejeté les matrices incompatibles. Le raccord final utilise le squelette du psion et rattache au crâne les influences incompatibles. Comparatif Grid 7 inspecté et test Godot Server Room réussi pour Psi Focus, marche et impact. 352 empreintes vérifiées. Ancien GLB, captures et sélection sous E:/CyberCity2085-3d-lab/outputs/null-silver-head. La coiffure est une adaptation, avec un col haut conservé. Suite : consolider le portable Windows et vérifier la sélection embarquée.

- 3D-PORTABLE-D3FA6CC8 — DONE pour le candidat Windows autonome. Build sur E: avec SkipInstaller et SkipTests, smoke intégré puis smoke depuis un autre répertoire avec PATH Windows réduit et profil isolé, sauvegarde de test relue. Les 352 empreintes et le contenu de l'index des 122 cartes correspondent à la sélection. Le projet et le Godot embarqués chargent exactement les six modèles de Grid 7 et rejouent Psi Focus, marche et impact de Null dans Server Room. Le pilote de test provient du dépôt. Preuves sur E:/CyberCity2085-3d-lab/outputs/null-silver-head/portable-proof et candidat E:/CyberCity2085-builds/cybercity-build-f6f000512c1e4a9eaffd01621464a830/dist/CyberCity2085. Raccourci physique, finition artistique globale et suite complète hors preuve de ce lot. Suite : reprendre les mesures et la revue au zoom tactique sur plusieurs familles de cartes.

- 3D-PORTABLE-PERF-THREE-FAMILIES — DONE pour les mesures sur le portable d3fa6cc8. Godot 4.6.3 Compatibility, RTX 5070 Ti, Full HD isométrique, deux séries de 240 images par carte. Temps d'image p95 au repos / effets : Blacksite Lab 5,52 / 5,04 ms, Subway Platform 4,18 / 4,20 ms, Convoy Crossing 3,77 / 3,79 ms. Neuf rafales par essai actif. Les trois rapports confirment la carte native et zéro sprite d'unité. Planche au zoom rapproché inspectée, avec occultation partielle au laboratoire et au métro. Echantillons courts sur un GPU, sans phase IA complète ni conclusion comparative de performance. Preuves sur E:/CyberCity2085-3d-lab/outputs/portable-d3fa6cc8-performance. Suite : comparer la lisibilité des impacts et les temps de phase sur des tours joués.

- 3D-PORTABLE-PLAYED-PHASES — DONE pour la mesure de neuf phases sur le portable d3fa6cc8. Sans capture simultanée : Factory Floor (5 alliés, 9 ennemis) 1,29–1,38 s et p95 image 7,55–7,78 ms, Convoy Crossing robots 0,79–0,89 s et 3,07–3,29 ms, PSI 0,94–1,05 s et 3,46–3,81 ms. Approche et tir joueur vérifiés en usine, armes robotiques vérifiées sur le convoi. Rejeu distinct avec capture en usine : six textes d'impact dégagés de quatorze barres, mais le rattachement visuel de plusieurs textes similaires reste ambigu dans la mêlée. Les portraits de test sont génériques. Captures et mesures sur E:/CyberCity2085-3d-lab/outputs/portable-d3fa6cc8-pacing. Suite : comparer un repère de rattachement des textes déportés sur ce même cas dense.

- 3D-IMPACT-TARGET-LEADERS — DONE dans les sources. Un trait discret relie le texte déporté au bord de la barre de vie de sa cible et disparaît avec le texte. Les labels proches gardent leur animation. Sur Factory Floor avec le Godot Windows et les GLB du portable, les trois phases passent. Cinq repères vérifiés sur six textes et quatorze barres, sans collision des textes, comparatif Full HD inspecté. Les traits peuvent se croiser en groupe dense. Preuves sur E:/CyberCity2085-3d-lab/outputs/impact-target-leaders. Suite : vérifier la lecture après changement d'angle et regrouper la correction dans le prochain portable.

- 3D-IMPACT-LEADERS-ROTATION — DONE pour le suivi du bord de la barre de vie pendant le changement d'angle. Seuls les traits encore visibles sont actualisés et la ligne est recalculée lorsque son ancrage change. Le rejeu Godot Factory Floor passe trois phases puis valide cinq ancrages sur les six textes avant et après un quart de tour. Le premier lancement a rejeté une erreur de syntaxe du test, corrigée avant la relance. Captures inspectées sous E:/CyberCity2085-3d-lab/outputs/impact-target-camera-rotation. Le placement initial des textes se conserve à la rotation, ce qui peut rapprocher certains libellés de barres voisines pendant leur fondu. Suite : comparer un replacement après rotation avant regroupement dans le portable.

- 3D-IMPACT-CAMERA-REFLOW — DONE dans les sources. Après rotation, les textes encore visibles sont replacés sur la projection actualisée, avec fondu d'origine et traits synchronisés. Les premiers essais ont exposé un chevauchement lorsque le placement intervenait avant la projection finale. Le rejeu Godot corrigé sur Factory Floor passe trois phases et vérifie six textes sans recouvrement avant et après rotation, avec cinq ancrages contrôlés. Capture inspectée sur E:/CyberCity2085-3d-lab/outputs/impact-target-camera-reflow. Portée : un quart de tour et un scénario dense. Suite : regrouper la finition dans le portable et rejouer le cas embarqué.

- 3D-PORTABLE-B729F9BF — DONE pour le candidat Windows avec textes d'impact repositionnés. Build SkipInstaller et SkipTests, smoke intégré puis depuis un profil isolé et un PATH Windows minimal avec sauvegarde de test relue. Les 352 empreintes et l'index des 122 cartes correspondent à la sélection précédente. Le Godot et le projet embarqués passent Factory Floor avec 5 alliés, 9 ennemis et trois phases, six textes sans recouvrement avant/après rotation et cinq ancrages contrôlés. Candidat sur E:/CyberCity2085-builds/cybercity-build-68b42f3534534bfa96b10f91ff21b618/dist/CyberCity2085 et preuves sur E:/CyberCity2085-3d-lab/outputs/impact-target-camera-reflow/portable. Suite : revenir aux écarts artistiques structurants sur les cartes et aux cas d'équilibrage encore ouverts.

- TACTICAL-BLACKSITE-PAIRED-SEEDS — DONE pour quatre combats isolés sur le Godot et le projet embarqués du portable b729f9bf. Mêmes PV de déploiement, graines 17 et 47. Graine 17 : fusil tour 3, soin tour 4, Longshot 36/41 puis 41/41, mais Oracle 41/41 puis 30/41. Graine 47 : deux victoires tour 4, Longshot 34/41 puis 40/41, Oracle 30/41 dans les deux cas. Street Medic rend 5 et 13 PV. Sept tests Python de composition passent. Le soin ne garantit pas une meilleure santé globale et les règles restent inchangées pour ces scénarios. Preuves sur E:/CyberCity2085-3d-lab/outputs/portable-blacksite-paired-seeds. Suite : comparer d'autres objectifs ou poursuivre les écarts artistiques repérés au zoom tactique.

- 3D-WORKSHOP-SURFACE-FINISH — DONE pour Factory Floor, IN_PROGRESS pour Server Room. Le nouveau profil ajoute un grain d'acier aux 24 primitives de consoles, supports et rouleaux de Factory Floor. Géométrie inchangée, console comparée en gros plan et GLB promu avec empreinte mise à jour. Les 38 primitives candidates de Server Room restent en essai : le mur masque le plan de travail au cadrage choisi. Huit captures Godot passent, quatre en combat et quatre cadrages ciblés. Preuves sur E:/CyberCity2085-3d-lab/outputs/workshop-surface-finish. Suite : cadrer un poste visible de Server Room puis revoir la finition de cette carte.

- 3D-SERVER-ROOM-WORKSHOP — DONE pour la finition des surfaces. Le cadrage du pupitre central montre le grain sur les commandes et le chant, auparavant unis. Les deux captures ciblées rendent la carte et les unités natives. Les nœuds, accesseurs et primitives géométriques sont identiques. Le GLB de Server Room est promu et la sélection inclut Factory Floor et Server Room, avec les anciens GLB conservés. Preuves sur E:/CyberCity2085-3d-lab/outputs/workshop-surface-finish. Suite : poursuivre les finitions par famille avant de refaire un portable.

- 3D-SUBWAY-PLATFORM-FURNITURE — DONE pour les matériaux promus localement. Grain d'émail sur les assises bleues, mains courantes et nez de marche (32 primitives UV). Deux captures Godot ciblées réussies et comparatif du banc nord inspecté. Nœuds, accesseurs et géométrie inchangés. Test de dégagement des deux sorties de voie réussi. GLB précédent, comparatif et index de sélection sous E:/CyberCity2085-3d-lab/outputs/subway-platform-furniture. Suite : comparer les surfaces des cartes extérieures et regrouper les finitions dans le portable.

- 3D-CONVOY-BARRIER-RELIEF — DONE pour les glissières de Convoy Crossing. La projection de route qui rayait les couronnes est remplacée par le béton d'origine avec UV dédiés et relief discret. Trois captures Godot passent, la première variante de relief seul laissait les rayures et la finale rend la silhouette lisible. Les surfaces restent assez uniformes au cadrage. Positions, indices, normales de géométrie et nœuds identiques. GLB promu et sélection mise à jour avec sauvegarde sous E:/CyberCity2085-3d-lab/outputs/convoy-barrier-relief. Suite : vérifier la sélection consolidée du portable.

- 3D-PORTABLE-FOUR-MAP-FINISHES — DONE pour le candidat Windows consolidé. Le premier assemblage a repris quatre GLB précédents car les empreintes des retouches n'étaient pas encore approuvées dans optimized_map_exports.json. Les quatre paires ont été corrigées, le résolveur vérifié sur les 92 GLB et le candidat actualisé avec les quatre fichiers approuvés. Smoke intégré réussi au premier assemblage, puis 352 empreintes et index 122 cartes vérifiés sur le package actualisé. Godot embarqué charge Factory Floor, Server Room, Subway Platform et Convoy Crossing en Full HD, zéro sprite d'unité. Un test Python de sélection réussi. Candidat E:/CyberCity2085-builds/cybercity-build-240c055029ce43278091c1aaa12dd3a6/dist/CyberCity2085, preuves sur E:/CyberCity2085-3d-lab/outputs/convoy-barrier-relief/portable-proof. Suite : revenir aux écarts artistiques structurants et aux conditions d'objectifs distinctes.

- TACTICAL-OBJECTIVE-COMPOSITION-MATRIX — DONE pour 24 simulations Python isolées, quatre compositions, graines 17 et 47. Data Theft sur Warehouse Floor et Extract sur Medical Clinic : 16 victoires sans perte. Sur Containment à Convoy Crossing, la composition de soutien gagne en 24 et 25 tours sans perte et sans First Aid, le fusil en 28 et 29 tours avec deux pertes, l'armure en 38 et 40 tours sans perte, le profil mixte perd deux fois. Ce contraste porte sur ces profils entiers et la politique de simulation, sans preuve d'un déséquilibre d'une capacité. Règles inchangées. 23 tests Python et deux régressions Godot de confinement passent. Preuves sur E:/CyberCity2085-3d-lab/outputs/objective-composition-matrix. Suite : reproduire le contraste mixte/soutien en combat Godot sur un objectif de confinement.

- TACTICAL-NATIVE-CONTAINMENT-COMPOSITIONS — DONE pour une paire Godot isolée sur Convoy Crossing, graine 17. Le pilote utilise les entrées normales et la carte du portable, avec assertion de modèle natif pour chaque allié au départ. Le profil mixte gagne au tour 13 avec 19 attaques. Avec les deux robots de soutien, le pilote ne tire pas et perd au tour 18 par franchissement de la ligne, tous les alliés vivants. Le contraste de simulation Python ne se reproduit pas sous ce pilote Godot, qui ne joue que tir, mêlée et déplacement et ne défend pas explicitement la ligne. Le libellé d'orientation de la fixture réutilisée mentionne un terminal. Règles inchangées. Deux captures terminales et journaux sous E:/CyberCity2085-3d-lab/outputs/native-containment-compositions. Suite : comparer un pilote qui garde la ligne et expliquer l'absence de contact de l'escouade de soutien.

- TACTICAL-NATIVE-CONTAINMENT-GUARD — DONE pour une paire Godot sur Convoy Crossing, graine 17. Le pilote choisit une case de garde accessible, ne cible que les ennemis visibles et utilise Overwatch. Le premier essai visait une case trop restrictive et a produit deux défaites sans contact. L'essai de recherche large a dépassé la limite du lanceur pour le soutien. La version finale choisit une route avant d'évaluer le déplacement et les deux profils gagnent au tour 45 sans perte. Mixte : cinq tours de contact, 13 attaques directes. Soutien : six tours de contact, 17 attaques directes. Le même soutien sans garde perdait sans tirer, ce qui motive une interprétation en termes de placement et de politique de test. Règles de jeu inchangées. Captures et journaux sous E:/CyberCity2085-3d-lab/outputs/native-containment-guard, sous-dossiers route-mixed et route-support. Suite : revenir aux écarts artistiques sur les cartes et unités.

- 3D-TITAN-STEEL — DONE pour la livrée locale. L'atlas de Titan donne aux plaques jaunes un acier gris bleuté, avec conservation du contraste des creux et de l'usure. Les deux captures Grid 7 passent avec les six identités natives. Comparatif inspecté : la différence de matière est visible, les capteurs et la silhouette restent ceux du modèle précédent. Géométrie, squelette et clips identiques. GLB local promu, empreinte et preuve actualisées sous E:/CyberCity2085-3d-lab/outputs/titan-sensor-palette. Suite : comparer une finition graphique des capteurs et grouper la prochaine sélection portable.

- 3D-TITAN-HULL-OPTICS — DONE pour les indicateurs du haut de coque. Masque d'émission violet ciblé sur les UV de 25 triangles. Grid 7 charge les six modèles natifs. Comparatif inspecté : un repère violet ressort sous la barre de vie à cet angle. Les deux zones du masque ne se distinguent pas séparément sur cette vue. Maillage, squelette et clips identiques. GLB local promu, empreinte et preuve actualisées sous E:/CyberCity2085-3d-lab/outputs/titan-hull-optics. Suite : appliquer une revue groupée des véhicules puis consolider le portable.

- 3D-GENERATED-GROUND-VEHICLE-MATERIALS — DONE pour le lot de cinq véhicules générés sur trois cartes. Le test a exposé l'absence de cartes PBR pour le démineur et le camion antiaérien. Ajout de rugosité et métallicité depuis l'albédo, sans repeindre les châssis. Vingt captures Godot passent avec identités exactes, PBR et quatre angles par véhicule. Un essai avec délai de 45 s a expiré après quatre véhicules et la relance a passé. Maillages et accesseurs d'animation identiques. Deux GLB promus et index actualisé sous E:/CyberCity2085-3d-lab/outputs/generated-vehicle-tactical-review. Suite : regrouper les finitions de Titan et des véhicules dans le portable.

- 3D-PORTABLE-TITAN-SERVICE-VEHICLES — DONE pour le candidat autonome Windows. L'assemblage SkipInstaller et SkipTests embarque Titan et les deux véhicules PBR ainsi que les quatre cartes retouchées du lot précédent. 352 empreintes et 122 identifiants vérifiés. Smoke intégré et smoke isolé avec sauvegarde relue. Contrat Godot embarqué : 256 modèles, 236 animés, 309 actions agents et soutien, 800 actions ennemies, 60 véhicules. Grid 7 charge les six modèles exacts et le lot véhicules passe sur trois cartes, quatre angles par modèle. Portable sur E:/CyberCity2085-builds/cybercity-build-1d6afed2c2e8424f82533b201494c4e8/dist/CyberCity2085 et preuves sur E:/CyberCity2085-3d-lab/outputs/generated-vehicle-tactical-review/portable-proof. Suite : comparer les familles encore visuellement faibles au zoom tactique et vérifier la couverture réelle des identités déployables.

- 3D-DEPLOYED-MEDIC-IDENTITIES — DONE pour les agents de rôle medic transmis par le pont. Le roster tactique choisit trois modèles médicaux déjà livrés au lieu de laisser l'identité implicite. Aucune nouvelle classe de recrutement. Cinq tests Python passent, dont trois apparences distinctes avec First Aid conservé. Le handoff de test créé par le pont charge Echo, Iris et Mara avec leurs GLB exacts sur Server Room, sélection par profondeur vérifiée. Preuves sur E:/CyberCity2085-3d-lab/outputs/deployed-medic-identities. Suite : comparer les identités ennemies générées aux GLB embarqués et intégrer le pont au prochain portable.

- 3D-GENERATED-ENEMY-CATALOGUE-AUDIT — DONE pour l'inventaire des identités sur 6176 rencontres Godot générées, 12 thèmes, huit contextes, quatre risques et deux contrats de robots géants. 137 identités d'ennemis et véhicules, 135 fichiers exacts, les deux clés implicites mutant sniper et mutant psi ont un alias natif déclaré et présent. Aucune clé explicite manquante ni identité sans fichier ou alias. Le premier essai avec preload du champ natif exposait un chargement trop tôt des signaux Godot. Le contrôle final utilise un chargement différé, journal sans erreur. Preuves sur E:/CyberCity2085-3d-lab/outputs/generated-enemy-catalogue-audit. Vérification de présence sur un échantillon, distincte du chargement et de la qualité artistique. Suite : comparer en situation les deux alias et les variantes ennemies les moins lisibles.

- 3D-LEGACY-MUTANT-SPECIALISTS — DONE pour les deux alias en combat 3D. Le pilote reprend deux ennemis issus du générateur et retire leur identité explicite pour rejouer le chemin implicite. Godot embarqué charge Gasmask Scavenger et Acid Psychic, sans corps sprite, joue Shoot et PsiCast, résout les impacts et rend la main au joueur. Les ennemis sont rapprochés pour rendre les actions visibles. Captures inspectées sur E:/CyberCity2085-3d-lab/outputs/generated-enemy-catalogue-audit/legacy-mutants. Erreur de calibration manette sans effet sur ce rejeu. Suite : comparer une nouvelle famille dont les rôles restent proches visuellement.

- 3D-NOVATEK-ROLE-COLORS — DONE pour les finitions lourde et PSI. Le lourd reçoit des plaques cuivrées, le PSI des tons violets. Les deux teintes se distinguent au zoom tactique sur Convoy Crossing. Deux rejeux Godot, trois phases chacun, six identités natives et le même recul de PV sur les trois phases. Maillage, squelette et clips identiques. GLB locaux promus et index actualisé sous E:/CyberCity2085-3d-lab/outputs/novatek-role-colors. Suite : comparer d'autres familles et regrouper la prochaine sélection portable.

- 3D-PORTABLE-NOVATEK-MEDICS — DONE pour le candidat Windows autonome. Assemblage du pont des médecins et des deux livrées Novatek. 352 empreintes et 122 identifiants de carte vérifiés. Smoke intégré et smoke isolé avec sauvegarde relue. Les 29 tests et 13 sous-tests du pont Python passent. Le Godot embarqué rejoue les six identités Novatek et trois phases sur Convoy Crossing. La répartition des médecins a été testée via le pont source et une scène isolée, pas au lancement depuis le menu Windows. Portable sur E:/CyberCity2085-builds/cybercity-build-7098410ebbd545ac8d42dfdb25b3010d/dist/CyberCity2085, preuves sur E:/CyberCity2085-3d-lab/outputs/novatek-role-colors/portable-proof. Suite : comparer les familles encore visuellement faibles et vérifier les objectifs ouverts.

- 3D-PORTABLE-MAP-ALIAS-EQUIVALENCE — DONE pour le portable Novatek. Godot Windows importe les 92 GLB et valide leurs 122 identifiants. Les 30 partages ont des PNG de même empreinte, les mêmes murs relevés et la même grille embarquée. Civic Plaza 11, Elevated Freeway 09 et Ruined Clinic 08 rendent les variantes en Full HD, carte et unités natives, zéro sprite. Preuves sur E:/CyberCity2085-3d-lab/outputs/novatek-role-colors/portable-proof. Le contrôle technique ne classe pas la qualité artistique des 92 décors. Suite : comparer et corriger les choix d'occultation sur les cartes de transport et intérieures.

- 3D-TRANSIT-ALLY-LOWER-CUTAWAY — DONE dans les sources. Le cadrage escouade teste aussi le bas du corps des alliés visibles, comme pour l'agent actif. Un obstacle de test, placé sur le rayon bas seulement, disparaît en cadrage escouade et reste affiché en cadrage individuel. Subway Platform, Metro Interchange et Train Tunnel passent ce test et le rejeu natif Full HD, avec rotation, sélection et mouvement. Le volume de régression est synthétique, et le comportement est vérifié sur les cartes et modèles du portable, avec sources du runtime corrigé. Preuves sur E:/CyberCity2085-3d-lab/outputs/transit-ally-lower-cutaway. Suite : comparer l'occultation sur les intérieurs denses puis consolider le portable.

- 3D-AUTHORED-LOWER-CUTAWAY — DONE pour trois décors réels. Le test cherche une case libre où le rayon haut passe et le rayon bas touche un obstacle. Godot vérifie l'occultation sur les cuves de Blacksite Lab (13,2), le mur ouest de Subway Platform (0,0) et la cloison nord de Ruined Clinic 08 (19,1). Les trois captures natives de l'escouade passent. La première invocation du test envoyait un tableau non typé, corrigé avant relance. La preuve valide l'intersection sur les volumes du décor, pas toute la jouabilité depuis ces cases. Journaux sur E:/CyberCity2085-3d-lab/outputs/interior-authored-ally-cutaway. Suite : consolider le runtime d'occultation dans le portable Windows.

- 3D-PORTABLE-SQUAD-CUTAWAY — DONE pour le candidat autonome Windows. L'assemblage SkipInstaller et SkipTests intègre l'occultation du bas du corps des alliés en cadrage escouade. 352 empreintes et 122 identifiants de carte vérifiés. Smoke intégré et smoke isolé avec sauvegarde relue. Le Godot embarqué passe les contrôles synthétique et sur obstacles natifs, ainsi que les captures de combat, sur Blacksite Lab, Subway Platform et Ruined Clinic 08. Candidat E:/CyberCity2085-builds/cybercity-build-87606d1f283a41579e2b24009b0b803b/dist/CyberCity2085, preuves sur E:/CyberCity2085-3d-lab/outputs/interior-authored-ally-cutaway/portable-proof. Suite : revenir aux familles dont la lisibilité reste insuffisante et aux actions tactiques encore ouvertes.

- DONE — Identifier dans le journal Godot le rendu natif ou le repli 2,5D et sa cause. Vérifié sur Subway Platform.

- DONE — Vérifier la référence GLB transmise par le pont sur Grid 7 et inventorier les 122 résolutions de carte pour les sources et le répertoire portable.

- DONE — Identifier la configuration Ctrl+5 et capturer le déploiement natif de Grid 7 en Full HD avec contrôle des six modèles alliés.

- DONE — Vérifier Grid 7 via la boîte de commandes du processus Godot persistant.

- DONE — Signaler les unités affichées en sprite dans une carte chargée en 3D native.

- IN_PROGRESS — Finition de Rook. L’essai de métallicité sur les vêtements a été comparé en jeu, avec un effet trop discret pour le retenir.

- DONE — Promouvoir la finition mate des vêtements de Rook après comparaison sur Grid 7.

- DONE — Renforcer le contraste de Bastion et Sentinel face à leurs châssis ennemis sur Convoy Crossing.

- DONE — Rendre reproductibles les deux livrées de recrues et valider leurs animations et actions après promotion.

- DONE — Patiner le béton des glissières de Convoy Crossing en préservant leur géométrie.

- DONE — Vérifier l’inclusion des quatre GLB récemment promus dans la sélection du prochain portable.

- DONE — Assembler et vérifier le candidat portable intégrant Rook, Bastion, Sentinel, Convoy Crossing et les nouvelles icônes tactiques.

- DONE — Récupérer l’espace des GLB dupliqués entre les deux portables récents et vérifier les empreintes des deux versions.

- DONE — Rapprocher les preuves de capture du catalogue complet avec les empreintes du portable actuel.

- DONE — Rejouer le tir au Magnum, le katana et les soins de Rook avec le Godot et le GLB du portable actuel.

- IN_PROGRESS — Carabine de Rook. Montage candidat et déclenchement de Plasma Burst vérifiés, revue du contact et sélection selon l’équipement ouvertes.

- IN_PROGRESS — Carabine de Rook. Le comparatif à distance confirme qu’une pose de carabine dédiée reste nécessaire.

- IN_PROGRESS — Carabine de Rook. Main d’appui ajustée et vérifiée dans Godot ; orientation et intégration encore ouvertes.

- IN_PROGRESS — Carabine de Rook. Axe horizontal et appui corrigés dans le candidat ; intégration selon l’arme équipée ouverte.

- DONE — Sélectionner la carabine ou le pistolet de Rook en fonction de Plasma Burst ou Magnum Shot.

- DONE — Vérifier l’animation et la bouche de la carabine avec les actions de Rook transmises par le pont sur Grid 7.

- DONE — Afficher le Mono-Knife à la place du katana lors de Silent Kill pour Rook.

- DONE — Faire partir le traceur de Longshot du canon de son fusil 3D intégré.

- DONE — Corriger le pan de manteau de Longshot qui s’étire pendant le tir de précision.

- DONE — Metro Interchange : restaurer le pavage sous la borne occultable et préserver les rails. Revue des autres familles de cartes et livraison finale ouvertes.

- DONE — Heavy Breacher : contraste de la livrée sur Convoy Crossing et Server Room. TODO — revue en mouvement et reprise du grain et de la topologie du corps.

- DONE — Heavy Breacher : contraste contrôlé en marche dans deux combats natifs. TODO — reprendre le raccord près de la séparation de l’arme et vérifier la pose de tir.

- IN_PROGRESS — Heavy Breacher : la fermeture de deux petits contours ne change pas la lecture au zoom tactique. Reprendre le contour principal dans la source équipée.

- DONE — Quatre livrées de camions de Convoy Crossing comparées à cadrage identique dans Godot.

- DONE — Bitume restauré au centre des cinq empreintes de camouflage du convoi. TODO — raccord autour des lignes jaunes et des contours.

- DONE — Halo de bitume réduit autour des marquages jaunes sur Convoy Crossing. Interruption de peinture d’origine encore visible près du cargo.

- DONE — Server Room : carrelage restauré au centre des empreintes des baies occultables et de la console. TODO — inspecter la variante intérieure 05.

- DONE — Variante Server Room 05 : sol des baies retouché selon son agencement et comparé dans Godot.

- DONE — Factory Floor : tôle restaurée sous deux rayonnages et deux consoles, sans dupliquer les marquages.

- DONE — Heavy Breacher : matière du fusil distinguée de la tenue et revue dans deux environnements natifs. TODO — raccord géométrique de la manche.

- DONE — Index de sélection et preuves par identifiant actualisés après les retouches ; package autonome final encore ouvert.

- DONE — Phantom : capteurs cyan et cellule atténuée, actions natives EMP Pulse et Sensor Lock vérifiées sur deux cartes.

### Cinematic close-up study

- [x] CINE-01 Render a standalone Longshot close-up using the existing Godot project and tactical rig.
- [x] CINE-01B Arcade-matched facial texture projected on the skinned mesh for Longshot.
- [x] CINE-01C Adjust facial proportions and framing against the Arcade-based texture.
- [x] CINE-01D Continuous cinematic head and neck, reviewed against the texture.
- [x] CINE-01E Costume and prop texture for the Longshot shot.
- [x] CINE-01F Bind costume UVs to the opening pose and verify the clay pass.
- [x] CINE-01G Restore collar lining and knit detail during the head lift.
- [x] CINE-01H Extend the neck into the upper chest and check both shoulder anchors.
- [x] CINE-01I Align the moving neckline and chest knit across both surfaces.
- [x] CINE-01J Lower the cinematic head while retaining the shoulder anchors.
- [x] CINE-02a Render standalone Blender/Godot Longshot with shared neck weights, animated eyes, three facial shapes and clay comparison.
- [x] CINE-02b Render and inspect the neon pass, animated mouth, eye shifts, swept hair and fitted shoulder pads in native 1080p.
- [x] CINE-02c Compare the Arcade portrait and two renders, inspect blinks and collar, correct tooth silhouette and mouth lighting.
- [x] CINE-CAST-01 Verify five Arcade identities and render Wraith-7 in colour and clay.
- [x] CINE-CAST-ROOK Render the first Rook study with an individual face, outfit and dialogue.
- [ ] CINE-BODY IN_PROGRESS. Target BG3 quality for all five bodies, garment textures and armour. Four human garments now use contact shading. Check anatomy, hands, seams and silhouette in motion.
- [ ] CINE-TACTICAL v223. Revoir reflets du dos Longshot et pli des manches Rook en combat.
- [ ] CINE-TACTICAL IN_PROGRESS. All five agents selected and moved after arrival on 122 maps. Restore equipment, check other actions, campaign entry points and packaging.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS Reprendre les jambes et appuis des quatre humains, actualiser les plans de Rook et revoir les reflets des manches.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v128. Revoir Longshot au niveau du debardeur et du harnais. Poursuivre la validation en mission.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v125. Verifier les reflets du metal de Wraith-7 par rapport a robot_66.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v124. Revoir la profondeur de l emmanchure et les tenues des autres agents a la lumiere du terrain.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v123. Affiner les coutures et le grain du cuir de Rook en marche.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS Revoir les poches et le col de la veste Oracle a mi-distance. Verifier ensuite la silhouette du col de Rook.
- [ ] CINE-ROOK-STUDIO / CINE-ORACLE-STUDIO v99. Revoir la coiffure et les couleurs d'Oracle, le matelassage de Null et la patine de Wraith-7.
- [ ] CINE-NULL-STUDIO / CINE-MATERIALS v130. Verifier les reflets en mission puis les sangles dorsales de Longshot.
- [ ] CINE-NULL-STUDIO / CINE-MATERIALS v118. Examiner les mains pres des vestes pendant la marche et poursuivre la validation des corps.
- [ ] CINE-NULL-STUDIO / CINE-MATERIALS v117. Affiner les racines au front et la transition vers la raie de Null. Revoir les volumes des corps en mouvement.
- [ ] CINE-NULL-STUDIO / CINE-MATERIALS v116. Assouplir les meches trop paralleles sur le profil de Null.
- [ ] CINE-NULL-STUDIO / CINE-MATERIALS v115. Fermer le jour sous les plaques du col et revoir la silhouette de profil.
- [ ] CINE-NULL-STUDIO / CINE-MATERIALS v114. Revoir la hauteur du col et les plis en mouvement face au portrait Arcade.
- [ ] CINE-NULL-STUDIO / CINE-WRAITH-7-STUDIO v100. Poursuivre la finition des meches d'Oracle et de la silhouette du masque de Wraith-7.
- [ ] CINE-ORACLE-STUDIO / CINE-MATERIALS Verifier le volume du bras et la posture des jambes sur le modele en pied.
- [ ] CINE-ORACLE-STUDIO / CINE-MATERIALS v127. Revoir la silhouette de profil et les plis de la veste sous la lumiere du terrain.
- [ ] CINE-ORACLE-STUDIO / CINE-TACTICAL v120. Verifier les poses de couverture et les cartes avec les dernieres corrections de mouvement.
- [ ] CINE-ORACLE-STUDIO / CINE-MATERIALS Verifier les plis sous un autre eclairage et revoir les cols face aux portraits Arcade. Rapprocher le masque de Wraith-7 du portrait.
- [ ] CINE-ORACLE-STUDIO / CINE-MATERIALS v102. Revoir la silhouette de Wraith-7 et les transitions tactiques dans le lancement persistant.
- [ ] CINE-TACTICAL / CINE-INTRO v389. Test Windows assemble corrige et rejoue en headless et GPU. Verification de la version distribuee restante.

- [ ] CINE-ROSTER v420. Portrait 42 masculin pour Samurai-102, Sniper-14 et Psi-53. 95/175. Prochain groupe (agent_male_43).

- [ ] CINE-ROSTER v419. Portrait 41 masculin pour Samurai-88, Sniper-10 et Psi-82. 94/175. Prochain groupe (agent_male_42).

- [ ] CINE-ROSTER v418. Portrait 40 masculin pour Samurai-77, Sniper-16 et Psi-155. 93/175. Prochain groupe (agent_male_41).

- [ ] CINE-ROSTER v417. Portrait 39 masculin pour Samurai-97, Sniper-46 et Psi-74. 92/175. Prochain groupe (agent_male_40).

- [ ] CINE-ROSTER v416. Portrait 38 masculin pour Samurai-176, Sniper-45 et Psi-27. 91/175. Prochain groupe (agent_male_39).

- [ ] CINE-ROSTER v415. Portrait 37 masculin pour Samurai-187, Sniper-9 et Psi-67. 90/175. Prochain groupe (agent_male_38).

- [ ] CINE-ROSTER v414. Portrait 36 masculin pour Samurai-76, Sniper-33 et Psi-130. 89/175. Prochain groupe (agent_male_37).

- [ ] CINE-ROSTER v413. Portrait 35 masculin pour Samurai-40, Sniper-160 et Psi-18. 88/175. Prochain groupe (agent_male_36).

- [ ] CINE-ROSTER v412. Portrait 34 masculin pour Samurai-7, Sniper-74 et Psi-21. 87/175. Prochain groupe (agent_male_35).

- [ ] CINE-ROSTER v411. Portrait 33 masculin pour Samurai-46, Sniper-61 et Psi-77. 86/175. Prochain groupe (agent_male_34).

- [ ] CINE-ROSTER v410. Portrait 32 masculin pour Samurai-38, Sniper-11 et Psi-101. 85/175. Prochain groupe (agent_male_33).

- [ ] CINE-ROSTER v409. Portrait 31 masculin pour Samurai-63, Sniper-8 et Psi-7. 84/175. Prochain groupe (agent_male_32).

- [ ] CINE-ROSTER v408. Portrait 30 masculin pour Samurai-30, Sniper-24 et Psi-17. 83/175. Prochain groupe (agent_male_31).

- [ ] CINE-ROSTER v407. Portrait 29 masculin pour Samurai-87, Sniper-63 et Psi-1. 82/175. Prochain groupe (agent_male_30).

- [ ] CINE-ROSTER v406. Portrait 28 masculin pour Samurai-6, Sniper-6 et Psi-328. 81/175. Prochain groupe (agent_male_29).

- [ ] CINE-ROSTER v405. Portrait 27 masculin pour Samurai-5, Sniper-2 et Psi-37. 80/175. Prochain groupe (agent_male_28).

- [ ] CINE-ROSTER v404. Portrait 26 masculin pour Samurai-29, Sniper-109 et Psi-36. 79/175. Prochain groupe (agent_male_27).

- [ ] CINE-ROSTER v403. Portrait 24 masculin pour Samurai-142, Sniper-50 et Psi-13. 78/175. Prochain groupe (agent_male_26).

- [ ] CINE-ROSTER v402. Portrait 23 masculin pour Samurai-13, Sniper-78 et Psi-3. 77/175. Prochain groupe (agent_male_24).

- [ ] CINE-ROSTER v401. Portrait 22 masculin pour Samurai-34, Sniper-62 et Psi-86. 76/175. Prochain groupe (agent_male_23).

- [ ] CINE-ROSTER v400. Portrait 21 masculin pour Samurai-39, Sniper-3 et Psi-33. 75/175. Prochain groupe (agent_male_22).

- [ ] CINE-ROSTER v399. Portrait 19 masculin pour Samurai-1, Sniper-97 et Psi-63. 74/175. Prochain groupe (agent_male_21).

- [ ] CINE-ROSTER v398. Portrait 18 masculin pour Samurai-35, Sniper-77 et Psi-139. 73/175. Prochain groupe (agent_male_19).

- [ ] CINE-ROSTER v397. Portrait 17 masculin pour Samurai-50, Sniper-110 et Psi-9. 72/175. Prochain groupe (agent_male_18).

- [ ] CINE-ROSTER v396. Portrait 15 masculin pour Samurai-119, Sniper-69 et Psi-288. 71/175. Prochain groupe (agent_male_17).

- [ ] CINE-ROSTER v395. Portrait 13 masculin pour Samurai-47, Sniper-54 et Psi-35. 70/175. Prochain groupe (agent_male_15).

- [ ] CINE-ROSTER v394. Portrait 12 masculin pour Samurai-132, Sniper-13 et Psi-57. 69/175. Prochain groupe (agent_male_13).

- [ ] CINE-ROSTER v393. Portrait 11 masculin pour Samurai-57, Sniper-1 et Psi-85. 68/175. Prochain groupe (agent_male_12).

- [ ] CINE-ROSTER v392. Portrait 10 masculin pour Samurai-10, Sniper-7 et Psi-22. 67/175. Prochain groupe (agent_male_11).

- [ ] CINE-ROSTER v391. Portrait 09 masculin pour Samurai-11, Sniper-37 et Psi-140. 66/175. Prochain groupe (agent_male_10).

- [ ] CINE-ROSTER v390. Portrait 08 masculin pour Samurai-85, Sniper-42 et Psi-129. 65/175. Prochain groupe (agent_male_09).

- [ ] CINE-ROSTER v389. Portrait 06 masculin pour Samurai-24, Sniper-32 et Psi-41. 64/175. Prochain groupe (agent_male_08).

- [ ] CINE-ROSTER v388. Portrait 05 masculin pour Samurai-16, Sniper-103 et Psi-14. 63/175. Prochain groupe (agent_male_06).

- [ ] CINE-ROSTER v387. Portrait 04 masculin pour Samurai-56, Sniper-5 et Psi-12. 62/175. Prochain groupe (agent_male_05).

- [ ] CINE-ROSTER v386. Portrait 03 masculin pour Samurai-20, Sniper-18 et Psi-44. 61/175. Prochain groupe (agent_male_04).

- [ ] CINE-ROSTER v385. Portrait 02 masculin pour Samurai-116, Sniper-151 et Psi-2. 60/175. Prochain groupe (agent_male_03).

- [ ] CINE-ROSTER v384. Portrait 01 masculin pour Samurai-36, Sniper-23 et Psi-66. 59/175. Prochain groupe (agent_male_02).

- [ ] CINE-ROSTER v383. Portrait 50 pour Samurai-6, Sniper-57 et Psi-135. 58/175. Prochain groupe (agent_male_01).

- [ ] CINE-ROSTER v382. Portrait 49 pour Samurai-85, Sniper-209 et Psi-22. 57/175. Prochain groupe (agent_female_50).

- [ ] CINE-ROSTER v381. Portrait 48 pour Samurai-2, Sniper-10 et Psi-249. 56/175. Prochain groupe (agent_female_49).

- [ ] CINE-ROSTER v380. Portrait 47 pour Samurai-30, Sniper-35 et Psi-61. 55/175. Prochain groupe (agent_female_48).

- [ ] CINE-ROSTER v379. Portrait 46 pour Samurai-45, Sniper-16 et Psi-23. 54/175. Prochain groupe (agent_female_47).

- [ ] CINE-ROSTER v378. Portrait 45 pour Samurai-4, Sniper-147 et Psi-102. 53/175. Prochain groupe (agent_female_46).

- [ ] CINE-ROSTER v377. Portrait 43 pour Samurai-8, Sniper-77 et Psi-70. 52/175. Prochain groupe (agent_female_45).

- [ ] CINE-ROSTER v376. Portrait 42 pour Samurai-26, Sniper-76 et Psi-13. 51/175. Prochain groupe (agent_female_43).

- [ ] CINE-ROSTER v375. Portrait 41 pour Samurai-32, Sniper-55 et Psi-96. 50/175. Prochain groupe (agent_female_42).

- [ ] CINE-ROSTER v374. Portrait 40 pour Samurai-48, Sniper-5 et Psi-36. 49/175. Prochain groupe (agent_female_41).

- [ ] CINE-ROSTER v373. Portrait 38 pour Samurai-53, Sniper-25 et Psi-2. 48/175. Prochain groupe (agent_female_40).

- [ ] CINE-ROSTER v372. Portrait 37 pour Samurai-15, Sniper-15 et Psi-5. 47/175. Prochain groupe (agent_female_38).

- [ ] CINE-ROSTER v371. Portrait 36 pour Samurai-154, Sniper-22 et Psi-29. 46/175. Prochain groupe (agent_female_37).

- [ ] CINE-ROSTER v370. Portrait 35 pour Samurai-49, Sniper-11 et Psi-104. 45/175. Prochain groupe (agent_female_36).

- [ ] CINE-ROSTER v369. Portrait 34 pour Samurai-231, Sniper-45 et Psi-19. 44/175. Prochain groupe (agent_female_35).

- [ ] CINE-ROSTER v368. Portrait 33 pour Samurai-256, Sniper-33 et Psi-101. 43/175. Prochain groupe (agent_female_34).

- [ ] CINE-ROSTER v367. Portrait 32 pour Samurai-44, Sniper-108 et Psi-12. 42/175. Prochain groupe (agent_female_33).

- [ ] CINE-ROSTER v366. Portrait 31 pour Samurai-21, Sniper-21 et Psi-77. 41/175. Prochain groupe (agent_female_32).

- [ ] CINE-ROSTER v365. Portrait 30 pour Samurai-16, Sniper-12 et Psi-11. 40/175. Prochain groupe (agent_female_31).

- [ ] CINE-ROSTER v364. Portrait 28 pour Samurai-9 (femme), Sniper-36 et Psi-31. 39/175. Prochain groupe (agent_female_30).

- [ ] CINE-ROSTER v363. Portrait 27 pour Vanta (femme), Samurai-43 et Psi-40. 38/175. Prochain groupe (agent_female_28).

- [ ] CINE-ROSTER v362. Portrait 26 pour Mantis, Sniper-163 et Psi-9. 37/175. Prochain groupe (agent_female_27).

- [ ] CINE-ROSTER v361. Portrait 25 feminin pour Samurai-13, Sniper-60 et Psi-39. 36/175. Prochain groupe (agent_female_26).

- [ ] CINE-ROSTER v360. Portrait 24 pour Samurai-59, Sniper-100 et Psi-21. 35/175. Prochain groupe (agent_female_25).

- [ ] CINE-ROSTER v359. Portrait 23 pour Morrow (femme), Samurai-74 et Sniper-20. 34/175. Prochain groupe (agent_female_24).

- [ ] CINE-ROSTER v354. Portrait 22 pour Samurai-258, Sniper-56 et Psi-97. 33/175. Prochain groupe (agent_female_23).

- [ ] CINE-ROSTER v350. Portrait 21 pour Samurai-19, Sniper-192 et Psi-129. 32/175. Prochain groupe (agent_female_22).

- [ ] CINE-ROSTER v349. Portrait 20 feminin pour Samurai-17, Sniper-94 et Psi-55. 31/175. Prochain groupe (agent_female_21).

- [ ] CINE-ROSTER v348. Portrait 19 pour Samurai-24, Sniper-114 et Psi-169. 30/175. Prochain groupe (agent_female_20).

- [ ] CINE-ROSTER v346. Portrait 18 pour Samurai-12, Sniper-46 et Psi-25. 29/175. Prochain groupe (agent_female_19).

- [ ] CINE-ROSTER v345. Portrait 17 pour Samurai-42, Sniper-116 et Psi-48. 28/175. Prochain groupe (agent_female_18).

- [ ] CINE-ROSTER v344. Portrait 16 pour Samurai-168, Sniper-24 et Psi-57. 27/175. Prochain groupe (agent_female_17).

- [ ] CINE-ROSTER v343. Portrait 15 pour Oracle (femme), Samurai-31 et Sniper-156. 26/175. Prochain groupe (agent_female_16).

- [ ] CINE-ROSTER v342. Portrait 14 pour Iris, Samurai-22 et Psi-54. 25/175. Prochain groupe (agent_female_15).

- [ ] CINE-ROSTER v340. Portrait 13 pour Samurai-56, Sniper-69 et Psi-46. 24/175. Prochain groupe (agent_female_14).

- [ ] CINE-ROSTER v339. Portrait 12 pour Samurai-131, Sniper-85 et Psi-26. 23/175. Prochain groupe (agent_female_13).

- [ ] CINE-ROSTER v337. Portrait 11 pour Samurai-23, Sniper-51 et Psi-37. 22/175. Prochain groupe (agent_female_12).

- [ ] CINE-ROSTER v336. Portrait 09 pour Samurai-96, Sniper-65 et Psi-10. 21/175. Prochain groupe (agent_female_11).

- [ ] CINE-ROSTER v334. Portrait 05 pour Samurai-46, Sniper-88 et Psi-14. 20/175. Prochain groupe (agent_female_09).

- [ ] CINE-ROSTER v333. Portrait 03 pour Samurai-76, Sniper-102 et Psi-18. 19/175. Prochain groupe (agent_female_05).

- [ ] CINE-ROSTER v332. Portrait 01 pour Samurai-33, Sniper-119 et Psi-20. 18/175. Prochain groupe (agent_female_03).

- [ ] CINE-ROSTER v331. Portrait 10 pour Viper, Sniper-9 et Psi-15. 17/175. Prochain groupe (agent_female_01).

- [ ] CINE-ROSTER v330. Portrait 07 feminin pour Echo, Samurai-92 et Psi-62. 16/175. Prochain groupe Viper (agent_female_10).

- [ ] CINE-ROSTER v327. Portrait 04 pour Static, Samurai-25 et Psi-17. 15/175. Prochain groupe Echo (agent_female_07).

- [ ] CINE-ROSTER v325. Portrait 02 pour Warden, Sniper-19 et Psi-60. 14/175. Prochain groupe Static (agent_female_04).

- [ ] CINE-ROSTER v323. Portrait 39 pour Hex, Nova, Samurai-71 et Sniper-49. 13/175. Prochain groupe Warden (agent_female_02).

- [ ] CINE-ROSTER v322. Portrait 44 pour Kestrel, Wisp et Sniper-13. 12/175. Prochain groupe Hex et Nova (agent_female_39).

- [ ] CINE-ROSTER v320. Portrait 29 pour Katana, Pulse et Psi-16. 11/175. Prochain groupe Kestrel et Wisp (agent_female_44).

- [ ] CINE-ROSTER v319. Portrait 25 pour Static, Morrow et Samurai-9. 10/175. Prochain groupe Katana et Pulse (agent_female_29).

- [ ] CINE-ROSTER v317. Portrait 20 pour Kestrel, Echo et Psi-197. 9/175. Prochain groupe Static et Morrow (agent_male_25).

- [ ] CINE-ROSTER v314. Portrait 07 pour Katana, Wisp et Sniper-22. 8/175. Prochain groupe Kestrel et Echo (agent_male_20).

- [ ] CINE-ROSTER v313. Portrait 08 pour Ash, Lumen et Psi-30. 7/175. Prochain groupe Katana et Wisp (agent_male_07).

- [ ] CINE-ROSTER v311. Portrait 47 en studio et en combat pour quatre variantes masculines. 6/175. Prochain groupe Ash et Lumen.

- [ ] CINE-ROSTER v308. Tous les recrutements Arcade. 175 portraits recenses, 5 modeles studio. Prochain groupe agent_male_47 et variantes partagees.

- [ ] CINE-NULL-STUDIO v303. Regards aux quatre raccords et reaction du casque. Recenser les autres agents Arcade.

- [ ] CINE-ROOK-STUDIO v300. Contact des levres des quatre humains, 407 pauses controlees. Revoir les regards aux raccords et la reponse de Wraith-7.

- [ ] CINE-ROOK-STUDIO v298. Diction des trois humains, pauses et montage controles. Revoir la jointure laterale des levres.

- [ ] CINE-ORACLE-STUDIO v295. Oracle, mouvement des meches et ombre des paupieres. Revoir la diction et les reactions du groupe.

- [ ] CINE-LONGSHOT-STUDIO v290. Col de Longshot referme. Controle groupe des quatre nuques. Revoir les cheveux en mouvement.

- [ ] CINE-WRAITH-7-STUDIO v284. Poignets et doigts articules, prise actualisee. Verifier le mouvement des autres tenues.

- [ ] CINE-WRAITH-7-STUDIO v282. Capture groupee de cinq agents en couleur et sans textures. 30 echantillons compares. Revoir les finitions.

- [ ] CINE-LONGSHOT-STUDIO v277. Epaules et cou de Longshot et Oracle, articulation et montage des cinq agents. Revoir la finition des cheveux et de la nuque.

- [ ] CINE-TACTICAL v273. Transitions des bras et manches, cadrage du pont verifies. Poursuivre la revue des gros plans et controles des autres cartes.

- [ ] CINE-TACTICAL v269. Pose a deux mains sur sept accessoires longs. Revoir les transitions et le cadrage du pont.

- [ ] CINE-LONGSHOT-STUDIO v266. Revue groupee des cinq agents en 0,88 s depuis le montage. Longshot ajuste. Revoir les poses en mouvement.

- [ ] CINE-TACTICAL v262. 122/122 cartes avec kits de depart, retour et selection. 0/122 validations artistiques. Refaire les captures.

- [ ] CINE-TACTICAL v261. Equipement de la mission dans les intros et sur la carte. 15 apparences, 5 agents verifies. Revoir les poses des bras et les cadrages sur les autres cartes.

- [ ] CINE-ORACLE-STUDIO v254. Trois quarts et montage. 8 tests passes. Revoir la coiffure et les accessoires tactiques.

- [ ] CINE-INTRO v253. Bunker 04 et coffre 05. Sols et retour au combat. Revoir le depot 06.

- [ ] CINE-TACTICAL Zoom manuel. Rendu 3D local verifie sur les cinq agents en salle serveurs. Revoir les sols et les autres cartes.

- [ ] CINE-TACTICAL Zoom manuel. Molette sans plafond, reprise et rotation verifiees. Ameliorer la nettete au gros plan.

- [ ] CINE-INTRO v249. Viaduc 03, sol et retour au combat. 6 tests passes. Voir cinematic_cast.md. Revoir le bunker 04.

- [ ] CINE-TACTICAL v248. 122/122 arrivees natives avec retour, 610 acteurs. Voir cinematic_cast.md. Revoir le depart sous le viaduc.

- [ ] CINE-LONGSHOT-STUDIO v247. Comparer les trois colonnes des cinq agents, 6 tests passes. Revoir la posture de Wraith-7.

- [ ] CINE-TACTICAL v246. Dix captures tactiques, deux angles, deux tests GPU passes. Voir cinematic_cast.md. Suivre arrival-matrix-25.

- [ ] CINE-LONGSHOT-STUDIO v245. Couture de manche et col, 12 tests passes. Voir cinematic_cast.md. Verifier les gros plans tactiques.

- [ ] CINE-LONGSHOT-STUDIO v244. Revoir les manches et le col de Longshot.

- [ ] CINE-WRAITH-7-STUDIO v243. Reacteur jaune ambre, 18 tests passes. Voir cinematic_cast.md. Verifier les raccords du montage.

- [ ] CINE-ORACLE-STUDIO v242. Plis du col et lumiere froide. 12 tests passes. Voir cinematic_cast.md. Revoir le reacteur de Wraith-7.

- [ ] CINE-NULL-STUDIO v241. Conserver le rendu valide de Null et Rook. Verifier separement les plans tactiques. Suite Oracle.

- [ ] CINE-NULL-STUDIO v240. Comparer la coiffure de Null et son col avec Arcade.

- [ ] CINE-WRAITH-7-STUDIO v239. Verifier les quatre coupes du montage des cinq agents.

- [ ] CINE-LONGSHOT-STUDIO v238. Revoir le raccord vers Wraith-7, sa mandibule et les reflets des optiques.

- [ ] CINE-LONGSHOT-STUDIO v237. Revoir la barbe et la ligne de la machoire par rapport au portrait Arcade.

- [ ] CINE-LONGSHOT-STUDIO v236. Comparer le volume de la coiffure et le relief du col a Arcade.

- [ ] CINE-INTRO v235. Revoir la diction de Longshot, puis les etals de la place 10.

- [ ] CINE-INTRO v234. Revoir le cadrage final de Wraith-7, Oracle et Null, puis les etals de la place 10.

- [ ] CINE-INTRO v233. Revoir Rook au marche 10, son col et les reflets du blouson.

- [ ] CINE-INTRO v232. Revoir Rook sur la place inondee 09 et le grain du sol du viaduc.

- [ ] CINE-INTRO v231. Examiner Longshot au viaduc 08 et les reflets du reacteur de Wraith-7.

- [ ] CINE-INTRO v230. Examiner Wraith-7 au marche 07 et comparer le beton avec la variante 02.

- [ ] CINE-INTRO v229. Examiner Ruined Downtown 06 puis les raccords du sol au marche.

- [ ] CINE-INTRO v228. Revoir Scavenger Plaza puis le mouvement des reflets de la place inondee.

- [ ] CINE-INTRO v227. Revoir le premier pas et le raccord tactique de la place inondee. Le bord de la rampe du viaduc reste sombre.

- [ ] CINE-MATERIALS v226. Garder bras et torses couverts. Revoir les tenues en mouvement dans les autres intros et les ombres sous les bras.
- [x] CINE-MATERIALS v224. Controler le pli des manches de Rook en retour de bras.
- [ ] CINE-MATERIALS v221. Revoir la doublure aux emmanchures de Longshot en mouvement.
- [ ] CINE-MATERIALS / CINE-NULL-STUDIO v187. Verifier acces autoroute, silhouette de la main et pointes de la frange.
- [ ] CINE-MATERIALS / CINE-NULL-STUDIO v186. Revoir relief du cuir et tissage des bretelles.
- [ ] CINE-MATERIALS / CINE-WRAITH-7-STUDIO v185. Revoir eclat du reacteur et armure basse.
- [ ] CINE-MATERIALS / CINE-WRAITH-7-STUDIO v184. Verifier usure et contraste du plastron.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO v183. Controler regard, voyelles, lumiere laterale et direction des meches.
- [ ] CINE-MATERIALS / CINE-TACTICAL v182. Revoir teinte de barbe et bord des ombres au soleil.
- [ ] CINE-MATERIALS / CINE-TACTICAL v181. Revoir deltoide, silhouette des mains et comparaison Arcade sur cinq agents.
- [ ] CINE-MATERIALS / CINE-TACTICAL v180. Reprendre le bord du maillot sous le bras.
- [ ] CINE-MATERIALS / CINE-TACTICAL v178. Revoir ombre sous le bras et refuge abandonne.
- [ ] CINE-MATERIALS / CINE-ROOK-STUDIO v172. Rook, verifier la boucle de profil et les ombres. Revoir la cuve de Blacksite Lab.
- [ ] CINE-MATERIALS / CINE-ROOK-STUDIO v171. Revoir coiffure, eclairage du cou et expression de Rook en mouvement.
- [ ] CINE-MATERIALS / CINE-ROOK-STUDIO v170. Relief des clavicules et contact du pendentif a revoir.
- [ ] CINE-MATERIALS / CINE-ROOK-STUDIO v169. Rook, ajuster la coupe et comparer la silhouette complete en mouvement.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO v160. Revoir la silhouette de profil et le cadrage de Holo Square.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO v159. Revoir la coiffure et le col en mouvement tactique.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO v158. Rapprocher le col et le volume de la coiffure du portrait Arcade.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO v157. Controler le relief du cou Oracle sous le col.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO v156. Revoir volume des cheveux, reflets et veste Oracle.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO v152. Revoir la posture en introduction et les cadrages des cartes signalees.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO v151. Affiner le dessin du tatouage et revoir la silhouette des cheveux.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO v150. Revoir la lumiere sur le buste et les cheveux en comparaison Arcade.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO v149. Affiner les volumes entre le sternum et les epaules.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO Examiner les panneaux du dos et le devant du col en contre-plongee.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO Comparer les volumes du col et les reflets des cheveux au portrait Arcade pendant la rotation.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO Verifier la tempe en rotation et assouplir les meches frontales.
- [ ] CINE-MATERIALS / CINE-TACTICAL Revoir la transition joue-oreille et les meches trop rigides en lumiere exterieure.
- [ ] CINE-MATERIALS / CINE-TACTICAL Examiner les ombres des poignets et les stries de peau sur le bras de Longshot.
- [ ] CINE-MATERIALS / CINE-TACTICAL Examiner les plis au poignet et les doigts en mouvement pour les quatre humains.
- [ ] CINE-MATERIALS / CINE-TACTICAL Controler les raccords a la cheville en mouvement et les entrees restantes.
- [ ] CINE-MATERIALS / CINE-TACTICAL Differencier les volumes et matieres des bottes, revoir les pas de profil et relancer la matrice complete.
- [ ] CINE-MATERIALS Review revised Rook shoulder panels and groom in motion. Fix the exposed map edge on Neon Market Alley.
- [ ] CINE-LONGSHOT-STUDIO v222. Controler le materiau tactique pendant la marche, puis remonter les reflets du col.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS Examiner les matieres en situation et le mouvement des raccords.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS v129. Revoir les poches et le matelassage de Null puis les attaches dorsales de Longshot.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS v98. Verifier les pointes mobiles en marche puis les coiffures de Rook et Oracle.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS v97. Revoir les meches trop paralleles et les racines frontales, puis la coiffure et les tenues de Rook et Oracle.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS v95. Revoir la ligne de cheveux et le grain du gilet de Longshot apres correction des deux epaules.
- [ ] CINE-LONGSHOT-STUDIO Check Longshot's hair, tattoo, arm shading and vest in motion against agent_male_49.
- [ ] CINE-LONGSHOT-STUDIO Refine hair volume, expression, tattoo and back detail. Check the packaged SVG.
- [ ] CINE-MATERIALS Check Oracle and Null collar, jewellery, skin and shoulder surfaces during movement.
- [ ] CINE-NULL-STUDIO / CINE-ORACLE-STUDIO Separate lid closure from the brow and verify eye movement frame by frame.
- [ ] CINE-MATERIALS Check gaze and speech transitions against dialogue-v2, next review Wraith-7.
- [ ] CINE-WRAITH-7-STUDIO / CINE-MATERIALS v126. Revoir la coiffure et le col d Oracle face au portrait Arcade puis le jeu des epaules des autres agents.
- [ ] CINE-WRAITH-7-STUDIO / CINE-MATERIALS Revoir la composition des entrees et les ombres sur les vestes. Relancer la matrice des cartes apres les changements de modeles.
- [ ] CINE-WRAITH-7-STUDIO / CINE-MATERIALS Comparer ensuite les matieres des tenues humaines a mi-distance et resserrer le masque du robot.
- [ ] CINE-WRAITH-7-STUDIO Verifier la lecture des materiaux de Wraith-7 en mouvement.
- [ ] CINE-WRAITH-7-STUDIO Revoir la mandibule et les optiques en mouvement, cheveux et expressions humaines.
- [ ] CINE-MATERIALS Verifications des expressions et de la diction en cours, notamment le regard de Longshot.
- [ ] CINE-LONGSHOT-STUDIO Continuer les controles visuels de terrain et les finitions des tenues et des coiffures.
- [ ] CINE-ROOK-STUDIO Rook v6. Revoir la doublure aux clavicules et les volumes des epaules en marche.
- [ ] CINE-ROOK-STUDIO Reprendre les coudes et les poignets de Rook en marche.
- [ ] CINE-ROOK-STUDIO Rook v8. Examiner les mains et les raccords du torse pendant toute la scene.
- [ ] CINE-ROOK-STUDIO Rook v9. Revoir la rigidite des pointes et les contrastes du visage.
- [ ] CINE-MATERIALS Revoir les cheveux de Null et les epaules de la veste Oracle puis comparer les raccords en mouvement.
- [ ] CINE-NULL-STUDIO Null v12. Examiner le raccord des cheveux courts et la tenue du col en plan rapproche.
- [ ] CINE-MATERIALS Verifier la souplesse des epaules et la toile huilee apres les manches v15.
- [ ] CINE-MATERIALS Verifier la toile v16 dans les eclairages des cartes et reprendre les mains.
- [ ] CINE-MATERIALS Corriger le bord du gant de Longshot et revoir le passage des doigts pres des hanches.
- [ ] CINE-LONGSHOT-STUDIO Affiner les sangles et les boucles de Longshot apres les manchettes v18. Revoir les cols et les plaques des autres agents.
- [ ] CINE-LONGSHOT-STUDIO Verifier les flancs du gilet et la forme des deltoides apres le harnais v21.
- [ ] CINE-ORACLE-STUDIO Revoir les sangles pectorales et la forme des epaules apres le col v26. Poursuivre les protections de Null.
- [ ] CINE-NULL-STUDIO Null v29, verifier la chaine et les attaches basses sur les mouvements extremes.
- [ ] CINE-ROOK-STUDIO Revoir la chaine et les plis de Rook, puis les plaques de Wraith-7.
- [ ] CINE-WRAITH-7-STUDIO Reprendre la silhouette des bras et les articulations vues sur Command Deck.
- [ ] CINE-WRAITH-7-STUDIO Affiner les epaulieres, les hanches et les surfaces en vue tactique.
- [ ] CINE-ROOK-STUDIO Revoir la rigidite du col et la hauteur des epaules de profil.
- [ ] CINE-NULL-STUDIO Verifier les marques en haut de manche et le volume du col de Null.
- [ ] CINE-NULL-STUDIO Reprendre la frange et la ligne des cheveux de Null en dialogue.
- [ ] CINE-NULL-STUDIO Reprendre les reflets des cheveux et les expressions de Null. Controler le collier de profil.
- [ ] CINE-NULL-STUDIO Utiliser la concentration de Null dans les introductions et verifier le retour au combat.
- [ ] CINE-NULL-STUDIO Revoir les reflets des cheveux et de la peau en lumiere tactique.
- [ ] CINE-MATERIALS Longshot v22. Revoir la hauteur du col et la largeur du buste par rapport au portrait Arcade, puis le coude plie.
- [ ] CINE-MATERIALS Evaluer le coude et le volume des epaules sur Riot Square avec le nouveau col.
- [x] CINE-ORACLE-STUDIO Oracle. Approfondir les plis du col et la texture de la veste selon male_16. Oracle v29 and v30, male_16 and Holo Square.
- [ ] CINE-MATERIALS Verifier les autres animations du coude de Longshot et les plis de la veste Oracle.
- [x] CINE-ORACLE-STUDIO Oracle. Poursuivre les attaches du plastron et les traces d usage de la toile ciree selon male_16. Oracle v30, oracle-webbing-v30.png.
- [ ] CINE-ORACLE-STUDIO Verifier les autres angles du harnais et les fixations de Wraith-7.
- [x] CINE-WRAITH-7-STUDIO Wraith-7. Revoir la calotte et les disques lateraux du casque en plongee. Wraith v10, wraith-crown-v10.png.
- [x] CINE-INTRO Finir la coiffure d Oracle en plongee. Oracle v28, Holo Square opening fixed. Other angles still open.
- [x] CINE-WRAITH-7-STUDIO Rendre visible le modele accessoire de Wraith-7 dans les introductions. Apartment Block and Command Deck sampled. Other maps pending.
- [x] CINE-INTRO Wraith-7. Articuler la silhouette des doigts et verifier les mains sur Apartment Block et Command Deck. Wraith v11, wraith-hands-v11.png. Fixed finger pose.
- [ ] CINE-WRAITH-7-STUDIO Verifier les autres cartes et les transitions des bras de Wraith-7 entre marche et repos.
- [ ] CINE-WRAITH-7-STUDIO Wraith-7. Revoir les transitions des six autres animations du catalogue apres le controle des cartes.
- [ ] CINE-TACTICAL Check tactical actions and alternate squads in the campaign after playback.
- [ ] CINE-MATERIALS Inspect instep under flexion. Differentiate lower silhouettes between roles.
- [ ] CINE-MATERIALS Verify instep on other actions and differentiate footwear.
- [ ] CINE-MATERIALS Control highlights on the robot legs under the frontal review light.
- [ ] CINE-WRAITH-7-STUDIO Review armour contrast on darker maps and check the remaining robot actions.
- [ ] CINE-TACTICAL Review hit recovery and terminal poses, then other actions and full campaign turns.
- [ ] CINE-TACTICAL Review terminal pose, upper-body transitions and remaining actions in real missions.
- [ ] CINE-WRAITH-7-STUDIO Review the robot's final ground contact and other transitions.
- [ ] CINE-TACTICAL Verifier les chutes en mission et detailler les semelles visibles de face.
- [ ] CINE-MATERIALS Revoir la maille des pantalons au genou en mouvement et en gros plan.
- [ ] CINE-MATERIALS Verifier la vue tactique au retour et les ombres sur Data Vault.
- [ ] CINE-WRAITH-7-STUDIO Verifier les reflets et l'usure de Wraith-7 au gros plan.
- [ ] CINE-WRAITH-7-STUDIO Approfondir la gestuelle de Wraith-7 et les differences entre les silhouettes humaines.
- [ ] CINE-WRAITH-7-STUDIO Verifier la lisibilite des sous-titres devant le coeur lumineux et la qualite du mouvement en temps reel.
- [ ] CINE-MATERIALS Differencier les embouts de bottes, les genoux et la coupe arriere des pantalons. Verifier les flexions profondes.
- [ ] CINE-WRAITH-7-STUDIO Revoir le rythme de la parole mecanique et des regards des cinq agents.
- [ ] CINE-MATERIALS Redonner du poids aux poses individuelles et differencier les silhouettes de dos. Revoir les tenues en eclairage de mission.
- [ ] CINE-TACTICAL Verifier les departs de marche et les silhouettes de dos en eclairage de mission.
- [ ] CINE-TACTICAL Verifier les arrets, changements de direction et petits trajets. Travailler le dos de Wraith-7 encore tres uniforme.
- [ ] CINE-WRAITH-7-STUDIO Revoir les jambes et les changements de direction en mission, ainsi que le rythme de la parole mecanique.
- [ ] CINE-TACTICAL Verifier les appuis au milieu du virage a cadence reelle et les interruptions de trajet. Poursuivre la validation en campagne et en version distribuee.
- [ ] CINE-TACTICAL Verifier les trajets interrompus et la lisibilite des tissus de Rook en combat.
- [ ] CINE-TACTICAL Corriger le haut de manche traversant la patte de Rook et examiner les points colores sur cheveux a distance.
- [ ] CINE-MATERIALS Verifier les coutures sur le mouvement complet, les reflets des cheveux et la ressemblance au portrait Arcade.
- [ ] CINE-MATERIALS Affiner la ligne des cheveux de Longshot et fermer la separation au sommet.
- [ ] CINE-LONGSHOT-STUDIO Affiner les pointes des cheveux, le regard et le jeu facial de Longshot. Verifier la version distribuee.
- [ ] CINE-LONGSHOT-STUDIO Corriger le jour au repos sur les trois autres visages et revoir les voyelles arrondies.
- [ ] CINE-ROOK-STUDIO / CINE-ORACLE-STUDIO / CINE-NULL-STUDIO Verifier les reflets lateraux sur les dents et le jeu facial de Rook et Oracle.
- [ ] CINE-ROOK-STUDIO / CINE-ORACLE-STUDIO / CINE-NULL-STUDIO / CINE-LONGSHOT-STUDIO Verifier commissures, volumes et tissus en mouvement.
- [ ] CINE-MATERIALS / CINE-WRAITH-7-STUDIO Verifier bassin et chevilles de profil, reprendre la coupe des pantalons humains.
- [ ] CINE-MATERIALS / CINE-TACTICAL Corriger la deformation du bas de veste en couverture, le dos et les silhouettes en campagne.
- [ ] CINE-MATERIALS / CINE-TACTICAL Verifier retour debout, reaction et transitions des vestes en campagne.
- [ ] CINE-MATERIALS / CINE-TACTICAL Revoir la forme de la hanche et les transitions en campagne.
- [ ] CINE-MATERIALS / CINE-TACTICAL Verifier les nouveaux corps sur les 122 cartes et dans le projet distribue.
- [ ] CINE-ROOK-STUDIO / CINE-ORACLE-STUDIO / CINE-NULL-STUDIO / CINE-LONGSHOT-STUDIO / CINE-WRAITH-7-STUDIO Affiner cols, epaules et jeu facial des gros plans. Examiner les intros en campagne.
- [ ] CINE-MATERIALS / CINE-LONGSHOT-STUDIO Verifier le contraste de la sangle et des inserts en mission.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO / CINE-LONGSHOT-STUDIO Reprendre la doublure a la nuque et poursuivre les controles artistiques des intros.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO Revoir la silhouette de Wraith-7 et les matieres en mouvement.
- [ ] CINE-MATERIALS / CINE-WRAITH-7-STUDIO Revoir usure du metal et contraste en mission, puis drape des vestes en mouvement.
- [ ] CINE-MATERIALS / CINE-ROOK-STUDIO Rook. Poursuivre les plis du cuir aux epaules et revoir les revers pendant les rotations.
- [ ] CINE-MATERIALS / CINE-ROOK-STUDIO Revoir les raccords du revers de Rook en rotation maximale et la tension des vestes Oracle et Null.
- [ ] CINE-MATERIALS / CINE-ORACLE-STUDIO / CINE-NULL-STUDIO Revoir les raccords aux angles extremes, le dos de la veste Oracle et le reste des missions.
- [ ] CINE-ORACLE-STUDIO / CINE-TACTICAL v193. Recaler les anneaux sur les lobes puis revoir la peau de profil.
- [ ] CINE-ORACLE-STUDIO / CINE-TACTICAL v194. Corriger le grain etire derriere la machoire.
- [ ] CINE-ORACLE-STUDIO / CINE-TACTICAL v195. Revoir volume des cheveux, ouverture du col et favoris avec Arcade.
- [ ] CINE-ORACLE-STUDIO / CINE-TACTICAL v196. Affiner les dents et le raccord du tricot.
- [ ] CINE-ORACLE-STUDIO / CINE-TACTICAL v197. Revoir extremites de la fermeture et contour des tempes.
- [ ] CINE-ORACLE-STUDIO / CINE-TACTICAL v198. Controler le profil en lumiere rasante puis poursuivre les autres agents.
- [ ] CINE-WRAITH-7-STUDIO / CINE-TACTICAL v199. Consolider les 122 retours de combat et revoir les cinq paires de videos.
- [ ] CINE-STUDIO (5 agents) v200. Revoir les ecarts de silhouette et de matiere notes dans le rapport par acteur.
- [ ] CINE-WRAITH-7-STUDIO / CINE-MATERIALS v204. Attenuer le reflet de l'epaule pendant la levee du bras et revoir le halo du reacteur.
- [ ] CINE-WRAITH-7-STUDIO / CINE-MATERIALS v205. Revoir la silhouette de Wraith-7 en marche et les cotes du debardeur de Longshot.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS v206. Corriger la transition du deltoide sans aplatir le haut du bras.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS v207. Revoir la forme des sangles laterales et les levres pendant la replique.
- [ ] CINE-LONGSHOT-STUDIO / CINE-MATERIALS v208. Revoir la doublure et les dents de Null, puis comparer les deux prises au portrait.
- [ ] CINE-NULL-STUDIO / CINE-MATERIALS v209. Comparer le col et la nuque d'Oracle au portrait. Verifier la meche de Null en rotation.
- [ ] CINE-ORACLE-STUDIO / CINE-MATERIALS v210. Revoir la brillance du col de Rook et le raccord avec les epaules.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v211. Lisser le bord du col sur la clavicule en mouvement et revoir le volume des cheveux de Rook.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v212. Assouplir les plis de veste sur les epaules de Rook en marche et en gros plan.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v213. Revoir les bords des panneaux dorsaux de Rook et le grain du cuir sous lumiere neutre.
- [ ] CINE-ROOK-STUDIO / CINE-MATERIALS v214. Revoir les reflets lombaires en mission. CINE-INTRO clinique, halo gris sous les lits.
- [ ] CINE-INTRO v220. Rook viaduc, tache floue pres des chaussures.
- [ ] CINE-INTRO v219. Marche incendie Longshot, traiter la facade beige derriere le profil.
- [ ] CINE-INTRO v218. Entrepot de Null, caisses de stockage et sol.
- [ ] CINE-INTRO v217. Cybercafe de Wraith-7, dos des moniteurs du groupe gaming_nw et sol sous le bureau.
- [ ] CINE-INTRO v216. Laboratoire de recherche Wraith-7, corriger la tache au premier plan droit.
- [ ] CINE-INTRO v215. Salle des serveurs Oracle, corriger la tache floue a gauche.
- [ ] CINE-INTRO / CINE-TACTICAL v203. Revoir la patine du plastron et les socles clairs.
- [ ] CINE-INTRO / CINE-TACTICAL v202. Revoir dalles centrales puis paillasses du laboratoire.
- [ ] CINE-INTRO / CINE-TACTICAL v201. Revoir le comptoir de Corporate Lobby derriere Longshot, verifier les deploiements et la livraison Windows.
- [ ] CINE-INTRO / CINE-TACTICAL v192. Revoir relief du cou sous la machoire et nettete du tapis.
- [ ] CINE-INTRO / CINE-TACTICAL v191. Verifier tapis et base du canape puis les autres cartes.
- [ ] CINE-INTRO / CINE-TACTICAL v190. Verifier reflets des cheveux et les deux refuges.
- [ ] CINE-INTRO / CINE-TACTICAL v189. Corriger les appuis noirs de Civic Plaza et verifier le bord du caniveau.
- [ ] CINE-INTRO / CINE-TACTICAL v188. Traiter la trainee sur Street 08 et verifier les autres bretelles.
- [ ] CINE-INTRO / CINE-TACTICAL v179. Verifier assises, tapis et accessoire en mouvement.
- [ ] CINE-INTRO / CINE-TACTICAL v177. Verifier le grain de peau du bras de Longshot et les plateaux illustres.
- [ ] CINE-INTRO / CINE-TACTICAL v176. Revoir les motifs au sol et les tables de Command Deck et Corporate Lobby.
- [ ] CINE-INTRO / CINE-TACTICAL v175. Revoir dallage du quai puis sol de Power Substation.
- [ ] CINE-INTRO / CINE-TACTICAL v174. Revoir ombres sous le mobilier. Reprendre le quai du metro.
- [ ] CINE-INTRO / CINE-TACTICAL v173. Revoir la plateforme grise du labo. Arrondir les dossiers du refuge.
- [ ] CINE-INTRO / CINE-TACTICAL v168. Revoir dessus de caisse et traces jaunes au sol.
- [ ] CINE-INTRO / CINE-TACTICAL v167. Revoir le sol du parking et le bloc de Data Vault.
- [ ] CINE-INTRO / CINE-TACTICAL v166. Revoir la glissiere ouest du parking et le sol du marche.
- [ ] CINE-INTRO / CINE-TACTICAL v165. Ajouter du relief au plateau du banc nord de Neon Market Alley.
- [ ] CINE-INTRO / CINE-TACTICAL v164. Revoir les marquages secondaires et le banc nord de Neon Market Alley.
- [ ] CINE-INTRO / CINE-TACTICAL v163. Reprendre le sol de Apartment Block et le comptoir de Neon Market Alley.
- [ ] CINE-INTRO / CINE-TACTICAL v162. Corriger la jonction au sol des batiments dans Apartment Block.
- [ ] CINE-INTRO / CINE-TACTICAL v161. Examiner les surfaces de Apartment Block, le sol et le banc de Holo Square.
- [ ] CINE-INTRO / CINE-TACTICAL v155. Raccord du dallage et mur a droite de Holo Square a revoir.
- [ ] CINE-INTRO / CINE-TACTICAL v154. Verifier le feuillage de Holo Square et Civic Center et le sol sous les bancs.
- [ ] CINE-INTRO / CINE-TACTICAL v153. Revoir les bancs de Civic Center et la surface des comptoirs.
- [ ] CINE-INTRO / CINE-TACTICAL v148. Revoir les transitions en mouvement et en version distribuee.
- [ ] CINE-INTRO / CINE-TACTICAL Retoucher les gants, reprendre les 44 plans et revoir les mouvements complets.
- [ ] CINE-INTRO / CINE-TACTICAL Reprendre les angles des assises et les bureaux sans relief.
- [ ] CINE-INTRO / CINE-TACTICAL Examiner les 44 reserves de cadrage et de decor et les transitions completes.
- [ ] CINE-INTRO / CINE-TACTICAL Differencier les appuis des quatre humains, revoir les reflets du dos et le sol gris.
- [ ] CINE-INTRO / CINE-TACTICAL Examiner les 55 planches restantes, revoir les cadrages et rejouer les changements d Oracle.
- [ ] CINE-INTRO / CINE-TACTICAL Poursuivre la revue des 108 autres cartes et revoir le dos sur Tech Market.
- [ ] CINE-INTRO / CINE-TACTICAL v122. Corriger la manche de Rook en mouvement et revoir les transitions en 1080p.
- [ ] CINE-INTRO / CINE-TACTICAL v121. Revoir Medical Clinic, Penthouse Atrium et Civic Plaza puis controler les textures en mouvement.
- [ ] CINE-INTRO / CINE-TACTICAL v119. Verifier les autres postures, les transitions et les entrees des cartes avec les dernieres tenues.
- [ ] CINE-INTRO / CINE-TACTICAL v113. Examiner les autres trajectoires et les textiles des agents en mouvement.
- [ ] CINE-INTRO / CINE-TACTICAL Revoir les plans restants sur les cartes et les formations de campagne. Ne pas confondre la matrice technique avec une validation artistique.
- [ ] CINE-INTRO / CINE-TACTICAL Adoucir le retour de la carte apres le noir sans ralentir la commande de saut.
- [ ] CINE-INTRO / CINE-TACTICAL Verifier les plans en bordure de carte et les transitions vers les combats pour les cinq agents. Pas de validation artistique globale.
- [ ] CINE-INTRO / CINE-TACTICAL Revoir le cadrage initial de Wraith-7 en fonction de la distance au bord du decor. Cause de la selection intermittente encore inconnue.
- [ ] CINE-INTRO / CINE-TACTICAL Reproduire la selection intermittente de Research Lab en charge avec le diagnostic enrichi. Revoir la mise en scene des entrees.
- [ ] CINE-INTRO / CINE-TACTICAL Verifier ensuite la fenetre Arcade et la version distribuee.
- [ ] CINE-INTRO / CINE-MATERIALS v94. Reprendre implantation des cheveux et volume du deltoide, controler les vues en interieur.
- [ ] CINE-INTRO / CINE-TACTICAL v93. Revoir la peau de Longshot puis les formations et le lancement persistant depuis Arcade.
- [ ] CINE-INTRO / CINE-MATERIALS Verifier le recadrage des accessoires, les autres cartes et les compositions alternatives.
- [ ] CINE-INTRO / CINE-MATERIALS Revoir la composition des plans humains et les decors proches, notamment Holo Square.
- [ ] CINE-INTRO / CINE-WRAITH-7-STUDIO Revoir sol et cadrage des accessoires, puis etendre la revue visuelle au reste des cartes et formations.
- [ ] CINE-INTRO / CINE-TACTICAL Verifier la campagne installee et les autres formations, revoir les plans en contexte.
- [ ] CINE-INTRO Revoir les plans des autres cartes et les accessoires de chaque agent dans le jeu livre.
- [ ] CINE-INTRO Corriger le sommet roux des cheveux de Null en plongee.
- [ ] CINE-INTRO Corriger le contraste peau et tempes en lumiere tactique. Verification artistique globale ouverte.
- [ ] CINE-INTRO Verifier les yeux et le retour des expressions a la pose de combat.
- [ ] CINE-INTRO Revoir les raccords du sol et le cadrage en mouvement dans la version distribuee.
- [ ] CINE-INTRO Revoir les coins du plateau et les ombres apres le passage GPU sur 122 cartes.
- [ ] CINE-INTRO Verifier les autres cartes avec les facades retablies.
- [ ] CINE-INTRO Examiner les autres cadrages et la limite lointaine du decor. Aucune validation artistique acquise.
- [ ] CINE-INTRO Verifier visuellement les cadrages par carte apres le second passage technique complet.
- [ ] CINE-INTRO Varier le premier role entre les cartes et verifier la limite du decor sur le plan large de Wraith-7.
- [ ] CINE-INTRO Verifier les autres cartes et les equipes sans Rook apres le raccord de marche.
- [ ] CINE-INTRO Review the end pose and the other 119 framings after three GPU samples per map on the first three maps.
- [ ] CINE-INTRO IN_PROGRESS. Rook enabled at native interactive deployment. Headless playback and return on 122 maps, skip and reduced motion sampled, zero final approvals. Cover other deployments and review each map. Follow tactical integration with a map-specific arrival, weapon already drawn, for every entry in [the inventory](cinematic_maps.csv).
- [x] CINE-CAST-03 Render Oracle and Null and compare both studies with Arcade.
- [x] CINE-MATERIALS-01 Apply knit, twill, hide and alloy texture maps to the five recorded close-ups.
- [ ] CINE-MATERIALS-02 Review garment seams in motion and retain the materials in the tactical cast.
- [x] CINE-ROSTER v422 Integrate male43 with fitted face in dialogue and tactical deployment. Next male44.

- [x] CINE-ROSTER v423 Inventory 378 variants and check 91 distinct neutral faces with expressions. See studio_roster.csv and cinematic_cast.md.
- [ ] CINE-ROSTER Refine male43 brow, beard, hair and weapon grip. Review the 18 similar heads, five references, squad performance and both uses per variant. Next missing male44.
- [x] CINE-ROSTER v421 Refit 85 dialogue faces from Pulse through male42 and render replacement color takes.
- [ ] CINE-ROSTER Review identity and expression timing against Arcade for all 85 corrected takes. Investigate the separate male25 tactical review failure.
- [ ] CINE-CAST-02 Finish and approve the five shots against their portraits. See [cast](cinematic_cast.md).
- [ ] CINE-02 Build and review the dedicated facial model, expressions and dialogue animation.

- [x] CINE-ROSTER v424 Male44 full rig and dialogue, three Police Records handoffs and native checks.
- [ ] CINE-ROSTER Compare FaceBuilder and Core with the v423/424 heads for male43, male44 and Pulse. Check licensing, export, expressions, neck continuity and simultaneous squad timing. No Reallusion dependency. Next absent male45.

- [x] CINE-ROSTER v425 FaceBuilder + Core installation and three local rig transfers, head and dialogue tests.
- [ ] CINE-ROSTER Improve surface alignment on male43, male44 and Pulse before approval. Review licensing before promotion. Repeat tactical captures with candidate heads.

- [x] CINE-ROSTER v426 Measure pilot facial surface fit, verify nine equipment handoffs and compare squad timings in Police Records.
- [ ] CINE-ROSTER Correct persistent brow, hair and jaw differences in the three matched views. Review weapon grip in close motion, retest male25, five reference regressions and full roster. Next missing male45.

- [x] CINE-ROSTER v428 Transfer three corrected head and hair studies into existing game rigs. Check 9 handoffs, walk and cover.
- [ ] CINE-ROSTER Investigate male25 review failure, compare 43 collar and beard, 44 forelock and Pulse cheek and gear in motion. Next missing male45.

- [x] CINE-ROSTER v429 Connect male45, verify three loadouts, isolate the five reference rigs and test each recruit. Fix male20 glove clearance and check the cropped male47 ridge.
- [ ] CINE-ROSTER Review male45 shoulder seams, forelock, hands and extreme zoom. Build Warden from male46, then male48 and male50. Recheck full cast and robots.

- [x] CINE-ROSTER v431 Add all remaining human masters, three role handoffs each, stills, dialogue clips and 3x closer walk capture.
- [ ] CINE-ROSTER Build robot_01 from its actual Arcade reference. Preserve Wraith-7. Review silhouettes, hands, details and animation for all profiles before sign-off.

- [x] CINE-ROSTER v432 Connect robot_01. Check optics, clearances, arrival, equipment, movement and Wraith compatibility.
- [ ] CINE-ROSTER Build robot_02 with joined violet visor and perforated ear covers. Compare robot01 jaw, neck cables and grip to Arcade.

- [x] CINE-ROSTER v433 Build and connect robot_02 to robot_05. Measure receiver contact for 01 to 05 and compare dialogue, clay and tactical zoom.
- [ ] CINE-ROSTER Next robot_06. Refine chest, shoulder silhouettes, carbine support and contact during firing. Revisit full cast art, squad timings and equipment variants.

- [x] CINE-ROSTER v434 Build robot_06 to robot_09, fit shoulder and chest plates, clear the radio gesture on 08 and record both uses.
- [ ] CINE-ROSTER Next robot_10 Rampart. Refine helmet silhouettes, inspect firing grips, compare squad timing and finish both visual reviews.

- [x] CINE-ROSTER v435 Build robot_10 to robot_13 and compare paired five-member squads on Police Records.
- [ ] CINE-ROSTER Reduce robot draw overhead, check the hand supporting the rifle, then robot_14 and remaining reviews.

- [x] CINE-ROSTER v436 Combine rigid armour by joint and finish. Check shape, shader coordinates and idle frame cost.
- [ ] CINE-ROSTER Verify two-hand robot carry, moving squad cost, robot_14 and remaining reviews.

- [x] CINE-ROSTER v437 Support long weapons with both robot arms and detail the plasma carbine.
- [ ] CINE-ROSTER Check firing pose and visual origin then robot_14.

- [x] CINE-ROSTER v438 Align the plasma carbine and its effect origin through the shooting clip.
- [ ] CINE-ROSTER Next robot_14 Robot-31. Inspect stock and finger clearance and moving squad timing.

- [x] CINE-ROSTER v439 Fit Arcade sentries 14 to 19 and measure moving squads.
- [ ] CINE-ROSTER 120/175 models, 323/378 starter handoffs. Check stock and distal finger overlap before robot_20 Robot-101.

- [x] CINE-ROSTER v440 Robot two-hand carbine clearance and recoil.
- [ ] CINE-ROSTER 120/175 models. Next robot_20 Robot-101 and human carbine stock review.

## FacialLab (2026-12-18)

- DONE F07 local studio GLB and Blender replacement, static Godot reload and three Arcade alias checks.
- TODO Continue 78 remaining replacements, starting with the next validated P1. Track portrait reviews separately in FacialLab/REPRISES.md. Motion and tactical review deferred.

## FacialLab D33
- DONE Six active local profiles including F07, F25, F31, M11, M27 and M34 with three roles each. TODO 73 further installations, including F09 after visual correction. See FacialLab/REPRISES.md.

- FacialLab D35 DONE M24 local static reload, 7/79 installed. IN_PROGRESS cheek module appearance. TODO 72 installations and remaining artistic reviews, see FacialLab/REPRISES.md.

- FacialLab D36 DONE F30 M43 local reload and aliases. IN_PROGRESS artistic review. TODO 70 further installations including F09 and F15.

- FacialLab D37 DONE F09 and F15 local reload, 11/79 installed. IN_PROGRESS visual review. TODO F37 and F47 cheek and ear transitions.

- FacialLab D38 DONE F37 F47 local reloads, 13/79 installed. IN_PROGRESS visual review of under-ear transitions and gaze. TODO M17, M47 and M50 to finish P1 installations.

## FacialLab D39 (2026-12-18)
- DONE M17 M47 M50 local studio replacements. tests/test_faciallab_studio.py 66 passed, FacialLab installed, ear, hair, dialogue, cast 162 passed. 16 installation checks and 66 game checks repeated after retiring superseded trials. E:/CyberCity2085/FacialLab/outputs/live39.jpg, clay39.jpg and M1716, M4716, M5016 compare39.png.
- IN_PROGRESS 16/79 installed, art review open for M17 forelock, M47 markings and M50 gaze. TODO M24 cheek review then F02. No package, animation or combat checks. Large assets local only.

## FacialLab D40 (2026-12-18)
- DONE Replaced local M24 studio after rear cheek revision. E:/CyberCity2085/FacialLab/outputs/M2416/profils40.png, arcade40.png, studio40.png. FacialLab installed and targeted M24/workshop checks 21 passed. python -m pytest -q tests/test_faciallab_studio.py 66 passed.
- IN_PROGRESS 16/79 installed, 6 portraits accepted. M24 residual groove and simpler housing remain in review. TODO F02 then F11. Static only. No package, combat or motion tests.

## FacialLab D41 (2026-12-18)
- DONE F02 local studio installed and reloaded. Warden, Sniper-19 and Psi-60 in tests/test_faciallab_studio.py, 70 passed. FacialLab 170 passed across six files. See E:/CyberCity2085/FacialLab/outputs/F0216/compare41.png, studio41.png, live.json.
- IN_PROGRESS 17/79 installed, 6 portraits accepted. Review F02 temple device, fringe and gaze. F11 geometry in progress. No package, combat or motion tests. No push.

## FacialLab D42 (2026-12-18)
- DONE F11 geometric study and editable Blender export in E:/CyberCity2085/FacialLab/outputs/F1116. See compare41.png, holdout.png, quality16.json. Lab multiview.py and test_multiview.py with 8 tests passed. No runtime asset change for F11.
- IN_PROGRESS 17/79 installed. F11 right low angle and lower jaw need further work. TODO revise with working profiles and check ears before hair and headset. Static only.

## FacialLab D43 (2026-12-18)
- DONE F11 studio and local Blender source replaced. Updated godot/combat_missions_ui/scripts/neck.gd and studio_rebuilt.gd and tests/test_faciallab_studio.py. 74 game tests passed including Samurai-23, Sniper-51 and Psi-37. Six FacialLab files 180 passed. See E:/CyberCity2085/FacialLab/outputs/F1116/compare43.png, studio43.png, live.json. Large files local only.
- IN_PROGRESS 18/79 installed, 6 portraits accepted. Review F11 hair reflections, low-angle jaw and gaze. TODO F17 reconstruction. No tactical, movement or packaging tests.

## FacialLab D44 (2026-12-18)
- DONE F17 editable clay mesh reopened in Blender. FacialLab multiview.py and test_multiview.py, 9 tests passed. E:/CyberCity2085/FacialLab/outputs/F1716/pose44.png and holdout.png.
- IN_PROGRESS F17 ear position and lower jaw need work before textured comparison. No runtime change for F17. 18/79 installed, 6 portraits accepted. No combat or motion tests.

## FacialLab D45 (2026-12-18)
- DONE F17 local Blender source and Godot studio replacement. Updated godot/combat_missions_ui/scripts/neck.gd, studio_rebuilt.gd and tests/test_faciallab_studio.py. 78 game tests passed including Samurai-42, Sniper-116 and Psi-48. FacialLab six files 189 passed. Evidence E:/CyberCity2085/FacialLab/outputs/F1716/compare45.png, studio45.png, live.json.
- IN_PROGRESS 19/79 installed, 6 portraits accepted. Review F17 short tail, gaze and choker. TODO F22 multiview. No combat, motion or package checks. No push.

## FacialLab D46 (2026-12-18)
- DONE F22 multiview geometry and local finish study. FacialLab multiview.py, finish.py and test_multiview.py, 11 tests passed. E:/CyberCity2085/FacialLab/outputs/F2216/finish46.png, eye46.png, holdout.png. Blender baseline reopened.
- IN_PROGRESS F22 right low camera unreliable, jaw and ears need further review. TODO F22 revised neck and textured assembly. 19/79 installed, 6 portraits accepted. No F22 runtime change, animation or combat checks.

## FacialLab D47 (2026-12-18)
- DONE F22 active studio replacement for Samurai-258, Sniper-56 and Psi-97. Updated neck.gd and studio_rebuilt.gd. tests/test_faciallab_studio.py 82 passed, FacialLab six suites 198 passed. LIVE_OK and E:/CyberCity2085/FacialLab/outputs/F2216/compare47.png and studio47.png reviewed. Superseded F22 trials removed following source checks.
- IN_PROGRESS 20/79 installed, 6 accepted. F22 inner collar tips, hairline and low-angle jaw remain under review. TODO F23. No animation or combat verification.

## FacialLab D48 (2026-12-18)
- DONE F23 isolated reconstruction and local sculpt study. FacialLab multiview.py, finish.py, test_multiview.py 13 passed. Baseline reopened in Blender. E:/CyberCity2085/FacialLab/outputs/F2316/finish48.png and hold48.jpg.
- IN_PROGRESS F23 neck cutoff and low jaw regression. TODO ear placement, neck and textured assembly. 20/79 installed, 6 accepted. No F23 production, animation or combat changes.

## FacialLab D49 (2026-12-18)
- DONE F23 active for Morrow, Sniper-20, Samurai-74. neck.gd, studio_rebuilt.gd rest eyelids and fade. tests/test_faciallab_studio.py 86 passed. FacialLab six suites 208 passed. LIVE_OK and fresh studio capture after squint adjustment. Inspected E:/CyberCity2085/FacialLab/outputs/F2316/cast360.png and rest49.png.
- IN_PROGRESS 21/79 installed, 6 approved. F23 hair, necklace and low jaw review open. TODO F24. No animation or combat verification.

## FacialLab D50 (2026-12-18)
- DONE F24 isolated geometry and local sculpt study. FacialLab predict.py, multiview.py, finish.py and test_multiview.py. 16 tests passed. Blender reopened. E:/CyberCity2085/FacialLab/outputs/F2416/finish50.png and hold50.jpg reviewed.
- IN_PROGRESS F24 low jaw and ear placement. TODO neck and textured assembly with swept green braids. 21/79 installed, 6 accepted. No F24 studio update, combat or motion tests.

## FacialLab D51 (2026-12-18)
- DONE F24 active for Samurai-59, Sniper-100, Psi-21. Updated neck.gd and studio_rebuilt.gd. tests/test_faciallab_studio.py 90 passed, FacialLab six suites 219 passed. LIVE_OK and E:/CyberCity2085/FacialLab/outputs/F2416/cast360.png and studio51.png reviewed.
- IN_PROGRESS 22/79 installed, 6 approved. F24 front wisps, rear plaits, neckline and low jaw review open. TODO F26 additional views. No combat or motion verification.

## FacialLab D52 (2026-12-18)
- DONE F26 multiview reconstruction, predict.py multiview.py finish.py test_multiview.py. 18 tests passed. Blender reopened 306756 vertices. Reviewed outputs/F2616/finish52.png, hold52.jpg and tmp/raw52.png. Two reserved low jaw errors 22.315 to 22.182 and 22.857 to 23.091. Slightly fuller cheeks, angular jaw retained. 
- IN_PROGRESS 22/79 installed, 6 approved. F26 cheeks still hollow in oblique light and low chin transition uneven. TODO M24 temple and cheek follow-up then F26 skin, ponytail, hoops and Godot.

## FacialLab D53 (2026-12-18)
- DONE M24 rebuilt and active. ear_fit.py widened the left posterior cheek below the rigid ear. Paired patch disparity 0.64 mm. goggles.py shortened and thinned both hooks, left upper support clearance 3.22 to 1.77 mm at nearest sampled vertices. Added test_ear_fit.py regression checks. Reviewed outputs/M2416/profils53.png (before left), arcade53.png and studio53.png. LIVE_OK, boards refreshed, 11 targeted checks passed and 90 game studio tests passed.
- IN_PROGRESS 22/79 installed, 6 approved. M24 crease below lobe still visible, side module simpler than Arcade. Samples do not guarantee full triangle clearance. TODO F26 skin, ponytail, hoops and Godot. No motion or combat checks.

## FacialLab D54 (2026-12-18)
- DONE F26 installed for Mantis, Sniper-163, Psi-9. Rebuilt skin and neck, blonde ponytail, copper hoops, adjusted coat. Rejected 3.57 mm pass, final 1.845 mm. verify_assembly.py checks hair against collar and seams, 44 overlapping pairs removed. LIVE_OK, 306756 vertices in Godot. Reviewed outputs/F2616/cast360.png, studio54.png, full.jpg, bare.jpg, clay.jpg, compare54.png and tmp/review54.png. After all angles finished, 228 passed across six lab suites and 94 passed in tests/test_faciallab_studio.py. Board and angles refreshed. Verified both local Blender sources independent. Retired 36 superseded exports in outputs/retired54.csv, free delta +1839005696 bytes.
- IN_PROGRESS 23/79 installed, 6 approved. F26 roots too uniform, gaze harder, collar and shirt differ from Arcade. Static only. TODO F34 fine braids, swept eyelids and narrow jaw. Arcade SHA256 F0D0C1389F28BA063DC4948C7AA92D47661EA8337159DA86703FEAE417B62828, first generated sheet cases/F34/views.png.

## FacialLab D55 (2026-12-18)
- DONE F34 baseline in predict.py. lab.py F34 --no-movie --no-blender BOARD_OK. Closed finite volume, Euler 2, 306926 vertices. Reviewed outputs/F34/comparaison.png. Held low angle normal error 20.8 degrees. Lower jaw appears short in profile and neck has a ridge below chin.
- IN_PROGRESS 23/79 installed, 6 approved. F34 not installed. TODO generate Low and Back sheets from cases/F34/views.png, retain two independent low views, solve 16 cameras and inspect eyelids and jaw before grooming.

## FacialLab D56 (2026-12-18)
- DONE F34 16 training cameras accepted, two independent low side views. Trial 6 selected. Held jaw errors 21.326 to 21.936 and 20.760 to 20.031 degrees before local finishing. finish.py narrows the lower cheek, extends canthi and chin. Reviewed outputs/F3416/finish56.png and hold56.jpg, tmp/raw56.png. Reopened F3416.blend, 306926 vertices. 19 multiview tests passed.
- IN_PROGRESS 23/79 installed, 6 approved. F34 jaw still short from low right. TODO fit skin, fine braids, hanging earrings, collar and verify Godot before replacement.

## FacialLab D57 (2026-12-18)
- DONE F34 installed for Samurai-231, Sniper-45, Psi-19. Separate cornrows, braided fall, jade drops, chain and lowered choker. Removed floating green collar trim. Blender hair clearance, Godot geometry audit and LIVE_OK checked. Reviewed outputs/F3416/first57.png, cast360.png, full.jpg, bare.jpg, clay.jpg, studio57.png and tmp/review57.png. Refreshed boards. Six FacialLab suites 236 passed, game studio 98 passed. Both local Blender sources independent. Retired 45 superseded exports listed in outputs/retired57.csv, free delta +1984278528 bytes.
- IN_PROGRESS 24/79 installed, 6 approved. F34 rear plaits still regular, eyes narrower in live shot, closed jacket and lights differ. No motion or combat tests. TODO F35 Samurai-49, Sniper-11, Siren and Psi-104. Verified female Siren and Psi-104 both resolve to female35, male Siren still male47.

## FacialLab D58 (2026-12-18)
- DONE F35 Arcade hash 905A99CFC8BF0B2217E1B03C9C4DC3B971AF8EEB4FBA065A80A6C50A8C464730. Female Siren and Psi-104 separately tested, 100 game studio tests passed. predict.py detects grey horizontal seam at 484. Two seam tests passed, nine earlier sheets pixel-identical. lab.py F35 --no-movie --no-blender BOARD_OK. Closed finite volume, Euler 2, 293711 vertices. Reviewed outputs/F35/comparaison.png, held normal error 15 degrees.
- IN_PROGRESS 24/79 installed, 6 approved. F35 baseline only, hollow lower cheeks in profile. TODO Low and Back sheets from cases/F35/views.png, 16-camera fit, preserve lip closure, fuller lower cheeks, chin-length bob over ears.

## FacialLab D59 (2026-12-18)
- DONE F35 multiview.py calibrated 16 work views, held two low angles out, selected iteration 6. Jaw error on held views 17.565 to 17.924 and 22.993 to 23.003 degrees before finishing. finish.py supports lower cheeks and lip and keeps seam height. 21 multiview tests passed, F3516.blend reopened with 293711 vertices. Reviewed outputs/F3516/finish59.png, hold59.jpg and tmp/raw59.png.
- IN_PROGRESS 24/79 installed, 6 approved. F35 under-chin transition still uneven. TODO check lip closure with skin, build curved bob covering ears and verify Godot.

## FacialLab D60 (2026-12-18)
- DONE F35 installed for Samurai-49, Sniper-11, Siren and Psi-104. New centre part, shortened bob sides, added temple coverage and fine roots, fitted steel necklace. Verified active reload LIVE_OK, Blender hair clearance, geometry, 245 tests across six FacialLab suites and 104 game studio tests. Reviewed outputs/F3516/first60.png, firstProfiles60.jpg, second60.png, cast360.png, full.jpg, bare.jpg, clay.jpg, studio60.png and tmp/review60.png. Boards refreshed. Both active sources independent. Retired 58 old exports listed in outputs/retired60.csv, free delta +2832629760 bytes.
- IN_PROGRESS 25/79 installed, 6 approved. F35 lips closed at rest. Nape too straight, side volume and stiff tips, jacket and expression still differ from Arcade. No motion or combat checks. TODO F41 Samurai-32, Sniper-55, Psi-96. Arcade SHA256 FA062737144C03D361C01C864171597305197AF5C99F22759A5EEB3E79860BC6.

## FacialLab D61 (2026-12-18)
- DONE F41 predict.py, multiview.py, finish.py and test_multiview.py. Reviewed outputs/F41/comparaison.png then outputs/F4116/finish61.png, hold61.jpg and tmp/raw61.png. Camera 7 recovered from 0.787 to 0.923 IoU with additional camera starts. 16 work views accepted, two held low angles excluded, trial 6 selected. Held jaw errors 17.722 to 18.024 and 20.622 to 20.749 degrees before local finishing. 22 multiview tests passed, F4116.blend reopened with 307482 vertices.
- IN_PROGRESS 25/79 installed, 6 approved. F41 high cheek ridge and upper lip adjusted, low chin still uneven. TODO bake F41 skin, cheek marking and pink asymmetric strands, fit headset and coat, inspect in Godot before replacement.

## FacialLab D62 (2026-12-18)
- DONE F41 installed for Samurai-32, Sniper-55, Psi-96. Reviewed outputs/F4116/compare62.png, cast360.png, studio62.png and tmp/review62.png. Pink ponytail, ear cushion, mic and baked cheek marking. Viewer preserves its gold detail. LIVE_OK, 307482 Blender vertices, 216854 checked in Godot within 0.000061 mm. Two independent sources verified, 66 superseded exports retired, free delta +3024838656 bytes. 254 lab and 108 studio checks passed.
- IN_PROGRESS 26/79 installed, 6 approved. Fringe gap and regular tips remain, headset simplified, gaze sterner and outfit differs. No motion or combat checks. TODO F44 Kestrel, Sniper-13, Wisp. Arcade SHA256 CD464D81DF1273352CE3171B54A4ADA86C4BC1BB9D569A7544BDD74C7073535E.

## FacialLab D63 (2026-12-18)
- DONE M24 verify_assembly.py now checks world-space triangle intersections on the evaluated Blender meshes. tmp/check63.log confirms both Workshop straps and socket clear the head. Verified both live hashes and equality of tested and active blend. 5 targeted checks passed. Still a crease below the lobe, review outputs/M2416/profils53.png.
- DONE F44 predict.py, multiview.py, finish.py and test_multiview.py. Reviewed outputs/F44/comparaison.png, outputs/F4416/finish63.png, hold63.jpg and tmp/raw63.png. Trial 6 from 16 accepted views. Two low angles excluded from fit and ranking. Jaw errors before local finishing 16.530 to 16.548 and 17.437 to 17.664 degrees. First cheek test missed the mesh. Recentered cheek and jaw corrections on measured surfaces, maximum displacement 1.856 mm. 23 multiview checks passed, F4416.blend reopened at 339319 vertices.
- IN_PROGRESS 26/79 installed, 6 approved. F44 chin still uneven in low view. TODO F44 skin, cheek markings, braided bun, green strands and Godot controls before installation. No combat or motion tests.

## FacialLab D64 (2026-12-18)
- DONE F44 Kestrel, Sniper-13 and Wisp. Three passes on kestrel.py, assemble, skin, ear fitting and viewer. Offset braided bun, lime locks, right cheek trace, clasp and collar. Widened band after skin showed through, checked hair against collar and buckle. Reviewed outputs/F4416/first64.png, cast360.png, compare64.png, full.jpg, bare.jpg, clay.jpg, studio64.png and tmp/review64.png. LIVE_OK with 339319 vertices and 232433 sampled within 0.000061 mm. Two independent Blender sources. 83 superseded exports retired, free delta +4318699520 bytes. Boards refreshed, 262 lab and 112 game tests passed. Godot logged gamepad USB warnings during static captures.
- IN_PROGRESS 27/79 installed, 6 approved. F44 braid pattern regular, light tips thin, eyelids lower in dialogue, outfit and lighting differ. No combat or motion tests. TODO F50 Samurai-114, Sniper-57 and Psi-135. Arcade SHA256 071BD7328A197F0FB734C896FA2A4D7AB2653FEF1C5ABCCDC85025D041786BD1.

## FacialLab D65 (2026-12-18)
- DONE F50 predict.py, multiview.py, finish.py, test_multiview.py. Reviewed outputs/F50/comparaison.png, outputs/F5016/finish65.png, before65.jpg, hold65.jpg and tmp/raw65.png. All 16 work views accepted, two low angles excluded from fit and ranking. Trial 6. Smoothed submental notch using scan envelope, maximum central step over 10 scan units fell from 13 to 7. Fit score 15.435 to 15.713, held jaw errors 21.478 to 20.951 and 21.660 to 21.026 degrees, before local eyelid, chin and cheek finishing within 1.929 mm. 24 multiview tests passed, F5016.blend reopened at 309129 vertices.
- IN_PROGRESS 27/79 installed, 6 approved. F50 still hollow below cheek and irregular at jaw underside. TODO bake F50 skin, fit short diagonal fringe, headset and mic, inspect cheeks, eyelids and jaw in Godot before replacement. No motion or combat checks.

## FacialLab D66 (2026-12-18)
- DONE F50 Samurai-114, Sniper-57, Psi-135. Three passes on samurai_f50.py, assemble, skin, ear fitting and viewer. Extended rigid pinna mask, short diagonal sweep, headset, mic, contoured cushions. First fringe too high, first cushion and band intersected, second left gaps. Blender verified all 52 final radio parts clear of scalp and hair. Reviewed outputs/F5016/first66.png, second66.png, cast360.png, compare66.png, full.jpg, bare.jpg, clay.jpg, studio66.png and tmp/review66.png. LIVE_OK with 309129 vertices and 215571 sampled within 0.000061 mm. Two independent Blender sources. 60 superseded exports retired, free delta +2496131072 bytes. Boards refreshed, 270 lab and 116 game tests passed. Gamepad calibration warning during static capture.
- IN_PROGRESS 28/79 installed, 6 approved. F50 temple lock stiff, gaze stern, cheek hollow, jacket differs from portrait. No combat or motion tests. TODO M04 Samurai-56, Sniper-20, Psi-12. Arcade SHA256 05917E29DB7DE3A29A3480223711C43B58685C55783742C7E23C42EA49F485DB.

## FacialLab D67 (2026-12-18)
- DONE M04 predict.py, multiview.py, finish.py, test_multiview.py. Reviewed outputs/M04/comparaison.png, outputs/M0416/finish67.png, hold67.jpg and tmp/profile67.jpg. Refit camera 6 from 0.758 to 0.818 IoU and held camera 17 from 0.712 to 0.794. All 16 work views accepted, two low angles excluded from fit and ranking. Trial 6. Held jaw errors 25.089 to 25.052 and 27.227 to 26.113 degrees before local eyelid, chin and cheek finishing within 1.728 mm. 25 multiview tests passed, M0416.blend reopened at 286878 vertices.
- IN_PROGRESS 28/79 installed, 6 approved. M04 uneven below jaw especially in left-facing view. TODO M04 skin, dense short copper beard, sweep with connected side lock and Godot checks before replacement. No motion or combat checks.

## FacialLab D68 (2026-12-18)
- DONE M04 Samurai-56, Sniper-20, Psi-12. Three passes on samurai56.py, assembly, ear fitting, skin and viewer. Replaced abrupt squared cheek growth with angular falloff, continuous swept curl and 19500 rooted copper hairs. Left cheek streak tested against right cheek and neighboring skin. Blender checked hair and beard against raised collar, rain liner and trim. Reviewed outputs/M0416/first68.png, second68.png, cast360.png, compare68.png, full.jpg, bare.jpg, clay.jpg, studio68.png and tmp/review68.png. LIVE_OK with 286878 vertices and 207276 sampled within 0.000061 mm. Two independent Blender sources. 37 superseded exports retired, free delta +1759629312 bytes. Boards refreshed, 279 lab and 120 game tests passed. Gamepad calibration warning during static capture.
- IN_PROGRESS 29/79 installed, 6 approved. M04 wave still high and regular, beard edge sparse, jacket and key light differ. No combat or motion tests. TODO M08 Samurai-85, Pulse, Psi-129. Arcade SHA256 C45845D7CEF2D970CF3E8A0A0F10875C0046B168AE3770BE2D193500AEBB3014.

## FacialLab D69 (2026-12-18)
- DONE M08 predict.py, multiview.py, finish.py, blender_export.py, test_multiview.py. Reviewed outputs/M08/comparaison.png, outputs/M0816/finish69.png, before69.jpg, hold69.jpg and tmp/profile69.jpg. Camera 7 and held 16 initially rejected, all trials had flipped triangles. Added camera starts, isolated tips and repaired the underside using a harmonic patch and depth interpolated from the intact rim. All 16 work views accepted, two low angles excluded from fit and ranking. Trial 6. Held jaw errors 23.329 to 23.533 and 25.610 to 25.301 degrees relative to repaired baseline, before eyelid crease, cheek and chin finishing within 1.579 mm. 26 multiview tests passed, M0816.blend reopened with 314324 vertices, no self intersections (tmp/export69.log).
- IN_PROGRESS 29/79 installed, 6 approved. M08 angular chin and neck base need textured review. TODO M08 skin, dark short beard and swept salt-and-pepper hair with separate grey temples, then Godot checks before replacement. No motion or combat checks.

## FacialLab D70 (2026-12-18)
- DONE M08 installed for Samurai-85, Pulse, Psi-129. Three grooming passes on swept silver temples, front waves, nape and dark stubble. Shared beard primitive checked identical on M04. Reviewed outputs/M0816/compare70.png, full.jpg, bare.jpg, clay.jpg, studio70.png and dialogue angles. LIVE_OK and 217160 vertices audited. 287 lab tests and 124 route checks passed. Both boards refreshed. Both Blender sources independent, 72 obsolete M08 trials retired after checks, E free delta 3215347712 bytes.
- IN_PROGRESS 30/79 installed, 6 approved. M08 cheek hollows deep, eyes narrow, regular lock tips and jacket more muted than Arcade. No motion or combat checks. TODO M10 Samurai-10, Sniper-15, Psi-22. Arcade SHA256 BF7E33518B0812B8315219124DD871A76FE133B79437039FC35125D0BDB21011.

## FacialLab D71 (2026-12-18)
- DONE M10 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two generated low views excluded from fit and ranking. Corrected folded underside using M10 rim centered at 114, isolated scan tips. Trial 6 held jaw normal error vs repaired baseline 15.013 to 14.718 and 17.987 to 17.643 degrees before cheek, lid, chin finishing up to 1.501 mm. Slight notch still under chin. Reviewed outputs/M10/comparaison.png, outputs/M1016/before71.jpg, hold71.jpg, finish71.png. Reopened 327475 vertices, no self intersections. 27 multiview tests passed.
- IN_PROGRESS 30/79 installed, 6 approved. TODO M10 fitted skin, swept wet fringe, goatee shadow and clothed Godot review. No motion or combat checks.

## FacialLab D72 (2026-12-18)
- DONE M10 installed for Samurai-10, Sniper-15, Psi-22. samurai10.py swept locks and stubble, 2 grooming passes. Reviewed outputs/M1016/compare72.png, full.jpg, bare.jpg, clay.jpg, studio72.png and dialogue angles. LIVE_OK and 222924 vertices audited. Studio eye emission now masked by scan depth. Same frontal hash after shader change and spots removed from nape (occiput_before.png, occiput_after.png). Then reduced M10 resting squint. Rechecked M24 assembly, no contact on Workshop straps and socket, reviewed outputs/M2416/controle72.png. 295 lab tests and 129 game checks passed. Both boards refreshed. Both M10 Blender sources independent, 48 obsolete trials retired after checks, E free delta 2102341632 bytes.
- IN_PROGRESS 31/79 installed, 6 approved. M10 temples still regular, chin notch and narrow cheeks. M24 crease below lobe and small module. No motion or combat checks. TODO M19 Samurai-78, Sniper-97, Psi-63. Arcade SHA256 3233602D181BD72A2C90F7F7435E855EE88C62CBFCB7C707C9E6B64341AA14EA.

## FacialLab D73 (2026-12-18)
- DONE M19 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low views excluded from fit and ranking. Corrected 5 opposing lower faces near depth 92 using the local rim centered at 97. Trial 6 vs repaired baseline held jaw errors 16.791 to 16.045 and 17.157 to 16.558 degrees, front worsens 13.983 to 14.55. Local jaw taper, cheek, chin and bridge adjustments up to 1.559 mm. Reviewed outputs/M19/comparaison.png, outputs/M1916/before73.jpg, hold73.jpg, finish73.png. Reopened 293952 vertices, no self intersections. 28 multiview tests passed.
- IN_PROGRESS 31/79 installed, 6 approved. M19 nose still pronounced. TODO M19 skin, copper quiff, beard taper, cheek marks and clothed Godot review. No motion or combat checks.

## FacialLab D74 (2026-12-18)
- DONE M19 installed for Samurai-78, Sniper-97, Psi-63. samurai78.py copper quiff, cheek trace, beard taper. First assembly failed 3 beard intersections with collar welt. Second fixed intersections, third moved forelock closer to skin. Reviewed outputs/M1916/compare74.png, full.jpg, bare.jpg, clay.jpg, studio74.png and dialogue angles. LIVE_OK and 208011 vertices audited. 303 lab tests and 133 game checks passed. Both boards refreshed. Both M19 Blender sources independent, 35 obsolete trials retired after checks, E free delta 1588875264 bytes.
- IN_PROGRESS 32/79 installed, 6 approved. M19 temple rows still regular, beard a little sharp and necklace sits high. No motion or combat checks. TODO follow up M24 sublobular dip and guard, then M21 Samurai-39, Sniper-143, Psi-33. Arcade SHA256 1878167E8D569EA89161679AF1D71177AA107A28B2F2220B66E25DCB2D35FE30.

## FacialLab D75 (2026-12-18)
- DONE M24 ear_fit.py goggles.py verify_assembly.py test_ear_fit.py test_cast.py. Extended posterior left cheek volume with falloff to zero on the rigid pinna. Width at 1470 mm height / 56 mm depth now 57.2 mm vs 54 previously, opposite side 60.1 mm. Broader workshop guard, angled lower edge, perimeter, rotor, grille and rivets. Blender checked 15 evaluated parts against skin. Reviewed outputs/M2416/profils75.png (old above), cast360.png, studio75.png. LIVE_OK, boards refreshed, 12 targeted lab tests and 133 game tests passed. 
- IN_PROGRESS 32/79 installed, 6 approved. M24 residual crease under lobe, housing simpler than Arcade. No motion or combat checks. TODO M21 jaw angle and brow.

## FacialLab D76 (2026-12-18)
- DONE M21 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low views excluded from fit and ranking. First three trials rejected for inverted triangles. Raised cut protection and reconstructed two lateral neck spurs from their rims. Trial 6 vs repaired baseline held jaw errors 19.302 to 18.966 and 23.965 to 23.587 degrees, front worsens 12.75 to 13.076. Jaw angle, brow and cheek adjustments up to 1.709 mm. Reviewed outputs/M21/comparaison.png, outputs/M2116/before76.jpg, hold76.jpg, finish76.png. Reopened 316255 vertices, no self intersections. 29 multiview tests passed.
- IN_PROGRESS 32/79 installed, 6 approved. M21 neck base still thick, check assembly. TODO M21 skin, dark swept quiff, stubble, stud and clothed Godot review. No motion or combat checks.

## FacialLab D77 (2026-12-18)
- DONE M21 installed for Samurai-39, Sniper-143, Psi-33. samurai39.py side sweep, stubble and domed lobe stud. Three passes to balance collar, nape and forelock. Reviewed outputs/M2116/compare77.png, full.jpg, bare.jpg, clay.jpg, studio77.png and dialogue angles. LIVE_OK and 218131 vertices audited. 311 lab tests and 137 game checks passed. Both boards refreshed. Both M21 Blender sources independent, 37 obsolete trials retired after checks, E free delta 1654616064 bytes.
- IN_PROGRESS 33/79 installed, 6 approved. M21 forelock thick, temples regular and collar edge stiff. No motion or combat checks. TODO M31 Samurai-63, Sniper-35, Psi-59. Arcade SHA256 536BC6C7ECF11972AF87C0A4C1F36D5A98EFD357CED4978DBDE6C766D90A2CB2.

## FacialLab D78 (2026-12-18)
- DONE M31 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. Replaced rejected camera 10 by Extra 4, fixed grey divider detection on Low and Extra. 16 work cameras, two synthetic low views excluded from fit and ranking. Three inverted trials then Blender found 48 overlap entries near the mental crease. Rebuilt strip locally, isolated from smoothing. Trial 6 vs repaired baseline held jaw errors 28.237 to 28.293 and 22.28 to 22.037 degrees before cheek taper and eyelid adjustments up to 1.652 mm. Reviewed outputs/M31/comparaison.png, outputs/M3116/rejected78.json, hold78.jpg, finish78.png. Reopened 305164 vertices, no self intersections. 30 multiview tests passed.
- IN_PROGRESS 33/79 installed, 6 approved. M31 jaw still angular, lower neck blunt. TODO skin, raised curls, volumetric gold cheek implant, headset and clothed Godot review. No motion or combat checks.

## FacialLab D79 (2026-12-18)
- DONE M31 installed for Samurai-63 Sniper-35 Psi-59. samurai63.py, ear_fit, bake_face, assemble, verify_assembly, viewer/cast, neck and studio_rebuilt. Shortened curls to clear the headset, raised gold relay. Blender clearance and LIVE_OK, 214408 checked vertices of 305164, maximum Godot deviation 0.000061 mm. Reviewed outputs/M3116/compare79.png, full.jpg, studio79.png and dialogue poses. Refreshed boards, 319 lab and 141 game tests passed. 33 retired M31 exports after local dependency checks, E free +1371475968 bytes.
- IN_PROGRESS 34/79 installed, 6 approved. M31 curls too regular, jaw angular, collar less gold than Arcade. No motion or combat checks. TODO M32 Samurai-38 Sniper-11 Psi-101. Arcade SHA256 6DB69A9E52C8D45A48805BA881C2B50A240F8740AD8976BEE340BE11C14D6D30.

## FacialLab D80 (2026-12-18)
- DONE M32 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Three reversed trials. Repaired neck tips, folded labiomental strip and chin on own scan, then smoothed scalloped underside. Trial 6 vs repaired baseline held jaw errors 22.155 to 21.271 and 24.148 to 23.368 degrees before 1.639 mm maximum local chin, nose, eyelid and cheek edits. Reviewed outputs/M32/comparaison.png, outputs/M3216/rough80.png, finish80.png and hold80.jpg. Blender reopened 332523 vertices, no overlaps. 31 multiview tests passed.
- IN_PROGRESS 34/79 installed, 6 approved. M32 neck stump and soft ear details remain visible. TODO M32 skin, angled temple fade, beard, ear device and clothed profile checks. No motion or combat checks.

## FacialLab D81 (2026-12-18)
- DONE M32 installed for Samurai-38 Sniper-11 Psi-101. samurai38.py, ear_fit, bake_face, assemble, verify_assembly, cast, neck, scalp and studio_rebuilt. Reworked black scalp band, temple steps, red inlays, stubble, collar clearance and ear stud. Blender confirmed two mounts contacting ear and five outer parts clear. LIVE_OK with 332523 vertices, 223286 compared within 0.000061 mm. Reviewed outputs/M3216/first81.png, cast360.png, angles81.png, compare81.png and studio81.png. Refreshed boards, 327 lab and 145 game tests passed. Godot reported USB controller calibration warning during static capture. Retired 53 superseded M32 exports after dependency checks, E free +2200084480 bytes.
- IN_PROGRESS 35/79 installed, 6 approved. M32 beard denser than Arcade, hard neck boundary, simpler ear module. No motion or combat checks. TODO F01 Samurai-33 Sniper-119 Psi-20. Arcade SHA256 E7BCBE10297EF42B54B2C2DACCB9098E81B6392FD55AFFB208789FB7FDDD7368.

## FacialLab D82 (2026-12-18)
- DONE F01 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 13.495 to 13.084 and 14.972 to 14.305 degrees before 1.823 mm maximum taper, lip depth, chin and lid edits. Reviewed outputs/F01/comparaison.png, outputs/F0116/finish82.png and hold82.jpg. Blender reopened 317941 vertices, no overlaps. 32 multiview tests passed.
- IN_PROGRESS 35/79 installed, 6 approved. F01 soft pinnae, scan cap visible below jaw. TODO F01 skin, platinum sweep with clear shaved temple, headset, wired cheek module and clothed profile checks. No motion or combat checks.

## FacialLab D83 (2026-12-18)
- DONE F01 installed for Samurai-33 Sniper-119 Psi-20. samurai_f01.py, ear_fit, bake_face, assemble, verify_assembly, cast, neck and studio_rebuilt. Filled bare crown, refit seal after 1946 hair overlaps, confirmed both cable connections from cheek to shell and collar, only cheek anchor embedded. LIVE_OK with 317941 vertices, 219462 compared within 0.000061 mm. Reviewed outputs/F0116/first83.png, cast360.png, angles83.png, compare83.png, eyes83.png and studio83.png. Reduced rest squint gain to .38 after A/B. Targeted installed test initially failed against stale capture, refreshed from live game and 2 targeted tests passed. Refreshed boards, 335 lab and 149 game tests passed. Godot controller USB warning. Retired 40 superseded F01 exports after dependency checks, E free +1964871680 bytes.
- IN_PROGRESS 36/79 installed, 6 approved. F01 hair more silver and regular than Arcade, heavier jacket, simpler earcup. No motion or combat checks. TODO F05 Samurai-46 Sniper-88 Psi-14. Arcade SHA256 5732D6486DDB64135133B77357010F7C3F84B18232D77A8B8574FFF65FC13775.

## FacialLab D84 (2026-12-18)
- DONE F05 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 11.529 to 10.989 and 14.234 to 13.139 degrees before 1.733 mm maximum cheek, ridge and chin edits. Reviewed outputs/F05/comparaison.png, outputs/F0516/finish84.png and hold84.jpg. Blender reopened 312518 vertices, no overlaps. 33 multiview tests passed.
- IN_PROGRESS 36/79 installed, 6 approved. F05 residual softness at ears and lower chin. TODO F05 skin, ear fitting, small earring, red diagonal on cheek and silver fringe covering brow, inspect clothed Godot poses. No motion or combat checks.

## FacialLab D85 (2026-12-18)
- DONE F05 installed for Samurai-46 Sniper-88 Psi-14. samurai_f05.py, ear_fit, bake_face, assemble, verify_assembly, audit_ears, cast, neck, skin, scalp and studio_rebuilt. Reworked brow coverage after two fringe test failures, corrected gaze and moved slash outward. Compared temple narrowing vs ear rotation. Mirrored rigid 18 degree rotation at tragus, centers advanced 18.90 / 18.21 mm, no folded skin, hoop attaches at lobe. LIVE_OK with 312518 vertices, 217583 compared within 0.000061 mm. Reviewed outputs/F0516/firstcast85.png, cast360.png, angles85.png, compare85.png and studio85.png. Refreshed boards, 343 lab and 153 game tests passed. Controller USB warning. Retired 46 superseded F05 exports after dependency checks, E free +2306121728 bytes.
- IN_PROGRESS 37/79 installed, 6 approved. F05 fringe more compact, slight lower cheek crease and taller jacket than Arcade. No motion or combat checks. TODO F13 Samurai-56 Sniper-69 Psi-46. Arcade SHA256 878539B528170BA84442333A51DB35CED12C521B3626EF169DDA7EEC04C9F6B0.

## FacialLab D86 (2026-12-18)
- DONE F13 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 21.441 to 21.348 and 13.010 to 12.030 degrees before 1.747 mm maximum brow, jaw and chin edits. Reviewed outputs/F13/comparaison.png, outputs/F1316/finish86.png and hold86.jpg. Blender reopened 316436 vertices, no overlaps. 34 multiview tests passed.
- IN_PROGRESS 37/79 installed, 6 approved. F13 faint residual fold below chin and soft ear details. TODO skin, amber eyes, swept pink bob curving around the cheek, headset and clothed profile checks. No motion or combat checks.

## FacialLab D87 (2026-12-18)
- DONE F13 installed for Samurai-56 Sniper-69 Psi-46. samurai_f13, samurai_f01 shared receiver, ear_fit, bake_face, landmarks, assemble, verify_assembly, audit_face, cast, neck, scalp and studio_rebuilt. Added temple and nape locks after first Godot review and cleared final tip from collar. 20 receiver parts clear of skin and hair. LIVE_OK with 316436 vertices, 220134 compared within 0.000061 mm. Reviewed outputs/F1316/cast360.png, angles87.png, compare87.png and studio87.png. Boards refreshed. 351 lab and 157 game tests passed. USB controller calibration warning. Retired 52 obsolete F13 exports after dependency checks, E free +2524774400 bytes. M24 rechecked profiles75 and studio75, five ear and goggle checks passed. Small crease persists under lobe.
- IN_PROGRESS 38/79 installed, 6 approved. F13 temple and nape still show pink fade, receiver rounder and armor heavier than portrait. No motion or combat checks. TODO F14 Samurai-22 Iris Psi-54. Arcade hash A19CEE283650A0C772A005C4C5756E67ED9EE31546780D357A5A9279502D5E42.

## FacialLab D88 (2026-12-18)
- DONE F14 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 12.819 to 12.249 and 14.828 to 14.508 degrees. Eye-level profiles worsened by 0.296 and 0.400 degrees. Separate lid, cheek, jaw and chin edits capped at 1.497 mm. Reviewed outputs/F14/comparaison.png, outputs/F1416/finish88.png and hold88.jpg. Blender reopened baseline 322868 vertices, no overlaps. 35 multiview tests passed.
- IN_PROGRESS 38/79 installed, 6 approved. F14 soft pinna and angular cheek transition remain. TODO bake corrected surface, align eyelids, green eyes and double stripes to ear module, fit braid and curved locks. Compare clothed profiles in Godot before replacement. No motion or combat checks.

## FacialLab D89 (2026-12-18)
- DONE F14 installed for Samurai-22 Iris Psi-54. iris.py, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, scalp, studio_rebuilt and tests. Pulled crown, curved wisps, braid clear of collar, nine receiver parts clear of hair and skin, pad within 0.5 mm. Extended cheek stripes and green iris tint. LIVE_OK with 322868 vertices, 219548 checked within 0.000061 mm. Reviewed outputs/F1416/cast360.png, angles89.png, compare89.png, bare.jpg and studio89.png. Fixed incorrect test groom selection. Initial suite 358 passed, one failed against a generic 23 mm ear limit. Iris raw tragus at pixel 289 required 24.45 mm of advance. Verified rigid centre, unchanged dimensions, eye/ear/nose ratios on each profile and edge marker before using a profile-specific check. 359 lab tests passed on rerun. 161 game tests passed. Controller USB warning. Updated boards. Removed 60 superseded exports after dependency checks, E free +3143553024 bytes.
- IN_PROGRESS 39/79 installed, 6 approved. F14 braid thicker and armor bulkier than Arcade, hairline regular and lime marks crisp. No motion or combat checks. TODO F16 Samurai-168 Sniper-24 Psi-57. Arcade SHA256 8D82D6869FC33BC06BDFE2B04D738AF840F92A9F989A5CB64F5A6E9F7706ECAA.

## FacialLab D90 (2026-12-18)
- DONE F16 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 10.920 to 10.289 and 19.239 to 18.929 degrees before 1.776 mm maximum eyelid, cheek, jaw and chin edits. Reviewed outputs/F16/comparaison.png, outputs/F1616/finish90.png and hold90.jpg. Blender reopened baseline 302580 vertices, no overlaps. 36 multiview tests passed.
- IN_PROGRESS 39/79 installed, 6 approved. F16 still hollow behind cheek and soft ear details. TODO skin, broken white fringe, receiver and three distinct cheek cuts. Check both profiles and collar in Godot before replacement. No motion or combat checks.

## FacialLab D91 (2026-12-18)
- DONE F16 installed for Samurai-168 Sniper-24 Psi-57. samurai_f16, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, scalp, studio_rebuilt and tests. Cheek cuts separated. Closed crown gap behind right part, maximum distance to hair at 144 probes improved from 17.28 to 1.66 mm on second pass. Regression limit 3 mm passed after final fringe changes. 26 receiver parts clear of hair and skin. LIVE_OK with 302580 vertices, 214011 checked within 0.000061 mm. Reviewed outputs/F1616/first91.png, second91.png, cast360.png, angles91.png, compare91.png, studio91.png and bottom of refreshed angles.png and coiffures.png. 10 targeted lab tests passed, 357 deselected, 165 game tests passed. Controller USB warning. Removed 49 superseded exports after dependency checks, E free +2639048704 bytes.
- IN_PROGRESS 40/79 installed, 6 approved. F16 still has a stiffer fringe and more geometric part, simpler receiver, taller armor than Arcade. No motion or combat checks. TODO F18 Samurai-12 Sniper-46 Psi-25. Arcade SHA256 D86A31B024EB525A4EEA341B49B0C493FCC7955298905ED519D8C0A146170CBF. Check nose, chin and lips at rest, fuller red lock.

## FacialLab D92 (2026-12-18)
- DONE F18 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 14.131 to 13.487 and 16.196 to 15.481 degrees, front worsened 11.821 to 12.074 before 1.855 mm maximum nose, chin and lip edits. Reviewed outputs/F18/comparaison.png, outputs/F1816/finish92.png and hold92.jpg. Blender reopened baseline 315336 vertices, no overlaps. 37 multiview tests passed.
- IN_PROGRESS 40/79 installed, 6 approved. F18 still has a slight crease beneath chin and soft ear details. TODO skin, full crimson fringe, high ponytail and left receiver. Check both profiles and collar in Godot before replacement. No motion or combat checks.

## FacialLab D93 (2026-12-18)
- DONE F18 installed for Samurai-12 Sniper-46 Psi-25. samurai_f18, shared samurai_f01 receiver, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. Full red fringe, high ponytail and fitted left cup. Corrected first disconnected support and added side and contact checks. Cleared rear collar collision and adjusted upper band. 23 headset parts clear of hair and skin. LIVE_OK with 315336 vertices, 222079 checked within 0.000061 mm. Reviewed outputs/F1816/first93.png, second93.png, cast360.png, angles93.png, compare93.png, studio93.png and last row of refreshed angles.png and coiffures.png. 34 targeted lab tests passed, 341 deselected, 169 game tests passed. Controller USB warning. Removed 62 superseded exports after dependency checks, E free +3250089984 bytes.
- IN_PROGRESS 41/79 installed, 6 approved. F18 ponytail more uniform than Arcade, simplified headset, thicker armor and a slight crease beneath chin. No motion or combat checks. TODO F19 Samurai-24 Sniper-114 Psi-169. Arcade SHA256 74E33E4DF43D3A490F5EF4BF1D433F2202820ADF7B133960D07FD15803AC2F2F. Restore side volume and soften inner brow.

## FacialLab D94 (2026-12-18)
- DONE F19 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 11.328 to 10.564 and 13.638 to 12.574 degrees before 1.530 mm maximum brow, cheek and chin edits. Reviewed outputs/F19/comparaison.png, outputs/F1916/finish94.png and hold94.jpg. Blender reopened baseline 303554 vertices, no overlaps. 38 multiview tests passed.
- IN_PROGRESS 41/79 installed, 6 approved. F19 slight jaw asymmetry and soft ear details. TODO skin, full violet crown with small cheek tendrils, high braid. Check both profiles and collar in Godot before replacement. No motion or combat checks.

## FacialLab D95 (2026-12-18)
- DONE F19 installed for Samurai-24 Sniper-114 Psi-169. samurai_f19, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. Lowered crown and added temple coverage and finer tendrils. High violet plait clears collar. LIVE_OK with 303554 vertices, 216477 checked within 0.000061 mm. Reviewed outputs/F1916/first95.png, cast360.png, angles95.png, compare95.png, studio95.png and last row of refreshed angles.png and coiffures.png. 26 targeted lab tests passed, 357 deselected, 173 game tests passed. Controller USB warning. Removed 49 superseded exports after dependency checks, E free +2557681664 bytes.
- IN_PROGRESS 42/79 installed, 6 approved. F19 still has a more rigid braid, regular side locks, higher armor and sleeves than Arcade. No motion or combat checks. TODO F21 Samurai-19 Sniper-192 Psi-129. Arcade SHA256 97735D782A3D3DFAB90434531804C921BEBE28CB611CED8FB719E4664E369055. Swept blonde hair, exposed temples and narrow light eyes.

## FacialLab D96 (2026-12-18)
- DONE F21 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 14.19 vs 15.20 and 13.32 vs 14.66 degrees before 1.67 mm maximum lid, cheek and chin edits. Reviewed outputs/F21/comparaison.png, outputs/F2116/finish96.png and hold96.jpg. Blender reopened baseline 324416 vertices, chin clear. 39 multiview tests passed.
- IN_PROGRESS 42/79 installed, 6 approved. F21 recessed ears, soft inner folds and slightly hollow cheeks. TODO skin, swept blonde ponytail, headset. Check both profiles and collar in Godot before replacement. No motion or combat checks.

## FacialLab D97 (2026-12-18)
- DONE F21 installed for Samurai-19 Sniper-192 Psi-129. samurai_f21, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. Paired headset, swept blonde crown, darker roots and thicker tail attachment after first review. LIVE_OK with 324416 vertices, 221661 audited within 0.000061 mm. Reviewed outputs/F2116/first97.png, cast360.png, angles97.png, full.jpg, compare97.png, studio97.png and refreshed angles.png and coiffures.png. 42 targeted lab passed, 349 deselected. Game 176 passed 1 failed due to test typo Psi-189, corrected to Psi-129 and rerun 177 passed. USB controller warning. Retired 38 superseded files after verifying local sources, E free +2007785472 bytes.
- IN_PROGRESS 43/79 installed, 6 approved. F21 regular hairline, angular cheeks, more open collar and simpler earcups than Arcade. No motion or combat checks. TODO F28 Samurai-9 Sniper-36 Psi-31. Arcade SHA256 13E1550AA541057AE2CFD518AF69B3E9B400659190AB104A162100DCF84E243A. Curve locks around cheeks, keep heavy eyelids.

## FacialLab D98 (2026-12-18)
- DONE F28 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 17.96 vs 18.23 and 14.32 vs 14.43 degrees before 1.87 mm maximum lid, cheek and chin edits. Reviewed outputs/F28/comparaison.png, outputs/F2816/finish98.png and hold98.jpg. Blender reopened baseline 294865 vertices, chin clear. 40 multiview tests passed.
- IN_PROGRESS 43/79 installed, 6 approved. F28 soft ear detail, cheek hollow, weak gain on unseen synthetic angles. TODO skin, high crimson tail, curved locks and review in Godot. No motion or combat checks.

## FacialLab D99 (2026-12-18)
- DONE F28 installed for Samurai-9 Sniper-36 Psi-31. samurai_f28, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. Curved crimson locks and high tail, filled nape and adjusted portrait framing after first review. LIVE_OK with 294865 vertices, 211142 audited within 0.000061 mm. Reviewed outputs/F2816/first99.png, cast360.png, angles99.png, full.jpg, compare99.png, studio99.png and refreshed angles.png and coiffures.png. Early groom count mismatch during export cleared on completed GLB. 50 targeted lab passed, 349 deselected, 181 game passed. USB controller warning. Retired 52 superseded files after verifying local sources, E free +2885685248 bytes.
- IN_PROGRESS 44/79 installed, 6 approved. F28 remaining dark patch behind lobes, missing small pink marks and bulkier armor than Arcade. No motion or combat checks. TODO F33 Samurai-256 Sniper-33 Psi-101. Arcade SHA256 1A1674A508ACA88E950E3651357F6048232EFD4CCCD1B4225651B0D6B3EA2C8B. Rounded pink bob, headphone, cheek markings and eyelids.

## FacialLab D100 (2026-12-18)
- DONE F33 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 10.32 vs 10.85 and 12.96 vs 14.42 degrees before 1.71 mm maximum lid, malar, cheek and chin edits. Reviewed outputs/F33/comparaison.png, outputs/F3316/finish100.png and hold100.jpg. Blender reopened baseline 302305 vertices, chin clear. 41 multiview tests passed.
- IN_PROGRESS 44/79 installed, 6 approved. F33 still slightly square with a soft ear fold. TODO cheek marks, pink bob, headphone and review in Godot. No motion or combat checks.

## FacialLab D101 (2026-12-18)
- DONE F33 installed for Samurai-256 Sniper-33 Psi-101. samurai_f33, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, skin.gdshader, studio_rebuilt and tests. Side-swept pink bob, 23 headset parts checked and bilateral cheek marks made visible in viewer as well as dialogue. Wider sweep failed Raised collar.001 intersection test, tips moved forward and all assembly checks passed. LIVE_OK with 302305 vertices, 215311 audited within 0.000061 mm. Reviewed outputs/F3316/first101.png, ink101.png, cast360.png, angles101.png, full.jpg, compare101.png, studio101.png and refreshed angles.png and coiffures.png. 58 targeted lab passed, 349 deselected, 185 game passed. USB controller warning. Retired 66 superseded files after verifying local sources, E free +2904522752 bytes.
- IN_PROGRESS 45/79 installed, 6 approved. F33 still has a denser fringe, more angular jaw, simpler headset and bulkier armor than Arcade. No motion or combat checks. TODO F39 Samurai-71 Sniper-49 Hex Nova. Verified all four via _agent_payload, both named aliases are psi. Arcade SHA256 9BBC2244A2F6F41049EE997E172EED8D2F325B25EE9B5EC26CAF89817392D5E5. Sculpt raised braids and temple wisps, lengthen eye line.

## FacialLab D102 (2026-12-18)
- DONE F39 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Smoothed lower chin scallops despite slight increase of trial 6 held errors from 11.24/16.16 to 11.32/16.19 degrees. Smoothed baseline 11.71/16.71. Further lid, canthus, cheek and jaw edits up to 1.61 mm. Reviewed outputs/F39/comparaison.png, outputs/F3916/finish102.png, initial102.jpg and hold102.jpg. Blender reopened baseline 339198 vertices, chin clear. 42 multiview tests passed.
- IN_PROGRESS 45/79 installed, 6 approved. F39 small residual under-chin irregularity. TODO woven crown, hanging braids, fine temple locks and review in Godot. No motion or combat checks.

## FacialLab D103 (2026-12-18)
- DONE F39 installed for Samurai-71 Sniper-49 Hex Nova. samurai_f39, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. Raised woven crown, separate temple wisps, nape strands, moved three plaits behind the ear and lowered over shoulder. Checked all garments against hair in Blender. LIVE_OK with 339198 vertices, 231863 audited within 0.000061 mm. Reviewed outputs/F3916/first103.png, initial103.jpg, drape103.jpg, cast360.png, angles103.png, full.jpg, compare103.png, studio103.png and refreshed angles.png and coiffures.png. 66 targeted lab passed, 349 deselected, 190 game passed. USB controller warning. Retired 88 superseded files after verifying local sources, E free +4788187136 bytes.
- IN_PROGRESS 46/79 installed, 6 approved. F39 has more regular plaits, a darker nape, less visible ear jewelry and bulkier armor than Arcade. No motion or combat checks. TODO F40 Samurai-48 Sniper-39 Veil, verified via _agent_payload. Arcade SHA256 52C95F092EAD19F8E7C56042D921C2ECBE2FFBAC6B000C13D8E24FD1A3D586ED. Cover temple with tapered diagonal fringe, refine cheek and neutral mouth.

## FacialLab D104 (2026-12-18)
- DONE F40 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 held jaw errors 12.08 vs 12.52 and 12.23 vs 13.26 degrees. Further lower cheek and chin edits up to 1.45 mm, corner heights preserved within 0.22 mm. Reviewed outputs/F40/comparaison.png, outputs/F4016/finish104.png and hold104.jpg. Blender reopened baseline 320203 vertices, chin clear. 43 multiview tests passed.
- IN_PROGRESS 46/79 installed, 6 approved. F40 still has a softer chin and inner ear than Arcade. TODO diagonal fringe, earring and review in Godot. No motion or combat checks.

## FacialLab D105 (2026-12-18)
- DONE F40 installed for Samurai-48 Sniper-39 Veil. samurai_f40, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. First draft left a forehead gap, right wisp failed clearance twice. Rebuilt sweep and lifted tips. Blender checked earring contact, hair and collar. LIVE_OK with 320203 vertices, audited within 0.000061 mm. Reviewed outputs/F4016/first105.png, initial105.jpg, cast360.png, angles105.png, full.jpg, compare105.png, studio105.png and refreshed angles.png and coiffures.png. 74 targeted lab passed, 349 deselected, 194 game passed. Controller calibration warning. Retired 65 superseded files after verifying local sources, E free +2788851712 bytes. M24 recheck 7 passed, nearest lateral gaps 0.95 and 1.26 mm at hooks, 0.47 mm at cheek guard. Residual sub-lobe crease.
- IN_PROGRESS 47/79 installed, 6 approved. F40 softer chin, regular tips, closed collar differs from Arcade. No motion or combat checks. TODO F43 longer chin, lower lids, uneven pink strands and headset. Arcade SHA256 7D3B78716738425362BBC13C683D7E2E3D1AF42A2195AF5C21EDF25CE33F6170.

## FacialLab D106 (2026-12-18)
- DONE F43 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 17.346 vs 17.538 and 20.787 vs 20.884 degrees before 1.748 mm maximum lid, cheek and chin edits. Reviewed outputs/F43/comparaison.png, outputs/F4316/finish106.png and hold106.jpg. Blender reopened baseline 308539 vertices, chin clear. 44 multiview tests passed.
- IN_PROGRESS 47/79 installed, 6 approved. F43 ear detail soft and hollow below cheek remains stronger than Arcade. TODO skin, headset and ponytail. Check both profiles and collar in Godot before replacement. No motion or combat checks.

## FacialLab D107 (2026-12-18)
- DONE F43 installed for Samurai-29 Sniper-77 Psi-70. samurai_f43, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. First tail clipped collar, moved arc back. Split cheek curls, darkened roots and fitted metal tie. Blender checked headset clearance, tie contact with locks and collar separation. LIVE_OK with 308539 vertices, audited within 0.000061 mm. Reviewed outputs/F4316/first107.png, second107.png, cast360.png, angles107.png, full.jpg, compare107.png, studio107.png and refreshed angles.png and coiffures.png. 82 targeted lab passed, 349 deselected, 198 game passed. Controller calibration warning. Retired 79 superseded files after verifying independent local sources, E free +3592974336 bytes.
- IN_PROGRESS 48/79 installed, 6 approved. F43 straighter hair, saturated nape, simpler headset and closed collar differ from Arcade. No motion or combat checks. TODO F45 diagonal fringe, red cheek marks and longer eyelids. Arcade SHA256 5D19C6A779F9586244BB86D97447BF62693801A0F25F6AAA6ED8DDACE081ABA1.

## FacialLab D108 (2026-12-18)
- DONE F45 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 14.115 vs 14.439 and 16.384 vs 16.788 degrees before 1.735 mm maximum lid, outer canthus, cheek and jaw edits. Reviewed outputs/F45/comparaison.png, outputs/F4516/finish108.png and hold108.jpg. Blender reopened baseline 316436 vertices, chin clear. 45 multiview tests passed including bilateral outer canthus extension.
- IN_PROGRESS 48/79 installed, 6 approved. F45 ear detail still soft. TODO diagonal fringe, skin, red interrupted cheek cuts, stud and both profiles in Godot before replacement. No motion or combat checks.

## FacialLab D109 (2026-12-18)
- DONE F45 installed for Samurai-10 Sniper-147 Psi-102. samurai_f45, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, skin shader, neck, studio_rebuilt and tests. First cuts too uniform. Tapered and split the strokes, added the faint-side mark and tested the gap. Blender verified stud mount contact and stone clearance. LIVE_OK with 316436 vertices, audited within 0.000061 mm. Reviewed outputs/F4516/first109.png, cast360.png, angles109.png, full.jpg, compare109.png, studio109.png and refreshed angles.png and coiffures.png. 91 targeted lab passed, 349 deselected, 202 game passed. All 49 test_installed cases passed separately. Controller calibration warning. Retired 62 superseded files after verifying independent local sources, E free +2706968576 bytes.
- IN_PROGRESS 49/79 installed, 6 approved. F45 temple fade abrupt, less volume at part, narrowed ear in three-quarter, closed collar differs from Arcade. No motion or combat checks. TODO F46 white tapered locks, visible metal fastener and lower green eyelids. Arcade SHA256 04DD45A267FC5679172798A688023638291FC13BB8B3D195F0E7E13F9BF8F7C6.

## FacialLab D110 (2026-12-18)
- DONE F46 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 14.183 vs 13.940 and 20.750 vs 20.790 degrees before 1.446 mm maximum lid, cheek, chin and jaw edits. Reviewed outputs/F46/comparaison.png, outputs/F4616/finish110.png and hold110.jpg. Blender reopened baseline 300778 vertices, chin clear. 46 multiview tests passed.
- IN_PROGRESS 49/79 installed, 6 approved. F46 soft ears, first held angle regressed 0.243 degrees. TODO white gathered locks and metal fastener, cheek marks, green iris and Godot profiles. No motion or combat checks.

## FacialLab D111 (2026-12-18)
- DONE F46 installed for Samurai-45 Sniper-16 Psi-23. samurai_f46, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, skin shader, neck, studio_rebuilt and tests. Lower clasp originally hit temple. Raised it 7 mm, reduced depth, added crown volume and separated cheek wisps. Blender verified all three clips contact hair and clear skin, earring contacts lobe. LIVE_OK with 300778 vertices, audited within 0.000061 mm. Reviewed outputs/F4616/first111.png, cast360.png, angles111.png, full.jpg, compare111.png, studio111.png and refreshed angles.png and coiffures.png. 100 targeted lab passed, 349 deselected, 206 studio tests passed. Controller calibration warning. Retired 72 superseded files after verifying independent local sources, E free +3524124672 bytes.
- IN_PROGRESS 50/79 installed, 6 approved. F46 clips more regular, tail projects back, nape and closed collar differ from Arcade. No motion or combat checks. TODO F49 raised variable braids, brow strands and elongated eyes. Arcade SHA256 3AD92A65CD58BA2E1CC8C0368EE592ED4E589070E1E39B564CCCEB34FF3C09E4.

## FacialLab D112 (2026-12-20)
- DONE F49 geometry. predict.py multiview.py finish.py blender_export.py test_multiview.py. 16 work cameras, two synthetic low profiles excluded from fit and ranking. Trial 6 vs baseline held jaw errors 14.455 vs 13.919 and 12.130 vs 12.747 degrees before 1.554 mm maximum lid, cheek and jaw edits. Reviewed outputs/F49/comparaison.png, outputs/F4916/finish112.png and hold112.jpg. Blender reopened baseline 293593 vertices, chin clear. 47 multiview tests passed.
- IN_PROGRESS 50/79 installed, 6 approved. F49 first held angle regressed 0.536 degrees. TODO raised violet braids, brow strands, headset and Godot profiles. No motion or combat checks.

## FacialLab D113 (2026-12-21)
- DONE F49 installed for Samurai-85 Sniper-209 Psi-22. samurai_f49, assemble, bake_face, landmarks, ear_fit, verify_assembly, audit_face, cast, neck, studio_rebuilt and tests. First draft had floating cyan strips, parallel brow locks and rope-like tails. Transferred strip material to fitted piping, varied loose strands and tapered plaits. Blender checked collar and 23 headset parts. LIVE_OK with 293593 vertices, audited within 0.000061 mm. Reviewed outputs/F4916/first113.png, cast360.png, angles113.png, full.jpg, compare113.png, studio113.png and refreshed angles.png and coiffures.png. 44 targeted lab passed, 413 deselected, 210 studio tests passed. Controller calibration warning. Retired 61 superseded files after verifying independent local sources, E free +2683076608 bytes.
- IN_PROGRESS 51/79 installed, 6 approved. F49 thicker regular braids, larger earphone, closed collar differ from Arcade. No motion or combat checks. TODO M01 review portrait and reconstruct.

## CyberCity mission backgrounds (2026-12-21)
- DONE game/ui/deployment_art.py selects one of 17 game/ui/Backgrounds PNGs by setting and stable mission key. world_map_view.py shows a cached crop after route warnings. mission_briefing.py keeps the same backdrop behind the existing mission preview. tools/packaging_helpers.py includes the directory. tests/test_deployment_art.py covers all 17 and a missing banner.
- DONE 51 passed, 4 skipped, 0 failed across deployment art, world map native/UI/beacons, briefing visual and release packaging tests. tools.check_world_map_visual checked 12 selections at each of three sizes. tools.check_mission_briefing_visual checked four sizes. Evidence E:/CyberCity2085/FacialLab/tmp/mapbg/world-map-1280x720.png and ../briefbg/briefing-1280x720.png. Frozen build NOT VERIFIED. TODO check backgrounds on next packaged build.

## FacialLab D114 (2026-12-21)
- DONE M01 geometry. Samurai-36, Sniper-23, Psi-66 resolved via _agent_payload to agent_male_01.png and male01. Built-in imagegen cases/M01, M01Low, M01Back/views.png and cases/M01/prompts.txt. Replaced duplicate upward pose. predict.py, multiview.py, finish.py, blender_export.py, test_multiview.py. Five-view baseline, 16 accepted work cameras, two withheld synthetic low profiles excluded from fitting and ranking. Trial 6. Reviewed outputs/M01/comparaison.png, outputs/M0116/raw114.png, holdout.png and finish114.png. Smoothed submental point, narrowed lids, recessed cheeks and adjusted nose and chin. Blender reopened baseline 250868 vertices, 501732 triangles, CHIN_CLEAR. 48 multiview tests passed.
- IN_PROGRESS 51/79 installed, 6 approved. Held jaw errors 32.046 to 32.442 and 25.742 to 24.269 degrees before finish. Second held camera flagged for high normal error. Chin underside still soft. TODO M01 textured review, scar, tapered beard, dark swept quiff, yellow graphite collar and Godot. No motion or combat checks.

## FacialLab D115 (2026-12-21)
- DONE M01 installed. Samurai-36 Sniper-23 Psi-66. samurai36, assemble, bake_face, landmarks, ear_fit, audit_ears, verify_assembly, aligned, angles, cast, neck, studio_rebuilt and tests. First shot showed brow penetration, dotted stubble and a gap in the parietal locks. Revised the sweep, added staggered side layers, thinned the beard and built the throat guard. Rigid 12 degree ear pivot with 20.93 mm forward translation. Blender verified 250868 head and 616681 hair vertices, collar clear. Godot INSPECT_OK, HAIR_OK, CAST_OK M01 281, DIALOGUE_OK, LIVE_OK. Maximum readback deviation below 0.000061 mm. Reviewed outputs/M0116/initial115.jpg, skin115.jpg, first115.png, dialogue/aligned.png, live.png, cast165.png and full profiles. Controller warning. Lab 21 passed, 377 deselected, studio 214 passed. Verified local dependencies, retired 100 superseded M01 files plus one clay backup, E free +4596256768 bytes.
- IN_PROGRESS 52/79 installed, 6 approved. M01 hair highlights and quiff more regular than Arcade, simplified collar and flat skin shading at neck, no motion or combat checks. TODO M02 Samurai-116, Sniper-151, Psi-20.

## FacialLab D116 (2026-12-21)
- DONE M02 geometry. Samurai-116, Sniper-151, Psi-20 verified through _agent_payload as agent_male_02.png and male02. Built-in imagegen cases/M02, M02Low, M02Back/views.png and cases/M02/prompts.txt. predict.py, multiview.py, finish.py, blender_export.py and test_multiview.py. Five-view baseline, 16 accepted work cameras, two blind synthetic low profiles excluded from fitting and ranking. First scan had 644 triangle overlaps around nostrils, neck and chin, all trials rejected. Harmonic repair and localized smoothing, trial 3 selected, trial 6 rejected for normal reversal. Reopened in Blender, CHIN_CLEAR, 258133 vertices. 49 multiview tests passed. Reviewed outputs/M02/comparaison.png, outputs/M0216/finish116.png and holdout.png.
- IN_PROGRESS 52/79 installed, 6 approved. Held jaw errors 25.930 to 25.972 and 22.922 to 22.106 degrees before lid and nostril edits. Smoother underside trades some fit on work views for a continuous contour. TODO M02 cheek trace and implant marks, swept hair, ear stud, collar, static Godot checks. No motion or combat checks.

## FacialLab D117 (2026-12-21)
- DONE M02 installed for Samurai-116, Sniper-151 and Psi-20. samurai116, assemble, bake_face, landmarks, ear_fit, verify_assembly, aligned, angles, cast, neck, skin shader, studio_rebuilt, install_face and tests. Replaced duplicate cheek projections and stray forehead marks with a single curved trace and two implants. Revised teal crest and stubble, seated the radio studs and restored the blue iris rim. Blender 258133 head vertices, 638468 hair vertices. Collar and radio clear. Godot INSPECT_OK DIALOGUE_OK HAIR_OK CAST_OK M02 290 LIVE_OK. Vertex and ear readbacks within 0.000061 mm. Reviewed outputs/M0216/first117.png, second117.png, cast360.png, cast165.png, dialogue/aligned.png and live.png. Controller calibration warning.
- DONE 24 targeted lab tests passed, 449 deselected. Studio 218 passed. Hair check measures crest above reconstructed crown after incorrect world-space threshold. D full caused rollback. Old QA staging relocation blocked by automatic review and not executed. Free space returned, NTFS compression trials reverted. Added and exercised bounded retries on Windows sharing violations with hashes. Verified local dependencies, retired 42 former M02 files and one clay backup on E, free +1881354240 bytes.
- IN_PROGRESS 53/79 installed, 6 approved. Resting lids look narrower under dialogue light. Forelock remains regular and yellow shoulder panels differ from Arcade. No motion or combat checks. TODO M03 Samurai-20 Sniper-18 Psi-44.

## FacialLab D118 (2026-12-21)
- DONE M03 Samurai-20 Sniper-18 Psi-44. _agent_payload male03 / agent_male_03.png. Built-in imagegen cases/M03/prompts.txt and views.png in M03, M03Low and M03Back. predict.py, multiview.py, finish.py, blender_export.py, test_multiview.py. Five-view baseline, sixteen accepted views, two withheld synthetic low profiles excluded from ranking. Trial 6, smoothed chin and neck tips, recessed lower lids and supported chin. Blender CHIN_CLEAR 289701 vertices. 50 multiview tests passed.
- IN_PROGRESS Reviewed outputs/M03/comparaison.png, M0316/raw118.png, finish118.png and holdout.png. Jaw normal error 30.08 to 30.84 and 19.20 to 17.85 degrees. Soft inner ears, angular neck cap requires assembled review. 53/79 installed, 6 approved. TODO M03 low glasses and swept hair, verify in Godot before replacement.

## FacialLab D119 (2026-12-21)
- DONE M03 Samurai-20 Sniper-18 Psi-44. samurai20, goggles, assemble, bake_face, landmarks, ear_fit, verify_assembly, aligned, angles, cast, neck, studio_rebuilt, tests. Low clear polygonal lenses, separate soul patch, tapered sides and swept forelock. Replaced opaque dialogue glass, filled side gap and seated arms over ears. Seven parts clear of skin. Sampled gaps 0.22/0.26/0.14 mm. 289701 head vertices and 715816 groom vertices. Reviewed outputs/M0316/first119.png, second119.png, dialogue/aligned.png, cast165.png, live.png and both profiles. Godot INSPECT_OK DIALOGUE_OK HAIR_OK CAST_OK M03 291 LIVE_OK. Vertex and ear readbacks within 0.000061 mm. Controller warning.
- DONE Early dialogue test read an unfinished log, all six passed after capture. First installation rolled back on Windows sharing violation. Retry passed and active hashes matched. Lab 24 passed, 457 deselected. Studio and deployment art 229 passed including 17 backgrounds. Packaged build NOT VERIFIED. Dependencies local, 55 former M03 files and one clay backup retired, E free +2323206144 bytes. Inventory and receipt outputs/inventory119.csv and retired119.txt.
- IN_PROGRESS 54/79 installed, 6 approved. Forelock taller, gaze harder, less exposed ears and different collar from Arcade. No motion or combat checks. TODO M05 Samurai-16 Sniper-103 Psi-14.

## FacialLab D120 (2026-12-21)
- DONE M05 Samurai-16 Sniper-103 Psi-14 verified via game.character and _agent_payload as agent_male_05.png and male05. Built-in imagegen cases/M05/prompts.txt and views.png in M05, M05Low and M05Back. predict.py, multiview.py, finish.py, blender_export.py and test_multiview.py. Five-view baseline, sixteen accepted views, two withheld synthetic low profiles excluded from ranking. Trial 6, smoothed uneven chin tip, narrowed upper lids and deepened frown. Blender CHIN_CLEAR 232636 vertices. 51 multiview tests passed.
- IN_PROGRESS Reviewed outputs/M05/comparaison.png, M0516/before120.png, finish120.png and holdout.png. Jaw normal error 29.91 to 30.36 and 25.60 to 25.10 degrees. Jaw still slopes up behind chin, expression severe. 54/79 installed, 6 approved. TODO M05 loose curls over both temples and static Godot checks.

## FacialLab D121 (2026-12-21)
- DONE M05 Samurai-16 Sniper-103 Psi-14. samurai16, groom, assemble, bake_face, landmarks, ear_fit, verify_assembly, aligned, angles, cast, neck, studio_rebuilt, tests. Blue-black swept crown, two loose curls on his right and one on his left. Reduced tip scatter and brightened the deep socket shadows. 232636 head vertices and 620583 groom vertices. Collar clear. Reviewed outputs/M0516/first121.png, dialogue/aligned.png, cast360.png, live.png and both profiles. Godot INSPECT_OK DIALOGUE_OK HAIR_OK CAST_OK M05 290 LIVE_OK. Vertex and ear readbacks within 0.000061 mm. Controller warning.
- DONE Shared file lock cleared during installation retry, active hashes matched. Lab 24 passed, 465 deselected. Studio and deployment art 233 passed. Dependencies local, 38 former M05 files and one clay backup retired, E free +1642590208 bytes. Inventory and receipt outputs/inventory121.csv and retired121.txt.
- IN_PROGRESS 55/79 installed with receipts, 6 approved. Gaze more severe, curl tips quite regular, collar lacks red illumination. No motion or combat checks. Packaged backgrounds NOT VERIFIED. TODO M06 Samurai-24 Sniper-32 Psi-41.

## FacialLab D122 (2026-12-21)
- DONE M06 Samurai-24 Sniper-32 Psi-41 verified via _agent_payload as agent_male_06.png and male06. Built-in imagegen cases/M06/prompts.txt and views.png in M06, M06Low and M06Back. predict.py, multiview.py, finish.py, blender_export.py and test_multiview.py. Five-view baseline, sixteen accepted views, two withheld synthetic low profiles excluded from ranking. Raw neck tunnel Euler 0, 188 overlaps. Smoothing alone left 148. Sealed both local boundaries, harmonically repaired pockets and excluded the repaired neck from jaw updates after normal reversals. Trial 6, smoothed chin tip, separated cheekbone and jaw. Blender CHIN_CLEAR 273590 vertices Euler 2. 52 multiview tests passed.
- IN_PROGRESS Reviewed outputs/M06/comparaison.png, M0616/before122.png, finish122.png and holdout.png. Jaw normal error 24.35 to 23.48 and 23.74 to 22.15 degrees. Still a sharp step under chin. 55/79 installed, 6 approved. TODO M06 varied stubble and left temple part, inspect assembled neck in Godot.
