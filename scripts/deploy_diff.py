"""deploy_diff: is what's running the same as what's on main?

BRIEF (Renato writes the code; this file holds only the brief)

Outcome
    One command tells you whether the images running in an environment match
    the image tags pinned in Terraform on main.

Must show
    Per service (api, web): the image tag running now, the tag pinned on main,
    and MATCH or DRIFT. For DRIFT, how many commits apart the two tags are.

Constraints
    - Read-only, for both AWS and git. Never checks out, pulls or changes branches.
    - Takes --profile and --env.
    - Works when the running tag isn't in local git history: say so, don't crash.

Questions to answer before writing
    - Where is the "running" image really recorded: the service, the task
      definition, or the running tasks? Can they disagree during a deploy?
    - How do you read the pinned tag without parsing HCL by hand? (Hint: one
      thing in envs/<env> already knows the value.)

New skill
    Calling git from Python (subprocess) and comparing two sources of truth.

Done when
    - Right after a pipeline deploy: MATCH for both services.
    - Bump api_image_url on a branch: the tool, pointed at that branch's value,
      reports DRIFT.
"""
