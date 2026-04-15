import cv2
from typing import List, Tuple

from detector import FaceMeshDetector
from metrics import eye_aspect_ratio, mouth_aspect_ratio, estimate_yaw_from_face
from alert import play_alert_sound
from logger import EventLogger
from config import (
    EAR_THRESHOLD,
    EAR_CONSEC_FRAMES,
    MAR_THRESHOLD,
    MAR_CONSEC_FRAMES,
    BLINK_MAX_FRAMES,
    HEAD_POSE_YAW_LEFT_THRESHOLD,
    HEAD_POSE_YAW_RIGHT_THRESHOLD,
    ALARM_COOLDOWN_SECONDS,
    WINDOW_NAME,
    CAMERA_INDEX,
    SHOW_FACE_MESH,
)

Point = Tuple[int, int]

LEFT_EYE_IDX = [33, 160, 158, 133, 153, 144]
RIGHT_EYE_IDX = [362, 385, 387, 263, 373, 380]
MOUTH_IDX = [78, 81, 13, 311, 308, 402, 14, 178]

NOSE_TIP_IDX = 1
FACE_LEFT_IDX = 234
FACE_RIGHT_IDX = 454


def get_points_by_index(all_points: List[Point], indices: List[int]) -> List[Point]:
    try:
        return [all_points[i] for i in indices]
    except (IndexError, TypeError):
        return []


def draw_points(frame, points: List[Point], color=(0, 255, 0)) -> None:
    for x, y in points:
        cv2.circle(frame, (x, y), 2, color, -1)


def put_text(frame, text: str, position: tuple[int, int], color=(0, 255, 255), scale: float = 0.7, thickness: int = 2) -> None:
    cv2.putText(
        frame,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        thickness,
    )


def compute_fatigue_score(
    closed_eyes_frame_count: int,
    yawn_frame_count: int,
    yaw_angle: float,
) -> int:
    score = 0

    if closed_eyes_frame_count >= EAR_CONSEC_FRAMES:
        score += 50
    elif closed_eyes_frame_count > 0:
        score += min(25, closed_eyes_frame_count)

    if yawn_frame_count >= MAR_CONSEC_FRAMES:
        score += 30
    elif yawn_frame_count > 0:
        score += min(15, yawn_frame_count)

    if yaw_angle < HEAD_POSE_YAW_LEFT_THRESHOLD or yaw_angle > HEAD_POSE_YAW_RIGHT_THRESHOLD:
        score += 20

    return min(score, 100)


def fatigue_status(score: int) -> tuple[str, tuple[int, int, int]]:
    if score >= 75:
        return "HIGH RISK", (0, 0, 255)
    if score >= 40:
        return "WARNING", (0, 165, 255)
    return "NORMAL", (0, 255, 0)


def main() -> None:
    cap = cv2.VideoCapture(CAMERA_INDEX)
    detector = FaceMeshDetector()
    logger = EventLogger()

    closed_eyes_frame_count = 0
    yawn_frame_count = 0

    blink_count = 0
    yawn_count = 0

    eye_closed_started = False
    yawn_started = False

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        detector.close()
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break

        frame = cv2.flip(frame, 1)

        results = detector.process_frame(frame)
        points = detector.get_landmark_points(frame, results)

        avg_ear = 0.0
        mar = 0.0
        yaw_angle = 0.0
        fatigue_score = 0

        if points:
            if SHOW_FACE_MESH:
                frame = detector.draw_landmarks(frame, results)

            left_eye = get_points_by_index(points, LEFT_EYE_IDX)
            right_eye = get_points_by_index(points, RIGHT_EYE_IDX)
            mouth = get_points_by_index(points, MOUTH_IDX)

            if len(left_eye) == 6 and len(right_eye) == 6:
                draw_points(frame, left_eye, color=(0, 255, 0))
                draw_points(frame, right_eye, color=(0, 255, 0))

                left_ear = eye_aspect_ratio(left_eye)
                right_ear = eye_aspect_ratio(right_eye)
                avg_ear = (left_ear + right_ear) / 2.0

                put_text(frame, f"EAR: {avg_ear:.3f}", (20, 35))

                if avg_ear < EAR_THRESHOLD:
                    closed_eyes_frame_count += 1
                    if not eye_closed_started:
                        eye_closed_started = True
                else:
                    if eye_closed_started and 1 <= closed_eyes_frame_count <= BLINK_MAX_FRAMES:
                        blink_count += 1
                        logger.log_event("blink", avg_ear, mar, fatigue_score, blink_count, yawn_count, yaw_angle)

                    closed_eyes_frame_count = 0
                    eye_closed_started = False

                put_text(frame, f"Closed Frames: {closed_eyes_frame_count}", (20, 65), color=(255, 255, 0))
                put_text(frame, f"Blinks: {blink_count}", (20, 95), color=(255, 255, 255))

            if len(mouth) == 8:
                draw_points(frame, mouth, color=(255, 0, 0))

                mar = mouth_aspect_ratio(mouth)
                put_text(frame, f"MAR: {mar:.3f}", (20, 135), color=(255, 0, 255))

                if mar > MAR_THRESHOLD:
                    yawn_frame_count += 1
                    if not yawn_started:
                        yawn_started = True
                else:
                    if yawn_started and yawn_frame_count >= MAR_CONSEC_FRAMES:
                        yawn_count += 1
                        logger.log_event("yawn", avg_ear, mar, fatigue_score, blink_count, yawn_count, yaw_angle)

                    yawn_frame_count = 0
                    yawn_started = False

                put_text(frame, f"Yawn Frames: {yawn_frame_count}", (20, 165), color=(0, 255, 255))
                put_text(frame, f"Yawns: {yawn_count}", (20, 195), color=(255, 255, 255))

            try:
                nose_tip = points[NOSE_TIP_IDX]
                face_left = points[FACE_LEFT_IDX]
                face_right = points[FACE_RIGHT_IDX]
                yaw_angle = estimate_yaw_from_face(face_left, face_right, nose_tip)

                put_text(frame, f"Yaw Angle: {yaw_angle:.1f}", (20, 235), color=(200, 200, 255))

                if yaw_angle < HEAD_POSE_YAW_LEFT_THRESHOLD:
                    put_text(frame, "LOOKING LEFT", (20, 265), color=(0, 165, 255))
                elif yaw_angle > HEAD_POSE_YAW_RIGHT_THRESHOLD:
                    put_text(frame, "LOOKING RIGHT", (20, 265), color=(0, 165, 255))
                else:
                    put_text(frame, "FOCUS FORWARD", (20, 265), color=(0, 255, 0))
            except IndexError:
                yaw_angle = 0.0

            fatigue_score = compute_fatigue_score(
                closed_eyes_frame_count=closed_eyes_frame_count,
                yawn_frame_count=yawn_frame_count,
                yaw_angle=yaw_angle,
            )

            status_text, status_color = fatigue_status(fatigue_score)

            put_text(frame, f"Fatigue Score: {fatigue_score}", (20, 305), color=status_color, scale=0.9)
            put_text(frame, f"Status: {status_text}", (20, 340), color=status_color, scale=1.0, thickness=3)

            if closed_eyes_frame_count >= EAR_CONSEC_FRAMES:
                put_text(frame, "DROWSINESS ALERT!", (20, 385), color=(0, 0, 255), scale=1.0, thickness=3)
                play_alert_sound(cooldown_seconds=ALARM_COOLDOWN_SECONDS)
                logger.log_event("drowsiness_alert", avg_ear, mar, fatigue_score, blink_count, yawn_count, yaw_angle)

            if yawn_frame_count >= MAR_CONSEC_FRAMES:
                put_text(frame, "YAWNING DETECTED!", (20, 425), color=(0, 0, 255), scale=1.0, thickness=3)
                play_alert_sound(cooldown_seconds=ALARM_COOLDOWN_SECONDS)
                logger.log_event("yawn_alert", avg_ear, mar, fatigue_score, blink_count, yawn_count, yaw_angle)

            if fatigue_score >= 75:
                put_text(frame, "TAKE A BREAK NOW", (20, 465), color=(0, 0, 255), scale=1.1, thickness=3)
                play_alert_sound(cooldown_seconds=ALARM_COOLDOWN_SECONDS)
                logger.log_event("high_risk", avg_ear, mar, fatigue_score, blink_count, yawn_count, yaw_angle)

        else:
            put_text(frame, "No face detected", (20, 35), color=(0, 0, 255))

        put_text(frame, "Press 'q' to quit", (20, frame.shape[0] - 20), color=(200, 200, 200), scale=0.6, thickness=1)

        cv2.imshow(WINDOW_NAME, frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    detector.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()