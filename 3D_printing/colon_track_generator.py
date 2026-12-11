import bpy
import bmesh
import math
import os
import sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project_data_paths import image_path


# -----------------------------------------------------------------------------
# Design parameters (all dimensions are in millimetres)
# -----------------------------------------------------------------------------
TRACK_X_LENGTH = 170.0
TRACK_Y_AMPLITUDE = 42.0
INNER_RADIUS = 15.0
WALL_THICKNESS = 3.0
ENTRY_FLARE = 2.0
PATH_SEGMENTS = 180
ARC_SEGMENTS = 56

# (path position, wall angle, height, longitudinal width, angular width)
# Upper shell angles are 0..pi; lower shell angles are pi..2*pi.
UPPER_POLYPS = [
    (0.34, 0.34 * math.pi, 3.5, 10.0, 0.22),
    (0.67, 0.62 * math.pi, 6.5, 14.0, 0.28),
]

LOWER_POLYPS = [
    (0.22, 1.50 * math.pi, 4.0, 11.0, 0.25),
    (0.51, 1.20 * math.pi, 7.0, 16.0, 0.32),
    (0.80, 1.74 * math.pi, 5.0, 9.0, 0.21),
]

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = image_path("3D_printing")
IMAGE_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                       bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def smoothstep(edge0, edge1, value):
    if edge0 == edge1:
        return 0.0
    x = max(0.0, min(1.0, (value - edge0) / (edge1 - edge0)))
    return x * x * (3.0 - 2.0 * x)


def angle_difference(a, b):
    return (a - b + math.pi) % (2.0 * math.pi) - math.pi


def centerline(t):
    """Return the centre point, tangent and horizontal normal of the S track."""
    x = -TRACK_X_LENGTH / 2.0 + TRACK_X_LENGTH * t
    y = TRACK_Y_AMPLITUDE * math.sin(2.0 * math.pi * t)
    dx = TRACK_X_LENGTH
    dy = TRACK_Y_AMPLITUDE * 2.0 * math.pi * math.cos(2.0 * math.pi * t)
    tangent = Vector((dx, dy, 0.0)).normalized()
    normal = Vector((-tangent.y, tangent.x, 0.0))
    return Vector((x, y, 0.0)), tangent, normal


def approximate_path_positions():
    """Calculate cumulative path distance for consistent polyp widths."""
    distances = [0.0]
    last, _, _ = centerline(0.0)
    for i in range(1, PATH_SEGMENTS + 1):
        p, _, _ = centerline(i / PATH_SEGMENTS)
        distances.append(distances[-1] + (p - last).length)
        last = p
    return distances


PATH_DISTANCE = approximate_path_positions()
TOTAL_PATH_LENGTH = PATH_DISTANCE[-1]


def local_inner_radius(t, theta, polyps):
    """Create smooth sessile polyps by deforming the inner tube wall inward."""
    base = INNER_RADIUS
    distance = t * TOTAL_PATH_LENGTH
    bump = 0.0
    for p_t, p_theta, height, long_width, angular_width in polyps:
        p_distance = p_t * TOTAL_PATH_LENGTH
        ds = (distance - p_distance) / long_width
        da = angle_difference(theta, p_theta) / angular_width
        bump += height * math.exp(-0.5 * (ds * ds + da * da))
    return max(5.5, base - bump)


def create_shell(name, theta_start, theta_end, polyps, material):
    vertices = []
    faces = []
    arc_count = ARC_SEGMENTS + 1
    ring_stride = arc_count * 2

    for i in range(PATH_SEGMENTS + 1):
        t = i / PATH_SEGMENTS
        centre, _, normal = centerline(t)
        binormal = Vector((0.0, 0.0, 1.0))

        # A larger first opening makes camera insertion easier.
        entry_factor = 1.0 - smoothstep(0.0, 0.075, t)
        base_inner = INNER_RADIUS + ENTRY_FLARE * entry_factor
        outer_radius = base_inner + WALL_THICKNESS

        outer_ring = []
        inner_ring = []
        for j in range(arc_count):
            f = j / ARC_SEGMENTS
            theta = theta_start + (theta_end - theta_start) * f
            radial = math.cos(theta) * normal + math.sin(theta) * binormal

            outer_ring.append(tuple(centre + outer_radius * radial))

            polyp_radius = local_inner_radius(t, theta, polyps)
            inner_radius = polyp_radius + ENTRY_FLARE * entry_factor
            inner_ring.append(tuple(centre + inner_radius * radial))

        vertices.extend(outer_ring)
        vertices.extend(inner_ring)

    def outer_index(i, j):
        return i * ring_stride + j

    def inner_index(i, j):
        return i * ring_stride + arc_count + j

    # Outer and inner swept surfaces.
    for i in range(PATH_SEGMENTS):
        for j in range(ARC_SEGMENTS):
            faces.append((outer_index(i, j), outer_index(i + 1, j),
                          outer_index(i + 1, j + 1), outer_index(i, j + 1)))
            faces.append((inner_index(i, j + 1), inner_index(i + 1, j + 1),
                          inner_index(i + 1, j), inner_index(i, j)))

    # Flat longitudinal seam walls.
    for i in range(PATH_SEGMENTS):
        faces.append((outer_index(i, 0), inner_index(i, 0),
                      inner_index(i + 1, 0), outer_index(i + 1, 0)))
        faces.append((outer_index(i, ARC_SEGMENTS), outer_index(i + 1, ARC_SEGMENTS),
                      inner_index(i + 1, ARC_SEGMENTS), inner_index(i, ARC_SEGMENTS)))

    # End caps close the wall material while keeping the lumen open.
    for j in range(ARC_SEGMENTS):
        faces.append((outer_index(0, j + 1), outer_index(0, j),
                      inner_index(0, j), inner_index(0, j + 1)))
        faces.append((outer_index(PATH_SEGMENTS, j),
                      outer_index(PATH_SEGMENTS, j + 1),
                      inner_index(PATH_SEGMENTS, j + 1),
                      inner_index(PATH_SEGMENTS, j)))

    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.validate(verbose=True)
    mesh.update()

    # Make face normals consistent.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    for polygon in mesh.polygons:
        polygon.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    obj["inner_diameter_mm"] = INNER_RADIUS * 2.0
    obj["wall_thickness_mm"] = WALL_THICKNESS
    obj["polyp_count"] = len(polyps)
    return obj


def create_material(name, color, metallic=0.0, roughness=0.6):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return material


def create_camera_mockup(material):
    """Create a 22 mm diameter camera capsule for fit checking in Blender."""
    start, tangent, _ = centerline(0.02)
    direction_rotation = Vector((0.0, 0.0, 1.0)).rotation_difference(tangent)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=11.0, depth=18.0,
                                        location=start)
    body = bpy.context.object
    body.name = "CameraMockup_Body_22mm"
    body.rotation_mode = "QUATERNION"
    body.rotation_quaternion = direction_rotation
    body.data.materials.append(material)

    for sign in (-1.0, 1.0):
        position = start + tangent * (9.0 * sign)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24,
                                            radius=11.0, location=position)
        sphere = bpy.context.object
        sphere.name = "CameraMockup_End"
        sphere.scale = (1.0, 1.0, 1.0)
        sphere.data.materials.append(material)

    collection = bpy.data.collections.new("Camera_Mockup_22mm")
    bpy.context.scene.collection.children.link(collection)
    for obj in [body] + [o for o in bpy.context.scene.objects
                         if o.name.startswith("CameraMockup_End")]:
        for old_collection in list(obj.users_collection):
            old_collection.objects.unlink(obj)
        collection.objects.link(obj)


def create_text_label(text, location, size=6.0):
    bpy.ops.object.text_add(location=location, rotation=(0.0, 0.0, 0.0))
    obj = bpy.context.object
    obj.data.body = text
    obj.data.align_x = "CENTER"
    obj.data.size = size
    obj.data.extrude = 0.15
    obj.color = (0.08, 0.08, 0.08, 1.0)
    return obj


def mesh_report(obj):
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    non_manifold = sum(1 for edge in bm.edges if not edge.is_manifold)
    bm.free()
    dimensions = obj.dimensions
    print(
        f"VALIDATION {obj.name}: vertices={len(mesh.vertices)}, "
        f"faces={len(mesh.polygons)}, edges={len(mesh.edges)}, "
        f"non-manifold-edges={non_manifold}, "
        f"size=({dimensions.x:.1f}, {dimensions.y:.1f}, {dimensions.z:.1f}) mm"
    )


def select_only(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def export_stl(filename, objects):
    select_only(objects)
    filepath = os.path.join(OUTPUT_DIR, filename)
    bpy.ops.wm.stl_export(
        filepath=filepath,
        export_selected_objects=True,
        ascii_format=False,
        apply_modifiers=True,
    )
    print(f"EXPORTED {filepath}")


def add_render_setup(lower, upper):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.studio_light = "paint.sl"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.display.shading.curvature_ridge_factor = 1.7
    scene.display.shading.curvature_valley_factor = 1.7
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (0.94, 0.94, 0.94)

    bpy.ops.object.camera_add(location=(0.0, -285.0, 250.0))
    camera = bpy.context.object
    scene.camera = camera
    target = Vector((0.0, 0.0, 0.0))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 52

    # Render an assembled reference image.
    scene.render.filepath = str(IMAGE_DIR / "colon_track_assembled.png")
    bpy.ops.render.render(write_still=True)

    # Render an exploded view so the inner polyps are easy to inspect.
    upper.location.y += 88.0
    upper.location.z += 52.0
    target = Vector((0.0, 38.0, 8.0))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 48
    scene.render.filepath = str(IMAGE_DIR / "colon_track_exploded.png")
    bpy.ops.render.render(write_still=True)
    upper.location.y -= 88.0
    upper.location.z -= 48.0
    upper.location.z -= 4.0


def main():
    clear_scene()

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.unit_settings.scale_length = 0.001

    lower_material = create_material("LowerShellMaterial", (0.82, 0.26, 0.22))
    upper_material = create_material("UpperShellMaterial", (0.96, 0.58, 0.38))
    camera_material = create_material("CameraMaterial", (0.08, 0.38, 0.82), 0.15, 0.3)

    lower = create_shell("ColonTrack_LowerShell", math.pi, 2.0 * math.pi,
                         LOWER_POLYPS, lower_material)
    upper = create_shell("ColonTrack_UpperShell", 0.0, math.pi,
                         UPPER_POLYPS, upper_material)

    lower["description"] = "Support-free lower half with three integrated polyps"
    upper["description"] = "Support-free upper half with two integrated polyps"

    create_camera_mockup(camera_material)
    create_text_label("CAMERA ENTRY", (-100.0, -72.0, 0.0), 6.0)
    create_text_label("5 INTEGRATED POLYPS", (0.0, 78.0, 0.0), 6.0)

    mesh_report(lower)
    mesh_report(upper)

    # Rotate the lower shell only for export so its flat seam is on the print bed.
    lower.rotation_euler.x = math.pi
    export_stl("colon_track_lower.stl", [lower])
    lower.rotation_euler.x = 0.0
    export_stl("colon_track_upper.stl", [upper])
    export_stl("colon_track_complete_assembly.stl", [lower, upper])

    add_render_setup(lower, upper)

    # Save with the shells in their correct assembled positions.
    select_only([lower, upper])
    blend_path = os.path.join(OUTPUT_DIR, "colon_track_with_polyps.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"SAVED {blend_path}")
    print(f"TRACK LENGTH approximately {TOTAL_PATH_LENGTH:.1f} mm")


if __name__ == "__main__":
    main()

