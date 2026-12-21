# Huss Huss ✌️

Show a peace sign and dissolve into an empty room. Hold an open palm to bring yourself back. The hand detector keeps watching the original camera feed while the audience sees the captured background.

![Simulated robot vanishing through the actual purple transition](demo.gif)

*Simulated preview using the same transition code. No webcam footage is included.*

## Try it on Windows

Use 64-bit Python 3.11 or 3.12. In the extracted project folder, run these commands in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

1. Keep your webcam still. Press **B**, then step out of the shot for five seconds. Return after the empty room has been captured.
2. Face your palm towards the lens. Hold an upright **V** with separated fingers for half a second. Open your hand to return.
3. Press **Space** to toggle manually, **B** to recapture or **Q** to quit. Release the gesture before using Space.

### Use it in a call

Install [OBS Studio](https://obsproject.com/) with its virtual camera. Close other programs using the physical webcam. Leave OBS's own virtual output stopped. Run:

```powershell
.\.venv\Scripts\python.exe app.py --virtual
```

Capture the room first. Select the device printed in the terminal (usually **OBS Virtual Camera**) in your call's camera menu. Check the preview before joining. Use `--camera 1` if the wrong webcam opens. The on-screen instructions stay local. See [pyvirtualcam](https://github.com/letmaik/pyvirtualcam) for supported backends on other systems.

## How it works

MediaPipe returns 21 hand landmarks. Finger extension and separation are scaled to palm size. A continuous hold filters accidental triggers. NumPy compares a cached noise field against the transition progress, replacing pixels with the saved scene along a purple wave.

This replaces the **whole frame** with a still photo, so background movement freezes. It does not mute audio or turn the camera off. A gesture can reveal the live scene again. Use the meeting app's camera-off control for privacy. No frames are saved or sent over the network by this program.

## Verify

Run `python -m unittest` in the activated environment. The tests cover synthetic landmarks, timing, state changes and pixel replacement. Run `python demo.py` to regenerate the simulated preview. Hardware, lighting, hand pose and virtual camera drivers can affect results. A live call still needs a device test.
