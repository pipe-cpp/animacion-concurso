"""Physical-scale Sun, planets, and Kelu-1 binary for the procedural scene."""

from math import cos, radians, sin, sqrt, tau

from cielo import KeplerOrbit, radii_au_from_kilometers
from config import (
    KELU_DISTANCE_LY,
    KELU_DISTANCE_PC,
    KELU_ORBIT_LINE_WIDTH_AU,
    ORBIT_ECCENTRICITY,
    ORBIT_INCLINATION_DEG,
    ORBIT_PERIOD_YEARS,
    ORBIT_SEMIMAJOR_AXIS_AU,
    PALETTE,
    PLANET_RADII_KM,
    SOLAR_ORBIT_LINE_WIDTH_AU,
)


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
    material.node_tree.links.new(
        emission.outputs["Emission"], output.inputs["Surface"]
    )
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


def _add_empty(bpy, name: str):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    return root


def _add_uv_sphere(
    bpy,
    name,
    equatorial_radius_au,
    polar_radius_au,
    material,
    parent=None,
    segments=32,
    rings=16,
):
    import bmesh

    mesh = bpy.data.meshes.new(f"{name} · malla física")
    sphere = bmesh.new()
    bmesh.ops.create_uvsphere(
        sphere,
        u_segments=segments,
        v_segments=rings,
        radius=1.0,
    )
    sphere.to_mesh(mesh)
    sphere.free()
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    obj.scale = (
        equatorial_radius_au,
        equatorial_radius_au,
        polar_radius_au,
    )
    return obj


def _add_ellipse_curve(
    bpy,
    name,
    semi_major_axis_au,
    eccentricity,
    perihelion_direction,
    transverse_direction,
    line_width_au,
    parent,
):
    """Draw a thin guide curve on the same AU geometry as its orbit."""
    curve = bpy.data.curves.new(name, type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth = line_width_au / 2.0
    curve.bevel_resolution = 1
    spline = curve.splines.new("POLY")
    sample_count = 256
    spline.points.add(sample_count - 1)
    for index, point in enumerate(spline.points):
        eccentric_anomaly = tau * index / sample_count
        x = semi_major_axis_au * (cos(eccentric_anomaly) - eccentricity)
        y = (
            semi_major_axis_au
            * sqrt(1.0 - eccentricity**2)
            * sin(eccentric_anomaly)
        )
        point.co = (
            x * perihelion_direction[0]
            + y * transverse_direction[0],
            x * perihelion_direction[1]
            + y * transverse_direction[1],
            x * perihelion_direction[2]
            + y * transverse_direction[2],
            1.0,
        )
    spline.use_cyclic_u = True
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


def _add_text(bpy, name, body, location, size, material, parent=None):
    from mathutils import Vector

    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.size = size
    curve.extrude = 0.0
    curve.align_x = "CENTER"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector(location)
    obj.parent = parent
    curve.materials.append(material)
    return obj


def _orbit_basis(direction):
    from mathutils import Vector

    line_of_sight = Vector(direction).normalized()
    reference = Vector((0.0, 0.0, 1.0))
    transverse = line_of_sight.cross(reference)
    if transverse.length < 1e-8:
        reference = Vector((0.0, 1.0, 0.0))
        transverse = line_of_sight.cross(reference)
    transverse.normalize()
    normal = (
        line_of_sight * cos(radians(ORBIT_INCLINATION_DEG))
        + transverse * sin(radians(ORBIT_INCLINATION_DEG))
    ).normalized()
    perihelion = normal.cross(line_of_sight).normalized()
    second_axis = normal.cross(perihelion).normalized()
    return tuple(perihelion), tuple(second_axis)


def add_binary_system(bpy, kelu_direction):
    """Create the equal-mass Kelu-1 pair with AU-sized geometry and a 40-y orbit."""
    import astropy.units as units
    from astropy.constants import R_jup

    relative_axis_au = float(
        (ORBIT_SEMIMAJOR_AXIS_AU * units.au).to_value(units.au)
    )
    period_years = float(
        (ORBIT_PERIOD_YEARS * units.yr).to_value(units.yr)
    )
    orbit_material = _emission_material(
        bpy, "Órbita Kelu-1 · guía", (0.38, 0.12, 0.055, 1.0), 0.7
    )
    primary_material = _surface_material(
        bpy, "Kelu-1A · óxido cálido", PALETTE["kelu_primary"], 0.35
    )
    companion_material = _surface_material(
        bpy, "Kelu-1B · ámbar", PALETTE["kelu_secondary"], 0.55
    )
    perihelion, transverse = _orbit_basis(kelu_direction)
    relative_orbit = KeplerOrbit(
        name="Kelu-1AB",
        semi_major_axis_au=relative_axis_au,
        eccentricity=ORBIT_ECCENTRICITY,
        period_years=period_years,
        initial_mean_anomaly_rad=0.0,
        perihelion_direction=perihelion,
        transverse_direction=transverse,
    )
    root = _add_empty(bpy, "Kelu-1 · baricentro a 61 años luz")
    _add_ellipse_curve(
        bpy,
        "Kelu-1 · órbita relativa (guía)",
        relative_axis_au / 2.0,
        ORBIT_ECCENTRICITY,
        perihelion,
        transverse,
        KELU_ORBIT_LINE_WIDTH_AU,
        root,
    ).data.materials.append(orbit_material)

    equatorial_radius, polar_radius = radii_au_from_kilometers(
        (R_jup.to_value(units.km), R_jup.to_value(units.km))
    )
    bodies = [
        _add_uv_sphere(
            bpy,
            "Kelu-1A",
            equatorial_radius,
            polar_radius,
            primary_material,
            parent=root,
        ),
        _add_uv_sphere(
            bpy,
            "Kelu-1B",
            equatorial_radius,
            polar_radius,
            companion_material,
            parent=root,
        ),
    ]
    for body in bodies:
        body["scientific_role"] = "enana marrón; radio estimado ≈ 1 radio de Júpiter"
    root["distance_pc"] = KELU_DISTANCE_PC
    root["relative_semi_major_axis_au"] = relative_axis_au
    root["orbital_period_years"] = period_years
    return root, relative_orbit, bodies


def add_solar_system_model(bpy, planet_orbits):
    """Create Sun, planets, and orbit guides with one Blender unit per AU."""
    import astropy.units as units
    from astropy.constants import R_sun
    from config import PLANETS

    root = _add_empty(bpy, "Sistema Solar · origen heliocéntrico")
    sun_material = _emission_material(
        bpy, "Sol · fotosfera", (1.0, 0.61, 0.23, 1.0), 3.2
    )
    orbit_material = _emission_material(
        bpy, "Órbitas planetarias · guía", (0.08, 0.20, 0.34, 1.0), 0.8
    )
    label_material = _emission_material(
        bpy, "Rotulación del Sistema Solar", (0.60, 0.78, 0.95, 1.0), 1.0
    )
    sun_radius_au = float(R_sun.to_value(units.au))
    sun = _add_uv_sphere(
        bpy,
        "Sol",
        sun_radius_au,
        sun_radius_au,
        sun_material,
        parent=root,
        segments=48,
        rings=24,
    )
    sun["radius_au"] = sun_radius_au

    colors = {display_name: color for _, display_name, color in PLANETS}
    colors["Tierra"] = (0.22, 0.53, 1.0)
    planet_objects = []
    for orbit in planet_orbits:
        _add_ellipse_curve(
            bpy,
            f"Órbita de {orbit.name} · guía",
            orbit.semi_major_axis_au,
            orbit.eccentricity,
            orbit.perihelion_direction,
            orbit.transverse_direction,
            SOLAR_ORBIT_LINE_WIDTH_AU,
            root,
        ).data.materials.append(orbit_material)
        equatorial_radius, polar_radius = radii_au_from_kilometers(
            PLANET_RADII_KM[orbit.name]
        )
        material = _emission_material(
            bpy, f"{orbit.name} · superficie", (*colors[orbit.name], 1.0), 1.0
        )
        body = _add_uv_sphere(
            bpy,
            orbit.name,
            equatorial_radius,
            polar_radius,
            material,
            parent=root,
            segments=32,
            rings=16,
        )
        body.location = orbit.position_at_years(0.0)
        body["semi_major_axis_au"] = orbit.semi_major_axis_au
        body["orbital_period_years"] = orbit.period_years
        body["equatorial_radius_au"] = equatorial_radius
        body["polar_radius_au"] = polar_radius
        planet_objects.append((orbit, body))

    _add_text(
        bpy,
        "Sistema Solar · escala física",
        "DISTANCIAS Y RADIOS A ESCALA REAL · ÓRBITAS KEPLERIANAS",
        (-34.0, -42.0, 0.0),
        1.15,
        label_material,
        parent=root,
    )
    return root, planet_objects


def _camera_text(bpy, camera, name, body, x, y, size, material):
    from mathutils import Vector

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


def _set_visible_range(obj, start, end, total_frames):
    for frame, hidden in (
        (1, start > 1),
        (start, False),
        (end, False),
        (end + 1, True),
    ):
        if frame <= total_frames:
            obj.hide_render = hidden
            obj.keyframe_insert(data_path="hide_render", frame=frame)
    action = obj.animation_data.action if obj.animation_data else None
    if action:
        for curve in action.fcurves:
            for keyframe in curve.keyframe_points:
                keyframe.interpolation = "CONSTANT"


def add_speed_hud(bpy, camera, neptune_period_years):
    """Show the actual simulation rate and the two-orbit departure milestone."""
    from config import TOTAL_FRAMES, TIME_LAPSE_END_FRAME
    from camara import speed_label

    white = _emission_material(bpy, "HUD · blanco", (0.86, 0.93, 1.0, 1.0), 1.4)
    cyan = _emission_material(bpy, "HUD · cian", PALETTE["accent"], 1.8)
    caption = _emission_material(
        bpy, "HUD · texto secundario", (0.55, 0.67, 0.80, 1.0), 1.0
    )
    speed = _camera_text(
        bpy,
        camera,
        "HUD · tiempo simulado",
        f"TIEMPO COMPRIMIDO · {speed_label(neptune_period_years)}",
        0.12,
        -0.21,
        0.025,
        caption,
    )
    _set_visible_range(speed, 1, TOTAL_FRAMES, TOTAL_FRAMES)
    milestone = _camera_text(
        bpy,
        camera,
        "HUD · dos órbitas de Neptuno",
        "NEPTUNO COMPLETA 2 ÓRBITAS · +330 AÑOS",
        0.12,
        -0.29,
        0.025,
        cyan,
    )
    _set_visible_range(milestone, 49, TIME_LAPSE_END_FRAME, TOTAL_FRAMES)

    title = _camera_text(
        bpy,
        camera,
        "HUD · Kelu-1",
        f"KELU-1  ·  {KELU_DISTANCE_LY:g} AÑOS LUZ",
        -0.52,
        0.25,
        0.032,
        white,
    )
    parameters = _camera_text(
        bpy,
        camera,
        "HUD · parámetros orbitales de Kelu-1",
        f"BINARIO  ·  T ≈ {ORBIT_PERIOD_YEARS:g} AÑOS  ·  "
        f"a ≈ {ORBIT_SEMIMAJOR_AXIS_AU:g} UA",
        -0.52,
        0.20,
        0.021,
        caption,
    )
    _set_visible_range(title, 1081, TOTAL_FRAMES, TOTAL_FRAMES)
    _set_visible_range(parameters, 1081, TOTAL_FRAMES, TOTAL_FRAMES)


def add_title_and_chapter_card(bpy, camera):
    """Create camera-space opening typography without altering body geometry."""
    title_material = _emission_material(
        bpy, "Título · blanco", (0.89, 0.94, 1.0, 1.0), 1.25
    )
    accent_material = _emission_material(
        bpy, "Título · acento", PALETTE["accent"], 1.5
    )
    from config import TOTAL_FRAMES

    title = _camera_text(
        bpy,
        camera,
        "Título",
        "KELU: EL ROJO QUE NO BRILLÓ",
        -0.66,
        0.33,
        0.070,
        title_material,
    )
    subtitle = _camera_text(
        bpy,
        camera,
        "Subtítulo",
        "15 DE MARZO DE 1997  ·  OBSERVATORIO LA SILLA",
        -0.65,
        0.25,
        0.027,
        accent_material,
    )
    _set_visible_range(title, 1, 190, TOTAL_FRAMES)
    _set_visible_range(subtitle, 1, 190, TOTAL_FRAMES)
