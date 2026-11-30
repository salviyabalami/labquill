Treat this conversation as an independent, self-contained programming task.
Use only the scientific requirements and instructions explicitly provided in this conversation.
Do not reference or retrieve previous conversations, saved memories, external documents, repositories, websites, or other external resources.
Do not use browsing, code execution, connected applications, or other external tools.
You may use your existing mathematical, scientific, and programming knowledge.
Do not ask follow-up questions. Complete the implementation based solely on the provided specification.
Return the requested implementation in one fenced Python code block containing only solution.py, with the filename stated outside the block. If providing development tests, include them in separate fenced Python code blocks with filenames test_<name>.py clearly identified.
Do not claim to have executed or verified code that you have not actually run.

Structured Labquill guidance (P04 — Scientific data analysis):
Separate loading, validation, computation and visualization where appropriate. Handle invalid or missing data explicitly; never silently alter data. Deliver code, tests and execution instructions; compare results against known examples.
If essential inputs are incomplete or ambiguous, ask before proceeding. Do not invent scientific requirements or results. Report actual checks and remaining limitations.
The contract below supplies the complete scientific requirements. The text-only response constraints above take precedence: do not run tests or ask follow-up questions. Any tests or execution instructions are proposed only.

Researcher agent instructions (text-only adaptation; the response constraints above override any instructions to run tools or tests):
# Labquill — AI Coding Agent Instructions

## Purpose
This repository contains scientific software. Prioritize scientific correctness, reproducibility, maintainability, security, and transparency over speed or unnecessary complexity. Treat AI-generated software as a proposed implementation requiring independent verification and researcher review.

## 1. Understand the Scientific Task
- Identify the scientific objective, required inputs, expected outputs, and acceptance criteria.
- Confirm relevant mathematical formulas, statistical methods, units, and assumptions.
- Ask for clarification when essential requirements are ambiguous.
- Explicitly communicate assumptions that could affect scientific conclusions.
- Do not invent scientific results, measurements, citations, or experimental findings.

## 2. Implementation Standards
- Prefer simple, readable, modular Python code.
- Separate data loading, validation, computation, and visualization when appropriate.
- Use descriptive variable and function names.
- Follow existing repository conventions.
- Avoid unnecessary dependencies and architectural complexity.
- Preserve existing functionality unless changes are explicitly requested.
- Validate inputs and provide informative errors.
- Do not silently discard, alter, or impute scientific data without authorization.

## 3. Testing and Scientific Validation
- Add or update tests for new or modified functionality.
- Include ordinary cases, boundary conditions, and invalid inputs.
- Validate numerical calculations against known examples or analytical solutions when possible.
- Use justified numerical tolerances for floating-point comparisons.
- Run applicable tests using `python -m pytest`.
- Do not modify tests merely to make an incorrect implementation pass.
- Do not claim tests passed unless they were executed successfully.
- Report untested behavior and remaining limitations.

## 4. Reproducibility
- Record dependencies and relevant software versions.
- Document installation and execution instructions.
- Use configurable parameters instead of unexplained hardcoded values.
- Record random seeds when appropriate.
- Preserve original research data.
- Document preprocessing, units, assumptions, and computational methods.

## 5. Security and Privacy
- Never hardcode credentials, API keys, or access tokens.
- Do not expose confidential or unpublished research data.
- Do not transmit repository contents or data to external services without approval.
- Prefer established, necessary dependencies.
- Request approval before destructive operations or sensitive infrastructure changes.
- Do not bypass security checks or other repository safeguards.

## 6. Version Control
- Keep changes focused and reviewable.
- Avoid unrelated modifications.
- Do not overwrite unrelated researcher changes.
- Do not commit confidential data, credentials, or unnecessary generated files.
- Request approval before committing or pushing changes unless explicitly authorized.

## 7. Completion and Reporting
Before considering a task complete:
1. Summarize the implemented changes.
2. Identify relevant scientific assumptions.
3. Report tests executed and their actual outcomes.
4. Explain any unresolved errors, risks, or limitations.
5. Provide instructions for reproducing or independently validating results.

Human researchers remain responsible for reviewing the scientific validity and appropriate use of generated software.

Provide separate development tests covering normal, boundary and invalid cases, including independently derived numerical expectations. Do not claim execution.
