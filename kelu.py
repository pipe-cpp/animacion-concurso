"""Procedural Kelu-1 binary and its illustrative Solar System companion."""

from math import cos, radians, sin, tau

from config import (
    KELU_DISTANCE_LY,
    ORBIT_ECCENTRICITY,
    ORBIT_INCLINATION_DEG,
    ORBIT_PERIOD_YEARS,
    ORBIT_SEMIMAJOR_AXIS_AU,
    PALETTE,
    PLANETS,
    EARTH_SCENE_RADIUS,
    SOLAR_SYSTEM_DIAMETER_TO_EARTH,
    SOLAR_SYSTEM_SEMI_MAJOR_AXIS_AU,
    solar_system_scene_radius,
)
from camara import orbital_phase


def _emission_material(bpy, name: str, color, strength: float):
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = color
    emission.inputs["Strength"].default_value = strength
    material.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return material


def _surface_material(bpy, name: str, color, emission_strength: float = 0.0):
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = color
    shader.inputs["Roughness"].default_value = 0.42
    if "Emission Color" in shader.inputs:
        shader.inputs["Emission Color"].default_value = color
        shader.inputs["Emission Strength"].default_value = emission_strength
    elif "Emission" in shader.inputs:
        shader.inputs["Emission"].default_value = color
        shader.inputs["Emission Strength"].default_value = emission_strength
    return material


def _add_uv_sphere(bpy, name, location, radius, material, segments=24, rings=12):
    import bmesh

    mesh = bpy.data.meshes.new(f"{name} · mesh")
    from mathutils import Vector

    sphere = bmesh.new()
    bmesh.ops.create_uvsphere(
        sphere,
        u_segments=segments,
        v_segments=rings,
        radius=radius,
    )
    sphere.to_mesh(mesh)
    sphere.free()
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(location)
    return obj


def _add_orbit_curve(bpy, name, center, semi_major, eccentricity, inclination, material):
    """Create a closed, low-poly ellipse in the binary's inclined orbital plane."""
    from mathutils import Vector

    curve = bpy.data.curves.new(name, type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth = 0.012
    curve.bevel_resolution = 1
    spline = curve.splines.new("POLY")
    spline.points.add(127)
    tilt = radians(inclination)
    for index, point in enumerate(spline.points):
        anomaly = tau * index / 128
        radius = semi_major * (1 - eccentricity**2) / (1 + eccentricity * cos(anomaly))
        x = radius * cos(anomaly)
        y = radius * sin(anomaly)
        point.co = (
            center[0] + x,
            center[1] + y * cos(tilt),
            center[2] + y * sin(tilt),
            1.0,
        )
    spline.use_cyclic_u = True
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    curve.materials.append(material)
    return obj


def _add_text(bpy, name, body, location, size, material, rotation=None):
    from mathutils import Euler, Vector

    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.size = size
    curve.extrude = 0.0
    curve.align_x = "CENTER"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(location)
    if rotation is not None:
        obj.rotation_euler = Euler(rotation)
    curve.materials.append(material)
    return obj


def add_binary_system(bpy, kelu_direction):
    """Create Kelu-1A/B, their orbit, and a measured-distance caption."""
    from mathutils import Vector

    direction = Vector(kelu_direction).normalized()
    center = direction * 100.0
    orbit_material = _emission_material(
        bpy, "Órbita · cobre tenue", (0.38, 0.12, 0.055, 1.0), 0.7
    )
    primary_material = _surface_material(
        bpy, "Kelu-1A · óxido cálido", PALETTE["kelu_primary"], 0.35
    )
    companion_material = _surface_material(
        bpy, "Kelu-1B · ámbar", PALETTE["kelu_secondary"], 0.55
    )
    # The quoted 6.4 AU is the relative semimajor axis; equal-mass components
    # each orbit the barycenter at half that distance.
    relative_axis = ORBIT_SEMIMAJOR_AXIS_AU * 0.38
    component_axis = relative_axis / 2
    tilt = radians(ORBIT_INCLINATION_DEG)
    _add_orbit_curve(
        bpy,
        "Kelu-1 · órbita proyectada",
        center,
        component_axis,
        ORBIT_ECCENTRICITY,
        ORBIT_INCLINATION_DEG,
        orbit_material,
    )
    bodies = []
    for name, material in (
        ("Kelu-1A", primary_material),
        ("Kelu-1B", companion_material),
    ):
        body = _add_uv_sphere(
            bpy,
            name,
            center,
            0.42,
            material,
            segments=32,
            rings=16,
        )
        body["scientific_role"] = "enana marrón; tamaño visual aumentado"
        bodies.append(body)

    # Bake a light set of keys for reliable playback and rendering in Blender.
    start, end = 1080, 1440
    for frame in range(start, end + 1, 4):
        angle = orbital_phase(frame, start, end)
        eccentric_anomaly = angle
        for _ in range(5):
            eccentric_anomaly -= (
                eccentric_anomaly
                - ORBIT_ECCENTRICITY * sin(eccentric_anomaly)
                - angle
            ) / (1 - ORBIT_ECCENTRICITY * cos(eccentric_anomaly))
        radius = component_axis * (
            1 - ORBIT_ECCENTRICITY * cos(eccentric_anomaly)
        )
        x = radius * cos(eccentric_anomaly)
        y = radius * sin(eccentric_anomaly)
        # Recompute both component positions at each keyframe.
        for body_index, body in enumerate(bodies):
            direction_sign = 1 if body_index == 0 else -1
            body.location = (
                center.x + direction_sign * x,
                center.y + direction_sign * y * cos(tilt),
                center.z + direction_sign * y * sin(tilt),
            )
            body.keyframe_insert(data_path="location", frame=frame)

    for body in bodies:
        action = body.animation_data.action if body.animation_data else None
        if action:
            for curve in action.fcurves:
                for keyframe in curve.keyframe_points:
                    keyframe.interpolation = "LINEAR"

    # Initially the object is below visual detectability, then it emerges as the
    # camera reaches the outer Solar System and brightens during the reveal.
    for body in bodies:
        body.scale = (0.0001, 0.0001, 0.0001)
        body.keyframe_insert(data_path="scale", frame=1)
        body.scale = (0.0001, 0.0001, 0.0001)
        body.keyframe_insert(data_path="scale", frame=590)
        body.scale = (0.55, 0.55, 0.55)
        body.keyframe_insert(data_path="scale", frame=690)
        body.scale = (1.0, 1.0, 1.0)
        body.keyframe_insert(data_path="scale", frame=1080)

    return center, bodies


def add_solar_system_model(bpy, solar_center, planet_longitudes):
    """Add a compressed-distance, diameter-proportional scale model."""
    from mathutils import Vector

    center = Vector(solar_center)
    sun_material = _emission_material(
        bpy, "Sol · marfil", (1.0, 0.61, 0.23, 1.0), 3.2
    )
    orbit_material = _emission_material(
        bpy, "Órbitas planetarias · azul tenue", (0.08, 0.20, 0.34, 1.0), 0.48
    )
    label_material = _emission_material(
        bpy, "Rotulación del sistema solar", (0.60, 0.78, 0.95, 1.0), 0.85
    )
    _add_uv_sphere(bpy, "Sol · modelo", center, 1.15, sun_material)

    radii = {
        name: solar_system_scene_radius(axis)
        for name, axis in SOLAR_SYSTEM_SEMI_MAJOR_AXIS_AU.items()
    }
    sizes = {
        name: EARTH_SCENE_RADIUS * diameter
        for name, diameter in SOLAR_SYSTEM_DIAMETER_TO_EARTH.items()
    }
    colors = {display_name: color for _, display_name, color in PLANETS}
    colors["Tierra"] = (0.22, 0.53, 1.0)
    planet_data = [
        ("Mercurio", 0.0),
        ("Venus", 0.0),
        ("Tierra", 0.0),
        ("Marte", 0.0),
        ("Júpiter", 0.0),
        ("Saturno", 0.0),
        ("Urano", 0.0),
        ("Neptuno", 0.0),
    ]
    for name, _ in planet_data:
        radius = radii[name]
        _add_orbit_curve(
            bpy, f"Órbita de {name}", center, radius, 0.0, 0.0, orbit_material
        )
        material = _emission_material(
            bpy, f"{name} · modelo", (*colors[name], 1.0), 1.2
        )
        longitude = planet_longitudes.get(name, 0.0)
        angle = radians(longitude)
        position = center + Vector((radius * cos(angle), radius * sin(angle), 0.0))
        _add_uv_sphere(bpy, f"{name} · modelo", position, sizes[name], material, 16, 8)

    _add_text(
        bpy,
        "Sistema Solar · escala",
        "NUESTRO VECINDARIO  ·  ESCALA COMPUESTA",
        center + Vector((-1.0, -22.0, 2.3)),
        0.60,
        label_material,
    )


def add_speed_hud(bpy, camera):
    """Attach the final playback-speed meter to the camera in screen space."""
    from mathutils import Vector

    white = _emission_material(bpy, "HUD · blanco", (0.86, 0.93, 1.0, 1.0), 1.4)
    cyan = _emission_material(bpy, "HUD · cian", PALETTE["accent"], 1.8)
    caption = _emission_material(
        bpy, "HUD · texto secundario", (0.55, 0.67, 0.80, 1.0), 1.0
    )

    def camera_text(name, body, x, y, size, material):
        curve = bpy.data.curves.new(name, type="FONT")
        curve.body = body
        curve.size = size
        curve.align_x = "LEFT"
        obj = bpy.data.objects.new(name, curve)
        bpy.context.scene.collection.objects.link(obj)
        obj.parent = camera
        obj.location = Vector((x, y, -2.0))
        curve.materials.append(material)
        return obj

    label = camera_text("HUD · etiqueta", "VELOCIDAD TEMPORAL", 0.12, -0.21, 0.031, caption)
    system_title = camera_text(
        "HUD · Kelu-1",
        f"KELU-1  ·  {KELU_DISTANCE_LY:g} AÑOS LUZ",
        -0.52,
        0.25,
        0.032,
        white,
    )
    system_caption = camera_text(
        "HUD · parámetros orbitales de Kelu-1",
        f"BINARIO  ·  {ORBIT_PERIOD_YEARS:g} AÑOS  ·  a = {ORBIT_SEMIMAJOR_AXIS_AU:g} UA",
        -0.52,
        0.20,
        0.021,
        caption,
    )
    value_objects = []
    for text, frame_start, frame_end in (
        ("10×", 1081, 1124),
        ("100×", 1125, 1199),
        ("1.000×", 1200, 1319),
        ("10.000×", 1320, 1440),
    ):
        value = camera_text(f"HUD · {text}", text, 0.12, -0.30, 0.070, cyan)
        value.hide_render = True
        value.keyframe_insert(data_path="hide_render", frame=1)
        value.keyframe_insert(data_path="hide_render", frame=frame_start - 1)
        value.hide_render = False
        value.keyframe_insert(data_path="hide_render", frame=frame_start)
        value.keyframe_insert(data_path="hide_render", frame=frame_end)
        if frame_end < 1440:
            value.hide_render = True
            value.keyframe_insert(data_path="hide_render", frame=frame_end + 1)
        value_objects.append(value)
    label.hide_render = True
    label.keyframe_insert(data_path="hide_render", frame=1)
    label.keyframe_insert(data_path="hide_render", frame=1080)
    label.hide_render = False
    label.keyframe_insert(data_path="hide_render", frame=1081)

    for obj in (system_title, system_caption):
        obj.hide_render = True
        obj.keyframe_insert(data_path="hide_render", frame=1)
        obj.keyframe_insert(data_path="hide_render", frame=1080)
        obj.hide_render = False
        obj.keyframe_insert(data_path="hide_render", frame=1081)

    for obj in [label, *value_objects, system_title, system_caption]:
        action = obj.animation_data.action if obj.animation_data else None
        if action:
            for curve in action.fcurves:
                for keyframe in curve.keyframe_points:
                    keyframe.interpolation = "CONSTANT"


def add_title_and_chapter_card(bpy, camera):
    """Create minimal camera-space typography for the opening and chapter cue."""
    from mathutils import Vector

    title_material = _emission_material(
        bpy, "Título · blanco", (0.89, 0.94, 1.0, 1.0), 1.25
    )
    accent_material = _emission_material(
        bpy, "Título · acento", PALETTE["accent"], 1.5
    )

    def camera_card(body, x, y, size, material, name):
        curve = bpy.data.curves.new(name, type="FONT")
        curve.body = body
        curve.size = size
        curve.align_x = "LEFT"
        text = bpy.data.objects.new(name, curve)
        bpy.context.scene.collection.objects.link(text)
        text.parent = camera
        text.location = Vector((x, y, -2.0))
        curve.materials.append(material)
        return text

    title = camera_card(
        "KELU: EL ROJO QUE NO BRILLÓ", -0.66, 0.33, 0.070, title_material, "Título"
    )
    subtitle = camera_card(
        "UNA HISTORIA A 61 AÑOS LUZ", -0.65, 0.25, 0.034, accent_material, "Subtítulo"
    )
    for text in (title, subtitle):
        text.hide_render = False
        text.keyframe_insert(data_path="hide_render", frame=1)
        text.keyframe_insert(data_path="hide_render", frame=190)
        text.hide_render = True
        text.keyframe_insert(data_path="hide_render", frame=215)
        action = text.animation_data.action
        for curve in action.fcurves:
            for keyframe in curve.keyframe_points:
                keyframe.interpolation = "CONSTANT"
