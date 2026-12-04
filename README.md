# Recurring report and anomaly checks

Produce a repeatable latest-period report with robust, explicitly defined anomaly thresholds for each segment.

Original TrueState reference implementation under Apache-2.0. The bundled sample is synthetic; calculated sample results are not production performance claims.

## Run locally

Requires Python 3.12 or newer. No package installation, account, model API, GPU or network connection is required for the sample. Download/extract the complete package and open this directory.

```sh
python3 run.py --input sample.csv --output-dir output
python3 -m unittest -v test_run.py
```

To analyse your own data, supply another CSV with the documented columns:

```sh
python3 run.py --input /path/to/input.csv --output-dir /path/to/results
```

## Data contract

CSV columns: ISO `date`, non-empty `segment`, finite numeric `value`. Dates must be unique within each segment. Each segment needs at least five historical observations and one current observation.

## Outputs and evidence

- `analysis.json`: actual calculated metrics, findings and detailed values.
- `report.md`: readable findings and limitations.
- `provenance.json`: input, source and output SHA-256 hashes plus the actual run time.

Outputs remain on the machine where you run this command. No usage telemetry or customer data is uploaded. Source bytes are recorded independently of Git; no upstream repository commit is invented.

## Local service / container deployment

```sh
python3 serve.py
# Open http://127.0.0.1:8080/analysis.json or /report.md
python3 deploy.py              # prints the local deployment plan
python3 deploy.py --execute    # explicitly builds and runs the local container
```

`deploy.py --execute` streams only the manifest-listed source files to Docker; local output directories and other private files are excluded from its build context. The helper uses Docker already installed on your machine.

`serve.py` calculates the selected CSV once at startup and serves allowlisted outputs only. It provides `/health` and honours `PORT`, `SOLUTION_INPUT`, `SOLUTION_OUTPUT` and `SOLUTION_HOST`. The default listener is loopback; the Docker image explicitly binds its container interface. The container runs as a non-root user with read-only application files.

Managed cloud deployment is assisted. An operator can deploy this HTTP container behind authenticated infrastructure after reviewing data, access and costs. No live cloud deployment, load qualification or signed distribution is claimed here. Do not bake customer data into an image or expose private reports publicly. Pin the base image digest for a production deployment.

## Method and limitations

The baseline is the last 14 observations before the latest point. A point is flagged when its absolute deviation exceeds the maximum of 3.5 scaled MAD, 10% of the baseline magnitude, and a small non-zero floor. Constants are explicit in source for adaptation. Alerting and scheduling are not silently configured by a local report run.

## Adapt and contribute

Change the method or configuration, add a known-answer test, run the tests and retain source/input/output receipts. Contributions should preserve the original solution ID and record upstream repository/commit identity when actually available. Publish only deliberately selected source and synthetic fixtures; private data and credentials are not part of the package.

## Schedule repeated reporting

Schedule the same tested command against a refreshed input file. Keep input and output paths private and absolute. A schedule refreshes reports; it does not send notifications or prove an anomaly has a business cause.

On macOS, use `crontab -e` to add an hourly command, replacing every example path with your own:

```cron
0 * * * * cd /absolute/path/reporting-anomalies && /absolute/path/python3 run.py --input /private/path/latest.csv --output-dir /private/path/reports
```

On Windows, open Task Scheduler and create a task with an hourly trigger. Use your installed `python.exe` as the program, `run.py --input C:\private\latest.csv --output-dir C:\private\reports` as the arguments, and the solution folder as **Start in**. Run it under the user who owns those files, then inspect the task's first result and `provenance.json`. Use an existing Python 3.12+ installation.

These are operator-applied local schedules. The solution does not install or modify scheduled jobs itself. Managed scheduling is an assisted service and requires its own data/access/cost review.
