# Third-Party Notices

Panda Plays Checkers is licensed under the GNU General Public License,
version 3 or later. See [LICENSE](LICENSE) for the full text.

This file lists the third-party software used by the project and reproduces
the notices required by their licenses. It does not replace the upstream
license texts.

## Direct dependencies

| Package | License | Upstream |
|---|---|---|
| py-draughts | GPL-3.0-or-later | https://github.com/miskibin/py-draughts |
| csc376-franky | MIT (see NOTICE below) | https://github.com/jbkahrs/robotics-toolbox-python-csc376 |
| roboticstoolbox-python | MIT | https://github.com/petercorke/robotics-toolbox-python |
| rtb-data | MIT | https://github.com/petercorke/robotics-toolbox-python |
| opencv-python | MIT wrapper; Apache-2.0 OpenCV | https://github.com/opencv/opencv-python |
| pyrealsense2 | Apache-2.0 | https://github.com/realsenseai/librealsense |

## Transitive runtime dependencies

These packages are installed automatically by `pip` and carry their own
license metadata in their distributions.

| Package | License | Upstream |
|---|---|---|
| numpy | BSD-3-Clause | https://numpy.org |
| scipy | BSD-3-Clause | https://scipy.org |
| matplotlib | PSF-based / BSD-compatible | https://matplotlib.org |
| spatialmath-python | MIT | https://github.com/rai-opensource/spatialmath-python |
| spatialgeometry | MIT | https://github.com/jhavl/spatialgeometry |
| swift-sim | MIT | https://github.com/jhavl/swift |
| ruckig | MIT | https://github.com/pantor/ruckig |
| ansitable | MIT | https://github.com/petercorke/ansitable |
| pgraph-python | MIT | https://github.com/petercorke/pgraph-python |
| robot_descriptions | Apache-2.0 | https://github.com/robot-descriptions/robot_descriptions.py |

## MIT-licensed components

The following components are used under the MIT License. The copyright
lines below apply to their respective components.

- **csc376-franky** — Copyright (c) 2026 The CSC376 robot interface authors
- **roboticstoolbox-python** — Copyright (c) 2020 jhavl
- **rtb-data** — Copyright (c) Peter Corke
- **swift-sim** — Copyright (c) 2020 jhavl
- **spatialmath-python** — Copyright (c) 2020 Peter Corke
- **spatialgeometry** — Copyright (c) 2021 Jesse Haviland
- **ruckig** — Copyright (c) 2021 Lars Berscheid
- **ansitable** — Copyright (c) 2020 Peter Corke
- **pgraph-python** — Copyright (c) 2020 Peter Corke
- **opencv-python** — Copyright (c) Olli-Pekka Heinisuo

### MIT License text

```text
MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Apache-2.0 components

- **pyrealsense2** — Intel RealSense SDK, Apache-2.0
- **OpenCV** — the OpenCV library bundled inside `opencv-python`, Apache-2.0
- **robot_descriptions** — Apache-2.0

The full Apache License 2.0 text is available at
https://www.apache.org/licenses/LICENSE-2.0.

Where an upstream project provides a `NOTICE` file, that notice is
reproduced below.

## GPL-3.0-or-later component

- **py-draughts** — Copyright (C) 2023-2023 Michał Skibiński

`py-draughts` is free software licensed under the GNU General Public
License, version 3 or later. The full GPL text is in [LICENSE](LICENSE).
The upstream source is https://github.com/miskibin/py-draughts.

## BSD-licensed components

- **numpy** — Copyright (c) 2005-2025, NumPy Developers.
  BSD-3-Clause, with some bundled components under 0BSD, MIT, Zlib, and CC0-1.0.
- **scipy** — Copyright (c) 2001-2002 Enthought, Inc.; 2003-2025 SciPy Developers.
  BSD-3-Clause.
- **matplotlib** — PSF-based matplotlib license, BSD-compatible.

The full license texts are available from the upstream projects linked above.

## csc376-franky NOTICE

The following notice is reproduced from `csc376-franky`:

```text
CSC376 robot interface

This folder is released under the MIT License (see LICENSE), except for the
parts listed below, which come from other projects.

libfranka
---------
server/src/motion_generator.cpp and
server/include/csc376_franky/motion_generator.hpp are a port of the
MotionGenerator in libfranka's examples/examples_common.cpp and
examples/examples_common.h (https://github.com/frankaemika/libfranka).

    Copyright (c) 2017 Franka Emika GmbH
    Licensed under the Apache License, Version 2.0:
    https://www.apache.org/licenses/LICENSE-2.0

Changes from the original: Eigen is replaced by plain arrays, and the generator
is evaluated as a function of time instead of being called as a libfranka
motion generator.

radiang/csc376
--------------
The joint impedance gains, the collision thresholds and the trajectory checks
of the robot server come from the joint trajectory controller in
https://github.com/radiang/csc376, used and adapted here with its author's
permission.

franky_toolbox_bridge
---------------------
csc376_franky/motion_generator.py and csc376_franky/visualizer.py are based on
Patrick Yao's franky_toolbox_bridge (GitHub: Patrick15Yao), which is no longer
online.
```
