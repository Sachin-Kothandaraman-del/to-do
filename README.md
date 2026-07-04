# Simple Todo App (AWS Free Tier Friendly)

Small CRUD app with:
- **Frontend:** React (Vite)
- **Backend:** Python Lambda + API Gateway
- **Database:** DynamoDB
- **Deployment automation:** GitHub + GitHub Actions + Amplify

## Architecture

- React app calls API Gateway.
- API Gateway triggers one Python Lambda function.
- Lambda performs CRUD operations on DynamoDB table.
- Frontend is hosted on AWS Amplify and auto-deploys from GitHub.
- Backend deploys from GitHub Actions using AWS SAM.

## Project Structure

- `frontend/` React UI
- `backend/` Lambda code
- `template.yaml` AWS SAM infrastructure (API + Lambda + DynamoDB)
- `amplify.yml` Amplify build settings
- `.github/workflows/deploy-backend.yml` backend CI/CD

## Local Run

### 1) Frontend

```bash
cd frontend
npm install
# PowerShell:
Copy-Item .env.example .env
# set VITE_API_URL to your deployed API URL
npm run dev
```

### 2) Backend (optional local deploy test)

Install [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html), then:

```bash
sam build
sam deploy --guided
```

## AWS Deployment (simple step-by-step)

Follow this once, then deploys are automatic from GitHub.

### 1) Push this project to GitHub

- Create repo: `https://github.com/Sachin-Kothandaraman-del/to-do`
- Push your code to `main`

### 2) Create GitHub OIDC access in AWS IAM

This lets GitHub Actions deploy to AWS without storing long-term AWS keys.

1. AWS Console -> IAM -> **Identity providers** -> **Add provider**
2. Provider type: **OpenID Connect**
3. Provider URL: `https://token.actions.githubusercontent.com`
4. Audience: `sts.amazonaws.com`
5. Save

### 3) Create deployment role for GitHub Actions

1. IAM -> **Roles** -> **Create role**
2. Trusted entity type: **Web identity**
3. Identity provider: `token.actions.githubusercontent.com`
4. Audience: `sts.amazonaws.com`
5. Attach permission policy:
   - Easiest for a personal demo: `AdministratorAccess` (you can tighten later)
6. Role name: `github-actions-simple-todo-deploy`
7. Create role
8. Open the role -> **Trust relationships** -> **Edit trust policy** and use:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<YOUR_AWS_ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:Sachin-Kothandaraman-del/to-do:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

### 4) Add GitHub Actions secrets

GitHub repo -> **Settings** -> **Secrets and variables** -> **Actions** -> **New repository secret**

Add:
- `AWS_ROLE_ARN` = ARN of `github-actions-simple-todo-deploy` role
- `AWS_REGION` = `us-east-1` (recommended for free tier experiments)

### 5) Deploy backend automatically (Lambda + API + DynamoDB)

Two options:
- Push any change to `main` that touches `backend/**` or `template.yaml`
- Or run workflow manually: GitHub -> **Actions** -> **Deploy Backend** -> **Run workflow**

After success, get API URL:
1. AWS Console -> CloudFormation
2. Open stack `simple-todo-backend`
3. Go to **Outputs**
4. Copy `ApiUrl` value

### 6) Deploy frontend in Amplify

1. AWS Console -> Amplify -> **New app** -> **Host web app**
2. Connect GitHub and select repo `to-do`, branch `main`
3. Amplify will use existing `amplify.yml`
4. In Amplify app settings, add environment variable:
   - `VITE_API_URL` = value of `ApiUrl` from CloudFormation
5. Save and deploy

### 7) Future deploy flow (fully automated)

- Backend: push backend/template changes to `main` -> GitHub Actions deploys AWS stack
- Frontend: push frontend changes to `main` -> Amplify builds and redeploys site

## API Endpoints

Base URL: `https://<api-id>.execute-api.<region>.amazonaws.com/prod`

- `GET /todos` list todos
- `GET /todos/{id}` get one todo
- `POST /todos` create todo (`{ "title": "Task" }`)
- `PUT /todos/{id}` update todo (`{ "title": "...", "completed": true }`)
- `DELETE /todos/{id}` delete todo

## Free-Tier Notes

- **Lambda:** generous monthly free tier.
- **API Gateway:** free tier available for low traffic.
- **DynamoDB:** free tier storage + read/write quota.
- **Amplify Hosting:** free tier build + hosting limits.

If traffic stays low, this app can stay near zero cost.

## Minimal Next Improvements

- Add authentication with Amazon Cognito.
- Add basic input validation tests.
- Add a custom domain in Amplify.
