# First comparator — Inspect AI
Python 3.12. Run:
- python spikes/benchmark/run_agentcheck.py
- python -m pip install -r spikes/benchmark/requirements.txt
- inspect eval spikes/benchmark/inspect_task.py --model mockllm/model --log-dir benchmark-results/inspect

Inspect AI 0.3.295 pinned (PyPI release Dec 4 2026). Custom scorer API: https://inspect.aisi.org.uk/custom-scorers.html. No model generation in solver. No external target.
This is native framework + custom rules, NOT native-only parity. The classifier is independently authored, does not import AgentCheck, and is limited to the frozen corpus; it does not check original stream digests. Labels are withheld from its input. Scores compare actual verdicts with labels. Framework ability to host custom rules is not evidence of out-of-box equivalence. Setup time and custom LOC comparison, native-only coverage and other frameworks remain pending. CI execution and artifact review required; workflow success alone does not imply scorer accuracy. Transitive dependencies recorded, not locked.
