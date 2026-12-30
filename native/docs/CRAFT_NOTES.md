# Craft notes: Blender 5.2 to Godot 4.8

**[T]** was tested here on 2026-12-30. The rest is practice from the sources at the end; trust your own test over it.

## Order of work
1. Real measurements first, then big forms, then panels and seams, then small parts. No detail on wrong proportions.
2. Judge from the player's camera and distance, in plain gray, before any texture.
3. Every measurement is a named number in the build script, with where it came from or `# guessed`.
4. The script rebuilds everything from nothing, so it can run again after each correction.
5. Write mistakes as measurements ("arch 30 mm too low"), fix, render again.

## Hard surfaces
- Apply scale before Bevel or Boolean. A cube scaled 4 times along X gets a bevel 80 mm wide one way and 20 mm the other. **[T]**
- Order: Mirror, Boolean, Bevel, Weighted Normal. With Bevel before Boolean the cut edges stay razor sharp: 15 of them on one test cube,
  0 the right way round. **[T]**
- Smooth shading with only a Bevel bends the light on flat faces by up to 15 degrees. Add Weighted Normal or turn on "Harden Normals", and it
  drops below 1 degree. **[T]**
- Boolean solvers are `EXACT`, `MANIFOLD` and `FLOAT`. For several holes, put the cutters in one collection and use one modifier: five
  holes, no open edges. **[T]** Cutters stick out past the surface on both sides.
- Bevel widths: 5 to 20 mm on big castings and furniture, 1 to 3 mm on panel edges and brackets, 0.5 to 1 mm on small parts. Two segments
  where the player gets close, one elsewhere. Not the same width on everything.
- Give sheet metal thickness. Panel gaps follow how the thing was put together: doors, hatches, seams between stampings.
- One bolt mesh, many objects. A bolt head needs about 50 triangles.
- Wheels, pipes and pulleys: spin a profile. 32 to 48 segments for a car wheel seen close.
- Hoses and wires: a curve with bevel depth, converted to a mesh before export.

## What changed in Blender
- `mesh.use_auto_smooth` is gone. Use `bpy.ops.object.shade_smooth_by_angle` or `shade_auto_smooth`. **[T]**
- The engine is `BLENDER_EEVEE`; `BLENDER_EEVEE_NEXT` is an error. **[T]** On this PC, EEVEE crashes without a window: render previews with
  `CYCLES` or `BLENDER_WORKBENCH`. **[T]**
- `action.fcurves` is gone. **[T]** Use `keyframe_insert`, or walk layers, strips and channelbags.
- Find shader nodes by `type`, never by name: names are translated.

## Export
- `export_apply` is **off** by default: without it, modifiers do not arrive. `export_yup` is on. **[T]**
- With `export_apply=True`, linked copies share one mesh only while they have **no modifiers**. Four bolts with a live Bevel became four
  separate meshes. Apply modifiers on the first one, then make linked copies. **[T]**
- Every material is two-sided unless `material.use_backface_culling = True`. Set it on everything closed. **[T]**
- Anything connected to Alpha makes the material transparent: slower, sorted wrongly, weak shadows. For leaves, grilles and hair, put a Math
  node "Greater Than 0.5" before Alpha; that exports as a cutout. Leave Alpha alone elsewhere. **[T]**
- Only plain Principled values and image textures survive. Bake or rebuild noise, ramps and mixes.
- Normal maps are the OpenGL kind (green up).
- Never Draco, meshopt or quantization: Godot 4.8 refuses the file. **[T]**
- Run `node native/tools/gltf/check.mjs file.glb` after every export.

## Names that Godot changes
Endings such as `_wheel`, `_col`, `_rigid`, `_occ`, `_vehicle`, `_noimp`, also with a number after them, turn the node into something else.
`_alpha` and `_vcol` do the same to materials. **[T]** Put the word earlier: `part_wheel_fl`. `TOOLS.md` has the setting that turns it off.
Our `col_` prefix means nothing to Godot: such a mesh arrives **visible** and without collision, so our own loader has to handle it. **[T]**

## UVs and textures
- Texel density in px/m = texture size x sqrt(UV area / real area). Keep it even over one object: about 512 to 1024 for what the player holds
  or leans over, 256 to 512 for the rest.
- Seams go where the real thing has edges, or underneath.
- UV2 holds our rust and paint masks. **Never import with "Static Lightmaps"** (`meshes/light_baking=2`): Godot then replaces UV2 with its
  own. **[T]** The default, 1, leaves it alone. **[T]**
- No light or shadow in color textures.
- Roughness to start from: car paint 0.3 to 0.5, rubber 0.7 to 0.9, concrete 0.8 to 0.95, bare worn steel 0.4 to 0.6. Metal is 1 for bare
  metal and 0 for paint, rust, plastic and dirt; in-between values only where one fades into the other.
- Wear follows contact and water: handles, sills, wheel arches, under the filler cap.

## LOD
- Godot makes levels by itself at import (`meshes/generate_lods=true`); a character's skin got 8. **[T]** Start with that.
- Make `_lod1` by hand only where the outline breaks or whole parts can go: interiors, bolts, engine internals, wiring.
- Remove parts before thinning surfaces. Keep the same materials in every level.
- Automatic levels do not lower the number of draw calls. For that, hide small things with `visibility_range_end`, merge them, or use a
  `MultiMesh`.

## Collision
- A few boxes, cylinders and convex pieces, never the visible mesh. A car: 3 to 8 convex pieces plus wheels. Stairs: a ramp.
- Closed shapes, scale applied, origin the same as the visible part.
- For things the player picks with a pointer, make the shape a little larger than the part. A 10 mm bolt is hard to hit.

## Godot scenes
- `collision_layer` and `collision_mask` are sums of powers of two: layers 1, 3 and 6 are 1 + 4 + 32 = 37. One of the sources writes
  `1 | 3 | 6` in a scene file. Godot loads it without complaint, as **1**. **[T]** In code, use `set_collision_mask_value(3, true)`.
- Type every variable; the compiler then finds mistakes for you.

## Shaders
- `SCREEN_TEXTURE` no longer exists. Use `uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;`. **[T]**
- Depth: `uniform sampler2D d : hint_depth_texture`. Depth is **reversed**, near is 1 and far is 0; a wall 5 m away reads 0.01. Do not compare raw
  values. This gives meters: **[T]**
  ```glsl
  vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(d, SCREEN_UV).r, 1.0);
  float meters = -v.z / v.w;
  ```
- A full-screen quad in 3D: `POSITION = vec4(VERTEX.xy, 1.0, 1.0);` on a 2 by 2 `QuadMesh`. **[T]**
- One material, many objects: `instance uniform float wear;` and `set_instance_shader_parameter("wear", 0.8)`. No copies of the
  material needed. **[T]**
- Color textures need `source_color`; roughness, masks and normals must not have it. Normal maps take `hint_normal`.
- Triplanar mapping reads each texture three times: fine for walls and ground, wasteful on small props.
- Avoid writing `ALPHA`: it moves the object to the transparent pass. Prefer `ALPHA_SCISSOR_THRESHOLD`.

## Sources
Ideas taken, checked and rewritten; no text or code copied. All three are MIT:
- `alexmeckes/godot-claude-skills`: shader, scene and code skills
- `majidmanzarpour/blender-game-skills`: `blender-image-to-3d` (c) 2026 Majid Manzarpour
- `arjun988/blender-skills`: hard-surface, blender-modeler, vehicle-artist, collision-proxy, lod-pipeline, godot-export, export-pipeline,
  asset-optimization, materials, texture-workflow and uv-workflow (c) 2026 blender-skills contributors
