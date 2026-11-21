"""Step through a folder of saved photos as if the camera were watching a game.

    python replay_photos.py                     the start of the game in the saved photos
    python replay_photos.py photos/game2        any folder of photos, one taken after each move

Each photo is one moment of the game, in the order the photos were taken.
The program looks at it exactly as it would look at the live camera, and says what it sees.
    n   next photo
    b   back one photo
    q   quit
"""
import copy
import sys
from pathlib import Path

import cv2
import numpy as np

from board_state import STILL_FRAMES
from live_check import annotate
from watch_game import GameWatcher

KEYS = "n = next photo    b = back    q = quit"

# The start of the game in the saved photos: a hand over the board, the start position twice,
# then the human playing 11-16 and the robot answering 23-19.
DEMO = ["20261118_183746.png", "20261118_183747.png", "20261118_183809.png",
        "20261118_183859.png", "20261118_183908.png"]


def show_photo(photo, number, total, watcher, messages):
    """The photo with the board outline, and a panel underneath saying what the program made of it."""
    image = cv2.imread(str(photo))
    camera_view, _ = annotate(image)
    lines = [f"Photo {number} of {total}:  {photo.name}"]
    if messages:
        lines += ["The program says:  " + message for message in messages]
    else:
        lines += ["Nothing new in this photo.  Still:  " + watcher.status]
    lines += ["", KEYS]
    panel = np.zeros((40 * len(lines) + 20, camera_view.shape[1], 3), np.uint8)
    for i, line in enumerate(lines):
        cv2.putText(panel, line, (20, 40 + 40 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
    cv2.imshow("replay", np.vstack([camera_view, panel]))


def look_at_photo(watcher, photo):
    """A copy of the watcher after looking at this photo, and what it said.
    The photo is shown long enough to count as the board holding still, like a second of live video."""
    watcher = copy.deepcopy(watcher)
    image = cv2.imread(str(photo))
    messages = []
    for _ in range(2 * STILL_FRAMES):
        message = watcher.look(image)
        if message is not None:
            messages.append(message)
    return watcher, messages


def main():
    if len(sys.argv) > 1:
        photos = sorted(Path(sys.argv[1]).expanduser().glob("*.png"))
    else:
        photos = [Path(__file__).parent / "photos" / name for name in DEMO]
    if not photos:
        print("No .png photos in that folder.")
        return
    print(__doc__)

    # after[i] is the watcher once it has seen photos 0 to i, and said[i] is what it said at photo i.
    after = []
    said = []
    current = 0
    while True:
        while len(after) <= current:
            before = after[-1] if after else GameWatcher()
            watcher, messages = look_at_photo(before, photos[len(after)])
            after.append(watcher)
            said.append(messages)
            for message in messages:
                print(f"photo {len(after)}: {message}")
        show_photo(photos[current], current + 1, len(photos), after[current], said[current])

        key = cv2.waitKey(0)
        if key == ord("q"):
            break
        if key == ord("n") and current < len(photos) - 1:
            current = current + 1
        if key == ord("b") and current > 0:
            current = current - 1

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
