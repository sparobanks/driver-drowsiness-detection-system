import math
from typing import List, Tuple

Point = Tuple[int, int]


def euclidean_distance(p1: Point, p2: Point) -> float:
    return math.dist(p1, p2)


def eye_aspect_ratio(eye_points: List[Point]) -> float:
    if len(eye_points) != 6:
        return 0.0

    p1, p2, p3, p4, p5, p6 = eye_points

    vertical_1 = euclidean_distance(p2, p6)
    vertical_2 = euclidean_distance(p3, p5)
    horizontal = euclidean_distance(p1, p4)

    if horizontal == 0:
        return 0.0

    return (vertical_1 + vertical_2) / (2.0 * horizontal)


def mouth_aspect_ratio(mouth_points: List[Point]) -> float:
    if len(mouth_points) != 8:
        return 0.0

    p1, p2, p3, p4, p5, p6, p7, p8 = mouth_points

    vertical_1 = euclidean_distance(p2, p8)
    vertical_2 = euclidean_distance(p3, p7)
    vertical_3 = euclidean_distance(p4, p6)
    horizontal = euclidean_distance(p1, p5)

    if horizontal == 0:
        return 0.0

    return (vertical_1 + vertical_2 + vertical_3) / (2.0 * horizontal)


def midpoint(p1: Point, p2: Point) -> Point:
    return ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)


def estimate_yaw_from_face(face_left: Point, face_right: Point, nose_tip: Point) -> float:
    """
    Simple yaw approximation from landmark geometry.
    Negative = looking left
    Positive = looking right
    """
    face_width = euclidean_distance(face_left, face_right)
    if face_width == 0:
        return 0.0

    face_center_x = (face_left[0] + face_right[0]) / 2.0
    offset = nose_tip[0] - face_center_x

    yaw_ratio = offset / face_width
    yaw_degrees = yaw_ratio * 90.0
    return yaw_degrees