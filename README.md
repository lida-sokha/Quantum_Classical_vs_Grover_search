# Quantum Search and Performance Analysis System Using Grover's Algorithm

An interactive Streamlit dashboard that runs classical search methods and
Grover's quantum search on the same search space and the same targets, shows
how each one works, and compares their performance.

## Features
- Three-step flow with a clickable stepper: **Setup Classical**, **Setup Grover**, **Results**
- Shared configuration: search space size (N = 2^n), one or more target items
- Four classical methods: linear, reverse linear, random search (no repeats),
  random guessing (repeats allowed), each with a step-by-step trace
- Grover's Algorithm in Qiskit: Hadamard, oracle, diffusion, measurement
- Adjustable Grover iterations and shots, with the theoretical optimum shown
- Depolarizing noise simulation with a choice of noisy gates (U and CX)
- Circuit view with noise boxes showing where errors are applied
- Classical vs Grover comparison: queries, success probability, scaling

## Tech stack
Python, Qiskit, Qiskit Aer, Streamlit, NumPy, Pandas, Matplotlib

## Project structure
```
Quantum_Classical_vs_Grover_search/
├── app.py                    # page layout, stepper and page routing
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml           # theme colors
├── core/                     # the algorithms
│   ├── classical.py          # classical search methods and query formulas
│   ├── grover.py             # Grover circuit, iterations, ideal success
│   ├── noise.py              # noise model and noisy simulation
│   └── analysis.py           # analysis helpers
└── ui/                       # everything the user sees
    ├── __init__.py
    ├── config.py             # colors, noise levels, noisy gate options
    ├── models.py             # Settings container shared between pages
    ├── styles.py             # global CSS, hero banner, stepper, callouts
    ├── classical_panel.py    # Step 1 form: search space, targets, classical method
    ├── grover_panel.py       # Step 2 form: shots, iterations, noise, noisy gates
    ├── grover_cache.py       # cached calls into core/ (grover_probs, grover_trace)
    ├── results_panel.py      # Step 3: summary, Classical, Grover, Circuit, Comparison tabs
    ├── plots.py              # chart drawing helpers
    ├── pages/                # one small file per step
    │   ├── setup_page.py
    │   ├── grover_setup_page.py
    │   └── results_page.py
    └── tabs/                 # earlier per-tab modules
        ├── __init__.py
        ├── side_by_side.py
        ├── grover_steps.py
        ├── noise_tab.py
        ├── scaling_tab.py
        └── summary_tab.py
```

## Installation
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run
```powershell
streamlit run app.py
```
Then open http://localhost:8501

## How to use
1. **Setup Classical:** choose the number of qubits, the target item(s) and a classical search method.
2. **Setup Grover:** choose shots, Grover iterations, the noise level and which gates are noisy.
3. **Results:** compare the two searches. Click any step in the stepper to go back and change settings.

## How queries are counted
- Classical: 1 item checked = 1 query
- Grover: 1 oracle application = 1 query (one per iteration)
- Only query complexity and success probability are compared. Simulation run
  time is not used as evidence of quantum speedup.

## Noise model
- Depolarizing error added after each selected gate type (U or CX)
- The circuit is transpiled into U and CX gates before the noisy simulation
- Measurement error is not modeled, and every qubit gets the same error rate

## Limitations
- Uses simulation, not real quantum hardware
- Small search spaces only (n <= 8) because of simulation cost
- Only a basic depolarizing noise model
- Covers Grover's Algorithm only

## AI Declaration
ChatGPT was used in this project for the following purposes:
- Suggesting improvements to the structure and organization of the code
- Explaining error messages and helping with debugging
- Debugging errors in the Qiskit noise model and Streamlit state handling

All AI-assisted output was reviewed, tested and edited by Group 4, who are
responsible for the final submission.

## Author
Group 4, Quantum Computing, 2026