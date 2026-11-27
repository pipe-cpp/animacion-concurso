"""Deterministic procedural stars and date-specific planetary sky markers."""

import random
from math import cos, sin, tau

from config import PALETTE, PLANETS


def _star_materials(bpy):
    materials = []
    for name, key, strength in (
        ("Estrellas · blanco", "star_white", 2.0),
        ("Estrellas · cálido", "star_warm", 2.1),
        ("Estrellas · azul", "star_blue", 2.2),
    ):
        material = bpy.data.materials.new(name)
        material.diffuse_color = PALETTE[key]
        material.use_nodes = True
        nodes = material.node_tree.nodes
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        emission = nodes.new("ShaderNodeEmission")
        emission.inputs["Color"].default_value = PALETTE[key]
        emission.inputs["Strength"].default_value = strength
        material.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])
        materials.append(material)
    return materials


def add_starfield(bpy, count: int = 1000, radius: float = 1800.0) -> None:
    """Build 1,000 tiny low-poly stars in one mesh with a seeded random layout."""
    randomizer = random.Random(19970315)
    vertices = []
    faces = []
    material_ids = []
    for _ in range(count):
        z = randomizer.uniform(-1.0, 1.0)
        angle = randomizer.uniform(0.0, tau)
        horizontal = (1.0 - z * z) ** 0.5
        direction = (
            horizontal * cos(angle),
            horizontal * sin(angle),
            z,
        )
        distance = radius * randomizer.uniform(0.97, 1.03)
        center = tuple(component * distance for component in direction)
        size = randomizer.uniform(0.45, 1.25)
        first = len(vertices)
        vertices.extend(
            (
                (center[0] + size, center[1], center[2]),
                (center[0] - size, center[1], center[2]),
                (center[0], center[1] + size, center[2]),
                (center[0], center[1] - size, center[2]),
                (center[0], center[1], center[2] + size),
                (center[0], center[1], center[2] - size),
            )
        )
        star_faces = (
            (0, 2, 4),
            (2, 1, 4),
            (1, 3, 4),
            (3, 0, 4),
            (2, 0, 5),
            (1, 2, 5),
            (3, 1, 5),
            (0, 3, 5),
        )
        faces.extend(tuple(first + index for index in face) for face in star_faces)
        material_ids.extend([randomizer.choices((0, 1, 2), (0.72, 0.16, 0.12))[0]] * 8)

    mesh = bpy.data.meshes.new("Campo estelar · malla unificada")
    mesh.from_pydata(vertices, [], faces)
    for material in _star_materials(bpy):
        mesh.materials.append(material)
    for polygon, material_index in zip(mesh.polygons, material_ids):
        polygon.material_index = material_index
    stars = bpy.data.objects.new("Campo estelar procedural", mesh)
    bpy.context.scene.collection.objects.link(stars)


def add_planet_markers(bpy, positions) -> None:
    """Place date-correct planet markers on the distant sky dome."""
    from mathutils import Vector

    colors = {display_name: color for _, display_name, color in PLANETS}
    scene = bpy.context.scene
    for position in positions:
        material = bpy.data.materials.new(f"{position.name} · marcador celeste")
        material.diffuse_color = (*colors[position.name], 1.0)
        material.use_nodes = True
        nodes = material.node_tree.nodes
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        emission = nodes.new("ShaderNodeEmission")
        emission.inputs["Color"].default_value = material.diffuse_color
        emission.inputs["Strength"].default_value = 2.8
        material.node_tree.links.new(emission.outputs["Emission"], output.inputs["Surface"])

        point = Vector(position.direction).normalized() * 1700.0
        mesh = bpy.data.meshes.new(f"{position.name} · punto")
        # An octahedron is sufficient for a tiny glowing point and avoids
        # expensive per-object sphere operators.
        mesh.from_pydata(
            [
                (0.0, 0.0, 7.0),
                (0.0, 0.0, -7.0),
                (7.0, 0.0, 0.0),
                (-7.0, 0.0, 0.0),
                (0.0, 7.0, 0.0),
                (0.0, -7.0, 0.0),
            ],
            [],
            [
                (0, 2, 4),
                (0, 4, 3),
                (0, 3, 5),
                (0, 5, 2),
                (1, 4, 2),
                (1, 3, 4),
                (1, 5, 3),
                (1, 2, 5),
            ],
        )
        mesh.materials.append(material)
        marker = bpy.data.objects.new(f"Planeta · {position.name}", mesh)
        scene.collection.objects.link(marker)
        marker.location = point
