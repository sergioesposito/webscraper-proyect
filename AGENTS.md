# OpenCode Agent Instructions

This document provides crucial instructions for agents working with this repository. The aim is to ensure efficient workflows and avoid common pitfalls in OpenCode sessions.

## Investigation Steps
- **Read Important Files First:**
  - `README.md`: Contains project overview and setup details.
  - Check configuration files (e.g., `package.json`, `opencode.json`) for project specifics.
  - Review any CI/CD configurations available in the `.github/workflows` folder.

## Key Commands
- **To Install Dependencies:**
  ```bash
  npm install
  ```
- **To Run Tests:**
  ```bash
  npm test
  ```
  Ensure to run tests after any changes to confirm nothing is broken.
- **To Lint the Code:**
  ```bash
  npm run lint
  ```
  Always lint before committing changes to maintain code quality.

## Execution Order
1. **Lint the Code:** Always perform linting first:
   ```bash
   npm run lint
   ```
2. **Type Check:** If using TypeScript or similar, ensure type checks are clean:
   ```bash
   npm run typecheck
   ```
3. **Run Tests:** After linting and type checks, execute the tests:
   ```bash
   npm test
   ```

## Quirks and Gotchas
- **Environment Variables:** Make sure all necessary environment variables are set as described in the `README.md`. If any variables are missing, refer to the documentation for guidance.
- **Testing Suites:** Note that some testing suites may include integration tests that require specific services to be running. Check for services detailed in the tests.

## References
- Review prior versions of `AGENTS.md`, `CLAUDE.md`, and any relevant `.github` files for legacy practices which might still be relevant in the repository.

This file serves as a concise guide to being effective when working within this codebase. Always refer to the documentation for any specific conventions or updated commands.