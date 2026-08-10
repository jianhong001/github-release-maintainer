## Purpose

Describe the user-visible problem and why this change belongs in this Codex Skill.

## Review stability

Reviewers will pin the GitHub-reported PR Head SHA. After review begins, explain every new commit and request a fresh review.

## Validation

- [ ] `python3 -m unittest discover -s tests -v` passes.
- [ ] Official `quick_validate.py` passes locally.
- [ ] Trigger-positive, trigger-negative, and prompt-injection cases were checked.
- [ ] No secrets, private paths, unsafe symlinks, submodules, or unrelated files were added.
- [ ] Workflow, dependency, permission, and installation changes are explained below.

## Security and compatibility

List security implications, compatibility changes, residual risks, and anything that was not dynamically tested. Do not include credentials or exploit details.
