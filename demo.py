"""Generate a synthetic preview with the actual transition, no webcam needed."""

import cv2
import numpy as np
from app import dissolve, field


def draw():
    room = np.full((320, 680, 3), (30, 17, 14), np.uint8)
    for x in range(0, 680, 32):
        cv2.line(room, (x, 0), (x, 320), (47, 29, 24))
    for y in range(0, 320, 32):
        cv2.line(room, (0, y), (680, y), (47, 29, 24))
    live = room.copy()
    purple = (255, 149, 198)
    white = (255, 244, 245)
    for r in (90, 115):
        cv2.circle(live, (485, 160), r, purple, 1, cv2.LINE_AA)
    cv2.rectangle(live, (409, 108), (561, 213), purple, -1)
    cv2.rectangle(live, (420, 122), (550, 180), (35, 16, 26), -1)
    for x in (455, 515):
        cv2.circle(live, (x, 151), 11, white, -1, cv2.LINE_AA)
    cv2.line(live, (485, 108), (485, 83), white, 4)
    cv2.circle(live, (485, 78), 7, white, -1)
    wave = field(*room.shape[:2])
    for i in range(64):
        level = min(1, max(0, (i - 10) / 16), max(0, (58 - i) / 16))
        frame = dissolve(live, room, wave, level).copy()
        for text, y, size, color in [
            ("HUSS HUSS", 127, 1.35, white),
            ("V  /  VANISH" if i < 32 else "PALM  /  RETURN", 176, 0.65, purple),
            ("SIMULATED CAMERA", 245, 0.42, white),
        ]:
            cv2.putText(
                frame,
                text,
                (33, y),
                cv2.FONT_HERSHEY_DUPLEX,
                size,
                color,
                2 if size > 1 else 1,
                cv2.LINE_AA,
            )
        yield frame


if __name__ == "__main__":
    from PIL import Image

    frames = [Image.fromarray(f[:, :, ::-1]) for f in draw()]
    frames[0].save(
        "demo.gif", save_all=True, append_images=frames[1:], duration=65, loop=0
    )
