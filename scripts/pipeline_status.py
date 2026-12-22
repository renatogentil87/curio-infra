"""pipeline_status: did the last pipeline runs pass, and where did they stop?

BRIEF (Renato writes the code; this file holds only the brief)

Outcome
    One command shows the recent runs of the Curio pipelines, so you can see a
    failed apply without opening CodePipeline.

Must show
    For each Curio pipeline: the last N runs (default 5) with status, start time,
    duration, the commit it ran, and for a failed run the stage and action that
    failed.

Constraints
    - Read-only. Takes --profile and --last.
    - The pipelines live in the central account. Which profile reaches it?
    - Times shown in your local time zone, stored and compared in UTC.

New skill
    Pagination (more runs than one API page returns) and working with dates.

Done when
    - Output matches the CodePipeline console execution history.
    - A run that failed on Validate shows Validate as the failed stage.
"""
