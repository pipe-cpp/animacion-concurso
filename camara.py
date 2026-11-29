"""True-distance camera choreography and the accelerated simulation clock."""

from math import cos, radians, sin, sqrt

from config import (
    FPS,
    KELU_CLOSEUP_DISTANCE_AU,
    KELU_DISTANCE_PC,
    KELU_APPROACH_DISTANCE_AU,
    NEPTUNE_REVOLUTIONS_BEFORE_DEPARTURE,
    PHASES,
    PLANET_RADII_KM,
    SCENE_UNITS_PER_AU,
    SOLAR_EDGE_DISTANCE_AU,
    SOLAR_OVERVIEW_DISTANCE_AU,
    TIME_LAPSE_END_FRAME,
    TIME_LAPSE_RAMP_SECONDS,
    TOTAL_FRAMES,
)


def frame_at(seconds: float) -> int:
    """Convert a storyboard time in seconds to a one-based frame number."""
    return max(1, round(seconds * FPS) + 1)


def time_scale_years_per_second(neptune_period_years: float) -> float:
    """Return the constant late-ramp rate that gives Neptune two pre-departure orbits."""
    if neptune_period_years <= 0:
        raise ValueError("El período orbital debe ser positivo.")
    duration = (TIME_LAPSE_END_FRAME - 1) / FPS
    if duration <= TIME_LAPSE_RAMP_SECONDS / 2:
        raise ValueError("La rampa temporal no cabe antes de la salida.")
    target_years = (
        NEPTUNE_REVOLUTIONS_BEFORE_DEPARTURE * neptune_period_years
    )
    return target_years / (duration - TIME_LAPSE_RAMP_SECONDS / 2)


def simulation_years_at_frame(frame: int, neptune_period_years: float) -> float:
    """Elapsed simulated years since 1997, with a smooth five-second ramp-up."""
    seconds = max(0.0, (frame - 1) / FPS)
    rate = time_scale_years_per_second(neptune_period_years)
    ramp = TIME_LAPSE_RAMP_SECONDS
    if seconds <= ramp:
        return rate * seconds**2 / (2.0 * ramp)
    return rate * (seconds - ramp / 2.0)


def speed_label(neptune_period_years: float) -> str:
    """Describe the configured maximum simulated-years-per-second rate."""
    rate = time_scale_years_per_second(neptune_period_years)
    return f"HASTA {rate:.1f} AÑOS/S"


def current_phase(frame: int) -> str:
    """Return the Spanish title for the phase containing ``frame``."""
    for phase in PHASES:
        if phase.start <= frame <= phase.end:
            return phase.name
    return PHASES[-1].name


def _add(first, second):
    return tuple(a + b for a, b in zip(first, second))


def _subtract(first, second):
    return tuple(a - b for a, b in zip(first, second))


def _scale(vector, factor):
    return tuple(component * factor for component in vector)


def _normalize(vector):
    length = sqrt(sum(component * component for component in vector))
    if length == 0:
        raise ValueError("No se puede normalizar un vector nulo.")
    return tuple(component / length for component in vector)


def _cross(first, second):
    return (
        first[1] * second[2] - first[2] * second[1],
        first[2] * second[0] - first[0] * second[2],
        first[0] * second[1] - first[1] * second[0],
    )


def _smoothstep(progress):
    progress = max(0.0, min(1.0, progress))
    return progress * progress * (3.0 - 2.0 * progress)


def camera_keyframes(
    scene,
    camera,
    kelu_direction: tuple[float, float, float],
    neptune_period_years: float,
    solar_root,
    planet_objects,
    kelu_root,
    binary_orbit,
    binary_bodies,
) -> None:
    """Keyframe camera and orbiting systems in a camera-relative AU frame.

    The Python calculations retain double precision in global AU coordinates.
    Before values enter Blender, the moving solar and Kelu roots are rebased
    around the camera. This preserves local precision during the 61-light-year
    traverse while all astronomical separations remain physical.
    """
    import astropy.units as units
    from mathutils import Vector

    direction = _normalize(kelu_direction)
    obliquity = radians(23.43928)
    ecliptic_north = (0.0, -sin(obliquity), cos(obliquity))
    side = _normalize(_cross(direction, ecliptic_north))
    kelu_distance_au = float(
        (KELU_DISTANCE_PC * units.pc).to_value(units.au)
    )
    kelu_center = _scale(direction, kelu_distance_au * SCENE_UNITS_PER_AU)
    overview_position = _scale(
        ecliptic_north, SOLAR_OVERVIEW_DISTANCE_AU * SCENE_UNITS_PER_AU
    )
    solar_edge_position = _scale(
        direction, -SOLAR_EDGE_DISTANCE_AU * SCENE_UNITS_PER_AU
    )
    approach_position = _add(
        kelu_center,
        _scale(side, KELU_APPROACH_DISTANCE_AU * SCENE_UNITS_PER_AU),
    )
    close_distance = KELU_CLOSEUP_DISTANCE_AU * SCENE_UNITS_PER_AU
    earth_orbit, _ = next(
        (orbit, obj) for orbit, obj in planet_objects if orbit.name == "Tierra"
    )
    earth_position = earth_orbit.position_at_years(0.0)
    earth_radius_au = (
        PLANET_RADII_KM["Tierra"][0] * units.km
    ).to_value(units.au)
    start_position = _add(
        earth_position,
        _scale(ecliptic_north, 3.0 * earth_radius_au),
    )
    close_sun_position = _scale(ecliptic_north, 0.04 * SCENE_UNITS_PER_AU)

    def set_keyframe(frame):
        elapsed_years = simulation_years_at_frame(frame, neptune_period_years)
        binary_relative = binary_orbit.position_at_years(elapsed_years)
        binary_primary = _scale(binary_relative, 0.5)
        binary_secondary = _scale(binary_relative, -0.5)

        if frame <= 24:
            progress = _smoothstep((frame - 1) / 23.0)
            camera_position = _add(
                _scale(start_position, 1.0 - progress),
                _scale(close_sun_position, progress),
            )
            target = _add(_scale(earth_position, 1.0 - progress), (0.0, 0.0, 0.0))
            lens = 50.0 - 15.0 * progress
        elif frame <= 120:
            progress = _smoothstep((frame - 24) / 96.0)
            camera_position = _add(
                _scale(close_sun_position, 1.0 - progress),
                _scale(overview_position, progress),
            )
            target = (0.0, 0.0, 0.0)
            lens = 35.0
        elif frame <= TIME_LAPSE_END_FRAME:
            camera_position = overview_position
            target = (0.0, 0.0, 0.0)
            lens = 35.0
        elif frame <= 900:
            progress = _smoothstep(
                (frame - TIME_LAPSE_END_FRAME)
                / (900 - TIME_LAPSE_END_FRAME)
            )
            camera_position = _add(
                _scale(overview_position, 1.0 - progress),
                _scale(solar_edge_position, progress),
            )
            target = _scale(kelu_center, progress)
            lens = 35.0
        elif frame <= 1080:
            progress = _smoothstep((frame - 900) / 180.0)
            camera_position = _add(
                _scale(solar_edge_position, 1.0 - progress),
                _scale(approach_position, progress),
            )
            target = kelu_center
            lens = 35.0
        elif frame <= 1320:
            camera_position = approach_position
            target = kelu_center
            lens = 35.0
        else:
            progress = _smoothstep((frame - 1320) / 120.0)
            camera_position = _add(
                _scale(approach_position, 1.0 - progress),
                _scale(
                    _add(
                        _add(kelu_center, binary_primary),
                        _scale(ecliptic_north, close_distance),
                    ),
                    progress,
                ),
            )
            target = _add(
                kelu_center,
                _scale(binary_primary, progress),
            )
            lens = 35.0

        camera.location = (0.0, 0.0, 0.0)
        camera.rotation_mode = "QUATERNION"
        camera_direction = _normalize(_subtract(target, camera_position))
        camera.rotation_quaternion = Vector(camera_direction).to_track_quat("-Z", "Y")
        camera.data.lens = lens
        camera.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        camera.data.keyframe_insert(data_path="lens", frame=frame)

        solar_root.location = _scale(camera_position, -1.0)
        solar_root.keyframe_insert(data_path="location", frame=frame)
        kelu_root.location = _subtract(kelu_center, camera_position)
        kelu_root.keyframe_insert(data_path="location", frame=frame)

        for orbit, body in planet_objects:
            body.location = orbit.position_at_years(elapsed_years)
            body.keyframe_insert(data_path="location", frame=frame)
        binary_bodies[0].location = binary_primary
        binary_bodies[0].keyframe_insert(data_path="location", frame=frame)
        binary_bodies[1].location = binary_secondary
        binary_bodies[1].keyframe_insert(data_path="location", frame=frame)

    for frame in range(1, TOTAL_FRAMES + 1):
        set_keyframe(frame)

    animated_objects = [camera, camera.data, solar_root, kelu_root]
    animated_objects.extend(body for _, body in planet_objects)
    animated_objects.extend(binary_bodies)
    for obj in animated_objects:
        action = obj.animation_data.action if obj.animation_data else None
        if not action:
            continue
        for curve in action.fcurves:
            for keyframe in curve.keyframe_points:
                keyframe.interpolation = "LINEAR"

    scene.frame_set(1)
