# Panda Plays Checker

The goal of this project is to integrate OpenCV with Franka Panda, such that it can play checkers with human; Human only needs to play the game (following the rules or not), and the robot should be able to game with the human, or tells if the human has cheated or not.

# Environment Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip isntall -U pip

# install dependencies
git clone https://github.com/jbkahrs/robotics-toolbox-python-csc376.git

cd robotics-toolbox-python-csc376/rtb-data
python3 -m pip install -e .

cd robotics-toolbox-python-csc376/
python3 -m pip install -e ".[swift]"

cd robotics-toolbox-python-csc376/robot-interface
python3 -m pip install -e ".[planning]"

# install server for testing (not required)
cd robotics-toolbox-python-csc376/robot-interface/server
python3 -m pip install -e .

# install this project (at repo root)
python3 -m pip install -e .
```

# Running

To run the program:
```bash
python3 -m checker_panda
```

To run any demo/examples
```bash
python3 testing_examples/interactive.py
```
see how the examples imports the classes

