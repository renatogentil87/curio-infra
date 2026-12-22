"""aurora_status: how busy is the Curio Aurora cluster right now?

BRIEF (Renato writes the code; this file holds only the brief)

Outcome
    One command shows the cluster's state and load, so you can check capacity
    and connections before and after a deploy.

Must show
    - Cluster status, engine version, and the min / max ACU configured.
    - Over the last N minutes (default 60): current and peak ACU, and current
      and peak database connections.

Constraints
    - Read-only. Takes --profile, --env and --minutes.
    - Never reads or prints the database secret. This tool doesn't need it.

Questions to answer before writing
    - Which CloudWatch namespace, metric names and dimensions hold ACU and
      connections for an Aurora Serverless v2 cluster? (Look them up; don't guess.)
    - What period and statistic make "peak" mean what you want?

New skill
    CloudWatch metrics and time windows (UTC datetimes).

Done when
    - Numbers match the RDS console Monitoring tab for the same window.
    - Hit /me/enrollments a few times: connections go up on the next run.
"""
