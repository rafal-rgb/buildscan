# Contributing to BuildScan

Thanks for your interest in BuildScan! We welcome contributions from everyone.

## Quick Start

```bash
git clone https://github.com/rafal-rgb/buildscan.git
cd buildscan
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[ui]"
python -m pytest tests/
```

## Ways to Contribute

- 🐛 **Bug reports** — open an issue with steps to reproduce
- 💡 **Feature requests** — open an issue describing the use case
- 📝 **Documentation** — fix typos, add examples, improve README
- 🔧 **Code** — fix bugs, add features (see issues tagged `good first issue`)
- 🧪 **Testing** — test with your own drawings and report what works/doesn't

## Code Guidelines

- Python 3.9+ compatible (no `str | Path` syntax, use `Union[str, Path]`)
- Type hints on public methods
- Docstrings on all classes and public methods
- Run tests before submitting PR

## Pull Request Process

1. Fork the repo
2. Create a branch (`git checkout -b feature/my-feature`)
3. Make changes and add tests
4. Run `python -m pytest tests/`
5. Commit with a clear message
6. Open a PR describing what changed and why

## Reporting Issues

When reporting a bug, include:
- Python version (`python3 --version`)
- OS (Windows/macOS/Linux)
- Steps to reproduce
- Expected vs actual result
- Sample PDF if possible (use fictional drawings, not real project data)

## Code of Conduct

Be respectful and constructive. We're builders — we build things up, not tear them down.

## Questions?

Open a GitHub Discussion or email rafal@techbuildltd.com
