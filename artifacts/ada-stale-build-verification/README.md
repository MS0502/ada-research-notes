# The agent checked the same stale build seven times

On October 22, 2026, a Gemma 4 session in Ada repeatedly ran browser acceptance checks on a voxel game after editing its source. The checks still served the same `dist` build. There were seven recorded checks between 51:08 and 78:19 into the run, all after the last observed build at 39:57. The recorded score stayed at 15/17 around those checks. The [seven rows](observed-checks.csv) are a redacted extract from one session.

A browser can correctly report what it sees while the agent is testing an older program. Vite's preview command serves the build directory, and its documentation tells users to build first. [Vite preview documentation](https://vite.dev/guide/cli#vite-preview)

## The check in Ada

Ada records fingerprints of the inputs and outputs of a successful build. Before a browser acceptance probe, it checks whether the selected output still belongs to the current inputs. When it cannot establish that link, it returns `BUILD_NOT_READY` and marks the probe as unexecuted. The tool feedback lists changed files and the last successful build command when available.

We ran a controlled check against the Ada acceptance path with a real Node fixture build and an instrumented browser probe. The stale output, edited source, and requested test were identical in the first two rows.

| Fixture state | Build check | Browser probe calls | Result |
| --- | --- | ---: | --- |
| Source v2, output v1 | Off | 1 | Probe received v1 |
| Source v2, output v1 | On | 0 | `BUILD_NOT_READY` |
| Source v2, output v2 after rebuild | On | 1 | Probe received v2 |

The [standalone demo](repro.mjs) illustrates the same decision with Node.js built-ins. Run `node repro.mjs` from this directory. It creates its own temporary files and asserts each of the three outcomes.

## What this establishes

The controlled check isolates one effect of the feature. It blocks a probe that would otherwise inspect an older build. A separate Gemma run also recorded three refusals. Two concerned changed source files, and one concerned a changed run configuration file whose effect on the build was unverified. Conservative input tracking can therefore add friction.

The seven original checks came from one session. A matched comparison against rebuilding before every check, including recovery time and task completion, remains open.

Related evidence in this repository · [When an agent eval gives a prompt echo full credit](../ada-eval-false-passes/README.md)
