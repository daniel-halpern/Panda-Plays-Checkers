The task is a repetition of the following feedback control loop:

# Read (when its the robot's turn in the game)

When the panda is at its home position, the camera mounted on the panda will take picture of the checkerboard.

If the camera detects that the checkers has been moved, this means that the human has made a move.

Now it should check if the move is valid or not. In the case of invalid move, it should stop the game (for now)

If the move is valid, the panda will plan its next move (next step, using the API);

The panda should also compute the exact location of the pieces, one for fine adjustment to pick the checkers up, and second if two pieces are too close to each other the panda should change the gripper rotation/arrangement to pick the checker up without touching other pieces.

The above information of the checkers should be stored for next steps.

# Process

Having the exact coordinate of the checker pieces, need to compute where exactly should the end-effector move to, and its gripper rotation.

The algorithm should tell the game moves that the panda has to make, like which checker moved to where, and its "path" of moving. (for jumping over multiple opponent checkers)

# Execution

The panda adjusts its gripper arrangement to pick the checker up, and plays the move.

There are 3 cases:

## One simple jump

Take up the pieces and place it to the desired grid.

## Jump over one opponent checker

Take up the piece and place it to the desired grid.

After placing it, it should also remove the opponent's checker from the board

## Jump over multiple opponent checkers

Take up the piece, make it "jump over" multiple opponent pieces, to simulate how human plays the game, and signal the opponent which pieces has been captured.

After placing the checker, remove the captured opponent checkers from the board.

# Issues

- Where should the captured pieces move to?

- How should the "King" pieces be represented? (Flipping? Stacking?)
