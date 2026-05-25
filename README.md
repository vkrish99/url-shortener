# Serverless URL Shortener

A fully serverless URL shortener built on AWS — no servers to manage, pay-per-request pricing, auto-scaling by default.

## Architecture

```
Browser → API Gateway → Lambda (shorten)  → DynamoDB
Browser → API Gateway → Lambda (redirect) → DynamoDB → 301 redirect
Browser → S3 (static frontend)
```

| Service | Role |
|---|---|
| **API Gateway** | HTTP entrypoint, routes POST /shorten and GET /{code} |
| **Lambda (shorten)** | Generates a 7-char base-62 code, writes to DynamoDB |
| **Lambda (redirect)** | Looks up the code, increments click counter, issues 301 |
| **DynamoDB** | Key-value store — `shortCode → originalUrl`, TTL = 90 days |
| **S3** | Hosts the static HTML/CSS/JS frontend |

## Features

- 7-character base-62 short codes (~3.5 trillion unique URLs)
- Click counter tracked atomically in DynamoDB
- 90-day TTL via DynamoDB TTL (auto-expiry, no cron needed)
- CORS headers for browser requests
- GitHub Actions CI/CD — push to `main` → auto-deploy

## Local development

### Prerequisites
- [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
- [Docker](https://www.docker.com/) (for `sam build --use-container`)
- AWS CLI configured (`aws configure`)

### Run locally

```bash
sam build
sam local start-api
# API now available at http://localhost:3000
```

Test the shorten endpoint:
```bash
curl -X POST http://localhost:3000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/very/long/path"}'
```

### Deploy to AWS

```bash
sam build
sam deploy --guided   # first time — saves config to samconfig.toml
sam deploy            # subsequent deploys
```

## CI/CD (GitHub Actions)

The workflow in [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) runs on every push to `main`:

1. Authenticates to AWS via OIDC (no long-lived secrets)
2. Builds and deploys the SAM stack
3. Injects the live API URL into the frontend
4. Syncs the frontend to the S3 bucket

**Required GitHub secret:** `AWS_ROLE_ARN` — the ARN of an IAM role with permission to deploy the stack (see AWS docs on [GitHub OIDC](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html)).

## Project structure

```
url-shortener/
├── template.yaml              # SAM / CloudFormation infrastructure
├── src/
│   ├── shorten/app.py         # POST /shorten Lambda
│   └── redirect/app.py        # GET /{code} Lambda
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
└── .github/workflows/
    └── deploy.yml             # GitHub Actions pipeline
```
