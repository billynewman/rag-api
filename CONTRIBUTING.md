# Contributing to RAG API Service

Thank you for your interest in contributing!

## Development Setup

1. Fork the repository
2. Clone your fork
3. Create a virtual environment
4. Install dependencies: `pip install -r requirements.txt`
5. Install dev dependencies: `pip install -r requirements-dev.txt` (if available)

## Code Style

- Follow PEP 8
- Use type hints for all functions
- Write docstrings for all public methods (Google style)
- Keep functions focused and under 50 lines when possible
- Add inline comments for complex logic

## Testing

Before submitting a PR:

```bash
# Run the test suite
python3 test_api.py

# Test manually with CLI
python3 chat.py
```

## Pull Request Process

1. Update README.md with details of changes if needed
2. Update docstrings and comments
3. Ensure all tests pass
4. Update the version number if applicable
5. Submit PR with clear description of changes

## Reporting Issues

When reporting issues, please include:
- Python version
- Ollama version
- Error messages (full stack trace)
- Steps to reproduce
- Expected vs actual behavior

## Feature Requests

We welcome feature requests! Please:
- Check existing issues first
- Provide clear use case
- Explain expected behavior
- Consider implementation complexity

Thank you for contributing!
