# Contributing

The KS Kompass is maintained in about two hours a week. Contributions that fit that budget are welcome.

## What helps most

- **Bug reports with a reproducible case.** Spec Kit or OpenSpec version, agent, the command you ran, what you expected, what happened. Use the issue form.
- **Misclassifications.** A feature that the questions put on the wrong K, with the human-confirmed level and one sentence why. These calibrate `core/questions.yaml`.
- **Compatibility fixes** after a Spec Kit or OpenSpec release.

## What stays out

- New axes, levels or controls. The matrix is deliberately small; changes to `core/matrix.yaml` need a discussion first.
- Telemetry, network calls or a required service.
- Features that let the agent confirm a level on a person's behalf.

## How

1. Open an issue before a larger pull request.
2. Edit the sources, not the generated files: `core/*.yaml`, `core/guide.*.md`, `spec-kit/`, `presets/`, `scripts/classification-*`.
3. Regenerate and check:
   ```bash
   python3 scripts/build_docs.py
   python3 scripts/build_openspec.py "$(npm root -g)/@fission-ai/openspec"
   python3 -m unittest discover -s tests
   scripts/package_speckit.sh
   ```
   CI runs the same on every pull request. A change to the record format needs a test in `tests/test_ks_check.py`.
4. Test on one real project with Spec Kit or OpenSpec and say so in the pull request.

By contributing you agree that your contribution is licensed under Apache-2.0.

No support commitment and no guaranteed response time.
