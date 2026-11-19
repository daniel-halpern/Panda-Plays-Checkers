import time
from pathlib import Path

import cv2
import numpy as np
import pyrealsense2 as rs

from board import find_corners, top_down, draw_grid
from pieces import find_pieces, draw_pieces

PHOTO_FOLDER = Path(__file__).parent / "photos"


def annotate(image):
    """Run the board and piece finders on one camera picture.
    Returns the camera picture with the board outline, and the flattened board with the pieces marked."""
    camera_view = image.copy()
    corners = find_corners(image)
    if corners is None:
        cv2.putText(camera_view, "No board found. Hand on the edge?", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        return camera_view, None

    cv2.polylines(camera_view, [corners.astype(np.int32)], True, (0, 255, 0), 2)
    flat = top_down(image, corners)
    pieces = find_pieces(flat)
    board_view = draw_grid(draw_pieces(flat, pieces))
    colours = [piece["colour"] for piece in pieces]
    summary = f"dark {colours.count('dark')}   light {colours.count('light')}"
    cv2.putText(board_view, summary, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
    return camera_view, board_view


def main():
    PHOTO_FOLDER.mkdir(exist_ok=True)

    camera = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 30)
    camera.start(config)

    print("Press s to save the photo, p to print the pieces, q to quit")
    while True:
        frames = camera.wait_for_frames()
        image = np.asanyarray(frames.get_color_frame().get_data())
        camera_view, board_view = annotate(image)
        cv2.imshow("camera", camera_view)
        if board_view is not None:
            cv2.imshow("board", board_view)

        key = cv2.waitKey(1)
        if key == ord("s"):
            name = PHOTO_FOLDER / time.strftime("%Y%m%d_%H%M%S.png")
            cv2.imwrite(str(name), image)
            print("saved", name.name)
        if key == ord("p"):
            corners = find_corners(image)
            if corners is None:
                print("No board found")
            else:
                for piece in find_pieces(top_down(image, corners)):
                    print(piece)
        if key == ord("q"):
            break

    camera.stop()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
