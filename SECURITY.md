# Security policy

## Reporting a problem

Please do **not** open a public issue for security problems — for
example, a way to read records the filter should have denied, or real
operational data that appears to have been included in this repository
by mistake.

Use GitHub's private vulnerability reporting instead:

1. Open this repository's **Security** tab.
2. Choose **Advisories**, then **Report a vulnerability**.
3. Describe what you found and how to reproduce it.

If private reporting is not enabled on the repository yet, a minimal
public issue that says only "security contact needed" (no details)
is acceptable.

## Handling

- Reports are read by the maintainer. There is no response-time
  guarantee; this is a small sample repository maintained as time
  allows.
- Confirmed filter-bypass problems are fixed in the reference
  implementation and noted in the release history without quoting
  the reporter's private details.
- Reports about accidentally included real data are treated as the
  highest priority: the data is removed first, questions later.

## Scope

This policy covers this repository's sample code and documents only.
The reference implementation is a teaching model — in-memory, with no
authentication — and is not intended to be deployed as a security
boundary as-is. See "What it does not do" in the README.
