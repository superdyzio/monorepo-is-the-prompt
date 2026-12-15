# Self-Healing CI instructions

- Do not change test expectations unless the PR description says the behavior change is intended.
- Make time-dependent tests deterministic (fixed time zone or fixed clock). Never skip, disable or retry tests.
- Never disable lint rules, never add `eslint-disable` comments, and never change module-boundary rules or project tags to make lint pass.
