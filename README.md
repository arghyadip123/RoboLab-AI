# RoboLab AI — Engineering & Simulation Workspace

A local full-stack platform for interactive 3D robotics, graph-search visualization, virtual electronics, drone navigation, computer-vision marker tracking and measured simulation performance.

![RoboLab AI v3.0 robotics workspace](preview.png)

## Features

| Module | Capability |
|---|---|
| Robotics simulator | Perspective 3D arena, editable obstacles, target selection, manual controls, virtual distance sensors and autonomous navigation |
| Robot programming | Bounded command interpreter with loops, conditional sensor reads and validation |
| Electronics lab | Three preset circuit models, idealized current/voltage and Arduino C++ reference sketches |
| Drone flight lab | Kinematic flight controls, altitude, obstacles, energy and landing mission |
| Vision control | Optional local webcam color-marker segmentation and robot commands |
| Algorithm visualizer | Animated exploration and route traces for A*, Dijkstra, BFS and DFS; selectable scenarios and four-way benchmark |
| Simulation testing lab | 25 deterministic engine checks covering routes, unreachable targets, sensors, boundaries and circuits |
| Simulation analytics | Recorded navigation distance, blocked moves, autonomous target rate, route efficiency and benchmark exploration metrics |
| Performance reports | Filtered telemetry history and CSV/JSON downloads; up to 200 records per account or guest workspace |
| Local accounts | Operator and administrator access, SQLite persistence and administrator reports |

## Quick start

Install Python 3.10+ and open a terminal in the repository directory. Run the commands separately:

```powershell
python -m pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:8000 in Chrome or Edge. Alternatively run `start_windows.bat`. Initial dependency installation requires internet access. The application itself uses no paid API or external assets.

Guest telemetry is stored locally in the browser. Register or sign in to sync records with the local server. Operator accounts require a password of at least eight characters. Administrator registration requires the setup key printed by the launcher; keep it private. The optional environment variable `ROBOLAB_TEACHER_KEY` sets a persistent administrator key. Existing account roles and legacy API fields are retained for compatibility with local data.

## Engineering workflow

1. In **Robotics simulator**, choose a map, place obstacles and run a navigation algorithm or command program.
2. Open **Algorithm visualizer**, choose a scenario and animate the search trace. Compare all four algorithms on identical scenarios.
3. In **Simulation testing lab**, execute the deterministic regression checks.
4. Review measured results in **Simulation analytics** and export filtered records from **Performance reports**.

### Metrics

- **Distance:** successful forward grid moves multiplied by 10 simulated centimeters; includes recorded autonomous and program runs only.
- **Collisions:** prevented forward moves during recorded runs, not physical impacts.
- **Target rate:** fraction of recorded autonomous attempts that reached the target, including stopped and unreachable attempts in the denominator.
- **Route efficiency:** shortest BFS route length divided by actual distance in grid moves for reached autonomous runs (100% if already at target).
- **Benchmark duration:** mean browser planning time over 50 executions, excluding rendering and animation; small timings may round to zero.
- **Explored cells:** distinct visited grid cells. DFS need not produce a shortest route; A*, Dijkstra and BFS do for this unit-cost grid.
- Reports retain the latest 200 events; analytics summarize retained history rather than lifetime totals. Manual control and webcam moves are not included in run telemetry.

## Technology stack

| Layer | Technology |
|---|---|
| Interface | HTML5, CSS3, JavaScript ES modules |
| Rendering | Canvas perspective projection of 3D coordinates |
| Search | A*, Dijkstra, BFS, DFS |
| Backend | Python, FastAPI, Uvicorn |
| Persistence | SQLite, localStorage |
| Vision | Browser camera API and color segmentation |
| Testing | Node.js test runner, Python unittest and FastAPI TestClient |

## Architecture

```text
Browser UI
  ├── engine.js            Search, sensors, commands and circuits
  ├── scene.js             3D projection and rendering
  ├── engineering-core.js  Benchmark, validation and report logic
  ├── engineering.js       Engineering interface and telemetry
  └── main.js              Simulation controls and API integration
         │ HTTP JSON / session cookie
         ▼
FastAPI + Uvicorn
  └── SQLite: users, sessions, workspace telemetry
```

Passwords are stored as salted PBKDF2 hashes; session tokens are hashed in SQLite. The server binds to localhost by default.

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

Commands: forward, left, right, wait, repeat N, if front|left|right <|>|<=|>=|== N, else, end. One command per line; // starts a comment. Loop nesting and operations are bounded.

## Tests

Node.js 18+ is needed only for JavaScript tests.

```bash
npm test
python -m pip install httpx
python -m unittest discover -s tests -p "*_test.py"
```

The automated tests cover search correctness, invalid/unreachable endpoints, sensor behavior, programming, circuits, benchmark measurements, telemetry summaries, CSV serialization, authentication, authorization and persistence. The built-in testing lab uses the same engine functions. The v3.0 frontend was exercised in Chromium with the published modules loaded inline; the autonomous route, drone landing, 25 validation checks, benchmarks and CSV/JSON downloads completed. This browser check did not verify live backend synchronization or webcam marker tracking. Run end-to-end checks locally before deployment.

## Screenshot gallery

The following images show the v3.0 workspace during actual demonstrations.

### Autonomous navigation

Target reached in 14 grid moves with zero blocked moves in the default scenario.

![Autonomous navigation](screenshots/autonomous-navigation.png)

### Electronics lab

Virtual push-button LED and measured idealized circuit values.

![Electronics lab](screenshots/electronics-lab.png)

### Drone flight lab

Completed landing mission with flight telemetry.

![Drone simulator](screenshots/drone-simulator.png)

### Vision control

Live webcam preview on a local installation. Robot control is disabled in this capture; no marker is detected.

![Vision control](screenshots/vision-control.png)

### Algorithm visualizer

Search exploration, route trace and four-algorithm benchmark.

![Algorithm visualizer](screenshots/algorithm-visualizer.png)

### Simulation testing lab

The deterministic validation suite reports 25 of 25 checks passed.

![Simulation testing](screenshots/simulation-testing.png)

### Simulation analytics

Recorded navigation metrics and latest benchmark results.

![Simulation analytics](screenshots/simulation-analytics.png)

### Performance reports

Recorded simulation events with CSV and JSON export controls.

![Performance reports](screenshots/performance-reports.png)

## Project structure

```text
RoboLab-AI/
├── app/main.py
├── static/
│   ├── index.html
│   ├── style.css
│   ├── engine.js
│   ├── scene.js
│   ├── engineering-core.js
│   ├── engineering.js
│   └── main.js
├── tests/
│   ├── engine.test.js
│   ├── engineering.test.js
│   └── api_test.py
├── screenshots/          # Module demonstrations
├── preview.png
├── .gitignore
├── package.json
├── requirements.txt
├── run.py
├── start_windows.bat
└── README.md
```

The database is created under the ignored data/ directory. Do not commit account data or setup keys.

## Scope and limitations

- The robot and drone use idealized grid/kinematic models, not a rigid-body or aerodynamic physics engine.
- Electronics are preset circuit models, not a general circuit simulator or Arduino compiler.
- Vision is color-based marker tracking, not trained gesture recognition.
- Telemetry is client-reported; intended for local experimentation, not safety certification.
- Designed for a trusted local environment. Public hosting requires HTTPS, secure cookies, rate limits, hardened authorization and deployment tests.
