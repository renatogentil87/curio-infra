"""ecs_service_check: are the Curio ECS services up?

BRIEF (Renato writes the code; this file holds only the brief)

Outcome
    One command shows the health of every Curio ECS service in an environment,
    without opening the console.

Must show
    Per service: desired / running / pending counts, the image tag it runs,
    and the state of the latest deployment.
    Per task: task ID, last status, started at, and whether it is healthy.

Constraints
    - Read-only.
    - Takes --profile and --env (dev | stage). Default credentials point at stage,
      so never rely on them.
    - A missing credential or a denied call prints a clear message, not a stack trace.

Question to answer before writing
    "Healthy" means two things: the ECS container health status and the ALB target
    health. Which one tells you a user can reach the API? Does the task definition
    define a container health check at all?

Done when
    - Output matches the ECS console for dev-curio.
    - Stop a task by hand: the next run shows it stopping, then its replacement.

Run
    python3 scripts/ecs_service_check.py --profile <profile> --env dev
"""
