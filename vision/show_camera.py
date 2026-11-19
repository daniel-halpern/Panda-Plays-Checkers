import time
from pathlib import Path

import cv2

from camera import open_camera, grab, close_camera

PHOTO_FOLDER = Path(__file__).parent / "photos"


def main():
    PHOTO_FOLDER.mkdir(exist_ok=True)
    camera = open_camera()

    print("Press s to save a photo, q to quit")
    while True:
        image = grab(camera)
        cv2.imshow("D415", image)
        key = cv2.waitKey(1)
        if key == ord("s"):
            name = PHOTO_FOLDER / time.strftime("%Y%m%d_%H%M%S.png")
            cv2.imwrite(str(name), image)
            print("saved", name.name)
        if key == ord("q"):
            break

    close_camera(camera)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
