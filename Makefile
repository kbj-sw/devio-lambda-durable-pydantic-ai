AWS_VAULT := your-profile
STACK := durable-pydantic-ai
FUNCTION := durable-pydantic-ai-agent
REGION := ap-northeast-1
# AWS::Serverless::Function の DurableConfig は SAM CLI 1.150.0 以降が必要
SAM := uvx --from aws-sam-cli==1.166.2 sam

build:
	$(SAM) build

deploy: build
	aws-vault exec $(AWS_VAULT) -- $(SAM) deploy --stack-name $(STACK) --region $(REGION) \
	  --resolve-s3 --capabilities CAPABILITY_IAM --no-confirm-changeset --no-fail-on-empty-changeset

invoke:
	aws-vault exec $(AWS_VAULT) -- aws lambda invoke --function-name $(FUNCTION):'$$LATEST' \
	  --region $(REGION) --cli-binary-format raw-in-base64-out \
	  --payload '{"prompt": "来週バンコクに行きます。天気とタイの通貨レートを調べて助言してください。"}' \
	  response.json && cat response.json

list-executions:
	aws-vault exec $(AWS_VAULT) -- aws lambda list-durable-executions-by-function --function-name $(FUNCTION) --region $(REGION)

delete:
	aws-vault exec $(AWS_VAULT) -- $(SAM) delete --stack-name $(STACK) --region $(REGION) --no-prompts
