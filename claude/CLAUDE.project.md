# Project

<!--
Project-specific parameters, read by Claude in every session (imported by .claude/CLAUDE.md).
Fill in what you know. Leave a field empty if unknown or not relevant: Claude asks for it
only when it needs it, and fills it in with your confirmation.
Section 9 "Tools" is managed by Claude.
-->

## 1. Overview
- Name:
- Purpose:                      <!-- 1–3 lines: what the project does -->
- Domain glossary:              <!-- terms Claude must understand, e.g. "tile: 512×512 crop of an orbital image" -->

## 2. Environment
- Language and version:         <!-- e.g. Python 3.11 -->
- Environment manager:          <!-- conda | venv | uv | poetry | none -->
- Environment name or path:     <!-- e.g. my-env -->
- Run command prefix:           <!-- how to run Python in the environment, e.g. `conda run -n my-env python` -->
- Install new packages with:    <!-- e.g. `conda install -c conda-forge <pkg>` or `pip install <pkg>` -->
- Target platforms:             <!-- Windows | Linux | macOS -->

## 3. Execution
- Where the code runs:          <!-- local | cluster | both -->
- Heavy jobs:                   <!-- what counts as heavy, e.g. "longer than 5 minutes or needs a GPU" -->

### Cluster manager
<!--
Leave "Cluster manager" empty if the project does not use a cluster job manager: Claude then ignores
this whole subsection. Otherwise name the manager (e.g. SLURM, PBS/Torque, LSF, SGE, HTCondor) and
fill in the fields below. The commented reference shows what to define, with SLURM as the example.
-->
- Cluster manager:
- Claude may submit jobs:       ask first   <!-- never | ask first | yes, within the default resources (subagents then submit short test jobs on their own) -->
- Agent job time limit:         10 min      <!-- longest job a subagent may submit and wait for on its own -->
<!--
Reference (SLURM). Copy the lines you need above this comment and fill them in:
- Partition / account / QOS:    e.g. gpu / my-account / normal
- Default resources:            e.g. 1 GPU, 8 CPUs, 32G memory, 02:00:00 time limit
- Modules to load:              e.g. `module load cuda/12.1`
- Job script template:          path, e.g. slurm/template.sbatch
- Submit / monitor / cancel:    `sbatch <script>` / `squeue -u $USER` / `scancel <job_id>`
- Job logs folder:              e.g. logs/slurm/
- Rules:                        e.g. "never run heavy jobs on the login node"
-->

## 4. Project layout
<!-- Paths relative to the project root. Access: read-only (Claude never modifies it) | read-write. -->
| Part | Path | Access for Claude |
|---|---|---|
| Source code | src/ | read-write |
| Command-line scripts | scripts/ | read-write |
| Tests | tests/ | read-write (only through implement-step) |
| Configuration | configs/ | read-write |
| Data | data/ | read-only |
| Results | results/ | read-write |
| Models / checkpoints | | |
| Notebooks | | |
| Documentation | docs/ | read-write |

## 5. External paths
<!--
Absolute paths OUTSIDE the project root where Claude can find tools or files useful to the project
(datasets, shared libraries, reference material...). Claude never scans them at session start: it
accesses them only when your request or an approved spec explicitly involves them.
One item per path: `absolute path`: what it contains.
-->
- read-only:
  <!-- - `/abs/path/to/dataset`: raw orbital images, GeoTIFF, ~200 GB -->
- full-access:
  <!-- - `/abs/path/to/scratch`: working area for large intermediate files -->

## 6. Tests
- Framework:                    <!-- e.g. pytest -->
- Command:                      <!-- e.g. `conda run -n my-env pytest -q` -->
- Markers:                      <!-- e.g. slow, gpu: excluded by default with `-m "not slow and not gpu"` -->

## 7. Results conventions
- Folder structure:             <!-- e.g. results/<experiment>/ -->
- Preferred formats:            <!-- e.g. tables CSV, arrays NPZ, figures PNG 300 dpi -->
- If an output already exists:  <!-- overwrite | skip | error: default proposed in new specs -->

## 8. Project-specific conventions
<!-- Only what differs from the kit rules, e.g. docstring style, line length, an internal library to reuse. -->

## 9. Tools (managed by Claude)
- graphify: to be checked
- graphify command:              <!-- how to run graphify, e.g. `conda run -n my-env graphify` or `.venv/Scripts/graphify` -->
