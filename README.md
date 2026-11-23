# Panda Plays Checker

The goal of this project is to integrate OpenCV with Franka Panda, such that it can play checkers with human; Human only needs to play the game (following the rules or not), and the robot should be able to game with the human, or tells if the human has cheated or not.

# Environment Setup

On Lab PC:
```bash
conda activate csc376
```

On your own machine:
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip isntall -U pip

git clone https://github.com/jbkahrs/robotics-toolbox-python-csc376.git

cd robotics-toolbox-python-csc376/rtb-data
python3 -m pip install -e .

cd robotics-toolbox-python-csc376/
python3 -m pip install -e ".[swift]"

cd robotics-toolbox-python-csc376/robot-interface
python3 -m pip install -e ".[planning]"

# install server (not required)
cd robotics-toolbox-python-csc376/robot-interface/server
python3 -m pip install -e .
```

Verify if the python works by running `testing_examples/sim_or_real_trajectory_with_wrapper.py`

If you're running it on your own machine, toggle `run_on_real` to `False`, otherwise leave it to `True` for it to run on the lab machine

