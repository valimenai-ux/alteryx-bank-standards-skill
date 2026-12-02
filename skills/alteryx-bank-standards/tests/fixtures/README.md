# Negative fixtures

Each file is the known-good test workflow from `conftest.make_good()` with one defect:

- `bad_anchor.yxmd`: a Filter wired from an `Output` anchor it does not have (rule S008).
- `duplicate_id.yxmd`: two nodes in different containers share ToolID 4 (rule S005).
- `embedded_password.yxmd`: a non-empty `<Passwords>` element (rule P101). The value is an obviously fake placeholder, not a credential.
