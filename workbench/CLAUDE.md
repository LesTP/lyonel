# Geometric Abstraction Workbench

## Framework
This project follows the From Idea to Code governance framework.

## Always Loaded
- @PROJECT.md — scope, audience, constraints
- @ARCHITECTURE.md — component spec, data flow, API contracts
- @GOVERNANCE.md — development process reference

## Load for Current Module
Single-module project. Load:
- DEVPLAN.md — current status, phase plan, cold start summary
- DEVLOG.md — history (load when debugging or reviewing)

## Available Modules
- workbench (single module — this project)

## Project-Specific Notes

### Language & Framework
- Python 3.10+, PySide6
- Dependencies: scikit-image, opencv-python-headless, numpy, PySide6

### File Structure
```
workbench/
  main.py              # Entry point, MainWindow, toolbar, worker thread
  pipeline.py          # 4-stage pipeline with caching + stage visualization
  color_science.py     # sRGB ↔ OKLAB ↔ OKLCH, chroma compression, palette matching
  palettes.py          # 5 named palette definitions
  widgets.py           # ParameterPanel (collapsible groups), ImageViewer (tabbed)
  requirements.txt     # pip dependencies
```

### Commands
```
# Install dependencies
pip install -r requirements.txt

# Run the workbench
python main.py
```

### Key Patterns
- Pipeline stages cache their output. Changing a parameter invalidates only that stage + downstream.
- Parameters dataclass uses stage annotations so the UI knows which stage to invalidate.
- QPainter renders all visualizations (no OpenGL).
- Worker thread (QThread) runs pipeline processing; UI stays responsive.
- 250ms debounce after last parameter change before re-processing.

## Automation
Running at Continuous autonomy. One step per loop iteration.
Commit per step. Decide and log — do not wait for human approval.

### Each Iteration
1. Read this file and follow `@` references to load PROJECT, ARCHITECTURE,
   and GOVERNANCE
2. Single-module project — load DEVPLAN.md and DEVLOG.md directly
3. Determine current state from DEVPLAN's Current Status section
4. Execute the next action — exactly one of:
   - **No active phase:** Run /phase-plan. Create or update DEVPLAN.
     Commit. Exit.
   - **Phase in progress:** Pick the next step from DEVPLAN. Execute
     it (Discuss → Code/Debug → Verify). Update DEVLOG. Commit. Exit.
   - **All steps complete:** Run /phase-review. Log decisions to
     DECISIONS.md. Exit.
   - **Review fixes done:** Run /phase-complete. Full doc update,
     contract propagation, DEVPLAN cleanup. Commit. Exit.
5. Output exit signal as the final two lines:
   ```
   LOOP_SIGNAL: CONTINUE
   REASON: [one line — what was done]
   ```

### Hard Stops (exit with ESCALATE)
- 3 consecutive failures on the same problem
- Work regime shifts to Refine or Explore
- Scope needs to expand beyond the defined phase
- Phase completion (human audits before next phase)
- All modules complete
