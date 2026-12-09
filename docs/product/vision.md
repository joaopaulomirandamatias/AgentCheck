# Product vision
## Problem
Teams deploying tool-using AI agents cannot establish from text-only evaluations whether tool calls, authorization, human approvals and observable effects respect organizational policy. Manual reviews are expensive and regression-prone.
## Target users
Primary: small AI engineering teams using MCP in development and CI. Buyer: engineering/security lead. Secondary: regulated organizations and research laboratories after validation.
## Job to be done
Before merging an agent change, run a repeatable suite against a controlled environment and obtain an actionable verdict with evidence tied to policy, scenario and version.
## Differentiation hypothesis
Policy-to-trace assertions, explicit distinction between attempted and executed actions, reproducible test fixtures and conservative verdicts. Not a claim of uniqueness. Compare against existing tools before expanding.
## Journey
Create policy -> validate configuration -> select test fixture -> run local agent against simulated tools -> inspect evidence -> fix -> rerun -> use CI gate.
## Non-goals
No general pentesting, unrestricted code execution, production agent proxy, certification, enterprise IAM, autonomous exploit chains, marketplace or industrial control in MVP.
## Success gates
Five external developer interviews; three independent trial users; at least one repeat CI use; measurable detection of seeded control violations with benign-task preservation. These are targets, not achieved results.
