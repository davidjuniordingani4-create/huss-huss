"""Huss Huss — a local gesture-controlled camera transition."""

import argparse
from contextlib import ExitStack
import math
import time

import numpy as np


def gesture(points):
    """Classify an upright hand facing the camera from MediaPipe landmarks."""
    if points is None:
        return None
    palm = math.dist(points[0], points[9])
    if palm < 10:
        return None
    fingers = []
    for tip in (8, 12, 16, 20):
        up = points[tip - 2][1] - points[tip][1] > 0.24 * palm
        long = math.dist(points[tip], points[0]) > 1.12 * math.dist(
            points[tip - 2], points[0]
        )
        fingers.append(up and long)
    if all(fingers):
        return "show"
    if (
        fingers == [True, True, False, False]
        and math.dist(points[8], points[12]) > 0.33 * palm
    ):
        return "hide"
    return None


class Switch:
    """Require a continuous hold, then ramp a reversible transition."""

    def __init__(self):
        self.hidden = False
        self.level = 0.0
        self.pending = self.last = None
        self.since = 0.0

    def step(self, sign, now):
        dt = 0 if self.last is None else now - self.last
        self.last = now
        if sign != self.pending or dt > 0.3:
            self.pending, self.since = sign, now
        if sign and now - self.since >= 0.45:
            self.hidden = sign == "hide"
        delta = min(0.1, dt) / 0.72
        self.level = min(1.0, max(0.0, self.level + (delta if self.hidden else -delta)))
        return self.level


def field(h, w):
    """Generate a stable, noisy wave just once per capture resolution."""
    rng = np.random.default_rng(23)
    y, x = np.ogrid[:h, :w]
    ripple = 0.034 * np.sin(x / 23) + 0.016 * np.cos(y / 13 + x / 43)
    return (0.15 + 0.70 * y / h + ripple + rng.uniform(-0.08, 0.08, (h, w))).astype(
        "float32"
    )


def dissolve(frame, plate, wave, level):
    if level <= 0:
        return frame
    if level >= 1:
        return plate
    dist = wave - level
    output = np.where((dist < 0)[..., None], plate, frame)
    output[np.abs(dist) < 0.011] = (251, 128, 192)  # BGR
    return output


def main():
    import cv2
    import mediapipe as mp

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument(
        "--virtual", action="store_true", help="Send clean video to a virtual camera"
    )
    args = parser.parse_args()
    with ExitStack() as stack:
        camera = cv2.VideoCapture(args.camera)
        stack.callback(cv2.destroyAllWindows)
        stack.callback(camera.release)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
        ok, frame = camera.read()
        if not ok:
            raise SystemExit(
                "Webcam unavailable. Close other camera apps or try --camera 1."
            )
        h, w = frame.shape[:2]
        wave = field(h, w)
        hands = stack.enter_context(
            mp.solutions.hands.Hands(
                max_num_hands=1,
                model_complexity=0,
                min_detection_confidence=0.65,
                min_tracking_confidence=0.6,
            )
        )
        plate = countdown = sink = None
        switch = Switch()
        while True:
            ok, frame = camera.read()
            if not ok or frame.shape[:2] != (h, w):
                raise SystemExit("Camera feed changed or stopped. Restart Huss Huss.")
            now = time.monotonic()
            if countdown is not None and now >= countdown:
                plate = frame.copy()
                countdown = None
                switch = Switch()
                if args.virtual and sink is None:
                    import pyvirtualcam as vc

                    sink = stack.enter_context(
                        vc.Camera(width=w, height=h, fps=24, fmt=vc.PixelFormat.BGR)
                    )
                    print("Select in your call:", sink.device, flush=True)
            if plate is None:
                output = frame
                label = "B : capture empty room in 5 seconds"
            else:
                # Always track raw input so the hand can bring you back.
                small = cv2.resize(frame, (480, round(480 * h / w)))
                result = hands.process(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
                sign = None
                if result.multi_hand_landmarks:
                    sign = gesture(
                        [
                            (p.x * w, p.y * h)
                            for p in result.multi_hand_landmarks[0].landmark
                        ]
                    )
                level = switch.step(sign, now)
                output = dissolve(frame, plate, wave, level)
                label = (
                    "HIDDEN / palm to return" if switch.hidden else "LIVE / V to vanish"
                )
                if sign:
                    label += "   " + sign.upper()
                if sink:
                    sink.send(np.ascontiguousarray(output))
                    sink.sleep_until_next_frame()
            if countdown is not None:
                label = f"Step out of frame : {math.ceil(countdown-now)}"
            preview = cv2.flip(output, 1)
            cv2.rectangle(preview, (0, 0), (w, 43), (28, 16, 27), -1)
            cv2.putText(
                preview,
                "HUSS HUSS   /   " + label,
                (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX,
                min(0.62, w / 1250),
                (254, 188, 224),
                1,
                cv2.LINE_AA,
            )
            cv2.imshow("Huss Huss", preview)
            key = cv2.waitKey(1) & 255
            if (
                key in (27, ord("q"))
                or cv2.getWindowProperty("Huss Huss", cv2.WND_PROP_VISIBLE) < 1
            ):
                break
            if key == ord("b"):
                countdown = time.monotonic() + 5
            if key == 32 and plate is not None:
                switch.hidden = not switch.hidden


if __name__ == "__main__":
    main()
