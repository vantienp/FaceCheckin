# Internal Check-in System

## Project Overview

This project is designed to facilitate the company's internal check-in system using security cameras. The system verifies employee check-ins and integrates with the company's internal systems.

## Project Structure

```
├── app/
│   ├── main.py
│   ├── config/
│   ├── core/
│   ├── capture/
│   ├── vision/
│   ├── ai/
│   ├── recognition/
│   ├── services/
│   ├── integration/
│   └── storage/
│
├── models/
│   ├── scrfd_500m_int8.onnx
│   ├── minifasnet.onnx
│   └── mobilefacenet.onnx
│
├── data/
│   ├── embeddings.pkl
│   └── logs/
│
├── scripts/
│   ├── benchmark.py
│   └── export_models.py
│
├── tests/
├── requirements.txt
└── README.md
```

## Setup Instructions

1. Clone the repository to your local machine.
2. Activate the virtual environment:
   - **Windows**: Run `& .\.icienv\Scripts\Activate.ps1` in PowerShell.
   - **Linux/Mac**: Run `source ./.icienv/Scripts/activate` in Bash.
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Contribution Guidelines

- Follow the existing project structure.
- Document your code thoroughly.
- Test your changes before committing.

## Contact

For any questions or issues, please contact the project maintainer.
