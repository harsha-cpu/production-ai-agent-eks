# Production AI Agent on AWS EKS

An independent portfolio project: a read-only DevOps runbook assistant. Version 0.1 implements a FastAPI service with keyword retrieval and optional Amazon Bedrock inference. It is a foundation for an agent, not yet an autonomous tool-calling agent or production-certified system.

## Local setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:AGENT_MODE = 'mock'
$env:AGENT_API_KEY = 'local-demo-only'
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs, select POST /ask, Try it out, enter `local-demo-only` in x-api-key and submit `{"question":"Why is my pod in CrashLoopBackOff?"}`. Mock mode returns matching runbooks without AWS calls; it does not generate AI answers.

## Real Bedrock inference

Install and authenticate AWS CLI using a temporary credential profile (e.g. IAM Identity Center). Verify access with `aws sts get-caller-identity`. Choose a Converse-compatible text model or inference profile supported by your region and account. Set the following in PowerShell before starting uvicorn:

```powershell
$env:AWS_REGION = 'ap-south-1'
$env:AWS_PROFILE = 'your-configured-profile'
$env:BEDROCK_MODEL_ID = 'REPLACE_WITH_SUPPORTED_MODEL_OR_PROFILE_ID'
$env:AGENT_MODE = 'bedrock'
```

Use `aws bedrock list-foundation-models --region ap-south-1` and `aws bedrock list-inference-profiles --region ap-south-1` to discover IDs; listing does not establish invocation access. Your role needs bedrock:InvokeModel scoped to the chosen model/profile and required backing models. Use another region if necessary. Never commit credentials. Inference incurs charges.

Reference: https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html

## Docker (local mock)

```powershell
docker build -t ai-agent:0.1.0 .
docker run --rm -p 127.0.0.1:8000:8000 -e AGENT_MODE=mock -e AGENT_API_KEY=local-demo-only ai-agent:0.1.0
```

## Kubernetes starter manifest

The manifest expects an existing cluster and a registry-accessible image. Replace REPLACE_WITH_ECR_IMAGE with your actual immutable image reference. In a disposable namespace create an `agent-api` Secret with key `api-key` using your chosen secret management workflow, then apply `k8s/deployment.yaml` in that namespace. Test locally with `kubectl port-forward svc/ai-agent 8000:8000`. The manifest defaults to mock mode, has no ingress, and does not grant Kubernetes API permissions. Do not expose it publicly. For real inference configure AGENT_MODE, AWS_REGION, BEDROCK_MODEL_ID and an EKS Pod Identity association with a scoped IAM role. See https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html.

## Roadmap

- [x] API, sample runbooks, keyword retrieval, mock mode, Bedrock adapter
- [x] API key check, request limits, basic Prometheus metrics, unit/API tests
- [x] Dockerfile, CI definition and Kubernetes deployment template
- [ ] Confirm actual Bedrock invocation in your AWS account
- [ ] Semantic RAG with embeddings, pgvector and evaluation dataset
- [ ] MCP read-only tools and namespace-scoped RBAC; bounded tool loop
- [ ] Terraform VPC/EKS/ECR and Pod Identity; private connectivity and HTTPS
- [ ] OpenTelemetry traces, dashboards, alarms, rate limits and OIDC authentication
- [ ] Secure pipeline, dependency locking, image scanning/signing, network policies
- [ ] Load tests, prompt injection evaluation, evidence accuracy, failure handling, cleanup

## API and monitoring

`GET /healthz` is process health only; `GET /metrics` exposes basic request metrics; `POST /ask` requires X-API-Key. Keep metrics and health on trusted network paths. Do not use sensitive runbooks or production logs in the demo. The response sources list retrieved files, not independently validated model citations. No live cluster inspection or remediation is implemented. Production hardening and cloud integration must be completed and validated before real deployment.

## GitHub

Create an empty repository named `production-ai-agent-eks`. From the extracted project directory run:

```powershell
git init
git add .
git commit -m "Initial AI DevOps assistant MVP"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/production-ai-agent-eks.git
git push -u origin main
```

Replace YOUR_USERNAME with your GitHub username. Review staged files first; keep credentials, keys and environment files out of Git.
