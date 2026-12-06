# [Shared] Debug Gym v2 setup and run

The setup guide now lives in one place:
[docs/setup.md](../../../../docs/setup.md) in the repository root. It covers the
prerequisites, the VS Code image, `run.py`, demo data, configuration, local
VS Code, checks and troubleshooting.

The short version, from the repository root:

```sh
docker build -t debug-gym-v2-ide app/v2/ide
cd app/v2/debug_gym
python3 run.py --demo
```

Other notes for developers in this folder:

- [style-guide.md](style-guide.md): page and CSS rules.
- [database.md](database.md): the tables in `core/models.py`.
- [workflow.md](workflow.md) and [checklist.md](checklist.md): team workflow.
