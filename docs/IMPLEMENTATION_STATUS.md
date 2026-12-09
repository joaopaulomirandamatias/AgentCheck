# Implementation status — checkpoint 16
Updated 2026-12-09. Experimental scope only. PR #1 foundation; draft #8 AC-09; draft #9 AC-10 stacked on #8. Main remains initialization-only. #8 consolidation head d90f7256c17685158cb391facd66780c1cfa2947 passed five applicable workflows; #9 code head 5d6a45ad4a21aaea8215d0c86cdde2db8c445ec7 passed three applicable workflows. Checkpoint #9 revision 1ac257d10ba36495c77d0a048711627b20844143 also passed three applicable workflows. AC-12 branch feat/ac12-acs-mapping adds packaged catalog and mapping CLI; exact CI pending.

| Area | State |
|---|---|
| FR-01 / AC-09 | v0.5 fixture and record JSON Schemas plus runtime cross-field checks implemented and initial CI green |
| FR-04/05 | Tool authorization/effects/temporal checks for synthetic records; full lifecycle/approval/argument controls not implemented |
| FR-09/10 | CLI exit codes, binding digests and determinism tested; signed evidence and real provenance not implemented |
| FR-03 / G1 | Historical v0.3 and resource-backed v0.5 MCP lab 20 test methods green; full agent lifecycle/provenance open |
| FR-02/06/07 | Full scope authorization, privacy and budgets incomplete |
| FR-08/11 | JSON diagnostic output exists; HTML and comparable retest bundles pending |
| G2 | 24/24 three custom-rule comparators; native-only/AGT/independent validation open |
| AC-12 | All 16 diagnostic IDs mapped informationally; seven profiles not claimed; independent review and CI pending |
| G3/G4 | Open; no commercial validation or license approval |
| FR-12–14 | Deferred / not implemented |

Internal review only; no external audit, no production certification, no merge. See EVIDENCE_REGISTRY.md and BLOCKERS.md.
