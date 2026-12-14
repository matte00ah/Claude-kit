# Running heavy jobs on the cluster (subagents)

Read only when the project defines a **cluster manager** in `.claude/CLAUDE.project.md` (section 3) and you need to run something heavy (as defined there), e.g. a test marked `slow` or `gpu`. Everything light runs directly, as usual.

## What you may do depends on "Claude may submit jobs"
- **`yes, within the default resources`:** submit and check the job yourself, without asking (rules below).
- **`ask first`** (default) or empty: do not submit. Prepare the job script and report it under `QUESTIONS FOR THE USER` (script path, resources, estimated duration); the main agent asks the user and submits it.
- **`never`:** prepare the job script only, and report it under `NOTES` so the user can submit it.

## Rules for autonomous submission
1. **Only the default resources** of `CLAUDE.project.md` (partition, account, GPUs, CPUs, memory, time limit), the modules to load and the job script template, if defined. Never ask for more. If the job needs more, treat it as `ask first`.
2. **Only what the step needs:** the tests (or the step's script on test data). Never production runs, sweeps or full datasets unless the spec asks for them. **One job at a time**, never job arrays.
3. **Short jobs only.** Set the time limit to the "Agent job time limit" of `CLAUDE.project.md` (10 minutes if empty), even when the default is longer. If the job cannot fit, treat it as `ask first`.
4. **Wait in one command**, do not poll: e.g. with SLURM `sbatch --wait <script>` (run with a tool timeout slightly above the time limit), then read only the end of the job log (e.g. `tail -n 40`) and `sacct -j <id> --format=JobID,State,Elapsed,ExitCode`. Other managers: their equivalent blocking submission.
5. Job scripts and logs go in `.claude/tmp/` (or the job logs folder of `CLAUDE.project.md`); delete the scripts you created when done.
6. **Never** cancel, modify or inspect other users' jobs, change cluster configuration, or run heavy work on the login node.
7. If the job fails for cluster reasons (queue, quota, node errors, not your code), do not retry more than once: report it in your response with the job ID and the error.
8. In your response, list every job you submitted: ID, purpose, resources, outcome.
