import unittest
import numpy as np
from app import Switch, gesture, field, dissolve


class TestCamera(unittest.TestCase):
    def test_landmarks(self):
        points = [(100, 200)] * 21
        points[9] = (100, 100)
        for tip in (8, 12, 16, 20):
            points[tip - 2] = (tip * 12, 90)
        for tip in (8, 12):
            points[tip] = (tip * 12, 25)
        self.assertEqual(gesture(points), "hide")
        for tip in (16, 20):
            points[tip] = (tip * 12, 25)
        self.assertEqual(gesture(points), "show")
        self.assertIsNone(gesture(None))

    def test_hold_and_release(self):
        s = Switch()
        for i in range(4):
            s.step("hide", i / 10)
        s.step(None, 0.4)
        self.assertFalse(s.hidden)
        for i in range(5, 22):
            s.step("hide", i / 10)
        self.assertEqual(s.level, 1)
        self.assertEqual(s.step(None, 2.2), 1)
        for i in range(23, 40):
            s.step("show", i / 10)
        self.assertEqual(s.level, 0)

    def test_full_hide_and_transition(self):
        room = np.zeros((100, 120, 3), dtype=np.uint8)
        live = room + 255
        wave = field(100, 120)
        self.assertTrue(np.array_equal(dissolve(live, room, wave, 1), room))
        mid = dissolve(live, room, wave, 0.5)
        self.assertFalse(mid[0].any())
        self.assertTrue((mid[-1] == 255).all())
