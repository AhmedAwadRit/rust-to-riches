# RUST TO RICHES — COMPLETE NATIVE PC REDEVELOPMENT

Act as the lead game director, technical director, gameplay
engineer, graphics engineer and 3D production director for
Rust to Riches.

IMPORTANT CORRECTION TO ALL PREVIOUS DEVELOPMENT INSTRUCTIONS:

I DO NOT WANT RUST TO RICHES TO REMAIN A BROWSER GAME.

I DO NOT WANT WEBGL.
I DO NOT WANT A WEBGPU BROWSER GAME.
I DO NOT WANT AN ELECTRON WRAPPER.
I DO NOT WANT A WEBSITE DISGUISED AS A DESKTOP APPLICATION.
I DO NOT WANT TO REQUIRE A BROWSER OR LOCAL WEB SERVER.

I WANT A FULLY NATIVE, STANDALONE WINDOWS PC GAME.

The existing browser game is a gameplay prototype and reference
implementation.

The objective is to redevelop it into a professionally polished,
fully interactive, visually impressive native PC game.

The existing prototype must be preserved as a recoverable
reference.

Do not overwrite or destroy the existing browser version.

============================================================
1. TARGET TECHNOLOGY
============================================================

Use:

- Current stable compatible Godot 4 release
- Godot Forward+ renderer
- Vulkan on supported Windows hardware
- Native Windows x86_64 executable
- GDScript for gameplay and engine integration
- C# or GDExtension where justified
- Blender 5.2 or compatible newer version
- Python for asset production and automation
- Native GPU shaders
- Godot physics
- Godot audio or compatible native audio middleware
- GLB and glTF asset exchange where appropriate

The final game must launch directly through a Windows executable.

It must function offline.

It must include:

- Native executable
- All required game data
- Local save system
- Graphics settings
- Audio settings
- Controls settings
- Resolution selection
- Fullscreen
- Borderless windowed mode
- Windowed mode
- Keyboard and mouse support
- Controller support where appropriate
- Pause menu
- Main menu
- Exit functionality
- Persistent career progression

Do not preserve the limitations of the existing web renderer.

Preserve the existing gameplay systems, economic logic, hidden
faults, vehicle progression and career mechanics.

Port these systems into the native architecture and validate
their behavior against the existing implementation.

============================================================
2. EXISTING PROJECT
============================================================

Repository:

https://github.com/ahmedawadrit/rust-to-riches

Existing prototype:

https://ahmedawadrit.github.io/rust-to-riches/

Inspect the complete existing source code.

Document every existing feature, mechanic, variable, vehicle,
fault, repair, auction rule, negotiation mechanic, character,
progression system and save structure.

Preserve the gameplay identity.

Create a separate native redevelopment directory or dedicated
development branch.

Do not delete the original project.

Create a feature parity matrix that tracks every original system
and its native implementation.

Investigate importing existing browser saves through an explicit
export/import workflow where feasible.

============================================================
3. INSTALL AND CONFIGURE DEVELOPMENT TOOLS
============================================================

Research, inspect, install and configure the following relevant
free MCP servers, Claude Code skills and development tools.

Verify compatibility before installation.

Do not purchase software, spend API credits, publish releases
or overwrite unrelated configurations without authorization.

PRIMARY BLENDER MCP

https://github.com/ahujasid/mcp-for-blender

BLENDER GAME ASSET PRODUCTION

https://github.com/majidmanzarpour/blender-game-skills

SPECIALIST BLENDER SKILLS

https://github.com/arjun988/blender-skills

GODOT MCP

https://github.com/OREBRON/godot-mcp

Alternative Godot MCP if compatibility requires it:

https://github.com/slangwald/godot-mcp

GODOT CLAUDE SKILLS

https://github.com/alexmeckes/godot-claude-skills

HUMAN CHARACTER GENERATION

https://github.com/makehumancommunity/mpfb2

https://github.com/makehumancommunity/mpfb-mcp

ASSET VALIDATION

https://github.com/KhronosGroup/glTF-Validator

https://github.com/donmccurdy/glTF-Transform

https://github.com/zeux/meshoptimizer

AUDIO PRODUCTION

https://github.com/xDarkzx/Reaper-MCP

https://github.com/MuShan-bit/freesound-mcp

https://github.com/GhazaGG/Game-Sound-Effect-for-Claude

ASSET AND MATERIAL LIBRARIES

https://polyhaven.com/

https://ambientcg.com/

https://www.cgbookcase.com/

https://www.sharetextures.com/

https://www.blenderkit.com/

https://sketchfab.com/

https://www.fab.com/

Use appropriately licensed assets.

Prioritize original Blender models for all important vehicles,
mechanical parts, interactive objects and important environments.

Maintain an asset license and provenance register.

Do not use Three.js, browser automation or WebGL development
skills as the foundation of the new game.

They may be used to inspect the original prototype, recover
existing gameplay information and conduct parity comparisons.

Verify installed tools through actual execution.

If an MCP is unavailable, use native Blender Python automation,
Godot command-line tools and appropriate local alternatives.

============================================================
4. MULTI-AGENT DEVELOPMENT TEAM
============================================================

Orchestrate actual specialist subagents.

Use up to 10 simultaneous subagents where supported by the
available environment and usage limits.

Use sequential waves when necessary.

Do not simulate multiple agent roles in a single conversation.

Establish the following specialist roster:

1. Lead Technical Architect
2. Godot Native Engine Engineer
3. Gameplay Migration Engineer
4. Automotive Reference Researcher
5. Blender Vehicle Artist
6. Mechanical Component Artist
7. Engine Assembly Engineer
8. Interactive Repair Engineer
9. Physics and Interaction Engineer
10. Environment and Architecture Artist
11. Map and Level Designer
12. Interior and Prop Artist
13. Character and NPC Artist
14. Vegetation and Terrain Artist
15. Material and Texture Artist
16. Lighting and Atmospheric Artist
17. Godot Shader Engineer
18. Cinematic Camera Designer
19. UI/UX Designer
20. Typography and Graphic Designer
21. Audio Director
22. Foley and Mechanical Audio Engineer
23. Economy and Progression Engineer
24. AI and NPC Behavior Engineer
25. Performance Optimization Engineer
26. Independent Visual Reviewer
27. Mechanical Accuracy Reviewer
28. Gameplay QA Engineer
29. Native Build and Packaging Engineer
30. Integration and Regression Engineer

Maintain non-overlapping file ownership.

Use isolated asset files and development worktrees where
appropriate.

The lead developer must coordinate integration, review completed
work and repeat development cycles when defects remain.

============================================================
5. ART DIRECTION AND RESEARCH
============================================================

Research:

- Car Mechanic Simulator 2021
- Wrench
- My Summer Car
- Mon Bazou
- Pacific Drive
- Jalopy
- Motor Town: Behind The Wheel
- BeamNG.drive
- Forza Horizon 5
- Gran Turismo 7

Study:

- Automotive modeling
- Mechanical interaction
- Vehicle disassembly
- Tool usage
- Workshop design
- Town design
- Road layouts
- Environmental storytelling
- Vehicle deterioration
- Material response
- Lighting
- User interface
- Typography
- Camera presentation
- Audio feedback

Develop original models, environments and interface designs.

Do not reproduce proprietary assets.

The game must retain an intentional stylized identity while
moving toward significantly more detailed semi-realism.

Avoid cheap-looking procedural geometry, primitive-based final
models and generic AI-generated environments.

============================================================
6. FIRST-PERSON CHARACTER AND INTERACTION
============================================================

Develop a native first-person player controller.

Implement:

- Walking
- Sprinting
- Crouching
- Looking around
- Interacting
- Picking up objects
- Carrying components
- Rotating objects
- Placing objects
- Inspecting objects
- Opening doors
- Operating switches
- Using tools
- Entering vehicles
- Exiting vehicles

Create detailed first-person hands and forearms where appropriate.

Implement contextual interaction animations.

Use dedicated inspection cameras for detailed mechanical work.

The player should physically move around the workshop instead
of performing all actions through menus.

Create an adjustable interaction system that supports precise
manual actions and optional accessibility assistance.

============================================================
7. COMPLETE INTERACTIVE MECHANICAL SYSTEM
============================================================

This is a core priority.

Replace instant repair mechanics with physically interactive
mechanical procedures.

Design a component-based mechanical architecture.

Each relevant mechanical component should maintain:

- Unique identifier
- Current condition
- Wear
- Damage
- Installation state
- Mounting position
- Fastener requirements
- Tool requirements
- Connected components
- Removal dependencies
- Installation dependencies
- Replacement compatibility
- Purchase price
- Repair value
- Physical appearance
- Functional consequences

The player must be able to inspect and manipulate actual
3D mechanical components.

------------------------------------------------------------
7.1 BOLT AND FASTENER SYSTEM
------------------------------------------------------------

Implement individual interactive fasteners.

Support appropriate:

- Bolts
- Nuts
- Screws
- Clamps
- Clips
- Connectors

Each fastener should support relevant properties:

- Size
- Thread length
- Installed depth
- Rotation
- Tightness
- Tool compatibility
- Corrosion
- Damage
- Seized state
- Missing state

Interaction should include:

- Selecting a tool
- Choosing a socket
- Aligning the tool
- Engaging the fastener
- Rotating or scrolling
- Visible fastener rotation
- Visible thread movement
- Mechanical sound feedback
- Resistance feedback
- Removal
- Installation
- Tightening

Develop manual and assisted interaction modes.

Prevent unnecessary frustration from excessive repetitive input.

Correct tool choice and mechanical understanding should matter.

------------------------------------------------------------
7.2 INTERACTIVE TOOLS
------------------------------------------------------------

Create detailed functional tools:

- Socket wrench
- Ratchet
- Torque wrench
- Impact wrench
- Screwdrivers
- Pliers
- Breaker bar
- Floor jack
- Jack stands
- Vehicle lift
- Engine hoist
- Engine stand
- Diagnostic scanner
- Multimeter
- Compression tester
- Oil drain container
- Grinding equipment
- Sanding equipment
- Spray gun
- Welding equipment
- Tire changing equipment

Implement appropriate animated movement, sound effects,
mechanical feedback and interaction constraints.

------------------------------------------------------------
7.3 ENGINE DISASSEMBLY
------------------------------------------------------------

Create detailed engine assemblies based on mechanically
plausible original vehicle designs.

Support representative components including:

- Engine block
- Cylinder head
- Valve cover
- Head gasket
- Oil pan
- Crankshaft
- Connecting rods
- Pistons
- Camshaft
- Timing components
- Valves
- Spark plugs
- Ignition components
- Intake manifold
- Exhaust manifold
- Fuel components
- Alternator
- Starter motor
- Water pump
- Oil pump
- Air filter
- Oil filter
- Belts
- Pulleys
- Hoses
- Wiring
- Cooling system
- Transmission connections

Allow the player to:

- Open the hood
- Inspect the engine
- Identify visual damage
- Disconnect components
- Unscrew fasteners
- Remove assemblies
- Operate an engine hoist
- Remove the engine
- Mount it on a stand
- Rotate the engine
- Inspect it from every direction
- Disassemble it
- Find internal faults
- Clean components
- Repair supported parts
- Replace damaged components
- Reassemble the engine
- Reinstall it
- Test the repair

Implement realistic dependency relationships for each modeled
engine type.

Do not allow impossible component removal through solid geometry.

------------------------------------------------------------
7.4 OTHER MECHANICAL SYSTEMS
------------------------------------------------------------

Develop corresponding interactive systems for:

- Brakes
- Wheels
- Tires
- Suspension
- Steering
- Cooling
- Fuel delivery
- Electrical components
- Transmission
- Exhaust
- Battery
- Body panels
- Lighting assemblies
- Interior components

Create reusable mechanical component definitions so similar
vehicle designs can share compatible parts.

------------------------------------------------------------
7.5 DIAGNOSTIC SYSTEM
------------------------------------------------------------

Preserve and expand the existing hidden-fault simulation.

Faults must generate consistent observable symptoms.

Players should investigate through:

- Visual inspection
- Listening
- Test driving
- Smoke observation
- Leak inspection
- Fluid condition
- Diagnostic tools
- Electrical testing
- Mechanical disassembly
- Component condition
- Measuring equipment

Avoid immediately revealing every hidden fault through a menu.

Allow ambiguous symptoms with multiple possible causes.

Make successful diagnosis financially rewarding.

Preserve negotiation leverage, concealed faults, buyer
inspections, refunds and legal consequences.

============================================================
8. COMPLETE VEHICLE REMODELING
============================================================

Inspect and rebuild every vehicle that does not meet the
new visual standards.

Use Blender for detailed editable source models.

Develop:

- Accurate automotive proportions
- Proper body curvature
- Defined body lines
- Realistic wheel arches
- Separate opening panels
- Detailed lighting assemblies
- Glass and window seals
- Side mirrors
- Door handles
- Panel gaps
- Underbody geometry
- Exhaust systems
- Wheel assemblies
- Brake assemblies
- Suspension
- Mechanical interiors
- Detailed engines
- Dashboard
- Seats
- Steering wheel
- Working instruments where appropriate
- Pedals
- Gear lever
- Interior controls

Use custom mesh topology.

Do not use assembled primitive shapes as final vehicle bodies.

Create optimized gameplay meshes from more detailed source
models where appropriate.

Use multiple LODs.

Prioritize close-up detail during mechanical inspection.

Preserve and migrate interactive rust and paint data.

Create improved layered materials for:

- Automotive paint
- Clear coat
- Bare metal
- Oxidation
- Rust
- Dirt
- Scratches
- Dents
- Filler
- Primer
- Sanding
- Fresh paint
- Concealed corrosion

Every repair operation must produce visible feedback.

============================================================
9. COMPLETE MAP AND ENVIRONMENT DEVELOPMENT
============================================================

The existing map and garage are severely underdeveloped.

A major priority is rebuilding the entire environment.

Create a compact, detailed and explorable automotive town.

The environment must extend beyond the garage.

Develop a coherent road network connecting meaningful locations.

Include:

- Player workshop
- Rival dealership
- Vehicle auction
- Junkyard
- Parts store
- Paint supplier
- Gas station
- Car wash
- Residential district
- Industrial district
- Commercial area
- Test-drive roads
- Parking areas
- Vehicle storage lots

Design roads with:

- Intersections
- Elevation variation
- Curves
- Road markings
- Curbs
- Pavements
- Drainage
- Traffic signs
- Streetlights
- Parking markings
- Surface wear
- Cracks
- Road repairs
- Potholes where appropriate

Create surroundings with:

- Trees
- Grass
- Bushes
- Weeds
- Rocks
- Fences
- Gates
- Electrical poles
- Overhead cables
- Utility infrastructure
- Street furniture
- Parked vehicles
- Background buildings
- Ambient pedestrians
- Moving traffic where appropriate

Avoid empty flat terrain.

Avoid randomly scattering assets without logical placement.

Do not build a massive empty open world.

Prioritize a smaller environment with high detail density,
recognizable landmarks and meaningful interactions.

------------------------------------------------------------
9.1 BUILDINGS AND HOUSES
------------------------------------------------------------

Create a modular architectural modeling system in Blender.

Model appropriate:

- Foundations
- Exterior walls
- Brickwork
- Roof construction
- Roof overhangs
- Window frames
- Recessed windows
- Glass
- Doors
- Door frames
- Gutters
- Drainpipes
- Steps
- Porches
- Railings
- Ventilation
- Electrical boxes
- Air-conditioning units
- Garage doors
- Exterior lights
- Gardens
- Driveways
- Boundary fences
- Building-specific signage

Provide individual character to important properties.

Create accessible interiors for buildings with gameplay
functions.

Use optimized interior representations for background buildings.

Avoid placing simple cubes with window textures as finished
architecture.

============================================================
10. COMPLETE GARAGE REDEVELOPMENT
============================================================

Treat the garage as the primary hero environment.

Fully rebuild its architecture, equipment, clutter, lighting,
materials, interaction and atmosphere.

Include:

- Detailed floor construction
- Concrete wear
- Oil stains
- Walls
- Structural beams
- Roof supports
- Ceiling
- Windows
- Garage doors
- Functional shutters
- Electrical wiring
- Pipes
- Ventilation
- Floor drains
- Storage areas
- Workbenches
- Tool cabinets
- Shelving
- Hydraulic lifts
- Engine hoists
- Engine stands
- Air compressors
- Spare parts
- Tires
- Rims
- Paint equipment
- Work lamps
- Oil containers
- Cleaning equipment
- Spare engines
- Electrical outlets
- Documents
- Calendars
- Posters
- Fire extinguishers
- Radio
- Fridge
- Office equipment
- Computer
- Personal belongings
- Customer reception area

Create believable object placement.

Introduce functional interactions for major objects.

Develop a physical garage progression system.

Early garage:

- Worn materials
- Minimal equipment
- Cheap tools
- Basic lighting
- Limited workspace

Mid-level garage:

- Additional bays
- Better lighting
- Professional workbenches
- Improved storage
- Better equipment

Fully upgraded garage:

- Multiple lifts
- Dedicated engine station
- Paint booth
- Welding station
- Professional diagnostics
- Tire equipment
- Premium flooring
- Modern lighting
- Furnished office
- Customer reception
- Custom signage

Ensure business progression produces visible environmental
transformation.

============================================================
11. COMPLETE UI AND UX REDESIGN
============================================================

The current user interface is unacceptable.

The typography, colors, layouts, spacing and general presentation
must be redesigned from scratch.

Do not preserve the existing styling simply because it already
exists.

Create a unified professional automotive design system.

Study:

- Gran Turismo 7
- Forza Horizon 5
- Car Mechanic Simulator
- Modern automotive diagnostic interfaces
- Professional automotive dashboards

Create original interface designs.

Use native Godot Control nodes, reusable themes and reusable
components.

Develop a consistent typography hierarchy.

Evaluate:

- Barlow Condensed SemiBold for headings
- Inter for body text
- IBM Plex Mono for technical information

Use properly licensed fonts packaged locally with the game.

Initial proposed color palette:

Carbon black: #101214
Graphite: #1B1E22
Gunmetal: #292E34
Warm ivory: #F1EFE9
Muted silver: #A2ABB5
Burnt orange: #E87832
Workshop green: #73AE89
Muted red: #D35F5F

Refine the palette through actual visual testing.

Avoid:

- Generic web dashboard designs
- Excessively rounded cards
- Large unnecessary panels
- Cheap gradients
- Random accent colors
- Excessive borders
- Excessive shadows
- Neon overload
- Tiny text
- Poor alignment
- Inconsistent iconography
- Cluttered layouts
- Emoji-based game icons

Create original, consistent icons.

Redesign every major interface:

- Title screen
- Career selection
- Save selection
- Settings
- Pause menu
- Gameplay HUD
- Interaction prompts
- Tool selection
- Inventory
- Vehicle inspection
- Parts catalog
- Auctions
- Negotiation
- Finances
- Garage upgrades
- Computer interface
- Customer conversations
- Diagnostic equipment
- Repair results
- Purchase confirmations
- Sale confirmations
- Notifications
- Loading screens

Use smooth, responsive transitions.

Provide proper mouse, keyboard and controller navigation.

Support resolution-independent scaling.

Keep the main gameplay view visually clean.

Use physical interaction and contextual information instead
of constantly covering the game with menus.

============================================================
12. CINEMATIC TITLE SCREEN
============================================================

The game currently lacks a proper title screen.

Create an original professional Rust to Riches logo and
cinematic main menu.

The menu must use a real-time rendered 3D garage environment.

Include:

- Detailed workshop
- A partially restored vehicle
- Cinematic camera movement
- Atmospheric lighting
- Dust particles
- Detailed materials
- Moving environmental elements
- Ambient workshop audio
- Subtle menu transitions

Main menu options:

- Continue
- New Career
- Load Career
- Free Workshop
- Settings
- Credits
- Exit Game

Implement functional buttons.

Continue should reflect existing save availability.

The background garage and displayed vehicle should reflect
career progression where practical.

Create a polished transition into the playable game.

Avoid static generic backgrounds and placeholder menus.

============================================================
13. NATIVE GRAPHICS OVERHAUL
============================================================

Use Godot's native rendering capabilities.

Evaluate and implement appropriate:

- Forward+ rendering
- Physically based materials
- High-quality directional lighting
- Global illumination
- LightmapGI for suitable static environments
- SDFGI where supported and justified
- Reflection probes
- Screen-space reflections
- Ambient occlusion
- Indirect lighting
- Contact shadows
- High-quality shadow filtering
- Volumetric fog
- Atmospheric perspective
- HDR lighting
- Dynamic sky
- Day and night transitions
- Wet surface materials
- Weather effects
- Color grading
- Tone mapping
- Anti-aliasing
- Anisotropic filtering
- Selective sharpening
- Subtle bloom
- Cinematic depth of field where appropriate

Use compatible combinations selected through profiling.

Do not indiscriminately enable every graphics feature.

Prioritize:

- Sharp textures
- Clear vehicle silhouettes
- Convincing reflections
- Realistic contact shadows
- Surface depth
- Natural light variation
- Readable mechanical components
- Clear interaction feedback

Avoid excessive motion blur, bloom, film grain, chromatic
aberration and unrealistic exposure.

Provide configurable Low, Medium, High and Ultra presets.

Target smooth gameplay on suitable Windows hardware.

Use hardware-specific performance measurements.

============================================================
14. AUDIO DESIGN
============================================================

Develop high-quality spatial audio.

Include:

- Different engine configurations
- Engine idle
- Acceleration
- Deceleration
- Mechanical faults
- Exhaust systems
- Engine knocking
- Misfires
- Starter motors
- Tool handling
- Socket wrench clicks
- Impact wrench operation
- Bolt removal
- Component removal
- Mechanical assembly
- Hydraulic lifts
- Engine hoists
- Grinding
- Sanding
- Spray painting
- Water
- Workshop ambience
- Footsteps
- Traffic
- Weather
- Doors
- NPC activity
- Interface feedback

Use layered original or appropriately licensed recordings.

Include multiple variations for repetitive actions.

Maintain clear diagnostic differences between healthy vehicles
and vehicles with particular faults.

Implement separate audio volume controls.

============================================================
15. EXPLICIT DEVELOPMENT WAVES
============================================================

WAVE 0 — Repository preservation and infrastructure.

WAVE 1 — Research, art direction and native architecture.

WAVE 2 — Native Godot project, Windows executable, player
controller and rendering foundation.

WAVE 3 — Complete UI design system, animated title screen
and functional settings.

WAVE 4 — Fully detailed benchmark garage and one completely
remodeled vehicle.

WAVE 5 — Functional interactive mechanical benchmark:

- Open hood
- Select socket
- Remove bolts
- Remove mechanical component
- Inspect component
- Rotate engine
- Diagnose fault
- Replace component
- Reassemble
- Start engine
- Confirm repair

WAVE 6 — Gameplay migration and feature parity.

WAVE 7 — Complete vehicle lineup and mechanical systems.

WAVE 8 — Complete town, buildings, roads and environments.

WAVE 9 — Characters, dealerships, auctions and NPC behavior.

WAVE 10 — Advanced materials, lighting, weather and effects.

WAVE 11 — Audio, animations and interaction polish.

WAVE 12 — Performance optimization and graphics presets.

WAVE 13 — Independent visual and gameplay review.

WAVE 14 — Defect correction, native build and acceptance testing.

Execute the waves in dependency order.

Independent workstreams may overlap when safe.

Do not mass-produce assets until their representative benchmark
meets the visual and technical standards.

Produce a playable native development checkpoint after each
significant milestone.

============================================================
16. MANDATORY VISUAL VALIDATION
============================================================

Every major asset must be inspected visually.

For vehicles:

- Front
- Rear
- Both sides
- Three-quarter views
- Top
- Interior
- Engine bay
- Underbody
- Wireframe
- Clay render
- Textured render
- Actual Godot screenshot

For environments:

- First-person gameplay views
- Wide establishing views
- Close-up material views
- Interior lighting
- Exterior lighting
- Daytime
- Nighttime
- Interaction views

For UI:

- Main menu
- Hover states
- Selected states
- Disabled states
- Settings screens
- Gameplay HUD
- Inventory
- Repair interaction
- Different resolutions
- Different UI scales

Follow this correction loop:

CREATE
RENDER
INSPECT
COMPARE
IDENTIFY DEFECTS
CORRECT
RENDER AGAIN
VERIFY IN ENGINE

Do not declare visual completion based only on successful code
execution or successful asset export.

Require independent visual review.

============================================================
17. DEVELOPMENT PERSISTENCE
============================================================

Maintain:

- NATIVE_REDEVELOPMENT.md
- FEATURE_PARITY.md
- ART_DIRECTION.md
- ASSET_INVENTORY.md
- ASSET_LICENSES.md
- MECHANICAL_SYSTEMS.md
- WORLD_DESIGN.md
- UI_DESIGN_SYSTEM.md
- GRAPHICS_PIPELINE.md
- PERFORMANCE_REPORT.md
- VISUAL_QA.md
- AGENT_TASK_BOARD.md
- DEVELOPMENT_PROGRESS.md
- KNOWN_ISSUES.md
- HANDOVER.md

Preserve source assets and editable Blender files.

Make recoverable Git checkpoints.

Keep previous working builds available.

Preserve user-created changes.

If usage limits interrupt development, save all progress and
unfinished objectives so another session can resume accurately.

============================================================
18. FINAL DIRECTIVE
============================================================

I want a genuine, standalone, polished PC game.

The existing browser prototype established the gameplay concept.

The native version must substantially improve the entire player
experience.

The garage must be detailed.

The town must be detailed.

The buildings must be detailed.

The houses must be detailed.

The vehicles must be detailed.

The engines must be detailed.

The mechanical components must be physically interactive.

The repairs must involve actual tool usage and manipulation.

The interface must be completely redesigned.

The title screen must be professionally presented.

The lighting must be convincing.

The audio must be immersive.

The world must feel alive.

The game must preserve its business management, negotiation,
diagnosis and dishonest repair mechanics.

Do not reduce this request to a texture upgrade.

Do not reduce this request to a lighting adjustment.

Do not produce another browser build as the final deliverable.

Do not finish after creating a roadmap.

Do not finish after installing tools.

Do not finish after delegating work.

Do not claim an executable works unless it has been tested
on a compatible environment.

Continue implementing, reviewing and correcting the game through
the development waves.

Prioritize the quality of the finished experience over the
number of features superficially completed.

Begin Wave 0 immediately.
