"""Render configuration and resumable image-sequence / H.264 export."""

import os

from config import FPS, RESOLUTION, TOTAL_FRAMES


def configure_scene(scene, preview: bool = False) -> None:
    """Set a deterministic, low-cost Blender 4.x Eevee render profile."""
    import bpy

    scene.render.engine = (
        "BLENDER_EEVEE_NEXT"
        if bpy.app.version >= (4, 2, 0)
        else "BLENDER_EEVEE"
    )
    scene.render.resolution_x = RESOLUTION[0]
    scene.render.resolution_y = RESOLUTION[1]
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.render.filepath = "//output/"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 20
    scene.render.use_overwrite = True
    scene.render.use_placeholder = True
    scene.render.threads_mode = "AUTO"
    scene.view_settings.view_transform = "AgX"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 16 if preview else 32


def render_animation(
    scene,
    output_dir: str,
    frames_only: bool = False,
    preview: bool = False,
    start_frame: int = 1,
    end_frame: int | None = None,
) -> str:
    """Render the full timeline as H.264 or as a restartable PNG sequence."""
    import bpy

    final_frame = TOTAL_FRAMES if end_frame is None else end_frame
    if not 1 <= start_frame <= final_frame <= TOTAL_FRAMES:
        raise ValueError(
            f"Rango de fotogramas inválido: {start_frame}–{final_frame}; "
            f"debe estar entre 1 y {TOTAL_FRAMES}."
        )

    os.makedirs(output_dir, exist_ok=True)
    if frames_only:
        frame_dir = os.path.join(output_dir, "frames")
        os.makedirs(frame_dir, exist_ok=True)
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = os.path.join(frame_dir, "kelu_")
        result_path = frame_dir
    else:
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"
        result_path = os.path.join(output_dir, "kelu_el_rojo_que_no_brillo.mp4")
        scene.render.filepath = result_path

    scene.render.resolution_percentage = 50 if preview else 100
    scene.frame_start = start_frame
    scene.frame_end = final_frame
    actual_width = scene.render.resolution_x * scene.render.resolution_percentage // 100
    actual_height = scene.render.resolution_y * scene.render.resolution_percentage // 100
    print(
        f"Renderizando fotogramas {start_frame}–{final_frame} "
        f"({final_frame - start_frame + 1}) a {actual_width}×{actual_height}, "
        f"{FPS} fps: {result_path}",
        flush=True,
    )
    bpy.ops.render.render(animation=True)
    return result_path
