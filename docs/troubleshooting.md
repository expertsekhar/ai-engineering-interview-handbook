# Troubleshooting

- If dependency installation fails, confirm that the active interpreter is Python 3.11 or newer (3.12 is recommended). Use a clean virtual environment and pip matching that interpreter.
- Run from the repository root using the harness or run a specific script by its relative path. The harness sets each child's working directory so companion imports and MCP helpers resolve correctly.
- Install the pinned requirements for NumPy, SciPy, pandas, scikit-learn and the legacy MCP SDK. Some platforms may need wheels or native build prerequisites.
- Run without `python -O`; assertions are part of the teaching checks.
- L32 and L33 each start their own local child process. Run the client files only; the server scripts wait for protocol messages and are not standalone tests.
- If an exercise exceeds the default 90-second per-script timeout on your hardware, use `python run_all.py --timeout 180 --lab Lxx` with the appropriate lab ID.
- Results can vary slightly between operating systems and numerical backends. Inspect failed assertions and numerical tolerance rather than assuming a displayed value is exact on every platform.
- No keys or paid model calls are expected. Do not supply real credentials or real confidential data to these examples.
