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

## AWS Setup (one-time)

1. Create an AWS account (free tier).
2. Create a GitHub repo and push this project.
3. In AWS IAM, create a role trusted by GitHub OIDC for this repository.
   - Permission policy can allow CloudFormation, Lambda, API Gateway, DynamoDB, and S3 for SAM artifacts.
4. In GitHub repo settings -> Secrets and variables -> Actions, add:
   - `AWS_ROLE_ARN`
   - `AWS_REGION` (for example `us-east-1`)
5. Push to `main` branch. GitHub Actions deploys backend stack automatically.
6. In AWS Amplify:
   - Connect GitHub repo.
   - Select `main` branch.
   - Amplify detects `amplify.yml`.
   - Add environment variable `VITE_API_URL` with the API URL output from deployed stack.
   - Save and deploy.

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
