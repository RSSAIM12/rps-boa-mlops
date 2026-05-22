import codecs
import subprocess

result = subprocess.run(
    [
        "docker",
        "exec",
        "rps_airflow_scheduler",
        "airflow",
        "tasks",
        "states-for-dag-run",
        "rps_boa_monthly_pipeline",
        "manual__2026-04-25T09:23:02+00:00",
    ],
    capture_output=True,
    text=True,
)

with codecs.open("airflow_states_utf8.txt", "w", "utf-8") as f:
    f.write(result.stdout)
    f.write("\nSTDERR:\n")
    f.write(result.stderr)
