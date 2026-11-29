"""Headless entry point for the procedural Kelu-1 animation.

Example:
    blender --background --python main.py -- --output-dir output
    blender --background --python main.py -- --frames --output-dir output
"""

import argparse
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)


def parse_arguments():
    """Read only options placed after Blender's ``--`` separator."""
    arguments = sys.argv
    arguments = arguments[arguments.index("--") + 1 :] if "--" in arguments else []
    parser = argparse.ArgumentParser(description="Render Kelu: El Rojo que No Brilló")
    parser.add_argument(
        "--output-dir",
        default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"),
        help="Carpeta destino para el MP4 o la secuencia PNG.",
    )
    parser.add_argument(
        "--frames",
        action="store_true",
        help="Renderiza PNG numerados en lugar de un MP4 (permite reanudar).",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Reduce la resolución para revisar el movimiento rápidamente.",
    )
    parser.add_argument(
        "--start-frame",
        type=int,
        default=1,
        help="Primer fotograma a renderizar (útil para reanudar una secuencia PNG).",
    )
    parser.add_argument(
        "--end-frame",
        type=int,
        default=None,
        help="Último fotograma a renderizar; por defecto, el final de la animación.",
    )
    return parser.parse_args(arguments)


def main():
    import bpy

    from camara import camera_keyframes
    from cielo import calculate_kelu_sky, calculate_solar_orbits
    from config import PALETTE
    from kelu import (
        add_binary_system,
        add_speed_hud,
        add_solar_system_model,
        add_title_and_chapter_card,
    )
    from render import configure_scene, render_animation

    args = parse_arguments()
    if bpy.app.version < (4, 0, 0):
        raise RuntimeError("Se requiere Blender 4.0 o posterior.")

    kelu_sky = calculate_kelu_sky()
    planet_orbits = calculate_solar_orbits()
    neptune_period_years = next(
        orbit.period_years
        for orbit in planet_orbits
        if orbit.name == "Neptuno"
    )

    # Start clean without selection-dependent operators or manual scene edits.
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    scene = bpy.context.scene
    configure_scene(scene, preview=args.preview)
    world = bpy.data.worlds.new("Cielo profundo · Kelu-1")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = PALETTE["background"]
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.18
    scene.world = world

    camera_data = bpy.data.cameras.new("Cámara cinematográfica")
    camera = bpy.data.objects.new("Cámara cinematográfica", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera_data.lens = 35.0
    camera_data.clip_start = 1e-7
    camera_data.clip_end = 2500.0

    solar_root, planet_objects = add_solar_system_model(bpy, planet_orbits)
    kelu_root, binary_orbit, binary_bodies = add_binary_system(
        bpy, kelu_sky.icrs_direction
    )
    camera_keyframes(
        scene,
        camera,
        kelu_sky.icrs_direction,
        neptune_period_years,
        solar_root,
        planet_objects,
        kelu_root,
        binary_orbit,
        binary_bodies,
    )
    add_title_and_chapter_card(bpy, camera)
    add_speed_hud(bpy, camera, neptune_period_years)

    # A deterministic background star field is separate from the measured
    # Solar System geometry.
    from stars import add_starfield

    add_starfield(bpy)
    setup_glow(scene)

    render_animation(
        scene,
        os.path.abspath(args.output_dir),
        frames_only=args.frames,
        preview=args.preview,
        start_frame=args.start_frame,
        end_frame=args.end_frame,
    )


def setup_glow(scene):
    """Add restrained bloom around bright procedural stars and text."""
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    layers = tree.nodes.new("CompositorNodeRLayers")
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "LOW"
    glare.threshold = 1.6
    glare.size = 7
    composite = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(layers.outputs["Image"], glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"], composite.inputs["Image"])


if __name__ == "__main__":
    main()
