"""Generate the V4 scaled colon-camera engineering phantom in Blender.

Run with Blender, not ordinary Python:
    blender --background --python scaled_colon_track_generator.py

The starting dimensions are deliberately larger than a real colon because the
prototype uses a 42 x 42 mm class camera board.  Change the parameters below
after measuring the complete camera, LED, battery and connector assembly.
"""

import bpy
import bmesh
import math
import os
import sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project_data_paths import image_path

IMAGE_DIR = image_path("3D_printing")
IMAGE_DIR.mkdir(parents=True, exist_ok=True)


# -----------------------------------------------------------------------------
# Main design parameters (millimetres)
# -----------------------------------------------------------------------------
CAMERA_WIDTH = 42.0
CAMERA_HEIGHT = 42.0
CAMERA_RIGID_LENGTH = 60.0

# The 42 x 42 mm board has a 59.4 mm rotating diagonal.  A 75 mm lumen leaves
# about 15.6 mm total clearance.  Increase this value if the complete hardware
# envelope is larger than the bare PCB.
INNER_DIAMETER = 75.0
INNER_RADIUS = INNER_DIAMETER / 2.0
ENTRY_DIAMETER = 95.0
WALL_THICKNESS = 4.5

# A 650 mm X span with a 60 mm sinusoidal offset produces an approximately
# 699 mm centreline and a minimum bend radius near 178 mm.
TRACK_X_LENGTH = 650.0
TRACK_Y_AMPLITUDE = 60.0
MODULE_COUNT = 6
PATH_SEGMENTS_PER_MODULE = 48
ARC_SEGMENTS = 56
ENTRY_TAPER_FRACTION = 0.075

# Generic external joint sleeve.  Five pairs are needed for six modules.
JOINT_LENGTH = 26.0
JOINT_RADIAL_CLEARANCE = 0.8
JOINT_WALL = 3.2

# Irregular folds are wall deformations, not full circumferential rings.
# (track position, wall angle, height, longitudinal sigma, angular sigma)
FOLDS = [
    # Keep folds near module centres so every butt joint stays circular and
    # creates no artificial brightness step.
    (0.255, 0.38 * math.pi, 8.0, 15.0, 0.55),
    (0.425, 1.56 * math.pi, 10.0, 18.0, 0.62),
    (0.590, 0.83 * math.pi, 7.0, 14.0, 0.50),
    (0.755, 1.23 * math.pi, 9.0, 17.0, 0.58),
]

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "scaled_prototype_v4")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights,
    ):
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
    """Return centre, tangent and horizontal normal along the scaled S path."""
    x = -TRACK_X_LENGTH / 2.0 + TRACK_X_LENGTH * t
    y = TRACK_Y_AMPLITUDE * math.sin(2.0 * math.pi * t)
    dx = TRACK_X_LENGTH
    dy = TRACK_Y_AMPLITUDE * 2.0 * math.pi * math.cos(2.0 * math.pi * t)
    tangent = Vector((dx, dy, 0.0)).normalized()
    normal = Vector((-tangent.y, tangent.x, 0.0))
    return Vector((x, y, 0.0)), tangent, normal


def path_table(samples=2400):
    points = []
    cumulative = [0.0]
    last, _, _ = centerline(0.0)
    points.append(last)
    for index in range(1, samples + 1):
        point, _, _ = centerline(index / samples)
        points.append(point)
        cumulative.append(cumulative[-1] + (point - last).length)
        last = point
    return points, cumulative


PATH_POINTS, PATH_DISTANCE = path_table()
TOTAL_PATH_LENGTH = PATH_DISTANCE[-1]


def path_distance_at(t):
    position = max(0.0, min(1.0, t)) * (len(PATH_DISTANCE) - 1)
    low = int(math.floor(position))
    high = min(low + 1, len(PATH_DISTANCE) - 1)
    fraction = position - low
    return PATH_DISTANCE[low] * (1.0 - fraction) + PATH_DISTANCE[high] * fraction


def entry_flare(t):
    factor = 1.0 - smoothstep(0.0, ENTRY_TAPER_FRACTION, t)
    return (ENTRY_DIAMETER - INNER_DIAMETER) * 0.5 * factor


def inner_radius_at(t, theta):
    """Apply smooth asymmetric folds while preserving a continuous surface."""
    base = INNER_RADIUS + entry_flare(t)
    distance = path_distance_at(t)
    reduction = 0.0
    for fold_t, fold_theta, height, long_sigma, angular_sigma in FOLDS:
        fold_distance = path_distance_at(fold_t)
        ds = (distance - fold_distance) / long_sigma
        da = angle_difference(theta, fold_theta) / angular_sigma
        reduction += height * math.exp(-0.5 * (ds * ds + da * da))
    return base - reduction


def make_mesh_object(name, vertices, faces, material=None):
    mesh = bpy.data.meshes.new(name + "Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.validate(verbose=False)
    mesh.update()

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    for polygon in mesh.polygons:
        polygon.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if material:
        obj.data.materials.append(material)
    return obj


def create_module_shell(module_number, upper, material):
    """Create one watertight clamshell half of one track module."""
    t_start = module_number / MODULE_COUNT
    t_end = (module_number + 1) / MODULE_COUNT
    theta_start, theta_end = ((0.0, math.pi) if upper else (math.pi, 2.0 * math.pi))

    vertices = []
    faces = []
    arc_count = ARC_SEGMENTS + 1
    ring_stride = arc_count * 2

    for path_index in range(PATH_SEGMENTS_PER_MODULE + 1):
        local_t = path_index / PATH_SEGMENTS_PER_MODULE
        t = t_start + (t_end - t_start) * local_t
        centre, _, normal = centerline(t)
        binormal = Vector((0.0, 0.0, 1.0))

        outer_ring = []
        inner_ring = []
        for arc_index in range(arc_count):
            fraction = arc_index / ARC_SEGMENTS
            theta = theta_start + (theta_end - theta_start) * fraction
            radial = math.cos(theta) * normal + math.sin(theta) * binormal
            inner_radius = inner_radius_at(t, theta)
            outer_radius = INNER_RADIUS + entry_flare(t) + WALL_THICKNESS
            outer_ring.append(tuple(centre + outer_radius * radial))
            inner_ring.append(tuple(centre + inner_radius * radial))

        vertices.extend(outer_ring)
        vertices.extend(inner_ring)

    def outer_index(i, j):
        return i * ring_stride + j

    def inner_index(i, j):
        return i * ring_stride + arc_count + j

    for path_index in range(PATH_SEGMENTS_PER_MODULE):
        for arc_index in range(ARC_SEGMENTS):
            faces.append(
                (
                    outer_index(path_index, arc_index),
                    outer_index(path_index + 1, arc_index),
                    outer_index(path_index + 1, arc_index + 1),
                    outer_index(path_index, arc_index + 1),
                )
            )
            faces.append(
                (
                    inner_index(path_index, arc_index + 1),
                    inner_index(path_index + 1, arc_index + 1),
                    inner_index(path_index + 1, arc_index),
                    inner_index(path_index, arc_index),
                )
            )

    # Long clamshell seam walls.
    for path_index in range(PATH_SEGMENTS_PER_MODULE):
        faces.append(
            (
                outer_index(path_index, 0),
                inner_index(path_index, 0),
                inner_index(path_index + 1, 0),
                outer_index(path_index + 1, 0),
            )
        )
        faces.append(
            (
                outer_index(path_index, ARC_SEGMENTS),
                outer_index(path_index + 1, ARC_SEGMENTS),
                inner_index(path_index + 1, ARC_SEGMENTS),
                inner_index(path_index, ARC_SEGMENTS),
            )
        )

    # End faces close the wall but leave the lumen open.
    for arc_index in range(ARC_SEGMENTS):
        faces.append(
            (
                outer_index(0, arc_index + 1),
                outer_index(0, arc_index),
                inner_index(0, arc_index),
                inner_index(0, arc_index + 1),
            )
        )
        faces.append(
            (
                outer_index(PATH_SEGMENTS_PER_MODULE, arc_index),
                outer_index(PATH_SEGMENTS_PER_MODULE, arc_index + 1),
                inner_index(PATH_SEGMENTS_PER_MODULE, arc_index + 1),
                inner_index(PATH_SEGMENTS_PER_MODULE, arc_index),
            )
        )

    half_name = "Upper" if upper else "Lower"
    name = f"V4_Module_{module_number + 1:02d}_{half_name}"
    obj = make_mesh_object(name, vertices, faces, material)
    obj["module_number"] = module_number + 1
    obj["inner_diameter_mm"] = INNER_DIAMETER
    obj["entry_diameter_mm"] = ENTRY_DIAMETER if module_number == 0 else INNER_DIAMETER
    obj["wall_thickness_mm"] = WALL_THICKNESS
    obj["camera_board_assumption_mm"] = f"{CAMERA_WIDTH} x {CAMERA_HEIGHT}"
    return obj


def create_straight_half_ring(name, inner_radius, outer_radius, length, upper, material):
    """Create a printable generic half sleeve or clearance gauge."""
    theta_start, theta_end = ((0.0, math.pi) if upper else (math.pi, 2.0 * math.pi))
    segments = 72
    vertices = []
    faces = []

    # Axis is X.  Each ring contains outer then inner vertices.
    for x in (-length / 2.0, length / 2.0):
        for radius in (outer_radius, inner_radius):
            for index in range(segments + 1):
                theta = theta_start + (theta_end - theta_start) * index / segments
                vertices.append((x, radius * math.cos(theta), radius * math.sin(theta)))

    stride = segments + 1

    def idx(x_end, surface, arc):
        return x_end * stride * 2 + surface * stride + arc

    for arc in range(segments):
        faces.append((idx(0, 0, arc), idx(1, 0, arc), idx(1, 0, arc + 1), idx(0, 0, arc + 1)))
        faces.append((idx(0, 1, arc + 1), idx(1, 1, arc + 1), idx(1, 1, arc), idx(0, 1, arc)))

    for x_end in (0, 1):
        for arc in range(segments):
            if x_end == 0:
                faces.append((idx(x_end, 0, arc + 1), idx(x_end, 0, arc), idx(x_end, 1, arc), idx(x_end, 1, arc + 1)))
            else:
                faces.append((idx(x_end, 0, arc), idx(x_end, 0, arc + 1), idx(x_end, 1, arc + 1), idx(x_end, 1, arc)))

    for arc in (0, segments):
        if arc == 0:
            faces.append((idx(0, 0, arc), idx(0, 1, arc), idx(1, 1, arc), idx(1, 0, arc)))
        else:
            faces.append((idx(0, 0, arc), idx(1, 0, arc), idx(1, 1, arc), idx(0, 1, arc)))

    return make_mesh_object(name, vertices, faces, material)


def create_sessile_insert(name, diameter, height, base_thickness, material):
    """Create one closed, support-free lesion insert with a flat adhesive base."""
    radial_segments = 12
    angular_segments = 64
    radius = diameter / 2.0
    vertices = [(0.0, 0.0, base_thickness + height), (0.0, 0.0, 0.0)]
    faces = []

    # Surface rings exclude the centre.  Dome height smoothly reaches the base.
    for ring in range(1, radial_segments + 1):
        radial_fraction = ring / radial_segments
        ring_radius = radius * radial_fraction
        dome = height * (1.0 - radial_fraction * radial_fraction) ** 2
        for angular in range(angular_segments):
            angle = 2.0 * math.pi * angular / angular_segments
            vertices.append((ring_radius * math.cos(angle), ring_radius * math.sin(angle), base_thickness + dome))

    top_center = 0
    bottom_center = 1

    def ring_index(ring, angular):
        return 2 + (ring - 1) * angular_segments + (angular % angular_segments)

    for angular in range(angular_segments):
        faces.append((top_center, ring_index(1, angular), ring_index(1, angular + 1)))

    for ring in range(1, radial_segments):
        for angular in range(angular_segments):
            faces.append(
                (
                    ring_index(ring, angular),
                    ring_index(ring + 1, angular),
                    ring_index(ring + 1, angular + 1),
                    ring_index(ring, angular + 1),
                )
            )

    # Vertical perimeter and triangulated bottom.
    bottom_ring_start = len(vertices)
    for angular in range(angular_segments):
        angle = 2.0 * math.pi * angular / angular_segments
        vertices.append((radius * math.cos(angle), radius * math.sin(angle), 0.0))

    for angular in range(angular_segments):
        top_edge = ring_index(radial_segments, angular)
        top_next = ring_index(radial_segments, angular + 1)
        bottom_edge = bottom_ring_start + angular
        bottom_next = bottom_ring_start + ((angular + 1) % angular_segments)
        faces.append((top_edge, bottom_edge, bottom_next, top_next))
        faces.append((bottom_center, bottom_next, bottom_edge))

    obj = make_mesh_object(name, vertices, faces, material)
    obj["diameter_mm"] = diameter
    obj["height_mm"] = height
    return obj


def create_camera_mockup(material):
    """Create a provisional 42 x 42 x 60 mm rigid prototype envelope."""
    t = 0.10
    centre, tangent, _ = centerline(t)
    rotation = Vector((1.0, 0.0, 0.0)).rotation_difference(tangent)
    bpy.ops.mesh.primitive_cube_add(location=centre)
    body = bpy.context.object
    body.name = "Camera_Envelope_42x42x60_PLACEHOLDER"
    body.dimensions = (CAMERA_RIGID_LENGTH, CAMERA_WIDTH, CAMERA_HEIGHT)
    body.rotation_mode = "QUATERNION"
    body.rotation_quaternion = rotation
    body.data.materials.append(material)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # Lens disk on the forward face.
    front = centre + tangent * (CAMERA_RIGID_LENGTH / 2.0 + 1.2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=6.0, depth=2.4, location=front)
    lens = bpy.context.object
    lens.name = "Camera_Lens_Placeholder"
    lens.rotation_mode = "QUATERNION"
    lens.rotation_quaternion = Vector((0.0, 0.0, 1.0)).rotation_difference(tangent)
    lens.data.materials.append(material)
    return [body, lens]


def mount_lesion(obj, t, theta, upper_shells, lower_shells):
    """Place a printable insert against the inner wall for the Blender preview."""
    centre, _, normal = centerline(t)
    binormal = Vector((0.0, 0.0, 1.0))
    radial = math.cos(theta) * normal + math.sin(theta) * binormal
    obj.location = centre + inner_radius_at(t, theta) * radial
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0.0, 0.0, 1.0)).rotation_difference(-radial)

    module = min(int(t * MODULE_COUNT), MODULE_COUNT - 1)
    parent = upper_shells[module] if 0.0 <= theta <= math.pi else lower_shells[module]
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()


def create_material(name, color, roughness=0.6, metallic=0.0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return material


def add_text(text, location, size=9.0):
    bpy.ops.object.text_add(location=location)
    obj = bpy.context.object
    obj.data.body = text
    obj.data.align_x = "CENTER"
    obj.data.size = size
    obj.data.extrude = 0.18
    return obj


def select_only(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def export_stl(filename, objects):
    select_only(objects)
    path = os.path.join(OUTPUT_DIR, filename)
    bpy.ops.wm.stl_export(
        filepath=path,
        export_selected_objects=True,
        ascii_format=False,
        apply_modifiers=True,
    )
    print(f"EXPORTED {path}")


def manifold_report(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    non_manifold = sum(1 for edge in bm.edges if not edge.is_manifold)
    bm.free()
    dimensions = obj.dimensions
    print(
        f"VALIDATION {obj.name}: non_manifold_edges={non_manifold}, "
        f"size=({dimensions.x:.1f}, {dimensions.y:.1f}, {dimensions.z:.1f}) mm"
    )
    return non_manifold


def min_bend_radius():
    # For y=A sin(2*pi*x/L), the minimum radius occurs at sine peaks.
    return TRACK_X_LENGTH * TRACK_X_LENGTH / (4.0 * math.pi * math.pi * TRACK_Y_AMPLITUDE)


def render_previews(upper_shells, lower_shells):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1500
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.studio_light = "paint.sl"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "BOTH"
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (0.94, 0.94, 0.94)

    bpy.ops.object.camera_add(location=(0.0, -720.0, 510.0))
    camera = bpy.context.object
    camera.name = "PreviewCamera"
    scene.camera = camera
    target = Vector((0.0, 0.0, 0.0))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 57

    scene.render.filepath = str(IMAGE_DIR / "v4_scaled_track_assembled.png")
    bpy.ops.render.render(write_still=True)

    # Open every upper half to show the lumen and folds, then restore assembly.
    for obj in upper_shells:
        obj.location.z += 105.0
    camera.location = (0.0, -780.0, 600.0)
    target = Vector((0.0, 0.0, 35.0))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(IMAGE_DIR / "v4_scaled_track_exploded.png")
    bpy.ops.render.render(write_still=True)
    for obj in upper_shells:
        obj.location.z -= 105.0


def main():
    clear_scene()
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.unit_settings.scale_length = 0.001

    lower_material = create_material("OpaquePETG_Lower", (0.54, 0.08, 0.07), 0.72)
    upper_material = create_material("OpaquePETG_Upper", (0.88, 0.27, 0.18), 0.68)
    accessory_material = create_material("Accessories", (0.16, 0.16, 0.18), 0.7)
    lesion_material = create_material("LesionInserts", (0.68, 0.16, 0.12), 0.48)
    camera_material = create_material("CameraEnvelope", (0.05, 0.30, 0.78), 0.32, 0.08)

    upper_shells = []
    lower_shells = []
    all_shells = []
    for module in range(MODULE_COUNT):
        lower = create_module_shell(module, False, lower_material)
        upper = create_module_shell(module, True, upper_material)
        lower_shells.append(lower)
        upper_shells.append(upper)
        all_shells.extend([lower, upper])
        manifold_report(lower)
        manifold_report(upper)

        # Each lower half is rotated only during export so its seam faces the bed.
        lower.rotation_euler.x = math.pi
        export_stl(f"module_{module + 1:02d}_lower.stl", [lower])
        lower.rotation_euler.x = 0.0
        export_stl(f"module_{module + 1:02d}_upper.stl", [upper])

    # One generic sleeve pair; print five pairs and wrap with opaque tape.
    joint_inner = INNER_RADIUS + WALL_THICKNESS + JOINT_RADIAL_CLEARANCE
    joint_outer = joint_inner + JOINT_WALL
    joint_upper = create_straight_half_ring(
        "Joint_Sleeve_Upper_PRINT_5", joint_inner, joint_outer, JOINT_LENGTH, True, accessory_material
    )
    joint_lower = create_straight_half_ring(
        "Joint_Sleeve_Lower_PRINT_5", joint_inner, joint_outer, JOINT_LENGTH, False, accessory_material
    )
    export_stl("joint_sleeve_upper_print_5.stl", [joint_upper])
    joint_lower.rotation_euler.x = math.pi
    export_stl("joint_sleeve_lower_print_5.stl", [joint_lower])
    joint_lower.rotation_euler.x = 0.0

    # Clearance gauges are deliberately separate so the bore can be tested first.
    gauge_objects = []
    for diameter in (70.0, 75.0, 80.0):
        for upper in (False, True):
            half = "upper" if upper else "lower"
            gauge = create_straight_half_ring(
                f"Gauge_{int(diameter)}_{half}",
                diameter / 2.0,
                diameter / 2.0 + 3.5,
                18.0,
                upper,
                accessory_material,
            )
            if not upper:
                gauge.rotation_euler.x = math.pi
            export_stl(f"clearance_gauge_{int(diameter)}mm_{half}.stl", [gauge])
            gauge.rotation_euler.x = 0.0
            gauge_objects.append(gauge)

    lesion_specs = [
        # label, diameter, height, track position, wall angle
        ("reference_small", 5.0, 2.5, 0.24, 1.48 * math.pi),
        ("reference_medium", 9.0, 4.5, 0.41, 0.56 * math.pi),
        ("reference_large", 14.0, 7.0, 0.61, 1.43 * math.pi),
        ("engineering_medium", 18.0, 7.0, 0.73, 0.32 * math.pi),
        ("engineering_large", 24.0, 10.0, 0.86, 1.62 * math.pi),
    ]
    lesion_objects = []
    for label, diameter, height, lesion_t, lesion_theta in lesion_specs:
        lesion = create_sessile_insert(
            f"Lesion_{label}", diameter, height, 1.2, lesion_material
        )
        export_stl(f"lesion_{label}.stl", [lesion])
        mount_lesion(lesion, lesion_t, lesion_theta, upper_shells, lower_shells)
        lesion_objects.append(lesion)

    camera_objects = create_camera_mockup(camera_material)
    add_text("95 mm ENTRY", (-340.0, -125.0, 0.0), 9.0)
    add_text("75 mm NOMINAL LUMEN - 6 MODULES", (0.0, 145.0, 0.0), 10.0)

    export_stl("v4_scaled_complete_assembly_REFERENCE_ONLY.stl", all_shells)

    # Loose print aids should remain in the Blender project but not obscure the
    # assembled and exploded design previews.
    loose_accessories = [joint_upper, joint_lower] + gauge_objects
    for obj in loose_accessories:
        obj.hide_render = True
    render_previews(upper_shells, lower_shells)

    # Organize loose accessories below the track in the editable Blender file.
    for index, obj in enumerate(loose_accessories):
        obj.location = (-210.0 + (index % 5) * 100.0, -250.0 - (index // 5) * 70.0, 0.0)

    select_only(all_shells)
    blend_path = os.path.join(OUTPUT_DIR, "v4_scaled_colon_track.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    print(f"SAVED {blend_path}")
    print(f"CAMERA ROTATING DIAGONAL {math.hypot(CAMERA_WIDTH, CAMERA_HEIGHT):.1f} mm")
    print(f"TRACK CENTRELINE LENGTH {TOTAL_PATH_LENGTH:.1f} mm")
    print(f"MINIMUM ANALYTIC BEND RADIUS {min_bend_radius():.1f} mm")
    print(f"NORMAL LUMEN {INNER_DIAMETER:.1f} mm; ENTRY {ENTRY_DIAMETER:.1f} mm")


if __name__ == "__main__":
    main()
