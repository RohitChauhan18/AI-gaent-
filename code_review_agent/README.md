# Code Review Agent

A lightweight Python CLI for reviewing local code changes and files.

## Features

- Review changed files from a git diff
- Review individual file paths or directories
- Python-specific static review rules for readability, maintainability, and correctness
- Structured output with categories and line references

## Install

```bash
python -m pip install -e .
```

## Usage

Review the current branch diff against `HEAD~1`:

```bash
code-review-agent --diff
```

Review a file or directory directly:

```bash
code-review-agent --path src/
```

Review a specific git base:

```bash
code-review-agent --diff --base main
```

## Extension

The agent is intentionally small so you can extend it with:

- GitHub PR integration
- additional language rules
- LLM-generated explanations
- test coverage review
