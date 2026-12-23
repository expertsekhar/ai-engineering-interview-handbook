# Validation record

The companion repository was locally retested on 23 December 2026 against the proofread manuscript.

- **88/88 entry points passed:** 50 labs and 38 additional examples/tests.
- All 88 stdout transcripts matched the corresponding final manuscript test run.
- Two MCP server helpers are exercised through their client entry points; they are not standalone tests.
- All exercises run without API credentials or paid inference, using synthetic fixtures or bundled data.

Environment: Python 3.12.16; `requirements.txt` records the tested package versions. The suite was executed from the companion repository root using:

```bash
python run_all.py --workers 4 --report results.json
```

This is a local functional verification, not a cross-platform compatibility, security, performance, or production-readiness certification. Hardware, OS, and dependency differences may affect execution. Keep the pinned environment and use the individual entry points or the runner for troubleshooting.
