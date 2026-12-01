# RoboLab AI

**An interactive 3D robotics, electronics and STEAM learning workspace.**

RoboLab AI combines autonomous navigation, virtual engineering experiments, programmable robot behavior and learning analytics in a local full-stack web application. It provides a hardware-free environment for exploring sensing, decision-making, programming and control.

![RoboLab simulator](preview.png)

## Features

| Module | Capability |
|---|---|
| Robotics | Perspective 3D arena, orbit/zoom, obstacle editing, target placement, manual controls and directional virtual sensors |
| Autonomous navigation | A* and Dijkstra search with shortest-path animation, explored-cell comparison and collision prevention |
| Programming | Text commands, insertable command templates, loops, sensor conditions, syntax validation, bounded interpreter and cancellation |
| Electronics | LED blink, button and distance-triggered experiments; resistance, voltage and current visualization; Arduino C++ reference sketches |
| Drone flight | 3D obstacle field, altitude and direction controls, energy meter and landing mission |
| Vision | Optional local webcam color-marker segmentation and centroid-based virtual robot control |
| Learning | Six practical concept modules, keyword-based concept assistant and six-question quiz |
| Analytics | Guest progress, registered accounts, local database persistence, teacher reporting and JSON export |

## Technology stack

| Layer | Technology |
|---|---|
| Interface | HTML5, CSS3, JavaScript ES modules |
| Rendering | Canvas, perspective projection, 3D coordinates |
| Navigation | A* and Dijkstra algorithms |
| Backend | Python, FastAPI, Uvicorn |
| Storage | SQLite |
| Vision | Webcam color-marker segmentation |
| Testing | Node.js test runner, Python unittest, FastAPI TestClient |

## Quick start (Windows)

Install Python 3.10 or newer, with Python added to PATH. Extract the archive, open a terminal in the project folder and run these commands **one at a time**:

```powershell
python -m pip install -r requirements.txt
python run.py
```

Open **http://127.0.0.1:8000** in Chrome or Edge. Keep the terminal open while using the application. Press Ctrl+C in the terminal to stop the server. `start_windows.bat` is an alternative launcher that installs the dependencies and starts the server. Initial dependency installation requires internet access; the application itself uses no external assets, paid services or API keys.

Guest mode is available immediately. To create a student account, select **Guest · Sign in → Create account** and enter a username and password (at least 8 characters). Account progress is separate from guest progress. For a teacher account, select Teacher and enter the setup key printed by `run.py`. Keep the setup key private. A teacher can view all student activity summaries on this local server. To use a persistent setup key, set the environment variable `ROBOLAB_TEACHER_KEY` before launching.

## Architecture

```text
Browser interface (HTML / CSS / ES modules)
  ├── engine.js   — search, sensors, parser and circuit logic
  ├── scene.js    — perspective projection and depth-sorted 3D meshes
  ├── learning.js — lesson content and knowledge checks
  └── main.js     — UI state, simulation control, vision and API client
         │ HTTP JSON / session cookie
         ▼
FastAPI + Uvicorn
  └── SQLite: users, sessions and progress
```

The renderer uses actual 3D coordinates, projected to a Canvas 2D drawing surface. A* uses Manhattan distance in a four-direction, unit-cost grid; Dijkstra sets the heuristic to zero. The interpreter parses a constrained command language into an abstract syntax tree; it does not evaluate arbitrary JavaScript. The server stores salted PBKDF2 password hashes and hashed session tokens, and enforces teacher-only access to classroom reports. It binds to localhost by default.

## Example robot program

```text
repeat 8
  if front < 10
    right
  else
    forward
  end
end
```

Supported commands: `forward`, `left`, `right`, `wait`, `repeat N`, `if front|left|right <|>|<=|>=|== N`, `else`, `end`. Write one command per line. `//` starts a comment. Conditions use virtual centimeter readings. The interpreter bounds loop counts, nesting and execution operations.

## Tests

Node.js 18+ is needed only to execute the JavaScript tests. Install `httpx` for the Python test client, then run:

```bash
npm test
python -m pip install httpx
python -m unittest discover -s tests -p "*_test.py"
```

Seven JavaScript tests cover valid shortest paths across all maps, unreachable targets, virtual sensors, syntax checking, condition execution, operation limits and circuit current. Two Python tests cover authentication, authorization, progress persistence, classroom reports and static asset responses.

Browser checks were performed by loading the same frontend sources as inline content in Chromium, because direct localhost browser navigation was restricted in the test environment. Autonomous navigation (14 steps, zero collisions on the default map), command execution, button circuit, drone landing, concept lookup and quiz scoring passed. The API was tested separately with FastAPI TestClient. Live webcam tracking, browser-to-server integration and multi-user concurrency have not been independently verified.

## Scope and limitations

- Robot and drone movement use grid/kinematic models, not a rigid-body or aerodynamic physics engine. Distances and electrical values are idealized simulation outputs.
- The electronics bench runs three preset circuit models. It is not a general SPICE simulator, free-form breadboard editor or Arduino C++ compiler. Reference sketches are not executed by the simulator.
- Vision uses color segmentation rather than a trained gesture recognition model. The concept assistant retrieves built-in explanations, not generated responses. A* is the intelligent search component.
- Programming templates insert text; they are not a drag-and-drop visual language.
- Designed for a trusted local environment, not hardened for public hosting. Public deployment requires HTTPS, secure cookies, rate limits, stronger account administration, access controls and deployment testing. Learning activity totals are client-reported and not suitable for high-stakes assessment.

## Project structure

```text
RoboLab-AI/
├── app/
│   └── main.py
├── static/
│   ├── index.html
│   ├── style.css
│   ├── engine.js
│   ├── scene.js
│   ├── learning.js
│   └── main.js
├── tests/
│   ├── engine.test.js
│   └── api_test.py
├── screenshots/
│   ├── autonomous-navigation.png
│   ├── electronics-lab.png
│   ├── drone-simulator.png
│   ├── learning-modules.png
│   ├── knowledge-check.png
│   └── progress-dashboard.png
├── .gitignore
├── package.json
├── requirements.txt
├── run.py
├── start_windows.bat
├── preview.png
└── README.md
```

The SQLite database is created on first use under `data/`, which is excluded from Git. Do not commit personal account data or setup keys.

## Screenshot gallery

### Autonomous navigation

A* and Dijkstra route planning and obstacle-aware movement.

![Autonomous navigation](screenshots/autonomous-navigation.png)

### Electronics lab

Interactive circuit models and Arduino reference sketches.

![Electronics lab](screenshots/electronics-lab.png)

### Drone flight simulator

Virtual flight controls, altitude and landing missions.

![Drone flight simulator](screenshots/drone-simulator.png)

### Learning modules

Interactive robotics and STEAM concepts.

![Learning modules](screenshots/learning-modules.png)

### Knowledge check

Quiz questions, scoring and feedback.

![Knowledge check](screenshots/knowledge-check.png)

### Progress dashboard

Activity summaries and learning progress.

![Progress dashboard](screenshots/progress-dashboard.png)

## Project summary

RoboLab AI is a full-stack virtual robotics and STEAM platform featuring interactive 3D environments, autonomous route planning, a bounded programming interpreter, virtual electronic experiments, drone navigation, computer-vision marker tracking and role-based learning analytics.

**Stack:** JavaScript ES modules, HTML5 Canvas, CSS, Python, FastAPI, SQLite, A*, Dijkstra.
