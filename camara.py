"""Camera choreography and frame-by-frame story beats."""

from math import atan2, degrees

from config import FPS, PHASES


def frame_at(seconds: float) -> int:
    """Convert a storyboard time in seconds to a one-based frame number."""
    return max(1, round(seconds * FPS) + 1)


def camera_keyframes(scene, camera, target_direction: tuple[float, float, float]) -> None:
    """Keyframe the eight narrative phases with eased, continuous motion."""
    from mathutils import Vector

    direction = Vector(target_direction).normalized()
    solar_center = -direction * 3.5
    kelu_position = direction * 100.0

    def aim_at(position: Vector, target: Vector):
        return (target - position).to_track_quat("-Z", "Y")

    def add_key(frame: int, position: Vector, target: Vector, lens: float) -> None:
        camera.location = position
        camera.rotation_mode = "QUATERNION"
        camera.rotation_quaternion = aim_at(position, target)
        camera.data.lens = lens
        camera.keyframe_insert(data_path="location", frame=frame)
        camera.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        camera.data.keyframe_insert(data_path="lens", frame=frame)

    # A slow pan in the opening lets the eye search before the target is named.
    up = Vector((0.0, 0.0, 1.0))
    right = direction.cross(up)
    if right.length < 0.01:
        right = Vector((1.0, 0.0, 0.0))
    else:
        right.normalize()
    scan_frames = (1, 70, 145, 216, 240)
    scan_offsets = (-0.11, 0.075, -0.045, 0.0, 0.0)
    for frame, offset in zip(scan_frames, scan_offsets):
        scan_target = direction + right * offset + up * (offset * 0.3)
        add_key(frame, Vector((0.0, 0.0, 0.0)), scan_target, 35.0 if frame < 217 else 48.0)

    # Long, measured approach. The destination deliberately uses a cinematic
    # scale; the true distance (61 ly) is supplied in the on-screen science.
    add_key(360, direction * 12.0, kelu_position, 48.0)
    add_key(600, direction * 57.0, kelu_position, 52.0)
    add_key(720, direction * 73.0, kelu_position, 52.0)

    # Pull back and turn to reveal the scale-model planetary system, then return
    # to the same line of sight for the final acceleration.
    add_key(790, direction * 43.0, solar_center, 42.0)
    add_key(912, direction * 38.0, solar_center, 38.0)
    add_key(1020, direction * 70.0, kelu_position, 52.0)
    add_key(1080, direction * 87.0, kelu_position, 58.0)
    add_key(1200, direction * 87.0, kelu_position, 62.0)
    add_key(1440, direction * 87.0, kelu_position, 62.0)

    action = camera.animation_data.action if camera.animation_data else None
    if action:
        for curve in action.fcurves:
            for keyframe in curve.keyframe_points:
                keyframe.interpolation = "BEZIER"
                keyframe.handle_left_type = "AUTO_CLAMPED"
                keyframe.handle_right_type = "AUTO_CLAMPED"
    lens_action = camera.data.animation_data.action if camera.data.animation_data else None
    if lens_action:
        for curve in lens_action.fcurves:
            for keyframe in curve.keyframe_points:
                keyframe.interpolation = "BEZIER"
                keyframe.handle_left_type = "AUTO_CLAMPED"
                keyframe.handle_right_type = "AUTO_CLAMPED"


def current_phase(frame: int) -> str:
    """Return the Spanish title for the phase containing ``frame``."""
    for phase in PHASES:
        if phase.start <= frame <= phase.end:
            return phase.name
    return PHASES[-1].name


def speed_label(frame: int) -> str:
    """Narrative playback-speed labels for the final orbit sequence."""
    if frame < 1081:
        return "1×"
    if frame < 1125:
        return "10×"
    if frame < 1200:
        return "100×"
    if frame < 1320:
        return "1.000×"
    return "10.000×"


def orbital_phase(frame: int, start_frame: int = 1081, end_frame: int = 1440) -> float:
    """Return a smoothly accelerating orbital angle in radians.

    The storyboard compresses multiple decades into the final seconds. Three
    apparent revolutions are shown, with angular velocity increasing over time.
    """
    if frame <= start_frame:
        return 0.0
    progress = min(1.0, (frame - start_frame) / (end_frame - start_frame))
    revolutions = 3.0 * progress**2.25
    from math import tau

    return tau * revolutions
