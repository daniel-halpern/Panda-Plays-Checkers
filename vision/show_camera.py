import time
from pathlib import Path

import cv2
import numpy as np
import pyrealsense2 as rs

PHOTO_FOLDER = Path(__file__).parent / "photos"


def main():
    PHOTO_FOLDER.mkdir(exist_ok=True)

    camera = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 30)
    camera.start(config)

    print("Press s to save a photo, q to quit")
    while True:
        frames = camera.wait_for_frames()
        image = np.asanyarray(frames.get_color_frame().get_data())
        cv2.imshow("D415", image)
        key = cv2.waitKey(1)
        if key == ord("s"):
            name = PHOTO_FOLDER / time.strftime("%Y%m%d_%H%M%S.png")
            cv2.imwrite(str(name), image)
            print("saved", name.name)
        if key == ord("q"):
            break

    camera.stop()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
