# Internal Check-in System (Gemini Context)

This project is a Face Recognition-based internal check-in system designed to work with security cameras for employee verification and integration with internal company systems.

## Project Overview

- **Goal:** Facilitate employee check-ins using real-time face detection, liveness check, and embedding comparison.
- **Architecture:** Follows a **Pipeline Architecture**:
  `Camera -> Face Detection -> Alignment -> Liveness Check -> Embedding -> Recognition -> Check-in Service`
- **Main Technologies:**
  - **Runtime:** Python 3.x
  - **Inference Engine:** ONNXRuntime
  - **Models:**
    - Detection: **SCRFD 500M** (`models/scrfd_500m_bnkps.onnx`)
    - Liveness: **MiniFASNetV2** (`models/MiniFASNetV2.onnx`)
    - Embedding: **MobileFaceNet** (`models/w600k_mbf.onnx`)
  - **Libraries:** OpenCV (CV), FAISS (Vector search), NumPy, PyYAML.

## Directory Structure

- `app/`: Core application logic.
  - `ai/`: Inference wrappers for liveness and embedding.
  - `capture/`: Camera and frame buffer services.
  - `configs/`: Configuration management (`setting.py`, `config.yaml`).
  - `core/`: ONNX wrappers and base types.
  - `vision/`: Computer Vision (Detector, Aligner).
  - `pipeline/`: Integration layer (`face_pipeline.py`).
  - `recognition/`: Vector DB (FAISS) and matcher.
  - `services/`: Business logic (Check-in, Enrollment, Anti-spam).
  - `ui/`: Graphical User Interface.
- `models/`: ONNX model files.
- `data/`: Storage for embeddings, logs, and FAISS index.
- `docs/`: Design documentation and research.
- `tasks/`: Task tracking and progress.

## Building and Running

### Setup

1.  **Virtual Environment**:
    - Windows: `& .\.icienv\Scripts\Activate.ps1`
    - Linux/Mac: `source ./.icienv/Scripts/activate`
2.  **Dependencies**: `pip install -r requirements.txt`

### Running

- (TODO) The project is currently a skeleton; entry points like `app/ui/gui.py` are being developed.

## Agent Workflow & Development Mandates

All AI agents working on this project MUST adhere to the following principles from `Agent.md`:

1.  **Plan First**: Enter planning mode for any task with 3+ steps or architectural impact. Write detailed specs before implementing.
2.  **Subagent Strategy**: Use subagents for research, exploration, and parallel analysis to keep the main context clean.
3.  **Self-Improvement Loop**: Update `tasks/lessons.md` after any user correction or fixed bug.
4.  **Verification**: Never mark a task as complete without proof of work (running tests, logs, or side-by-side comparison).
5.  **Elegance**: For non-trivial changes, pause and ask if there's a more elegant implementation.
6.  **Development Order**:
    1. Camera -> 2. Detector -> 3. Aligner -> 4. Embedder -> 5. Embedding DB -> 6. Pipeline -> 7. Enrollment -> 8. Check-in -> 9. FAISS -> 10. API.

## Key Files

- `docs/Skeleton Project.md`: Detailed architectural developer guide.
- `Agent.md`: Core workflow and coordination instructions.
- `app/configs/setting.py`: Configuration loading system.

## User rule

1. Keep all project code in English, while using Vietnamese in conversations and documentation files within @./docs/
2. Always carefully read the documentation in the @./docs/ directory and follow the requirements in the @./Agent.md file. When using a skill, read the @./skills/GUIDE.md file first and choose the appropriate skill to use.
3. Proactively evaluate the current source code before making modification decisions to minimize conflicts.
