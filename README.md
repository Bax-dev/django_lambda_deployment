# Django Lambda API

Django REST API deployed on AWS Lambda with API Gateway and MongoDB Atlas.

## Quick Start

### Prerequisites
- Python 3.11+
- Virtual environment activated
- MongoDB Atlas connection string configured

### Local Testing

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Django development server:**
   ```bash
   python manage.py runserver
   ```

<!-- 3. **Test Swagger UI in browser:**
   - Swagger UI: `http://localhost:8000/swagger/` or `http://localhost:8000/docs/`
   - ReDoc: `http://localhost:8000/redoc/`
   - OpenAPI JSON: `http://localhost:8000/swagger.json`
   - OpenAPI YAML: `http://localhost:8000/swagger.yaml` -->

4. **Optional: Test with script** (requires `requests` library):
   ```bash
   pip install requests
   python test_swagger_local.py
   ```
   This will test all Swagger endpoints and verify CDN URLs are used.

4. **Test API endpoints:**
   - Register: `POST http://localhost:8000/api/accounts/register/`
   - Login: `POST http://localhost:8000/api/accounts/login/`
   - Products: `GET http://localhost:8000/api/products/` (requires JWT token)

### Deployment to AWS Lambda

#### Option 1: Automatic Deployment (Recommended)

The project includes GitHub Actions workflows for automatic deployment:

1. **Set up GitHub Secrets** (see [.github/SECRETS_SETUP.md](.github/SECRETS_SETUP.md)):
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `MONGODB_HOST`
   - `MONGODB_DATABASE`
   - `SECRET_KEY`

2. **Push to main/master branch** - Deployment happens automatically!

3. **Check deployment status** in the GitHub Actions tab

#### Option 2: Manual Deployment

**Prerequisites:**
1. **AWS CLI** configured with credentials:
   ```powershell
   aws configure
   ```

2. **SAM CLI** installed:
   ```powershell
   pip install aws-sam-cli
   ```

3. **Docker Desktop** running (required for SAM build)

**Deploy:**
```powershell
sam build --use-container
sam deploy
```

**After deployment:**
- View logs: `sam logs -n DjangoLambdaFunction --stack-name django-lambda-stack --tail`

## Configuration

- **MongoDB**: Connection string configured in `django_lambda/settings.py`
- **Lambda Environment**: Variables configured in `template.yaml` and `samconfig.toml`

## Project Structure

```
├── .github/
│   └── workflows/
│       ├── deploy.yml     # CI/CD deployment workflow
├── template.yaml          # SAM template
├── lambda_handler.py      # Lambda entry point
├── requirements.txt       # Dependencies
├── samconfig.toml         # SAM config (gitignored)
├── django_lambda/         # Django project
├── accounts/              # User authentication app
└── products/              # Products API app
```



### API Documentation
- `GET /swagger/` or `GET /docs/` - Interactive Swagger UI
- `GET /redoc/` - ReDoc documentation
- `GET /swagger.json` - OpenAPI specification (JSON)
- `GET /swagger.yaml` - OpenAPI specification (YAML)

**Note:** To use authenticated endpoints, include the JWT token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

