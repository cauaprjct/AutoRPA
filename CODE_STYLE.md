# Code Style Guide - AutoRPA Studio

This document describes the code formatting and linting standards for the AutoRPA Studio project.

## Overview

We use automated tools to ensure consistent code style across the project:

- **Backend (Python)**: Black for formatting, Ruff for linting
- **Frontend (TypeScript/JavaScript)**: Prettier for formatting, ESLint for linting
- **Pre-commit hooks**: Husky + lint-staged to automatically format code before commits

## Backend - Python

### Black (Code Formatter)

Black is an opinionated code formatter that ensures consistent Python code style.

**Configuration** (in `backend/pyproject.toml`):
```toml
[tool.black]
line-length = 100
target-version = ['py312']
```

**Usage**:
```bash
cd backend

# Format all Python files
poetry run black src tests

# Check formatting without making changes
poetry run black --check src tests

# Or use Makefile
make format
make check
```

### Ruff (Linter)

Ruff is a fast Python linter that checks for code quality issues.

**Configuration** (in `backend/pyproject.toml`):
```toml
[tool.ruff]
line-length = 100
target-version = "py312"
select = ["E", "F", "I", "N", "W", "UP", "B", "C4", "SIM"]
ignore = ["E501"]  # line too long (handled by black)
```

**Enabled Rules**:
- `E`: pycodestyle errors
- `F`: pyflakes (undefined names, unused imports)
- `I`: isort (import sorting)
- `N`: pep8-naming (naming conventions)
- `W`: pycodestyle warnings
- `UP`: pyupgrade (modern Python syntax)
- `B`: flake8-bugbear (common bugs)
- `C4`: flake8-comprehensions (better comprehensions)
- `SIM`: flake8-simplify (simplification suggestions)

**Usage**:
```bash
cd backend

# Run linter
poetry run ruff check src tests

# Auto-fix issues
poetry run ruff check --fix src tests

# Or use Makefile
make lint
make format
```

### Backend Makefile Commands

```bash
cd backend

make install    # Install dependencies with Poetry
make test       # Run tests with pytest
make coverage   # Run tests with coverage report
make lint       # Run linting with Ruff
make format     # Format code with Black and Ruff
make check      # Check code formatting and linting
make clean      # Clean cache and build files
```

## Frontend - TypeScript/JavaScript

### Prettier (Code Formatter)

Prettier is an opinionated code formatter for JavaScript/TypeScript.

**Configuration** (in `frontend/.prettierrc`):
```json
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": true,
  "printWidth": 100,
  "tabWidth": 2,
  "useTabs": false,
  "arrowParens": "always",
  "endOfLine": "lf"
}
```

**Usage**:
```bash
cd frontend

# Format all files
npm run format

# Check formatting without making changes
npm run format:check
```

### ESLint (Linter)

ESLint checks for code quality issues in TypeScript/JavaScript.

**Configuration** (in `frontend/eslint.config.mjs`):
- Uses Next.js recommended rules
- TypeScript support enabled

**Usage**:
```bash
cd frontend

# Run linter
npm run lint

# Auto-fix issues
npm run lint:fix
```

## Root-Level Commands

From the project root, you can run formatting and linting for the entire monorepo:

```bash
# Format all code (frontend + backend)
npm run format

# Check formatting without making changes
npm run format:check

# Run linters for all packages
npm run lint
```

## Pre-commit Hooks

We use Husky and lint-staged to automatically format and lint code before commits.

**How it works**:
1. When you run `git commit`, Husky triggers the pre-commit hook
2. lint-staged runs formatters and linters only on staged files
3. If there are issues, the commit is blocked until they're fixed

**Configuration** (in `package.json`):
```json
{
  "lint-staged": {
    "frontend/**/*.{ts,tsx,js,jsx}": [
      "prettier --write",
      "eslint --fix"
    ],
    "*.{json,md}": [
      "prettier --write"
    ],
    "backend/**/*.py": [
      "poetry run black",
      "poetry run ruff check --fix"
    ]
  }
}
```

**What gets checked**:
- Frontend TypeScript/JavaScript files: Prettier + ESLint
- JSON and Markdown files: Prettier
- Backend Python files: Black + Ruff

## IDE Integration

### VS Code

Install these extensions for automatic formatting on save:

1. **Python**:
   - [Black Formatter](https://marketplace.visualstudio.com/items?itemName=ms-python.black-formatter)
   - [Ruff](https://marketplace.visualstudio.com/items?itemName=charliermarsh.ruff)

2. **TypeScript/JavaScript**:
   - [Prettier](https://marketplace.visualstudio.com/items?itemName=esbenp.prettier-vscode)
   - [ESLint](https://marketplace.visualstudio.com/items?itemName=dbaeumer.vscode-eslint)

**Recommended settings** (`.vscode/settings.json`):
```json
{
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.codeActionsOnSave": {
      "source.organizeImports": true
    }
  },
  "ruff.enable": true,
  "ruff.organizeImports": true
}
```

## Best Practices

1. **Always run formatters before committing**: The pre-commit hook will do this automatically, but you can also run them manually.

2. **Don't fight the formatters**: Black and Prettier are opinionated by design. Accept their formatting decisions to maintain consistency.

3. **Fix linter warnings**: Ruff and ESLint catch potential bugs and code quality issues. Don't ignore them.

4. **Keep line length at 100 characters**: This is configured for both Python and TypeScript.

5. **Use type hints in Python**: The project uses `mypy` for type checking. Add type hints to all functions.

6. **Follow naming conventions**:
   - Python: `snake_case` for functions/variables, `PascalCase` for classes
   - TypeScript: `camelCase` for functions/variables, `PascalCase` for classes/components

## Troubleshooting

### Pre-commit hook not running

```bash
# Reinstall Husky hooks
npm run prepare
```

### Formatting conflicts between tools

If you see conflicts between Black/Prettier and ESLint/Ruff:
1. Black and Prettier always win for formatting
2. Configure linters to ignore formatting rules
3. We've already done this in the config files

### Poetry not found in pre-commit hook

Make sure Poetry is installed and available in your PATH:
```bash
poetry --version
```

If not installed, follow the [Poetry installation guide](https://python-poetry.org/docs/#installation).

## Summary

- **Backend**: `make format` and `make lint` in `backend/`
- **Frontend**: `npm run format` and `npm run lint` in `frontend/`
- **Root**: `npm run format` and `npm run lint` for everything
- **Pre-commit**: Automatic formatting on `git commit`

Following these guidelines ensures consistent, high-quality code across the entire project.
