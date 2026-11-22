"""Finds the pieces on the flattened board, and whether each one is dark or light.

Pieces are found as circles. A piece is dark or light depending on how bright its middle is.
    python pieces.py photos/20261118_183809.png     prints each piece and shows them marked on the board
"""
import cv2
import numpy as np

from board import CELL, find_corners, top_down

# Real width of one square divided by its width in the flattened picture (80 pixels).
# 40 mm is a guess until the board is measured.
MM_PER_PIXEL = 40 / CELL

# Pieces are about 28 pixels in radius in the flattened picture.
SMALLEST_RADIUS = 20
LARGEST_RADIUS = 34

# In the photos, dark pieces measured 20 to 63 in brightness and light ones 143 to 183.
DARK_LIGHT_SPLIT = 110


def find_circles(flat):
    """Find every piece shaped circle in the flattened picture, as a list of (x, y, radius) in pixels."""
    gray = cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1, minDist=40, param1=50, param2=25,
                               minRadius=SMALLEST_RADIUS, maxRadius=LARGEST_RADIUS)
    if circles is None:
        return []
    return circles[0].tolist()


def piece_brightness(flat, x, y, radius):
    """Average brightness of the inner part of a piece, from 0 for black to 255 for white."""
    gray = cv2.cvtColor(flat, cv2.COLOR_BGR2GRAY)
    inside = np.zeros(gray.shape, np.uint8)
    cv2.circle(inside, (round(x), round(y)), round(radius * 0.6), 255, -1)
    return cv2.mean(gray, mask=inside)[0]


def find_pieces(flat):
    """Every piece on the board with its colour, its square, and how far it sits from that square's centre.
    Row 0 is the top of the flattened picture and column 0 is its left side.
    The offset is in mm, with x to the right and y down in the picture."""
    pieces = []
    for x, y, radius in find_circles(flat):
        row = int(y // CELL)
        col = int(x // CELL)
        if piece_brightness(flat, x, y, radius) < DARK_LIGHT_SPLIT:
            colour = "dark"
        else:
            colour = "light"
        offset_x = (x - (col + 0.5) * CELL) * MM_PER_PIXEL
        offset_y = (y - (row + 0.5) * CELL) * MM_PER_PIXEL
        pieces.append({"colour": colour, "row": row, "col": col,
                       "offset_mm": (round(offset_x, 1), round(offset_y, 1))})
    return pieces


def draw_pieces(flat, pieces):
    """Mark each piece's centre and colour so you can check the result by eye."""
    picture = flat.copy()
    for piece in pieces:
        centre_x = (piece["col"] + 0.5) * CELL + piece["offset_mm"][0] / MM_PER_PIXEL
        centre_y = (piece["row"] + 0.5) * CELL + piece["offset_mm"][1] / MM_PER_PIXEL
        marker = (0, 0, 255) if piece["colour"] == "dark" else (255, 0, 0)
        cv2.circle(picture, (round(centre_x), round(centre_y)), 6, marker, -1)
    return picture


if __name__ == "__main__":
    import sys
    image = cv2.imread(sys.argv[1])
    corners = find_corners(image)
    if corners is None:
        print("Couldn't find the board")
    else:
        flat = top_down(image, corners)
        pieces = find_pieces(flat)
        for piece in pieces:
            print(piece)
        cv2.imshow("pieces", draw_pieces(flat, pieces))
        cv2.waitKey(0)
