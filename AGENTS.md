# Instructions for AI agents

This repository is one package: `skills/alteryx-bank-standards/`. It builds, validates and reviews Alteryx Designer workflows to bank standards.

**Start here:** read `skills/alteryx-bank-standards/HANDOFF.md`, then `skills/alteryx-bank-standards/SKILL.md`. The handoff is written for any model and any tooling.

The rules that matter before you read anything else:

1. Assume there is no connection to Alteryx. You produce a file; a person opens it in Designer and reports back.
2. Never write Alteryx XML from memory. Every plugin string, anchor and Configuration shape comes from `scripts/catalog.json`. Missing or UNVERIFIED means stop and ask for a Designer-saved example.
3. Never put credentials, connection strings, absolute paths or real customer data in a workflow, a document, a commit or a reply.
4. A workflow that passed the validator is "validated, not run". Only a Designer run reported by a person makes it "run".
5. Nothing in this repository has been executed by the Alteryx Engine. Treat it as a careful draft.

Setup and tests, from `skills/alteryx-bank-standards/`:

```bash
python -m pip install lxml pytest
```

```bash
python -m pytest tests
```

If you change `scripts/catalog.json`, regenerate `references/tool-catalog.md` and the examples and rerun the tests; the handoff, section 8, has the commands.
