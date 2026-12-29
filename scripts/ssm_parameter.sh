unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN

for ENV in dev stage prod; do
  PROFILE=curio-$ENV
  echo "== $ENV $(aws sts get-caller-identity --profile $PROFILE --query Account --output text)"
  read -r -s -p "Slack webhook url for $ENV: " URL; echo
  aws ssm put-parameter --profile $PROFILE --region ca-central-1 \
    --name /shopflow/config/slack-webhook-url \
    --type SecureString \
    --value "$URL" \
    --description "Slack incoming webhook for Curio $ENV alarms" \
    --tags Key=auto-delete,Value=never Key=Application,Value=curio Key=Environment,Value=$ENV
  unset URL
done