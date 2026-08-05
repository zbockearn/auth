# Math AI Solver

A production-quality Gradio application that solves mathematics step by step using a **SymPy-first verification workflow** and **Groq GPT OSS 120B** for natural-language explanations.

## Beginner Windows Setup

Windows 10 and Windows 11 users do not need terminal commands:

1. Double-click `install.bat`.
2. Open the generated `.env` file and add your Groq API key after `GROQ_API_KEY=`.
3. Double-click `run.bat`.

The installer checks for Python, creates a `venv` virtual environment, upgrades pip, installs dependencies from `requirements.txt`, creates `.env` when needed, shows progress messages, and pauses if an error occurs.

`run.bat` activates the virtual environment, verifies required dependencies, starts `python app.py`, and opens `http://127.0.0.1:7860` automatically if the browser does not open on its own.

`update.bat` activates `venv`, upgrades pip, upgrades installed packages, and reinstalls/upgrades packages from `requirements.txt`.

## Features

- SymPy-first solving for verified symbolic answers
- Groq-powered explanations that are instructed **not to recalculate** verified results
- AI fallback when SymPy cannot verify a problem
- Markdown and LaTeX rendering
- Modern responsive Gradio UI with dark-friendly styling
- Solve, clear, copy-output, examples, loading spinner, status indicator, and session question history
- Environment-based configuration with `python-dotenv`
- Modular Python package layout with type hints, docstrings, logging, and reusable components

## Supported Operations

Math AI Solver can detect and route common requests including:

- Solve equations
- Simplify, expand, and factor expressions
- Differentiate and integrate
- Limits and series
- Matrices, determinants, inverses, eigenvalues, and eigenvectors
- Trigonometry, logarithms, roots, and complex-number expressions supported by SymPy parsing

## Project Structure

```text
math_ai/
├── app.py
├── install.bat
├── run.bat
├── update.bat
├── requirements.txt
├── .env.example
├── README.md
├── core/
│   ├── solver.py
│   ├── ai.py
│   ├── formatter.py
│   ├── prompts.py
│   └── utils.py
└── assets/
```

## Manual Installation

From the repository root:

```bash
cd math_ai
python3.10 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

If your system default Python is already 3.10 or newer, `python -m venv venv` is also fine.

## Configure Groq

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and set your Groq credentials:

```env
GROQ_API_KEY=your_real_groq_api_key
MODEL_NAME=openai/gpt-oss-120b
```

The app never hardcodes or commits API keys. `MODEL_NAME` is optional and defaults to `openai/gpt-oss-120b`. The legacy `GROQ_MODEL` variable is also accepted for compatibility.

## Run Manually

```bash
cd math_ai
source venv/bin/activate
python app.py
```

Open the local Gradio URL printed in your terminal if your browser does not open automatically.

## Example Questions

```text
solve x²+5x+6=0
integrate x²+5x
differentiate sin(x)
factor x²−9
expand (x+2)^3
determinant Matrix([[1, 2], [3, 4]])
inverse Matrix([[1, 2], [3, 4]])
series sin(x)
```

## How the Solver Works

1. The user enters a math question.
2. The app detects the operation.
3. SymPy attempts to solve the problem first.
4. If SymPy succeeds, the result is treated as verified.
5. Groq receives only an explanation request containing the original question and verified answer.
6. If SymPy cannot solve or verify the problem, Groq is used as a fallback and the UI displays a warning that the answer is AI generated.

## Error Handling

The app handles:

- Empty input
- Invalid expressions
- SymPy parsing or solving errors
- Missing API keys
- Groq API failures
- Network errors
- Unexpected application errors

When Groq is unavailable but SymPy succeeds, the app still displays the verified SymPy result with a graceful warning.
