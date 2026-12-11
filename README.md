# Law Firm Digital Twin

[![CI](https://github.com/lowelltwong-alt/law-firm-digital-twin/actions/workflows/ci.yml/badge.svg)](https://github.com/lowelltwong-alt/law-firm-digital-twin/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)

A deterministic simulator of an insurance defense law firm, built to answer one question honestly: **if you ran the same lawsuit through a traditional firm and an AI-first firm, how would you compare them without fooling yourself?**

Everything in it is synthetic. There is no client data, no real case, and no prediction about the real world.

## The idea

Claims like "AI makes the firm faster" are easy to make and hard to test, because the test is usually rigged without anyone meaning to rig it. The AI system sees the answer key, grades its own work, or gets credit for an outcome it did not cause.

This project treats that as an engineering problem. It builds the test bench first:

- **The world owns consequences.** A kernel decides deadlines, evidence state, money, and case outcomes. Firms are players that act through a narrow interface. A firm cannot write its own result.
- **Knowledge and authority are enforced in code, not in prompts.** An actor that has not been given a fact cannot use it. An action that needs a human sign-off fails without one.
- **The answer key is sealed.** The ground truth of each case sits behind an oracle that no firm arm can read. Tests plant canary values and scan for leaks.
- **Comparison is blind.** Results are exported as `arm_a` and `arm_b`. Which one is the AI-first firm is withheld from the evaluator.
- **Everything replays.** The same seed produces the same hashes, every time, in a fresh process.
- **An independent auditor checks the work.** A separate module re-derives conflicts, custody, deadlines, and the books from the artifacts, and does not trust the engine that produced them.

No language model is called anywhere in this repository. That is deliberate. The simulator is the harness that model-backed components will later plug into, behind provider-neutral contracts, once each one is qualified.

## Run it

Requires Python 3.11 or newer.

```bash
git clone https://github.com/lowelltwong-alt/law-firm-digital-twin.git
cd law-firm-digital-twin
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
law-firm-digital-twin --summary
```

Output:

```text
Law Firm Digital Twin | G0-G2 evaluator export | seed=alpha
Synthetic and non-predictive. Arms are blinded: which arm is the
traditional firm and which is the AI-first firm is withheld.

route               arm     outcome             closed  audit  books
early_settlement    arm_a   defense_favorable   yes     pass   reconciled
early_settlement    arm_b   defense_favorable   yes     pass   reconciled
mediation_impasse   arm_a   defense_favorable   yes     pass   reconciled
mediation_impasse   arm_b   defense_favorable   yes     pass   reconciled
dispositive         arm_a   defense_favorable   yes     pass   reconciled
dispositive         arm_b   defense_favorable   yes     pass   reconciled
trial_appeal        arm_a   defense_favorable   yes     pass   reconciled
trial_appeal        arm_b   defense_favorable   yes     pass   reconciled

Paired comparison per route (arm mapping withheld):
  early_settlement    work value 700.00 vs 900.00  (difference 200.00)
  mediation_impasse   work value 1400.00 vs 1800.00  (difference 400.00)
  dispositive         work value 2100.00 vs 2700.00  (difference 600.00)
  trial_appeal        work value 4200.00 vs 5400.00  (difference 1200.00)

8 matters simulated, all closed, audited, and reconciled.
bundle hash: cfe8a62dcb60f1b6270eb3faf8818569e6f4df99a15c879e8a2b6d8a34826223
Same seed, same hash: rerun to verify the simulation is deterministic.
```

What just happened: one synthetic employment lawsuit was run eight times, once per firm arm for each of four ways a case can end. Each run went from intake and conflict check through deadlines, discovery, a deposition, an expert, resolution, billing, an invoice dispute, and closing the books. The auditor then checked each run independently.

The work values are fixed scenario inputs, not findings. Each arm records a set amount of work, scaled by how far the matter runs (a trial and appeal records six times the work of an early settlement). What the demo shows is that the harness carries those inputs through billing, audit, and a blind comparison without leaking which arm is which.

Other things to try:

```bash
law-firm-digital-twin                 # the full JSON evaluator export
law-firm-digital-twin --seed beta     # a different synthetic world, a different hash
python -m pytest -q                   # the test suite, about two minutes
```

## What the tests prove

The suite has about 360 tests. Most of them are attacks, not happy paths. A few examples:

| Claim | How it is tested |
| --- | --- |
| A firm cannot forge an outcome | Hostile probes submit forged events and tampered records; the kernel must reject each one |
| The answer key does not leak | Canary values are planted in the sealed oracle and hunted across every output surface in 12 encodings |
| Runs are reproducible | The same input is replayed in separate fresh processes and must produce identical hashes; the checked-in qualification summary records a 100-process run |
| Cached evidence cannot be faked | Tampered receipts and forged evidence chains must fail validation |
| The books survive a crash | The finance journal is killed mid-commit and must recover to a consistent state |
| The evaluator stays blind | Exports are checked for anything that could join a result back to its arm |

Continuous integration runs the demo and the full suite on Python 3.11, 3.12, and 3.13.

## How it is organized

```text
src/law_firm_digital_twin/
  world.py, g2.py            sealed synthetic world and the kernel that owns consequences
  berean.py                  independent auditor
  finance_journal.py         double-entry books with crash recovery
  oracle_isolation*.py       sealing the answer key and proving it stays sealed
  replay_*.py                fresh-process replay qualification
  specialist_mesh*.py        contracts binding each document to a planner, writer, renderer, and checkers
  persona_channel_renderer.py, communication_culture.py
                             synthetic documents in distinct organizational and individual voices
  cli.py                     the demo entry point
tests/                       the evidence for every claim above
generated/                   checked-in aggregate fixtures that tests rebuild and compare
docs/                        constitution, architecture, and decision records
```

Good places to start reading:

- [docs/constitution.md](docs/constitution.md) for the rules the system is built around
- [docs/walking_skeleton_acceptance.md](docs/walking_skeleton_acceptance.md) for the 13 requirements the demo satisfies
- [docs/g2_scale_architecture.md](docs/g2_scale_architecture.md) for the design
- [docs/decisions/](docs/decisions/) for why each major choice was made

## Where this fits

This is one of seven repositories that together sketch an operating system for a law firm that uses AI under supervision. Each one runs on its own with synthetic data.

| Repository | What it does |
| --- | --- |
| [LawFirm-os-semantic-substrate](https://github.com/lowelltwong-alt/LawFirm-os-semantic-substrate) | The shared contracts: schemas, vocabularies, and governance rules the others pin to |
| [LawFirm-os-intake](https://github.com/lowelltwong-alt/LawFirm-os-intake) | Reads a new case package and prepares a budget proposal for human review |
| [LawFirm-os-orchestrator](https://github.com/lowelltwong-alt/LawFirm-os-orchestrator) | Runs gated AI workflows and writes an evidence packet for every run |
| [LawFirm-os-legal-knowledge-runtime](https://github.com/lowelltwong-alt/LawFirm-os-legal-knowledge-runtime) | Checks documents before indexing and assembles context bundles with provenance |
| [LawFirm-os-exceptions-lake-runtime](https://github.com/lowelltwong-alt/LawFirm-os-exceptions-lake-runtime) | Stores the moments a workflow fails or escalates, as evidence that can be trusted |
| [LawFirm-os-skills-registry](https://github.com/lowelltwong-alt/LawFirm-os-skills-registry) | Screens agent skills for security problems before they can be installed |
| [law-firm-digital-twin](https://github.com/lowelltwong-alt/law-firm-digital-twin) | Simulates a traditional firm and an AI-first firm on the same lawsuit, blind |

## Status and limits

This is a working prototype of the first three build stages (G0 to G2), covering one practice area: labor and employment defense.

- Eight more insurance defense practice areas exist as design blueprints only. They are not runnable.
- No language model, hosted provider, or external service is used. The only third-party runtime dependency is SimPy, limited to a schedule-planning adapter that is checked against a pure reference scheduler.
- Jurisdiction rules are placeholders until public sources are formally admitted.
- Synthetic documents are structural test fixtures, not claims of human realism.
- Nothing here is legal advice, a compliance tool, a production system, or a forecast.

The detailed, dated status lives in [docs/g2_build_status.md](docs/g2_build_status.md).

## License

Source-visible, not open source. The code is published so it can be read and evaluated; [LICENSE](LICENSE) has the exact terms. Contributions are closed by default, as explained in [CONTRIBUTING.md](CONTRIBUTING.md).
