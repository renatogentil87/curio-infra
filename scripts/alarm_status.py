"""alarm_status: which Curio alarms are firing, and since when?

BRIEF (Renato writes the code; this file holds only the brief)

Outcome
    One command lists the CloudWatch alarms for an environment and makes the
    ones in ALARM impossible to miss.

Must show
    Per alarm: name, state (OK | ALARM | INSUFFICIENT_DATA), when it last changed
    state, and the reason text. ALARM first, then INSUFFICIENT_DATA, then OK.

Constraints
    - Read-only. Takes --profile and --env.
    - Only Curio alarms for that environment. Decide how to select them
      (name prefix? tags?) and say why in a comment.
    - Covers metric alarms and composite alarms if you have any.

New skill
    Filtering and sorting a list of results.

Done when
    - Output matches the CloudWatch console alarm list for the environment.
    - Use `aws cloudwatch set-alarm-state` on one alarm: the next run shows it
      in ALARM at the top, then back to OK after the next evaluation.
"""
