"""Opens the D415 camera and grabs pictures from it.

On the lab PC it uses the RealSense library. On a Mac it opens the D415 as a normal webcam.
"""
import json
import subprocess

import cv2
import numpy as np


def find_webcam_number():
    """The number OpenCV gives the D415's colour camera on a Mac.
    The D415 shows up as two cameras, its colour one ("RGB") and the one inside its depth sensor.
    OpenCV numbers the cameras in order of their hidden unique IDs, and the list changes whenever
    something is plugged in, like a phone. So ask macOS for the list each time and sort it the same way."""
    listing = subprocess.run(["system_profiler", "-json", "SPCameraDataType"], capture_output=True, text=True).stdout
    cameras = json.loads(listing)["SPCameraDataType"]
    cameras.sort(key=lambda camera: camera["spcamera_unique-id"])
    for number, camera in enumerate(cameras):
        if "RealSense" in camera["_name"] and "RGB" in camera["_name"]:
            return number
    raise RuntimeError("Couldn't find the D415's colour camera. Is it plugged in?")


def open_camera():
    """Open the D415's colour picture at 1280 by 720.
    Uses the RealSense library on the lab PC. On a Mac, where that library won't install,
    it opens the D415's colour camera as a plain webcam instead."""
    try:
        import pyrealsense2 as rs
    except ImportError:
        camera = cv2.VideoCapture(find_webcam_number())
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        return camera
    camera = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 30)
    camera.start(config)
    return camera


def grab(camera):
    """The next colour picture from the camera."""
    if isinstance(camera, cv2.VideoCapture):
        ok, image = camera.read()
        if not ok:
            raise RuntimeError("The camera gave no picture")
        return image
    frames = camera.wait_for_frames()
    return np.asanyarray(frames.get_color_frame().get_data()).copy()


def close_camera(camera):
    if isinstance(camera, cv2.VideoCapture):
        camera.release()
    else:
        camera.stop()
