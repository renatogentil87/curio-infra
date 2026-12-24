"""db_enrollments: seed the test users and their course assignments in Aurora.

Outcome
    One command seeds an environment's Aurora database with the test users and
    their assignments, so the "Your trainings" page has data to show.

Must do
    1. Look up the test users' Cognito `sub` for the chosen environment.
    2. Insert one `users` row per test user (`user_id` = sub, `email` required and
       unique, `role`).
    3. Insert `enrollments` for one learner: one assigned (future due_date), one
       overdue (past due_date, completed_at NULL), one completed (completed_at set).
       `course_id` must exist in the catalog: c-net-101, c-sec-101, c-py-101.

Constraints (this tool WRITES, unlike the other scripts)
    - --profile and --env are required, no defaults. Default credentials point at stage.
    - Safe to run twice: a second run inserts nothing new and creates no duplicates.
    - --dry-run prints what it would insert and writes nothing.
    - Values go in as bound parameters, never formatted into the SQL string.
    - Never prints the database secret or the password.
"""

import argparse
import boto3
import json
from botocore.exceptions import ProfileNotFound


def get_cognito_client(profile_name: str | None = None, region_name: str | None = None, environment: str | None = None) :

    try:
        # If profile_name is None, boto3 uses AWS_PROFILE env var or [default]
        session = boto3.Session(profile_name=profile_name, region_name=region_name)
        return session.client("cognito-idp")
    except ProfileNotFound as e:
        raise SystemExit(f"Error: {e}. Check ~/.aws/config or ~/.aws/credentials.")


def get_cluster_arns(session, cluster_name):
    rds = session.client("rds")
    response = rds.describe_db_clusters(DBClusterIdentifier=cluster_name)
    cluster = response["DBClusters"][0]
    cluster_arn = cluster["DBClusterArn"]
    secret_arn = cluster["MasterUserSecret"]["SecretArn"]
    return cluster_arn, secret_arn


def main():
    parser = argparse.ArgumentParser(description="Manage AWS Cognito resources.")
    parser.add_argument(
        "--profile",
        type=str,
        default=None,
        required=True,
        help="AWS CLI profile name (defaults to AWS_PROFILE or 'default')",
    )
    parser.add_argument(
        "--region",
        type=str,
        default=None,
        required=True,
        help="AWS region override (e.g., us-east-1)",
    )
    parser.add_argument(
        "--env",
        type=str,
        required=True,
        help="AWS environment (e.g., dev, prod, stage)",
    )
    parser.add_argument(
        "--database",
        type=str,
        required=True,
        default=None,
        help="AWS database name (e.g., mydb)",
    )
    args = parser.parse_args()
    session = boto3.Session(profile_name=args.profile, region_name=args.region)
    cognito = get_cognito_client(profile_name=args.profile, region_name=args.region, environment=args.env)

    pools = cognito.list_user_pools(MaxResults=10)
    for i in pools['UserPools']:
        pool_id = i['Id']

    cluster_arn, secret_arn = get_cluster_arns(session, f"{args.env}-curio")

    data = session.client("rds-data")
    GROUPS = ["learner", "instructor", "manager", "admin"]
    INSERT_USER_SQL = f"INSERT INTO users (user_id, email, role) VALUES (:user_id, :email, :role) ON CONFLICT (user_id) DO NOTHING"

    cognito = session.client("cognito-idp")
    for role in GROUPS:                                   # the group name IS the role
        response = cognito.list_users_in_group(UserPoolId=pool_id, GroupName=role)
        for user in response["Users"]:
            attrs = {a["Name"]: a["Value"] for a in user["Attributes"]}   # list -> dict
            sub = attrs["sub"]
            email = attrs["email"]
            result = data.execute_statement(
                resourceArn=cluster_arn,
                secretArn=secret_arn,
                database=args.database,
                sql=INSERT_USER_SQL,
                parameters=[
                    {"name": "user_id", "value": {"stringValue": sub}},
                    {"name": "email",   "value": {"stringValue": email}},
                    {"name": "role",    "value": {"stringValue": role}},
                ],
            )
            print(f"{role:10} {email:28} inserted={result['numberOfRecordsUpdated']}")



if __name__ == "__main__":
    main()
