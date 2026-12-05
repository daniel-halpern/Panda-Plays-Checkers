# Panda Plays Checker

The goal of this project is to integrate OpenCV with Franka Panda, such that it can play checkers with human; Human only needs to play the game (following the rules or not), and the robot should be able to game with the human, or tells if the human has cheated or not.

# Video Demo

**Double capture + promotion movement:**

[![robot movement demo](https://img.youtube.com/vi/T73Ko-5o-1k/sddefault.jpg)](https://www.youtube.com/watch?v=T73Ko-5o-1k)

**Full game rundown:**

[![full game demo](https://img.youtube.com/vi/dhHPessq1xg/sddefault.jpg)](https://www.youtube.com/watch?v=dhHPessq1xg)

# Environment Setup

## Python setup

On your own device
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -U pip

# install dependencies
pip install -e .
```

On lab machines (with conda environment)
```bash
conda activate csc376
# install the project without dependencies
pip install --no-deps -e .
# install the checker engine
pip install py-draughts
```

(optional: install server for testing purposes)
```bash
git clone https://github.com/jbkahrs/robotics-toolbox-python-csc376.git

# install server for testing (not required)
cd robotics-toolbox-python-csc376/robot-interface/server
python3 -m pip install -e .
```

## Robot task space setup

The task space is a regular csc376 franka robot desk setup. In order to run the main program, an intel real sense camera module is required. You can also choose to only run the demo programs which does not require the camera module.

The checker board supports should be printed out and setup as the following image, with respective screw mounting locations relative to the panda base:

![Board Support Setup](img/board_support_setup.png)

For the checker board, panda is the white pieces, human are the black pieces.

## Robot calibration

Since every franka robot have a different real-world offsets, and the coordinate does not fully matches the screw holes on the optical table, calibration may be required.

Before any calibration, please remove the checker board, and unscrew any screws to make sure the support pieces are free to move on the table.

Run the `calibration.py` in `testing_examples/`, and make sure the panda is interacting with the support pieces as shown in the visualizer:
```bash
python3 -m testing_examples/calibration.py --run-on-real --no-prompt
```

The calibration program should make the robot perform 3 different joint configurations, which is a representation of y, x, and z axis alignment respectively.

If the end-effector is not aligned, adjust numerical value in the `X_OFFSET`, `Y_OFFSET`, and `PICKUP_Z` variables (in `src/checker_panda/checker_robot.py`)

# Running the program

To run the program: (Requires intel real sense camera connected and real franka robot)
```bash
python3 -m checker_panda --run-on-real --no-sim --no-prompt
```

> `--no-sim` disables the visualizer, `--no-prompt` disables the real robot movement confirmation prompt

> 
> If you wish to run the program with robot movement confirmation
> ```bash
> python3 -m checker_panda --run-on-real --no-sim
> ```
> 
> If you wish to run the program with visualizer
> ```bash
> python3 -m checker_panda --run-on-real --no-prompt
> ```

The camera will only start reading the board when there are no obstructions to any side or corner of the board.

The game will not start until the checker pieces are in the correct starting positions, please move the checker pieces to the correct starting positions.

The game will happen in turns, human should move first. On the robot's turn, it will move its pieces and discard the captured pieces; On the human's turn, human should make a valid move and discard captured pieces. The GUI would remind the human when they make an invalid move or forgot to discard the captured pieces, the game will pause and wait until the human make a correct move.

When the white pieces moved to the end of the board, it should be promoted to king, which is represented by flipping the checker piece. On the robot's turn, it will automatically perform the flip.

## demos

If there is no camera attached, you can run the following demo programs that only controls the robot

### `interactive.py`
```bash
python3 testing_examples/interactive.py

# or run on real robot:
python3 testing_examples/interactive.py --run-on-real
```
(you can add `--no-sim` to disable visualizer, and `--no-prompt` to disable movement confirmation prompt when running on the real robot)

This example prompts user to enter ***chessboard coordinate*** twice: first is where to *pickup* the checker piece, second is where to place it.


### `flip.py`
```bash
python3 testing_examples/flip.py

# or run on the real robot:
python3 testing_examples/flip.py --run-on-real
```
(again, you can add `--no-sim` to disable visualizer, and `--no-prompt` to disable movement confirmation prompt)

This example prompts user to enter a ***chessboard coordinate***, it will then pick up a checker piece from that coordinate and perform a flip (king promotion in checker), then put it back from where it took it

Checkout other files in `testing_examples` to see how to interact with the `CheckerRobot` class, if you wish to build upon this project.

