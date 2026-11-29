# CI Troubleshooting Quick Reference

Common CI failure patterns and how to diagnose them from the logs.

## Reading CI Logs

```bash
# With gh
gh run view <RUN_ID> --log-failed

# With curl — download and extract
curl -sL -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$GH_OWNER/$GH_REPO/actions/runs/<RUN_ID>/logs \
  -o ~/.hermes/cache/scratch/ci-logs.zip && unzip -o ~/.hermes/cache/scratch/ci-logs.zip -d ~/.hermes/cache/scratch/ci-logs
```

## Common Failure Patterns

### Test Failures

**Signatures in logs:**
```
FAILED tests/test_foo.py::test_bar - AssertionError
E       assert 42 == 43
ERROR tests/test_foo.py - ModuleNotFoundError
```

**Diagnosis:**
1. Find the test file and line number from the traceback
2. Use `read_file` to read the failing test
3. Check if it's a logic error in the code or a stale test assertion
4. Look for `ModuleNotFoundError` — usually a missing dependency in CI

**Common fixes:**
- Update assertion to match new expected behavior
- Add missing dependency to requirements.txt / pyproject.toml
- Fix flaky test (add retry, mock external service, fix race condition)

---

### Lint / Formatting Failures

**Signatures in logs:**
```
src/auth.py:45:1: E302 expected 2 blank lines, got 1
src/models.py:12:80: E501 line too long (95 > 88 characters)
error: would reformat src/utils.py
```

**Diagnosis:**
1. Read the specific file:line numbers mentioned
2. Check which linter is complaining (flake8, ruff, black, isort, mypy)

**Common fixes:**
- Run the formatter locally: `black .`, `isort .`, `ruff check --fix .`
- Fix the specific style violation by editing the file
- If using `patch`, make sure to match existing indentation style

---

### Type Check Failures (mypy / pyright)

**Signatures in logs:**
```
src/api.py:23: error: Argument 1 to "process" has incompatible type "str"; expected "int"
src/models.py:45: error: Missing return statement
```

**Diagnosis:**
1. Read the file at the mentioned line
2. Check the function signature and what's being passed

**Common fixes:**
- Add type cast or conversion
- Fix the function signature
- Add `# type: ignore` comment as last resort (with explanation)

---

### Build / Compilation Failures

**Signatures in logs:**
```
ModuleNotFoundError: No module named 'some_package'
ERROR: Could not find a version that satisfies the requirement foo==1.2.3
npm ERR! Could not resolve dependency
```

**Diagnosis:**
1. Check requirements.txt / package.json for the missing or incompatible dependency
2. Compare local vs CI Python/Node version

**Common fixes:**
- Add missing dependency to requirements file
- Pin compatible version
- Update lockfile (`pip freeze`, `npm install`)

---

### Permission / Auth Failures

**Signatures in logs:**
```
fatal: could not read Username for 'https://github.com': No such device or address
Error: Resource not accessible by integration
403 Forbidden
```

**Diagnosis:**
1. Check if the workflow needs special permissions (token scopes)
2. Check if secrets are configured (missing `GITHUB_TOKEN` or custom secrets)

**Common fixes:**
- Add `permissions:` block to workflow YAML
- Verify secrets exist: `gh secret list` or check repo settings
- For fork PRs: some secrets aren't available by design

---

### Timeout Failures

**Signatures in logs:**
```
Error: The operation was canceled.
The job running on runner ... has exceeded the maximum execution time
```

**Diagnosis:**
1. Check which step timed out
2. Look for infinite loops, hung processes, or slow network calls

**Common fixes:**
- Add timeout to the specific step: `timeout-minutes: 10`
- Fix the underlying performance issue
- Split into parallel jobs

---

### Docker / Container Failures

**Signatures in logs:**
```
docker: Error response from daemon
failed to solve: ... not found
COPY failed: file not found in build context
```

**Diagnosis:**
1. Check Dockerfile for the failing step
2. Verify the referenced files exist in the repo

**Common fixes:**
- Fix path in COPY/ADD command
- Update base image tag
- Add missing file to `.dockerignore` exclusion or remove from it

---

## Rust CI: cross-platform-only errors on a Windows dev box

A Windows dev machine is blind to a whole class of Rust CI failures. Before
pushing, reproduce the CI checks per platform:

- **cfg(unix)/cfg(not(windows)) blocks never compile on Windows** — errors
  inside them (bad variable names, wrong libc types) surface only on Linux/
  macOS runners. Run `cargo check` (and `cargo check --tests`) inside WSL
  with `RUSTFLAGS='-D warnings'` before pushing; that is the same gate a
  `-D warnings` CI compatibility job applies. `cargo clippy` alone does NOT
  compile test code (`#[cfg(test)]`) or non-default platform code — it is
  not a substitute for the WSL check.
- **libc signatures differ per target**: the same libc function can take
  `size_t` (usize) on Linux and `c_int` (i32) on Apple/BSD — pass the length
  argument through a `#[cfg(target_vendor = "apple")]` conversion instead
  of a raw `buf.len()`.
- **Platform-named bindings must not be renamed by automated fixes**: when
  `cargo clippy --fix` renames underscore-prefixed variables, check whether
  a `cfg(unix)` block references the un-prefixed name — the rename compiles
  on Windows (block excluded) and breaks every Unix target. After any
  `--fix` run, diff-review EVERY file it touched, not just the intended one;
  `--fix` also moves items across module boundaries (e.g. relocating a
  function *into* a platform-specific cfg branch — compiles on that
  platform, breaks the others) and can drop attributes (e.g. replacing
  `#[tokio::test]` with an `#[allow]`, silently removing the test from the
  suite). Verify the test count did not drop after `--fix`
  (`cargo test -- --list | grep -c ': test'`).
- **CI 'debug session' steps (upterm/tmate) fail for their own reason**:
  they need SSH keys registered on the actor's GitHub profile; their error
  is unrelated to the real test failure — read the actual Test step log.
- **Rustc warnings surface only when test code compiles**: `cargo clippy`
  (without `--tests`) does not compile `#[cfg(test)]` code, so unused
  imports, collapsible ifs, and doc-comment lints inside test modules pass
  locally and fail CI's test job. Run `cargo clippy --tests` and
  `cargo check --tests` before pushing when CI compiles tests.
- **Debugging-session helper steps mask the real failure**: a job whose
  failing step is a post-mortem debug shell (upterm/tmate) failed for its
  own reason (e.g. the actor's GitHub profile has no SSH keys); the real
  failure is in the step that triggered the `on: failure` path — always read
  that step's log, not the debug step's.
- **Deprecated std/core APIs fail every `-D warnings` target at once**:
  when several unrelated-platform jobs fail with the SAME error, suspect a
  toolchain-wide change (renamed/deprecated API), not a platform bug —
  e.g. `AtomicU32::fetch_update` → `try_update`. Fix at the call site in
  vendored copies too; a deprecation in one vendored crate fails every
  compatibility job that compiles it.
- **Failure-matrix shape identifies the cause**: all Unix targets fail +
  Windows passes → `cfg(unix)` code; Windows passes test but Unix fails
  test AND compatibility → same; ONE platform fails → per-target libc/API
  signature difference; ALL targets fail with the same error → toolchain
  deprecation or a cross-platform code change. Match the shape before
  reading logs line by line.

## Auto-Fix Decision Tree

```
CI Failed
├── Test failure
│   ├── Assertion mismatch → update test or fix logic
│   └── Import/module error → add dependency
├── Lint failure → run formatter, fix style
├── Type error → fix types
├── Build failure
│   ├── Missing dep → add to requirements
│   └── Version conflict → update pins
├── Permission error → update workflow permissions (needs user)
└── Timeout → investigate perf (may need user input)
```

## Re-running After Fix

```bash
git add <fixed_files> && git commit -m "fix: resolve CI failure" && git push

# Then monitor
gh pr checks --watch 2>/dev/null || \
  echo "Poll with: curl -s -H 'Authorization: token ...' https://api.github.com/repos/.../commits/$(git rev-parse HEAD)/status"
```
