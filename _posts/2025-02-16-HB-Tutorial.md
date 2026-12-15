---
layout: post
published: true
title: "Running Slurm jobs on UCSC Hummingbird"
date: 2025-02-16
updated: 2026-12-15
last_modified_at: 2026-12-15
last_verified: 2026-07-29
compact_header: true
theme: Scientific computing
tags: [slurm, hpc, reproducibility, ucsc]
description: "A small R job tests the paths, packages and output files before an array of 100 tasks goes into the queue."
excerpt: "A job can finish successfully and write the same result a hundred times if the script ignores the array index."
math: false
---

Can a batch script load R, locate its input and save a result without an interactive shell?

On Hummingbird, a small input and one CPU usually suffice for the first trial. Run the same computation twice, first on an interactive compute node and then as a batch job. Compare the two output files before submitting the array.

The login node is suitable for editing scripts, submitting jobs and checking status. The current partition names and module versions are available there and may differ from those recorded for an earlier run.

## Hosts, partitions and modules
{: #connect-and-inspect-the-current-system}

The open Hummingbird service has used `hb.ucsc.edu`. Some PI-specific allocations may use different entry points, including Elkhorn-managed resources. The instructions for each allocation specify the appropriate endpoint.

After logging in, inspect the live system:

```bash
ssh your_ucsc_id@hb.ucsc.edu
sinfo -o "%P %a %l %D %c %m %G"
scontrol show partition
module avail
```

These commands report available partitions, their status and limits, and installed modules. Use the output together with the policy for the allocation when specifying resource requests. Save the relevant configuration with the run record so later changes in the cluster environment can be identified.

Check the partitions and modules again after changing allocations. A script from last year may still run with a different default version of R or a lower memory limit.

## Project directories
{: #keep-a-reproducible-project-layout}

Use separate directories for the program, inputs, logs and results.

```text
project/
  code/
  data/
  config/
  logs/
  results/
  scratch/
```

Keep source code under version control. Store job logs separately from results. Write outputs to a run-specific directory. Avoid editing scripts inside generated result folders because that makes it harder to reconstruct the run later.

## An interactive allocation
{: #start-with-an-interactive-allocation}

An interactive session provides a quick test of paths, package loading and a reduced example. The partition and resource limits depend on the output of `sinfo` and the allocation policy.

```bash
srun --pty --cpus-per-task=1 --mem=4G --time=00:30:00 bash
hostname
pwd
```

Inside that shell, run the smallest version of the analysis. For R:

```bash
module avail R
module load R
R --vanilla
```

For Python:

```bash
module avail python
module load python
python --version
```

A user-level environment in the home or project directory can reduce dependence on a particular module version. Its installation commands belong with the project.

## A single batch job
{: #use-conservative-batch-scripts}

Slurm opens the output and error files before the batch script runs. A command inside the script that creates the log directory therefore comes too late for those two files.

The example assumes a script named `fit.sh` in the project root and a program at `code/run_model.R` that accepts the two options shown below. Running `mkdir -p logs results` from the project root prepares the directories before submission. For the first run, `config/base.yml` should specify a small test case.

A batch script should request resources supported by measurements of the analysis. Unused memory, CPUs, or wall time can restrict scheduling without improving the calculation. Check that the code actually uses the requested parallelism and that memory requirements are measured at the intended problem size.

```bash
#!/usr/bin/env bash
#SBATCH --job-name=fit_model
#SBATCH --output=logs/%x_%j.out
#SBATCH --error=logs/%x_%j.err
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G

set -euo pipefail

cd "$SLURM_SUBMIT_DIR"
mkdir -p logs results

module load R

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1

Rscript --vanilla code/run_model.R --config config/base.yml --out results/run_${SLURM_JOB_ID}.rds
```

Submit with `sbatch fit.sh` and keep the returned job number. For job 12345, look for `logs/fit_model_12345.err` and `results/run_12345.rds`. A missing log is a reason to check the submission directory, job state and permissions before debugging R.

Many R and Python numerical libraries use threaded BLAS or OpenMP. When several processes each start multiple threads, their combined demand can exceed the allocated CPUs. Set thread counts explicitly and choose whether to parallelize across processes, within a process, or through a documented combination of both.

## Job arrays

In an array of 100 simulation replicates, `SLURM_ARRAY_TASK_ID` selects the replicate and supplies the number in its output filename. The same convention works for chains or bootstrap samples.

```bash
#!/usr/bin/env bash
#SBATCH --job-name=sim_array
#SBATCH --array=1-100
#SBATCH --output=logs/%x_%A_%a.out
#SBATCH --error=logs/%x_%A_%a.err
#SBATCH --time=01:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G

set -euo pipefail

cd "$SLURM_SUBMIT_DIR"
mkdir -p logs results

if [[ -z "${SLURM_ARRAY_TASK_ID:-}" ]]; then
  echo "Missing SLURM_ARRAY_TASK_ID" >&2
  exit 1
fi

module load R
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1

Rscript --vanilla code/run_simulation.R \
  --replicate "${SLURM_ARRAY_TASK_ID}" \
  --out "results/sim_${SLURM_ARRAY_TASK_ID}.rds"
```

Validate the array index inside the analysis script as well. Reject missing or out-of-range indices with an error before opening output files. Include the validated index in the result path and logs so separate tasks can be traced to their inputs.

## Memory and runtime from sacct
{: #monitor-and-size-jobs-empirically}

Submit, inspect, and adjust:

```bash
sbatch code/job.sh
squeue -u "$USER"
sacct -j JOBID --format=JobID,State,Elapsed,MaxRSS,ReqMem,ExitCode
tail -n 80 logs/fit_model_JOBID.out
tail -n 80 logs/fit_model_JOBID.err
```

Use `sacct` output to tune future requests. If a job used 1.5 GB, requesting 64 GB is not justified. If it died from memory pressure, increase memory or change the algorithm. If it hit the time limit, checkpoint intermediate results and estimate runtime from smaller runs.

## Jupyter on a compute node
{: #jupyter-through-an-allocation}

Run Jupyter on a compute node, not on the login node. First request an allocation. Then start Jupyter without opening a browser:

```bash
srun --pty --cpus-per-task=2 --mem=8G --time=02:00:00 bash
hostname
jupyter lab --no-browser --ip=127.0.0.1 --port=8888
```

The SSH tunnel starts on the local machine and passes through the login host to the allocated compute node. Here `COMPUTE_NODE` stands for the hostname printed inside the allocation.

```bash
ssh -L 8888:COMPUTE_NODE:8888 your_ucsc_id@hb.ucsc.edu
```

Then open the local URL shown by Jupyter. Shut down the server and release the allocation when finished.

## Checkpoints and dependencies

For a long fit, save intermediate states and write the final result atomically when possible. A separate summary job can wait for the fit to finish successfully.

```bash
first=$(sbatch --parsable code/preprocess.sh)
sbatch --dependency=afterok:${first} code/fit_model.sh
```

Do not hard-code private paths, module versions, GPU syntax, or partition names in public instructions. Put allocation-specific details in a local README or configuration file that can be updated independently.

Test the exact submission command on a small input, with logs and noninteractive plotting enabled. An analysis that works in an interactive session may depend on objects left in memory or a graphical display unavailable to a scheduled job.

Open the first two results. Compare their input identifiers, dimensions and seeds with the intended cases. A job can exit successfully a hundred times and write the same answer a hundred times if the program never reads its array index.

## References

- UCSC Hummingbird. [Getting started documentation](https://hummingbird.ucsc.edu/getting-started/).
- SchedMD. [Slurm job array documentation](https://slurm.schedmd.com/job_array.html).
