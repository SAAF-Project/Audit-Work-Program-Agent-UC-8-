# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

UC8 drafts an engagement work program from a hierarchical UC7 2.0.0 Risk & Control Matrix and an auditor resource directory. It supports GIAS 13.5 and 13.6 planning and requires auditor and CAE review.

## Run and test

Use Python 3.10 or 3.12. Install the runtime lock with `python -m pip install --require-hashes -r requirements.txt` and run `python work_program_generator.py --demo --output outputs/demo/work_program.json`. For tests, install the separate lock in `requirements-dev.txt` and run `python -m pytest -q`. The tests use synthetic inputs, a fake provider client or a stub, and forbid creating a live client. See [README.md](README.md) for approved provider-mode inputs and outputs.

## Architecture

1. `contracts.py` validates the input schemas plus occurrence uniqueness within each risk and cross-references before generation. `flatten_rcm()` traverses the hierarchy in source order and records a JSON Pointer for each control.
2. The CLI chooses authored synthetic answers or one Anthropic batch. Provider mode records the exact prompt, answer text, response ID, token usage and known batch ID. The CLI persists a private intent before the POST, then the known batch ID before retrieval and receipts as validated answers arrive. Result retrieval uses the verified finished metadata and the documented HTTPS result path at the configured provider. A resume retrieves the same known batch. A contradictory verified receipt remains quarantined with its original and conflicting bytes retained. Missing, duplicate, unexpected, malformed or failed responses and transport errors make the run incomplete. Source text in prompts is fenced as data.
3. `anchor_to_rcm()` binds the answer to the requested control and records model changes to source-owned fields as overrides. The structured answer must satisfy the planning schema and include an objective when the source describes the control before sufficiency checks run.
4. Assignments use exact normalized skill labels and share remaining auditor capacity across skill groups. Unmatched steps stay visibly unassigned. The literal-name independence check and resource totals run after assignment.
5. The output contract checks the schema and correlates occurrence, request and response counts, identities and status. JSON, Markdown, Excel and a trace are staged and hashed before one atomic publication-pointer switch. Verify and pin a generation to read several files, especially across concurrent publication. The JSON and log contain the full trace. The workbook renders source strings as text and keeps numeric resource totals numeric.
6. Never treat an incomplete run as a finished work program or retry an ambiguous provider submission before checking its status. No CAAT code is executed.

`Input/rcm-schema.json` is the archived UC7 producer schema. The contracts used by this repository are under `schemas/`. Fixture-only CI passes do not change provider or UC9 validation status.

## Behavioral Guidelines

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### Think Before Coding

Before implementing: state assumptions explicitly, surface tradeoffs, ask when unclear.

### Simplicity First

Minimum code that solves the problem. No speculative features, no single-use abstractions, no error handling for impossible scenarios.

### Surgical Changes

Touch only what the request requires. Match existing style. Mention unrelated dead code but don't delete it. Remove only imports/variables that YOUR changes made unused.

### Goal-Driven Execution

Transform tasks into verifiable goals. For multi-step tasks, state a brief plan with success criteria before starting.
