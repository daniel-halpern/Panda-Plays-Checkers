"""Finds the board in a camera picture and flattens it into a straight on view, 640 by 640 pixels.

The board is found by its brown colour. Its four corners are used to undo the camera's angle,
so every square ends up 80 pixels wide.
    python board.py photos/20261118_183809.png      shows the flattened board with the grid drawn on
"""
import cv2
import numpy as np

SIZE = 640
CELL = SIZE // 8

# Width of the brown border around the squares, as a share of the whole board's width.
# Measured from the photos.
BORDER = 0.036


def board_mask(image):
    """White where the picture is board brown, black everywhere else.
    The board's browns are orange-red with some saturation. The table is grey and the tape is cyan."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hue, saturation, _ = cv2.split(hsv)
    is_brown = ((hue < 20) | (hue > 170)) & (saturation > 50)
    mask = is_brown.astype(np.uint8) * 255
    kernel = np.ones((5, 5), np.uint8)
    return cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)


def order_corners(points):
    """Put four corners in the order top left, top right, bottom right, bottom left."""
    total = points.sum(axis=1)
    difference = points[:, 1] - points[:, 0]
    return np.float32([points[np.argmin(total)], points[np.argmin(difference)],
                       points[np.argmax(total)], points[np.argmax(difference)]])


def is_square(corners):
    """True if all four sides are within 5% of the same length."""
    sides = [np.linalg.norm(corners[i] - corners[(i + 1) % 4]) for i in range(4)]
    return max(sides) / min(sides) < 1.05


def find_corners(image):
    """Find the four outer corners of the board, or None if the board's outline isn't a clean square.
    A hand touching the board's edge gets counted as board and stretches the outline, so check for None."""
    contours, _ = cv2.findContours(board_mask(image), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if len(contours) == 0:
        return None
    board = max(contours, key=cv2.contourArea)
    hull = cv2.convexHull(board)
    outline = cv2.approxPolyDP(hull, 0.02 * cv2.arcLength(hull, True), True)
    if len(outline) != 4:
        return None
    corners = order_corners(outline.reshape(4, 2))
    if not is_square(corners):
        return None
    return corners


def top_down(image, corners):
    """Warp the picture so the 8 by 8 squares fill a SIZE by SIZE picture, with the border cut off."""
    outer = SIZE / (1 - 2 * BORDER)
    edge = (outer - SIZE) / 2
    target = np.float32([[-edge, -edge], [SIZE + edge, -edge], [SIZE + edge, SIZE + edge], [-edge, SIZE + edge]])
    warp = cv2.getPerspectiveTransform(corners, target)
    return cv2.warpPerspective(image, warp, (SIZE, SIZE))


def draw_grid(flat):
    """Draw the square edges on the top down picture so you can check the fit by eye."""
    picture = flat.copy()
    for i in range(9):
        cv2.line(picture, (i * CELL, 0), (i * CELL, SIZE), (0, 255, 0), 2)
        cv2.line(picture, (0, i * CELL), (SIZE, i * CELL), (0, 255, 0), 2)
    return picture


if __name__ == "__main__":
    import sys
    image = cv2.imread(sys.argv[1])
    corners = find_corners(image)
    if corners is None:
        print("Couldn't find the board")
    else:
        cv2.imshow("board", draw_grid(top_down(image, corners)))
        cv2.waitKey(0)
