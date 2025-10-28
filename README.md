# Chat Bot using Gemma3-270M Model

## Introduction
A chatbot implementation using Google's Gemma3-270M language model with non-streaming responses, deployed via Dockerized AWS Lambda with API Gateway integration.

## Project Overview
This project builds a chatbot with the following core capabilities:
- Support for non-streaming responses from LLM
- Deployment via Dockerized AWS Lambda
- API Gateway integration for REST endpoints
- Response interaction with Gemma3-270M model

## About the Model
**Gemma3-270M** is a lightweight large language model developed by Google, designed for efficient inference and deployment in resource-constrained environments. It has 270 million parameters and supports natural language understanding and generation tasks. In this project, Gemma3-270M is used to process user queries and generate relevant responses via a REST API.
- Model files are stored locally in the `models--google--gemma-3-270m-it` directory.
- The model is loaded using Hugging Face Transformers and integrated with LangChain for prompt management and response extraction.
- All inference is performed on CPU for compatibility with AWS Lambda.

**The Gemma 3 includes the following key features:**

**Image and text input:** Multimodal capabilities let you input images and text to understand and analyze visual data. 

**128K token context:** Significantly large input context for analyzing more data and solving more complex problems.

**Function calling:** Build natural language interfaces for working with programming interfaces.
 
**Wide language support:** Work in your language or expand your AI application's language capabilities with support for over 140 languages.

**Developer friendly model sizes:** Choose a model size (270M, 1B, 4B, 12B, 27B) and precision level that works best for your task and compute resources.

## Services Used
This project leverages several AWS and open-source services:
- **AWS Lambda**: Runs the chatbot as a serverless container, handling incoming API requests and returning model responses.
- **AWS ECR (Elastic Container Registry)**: Stores the Docker image for deployment to Lambda.
- **API Gateway**: Provides a RESTful HTTP endpoint for users to interact with the chatbot.
- **AWS CloudWatch**: Collects logs and metrics for monitoring and troubleshooting.
- **Docker**: Containerizes the application for consistent deployment and dependency management.
- **Python**: Main programming language for the chatbot logic and API.
- **Flask**: Lightweight web framework for API development (used in local development and Lambda container).
- **LangChain**: Orchestrates LLM interactions, prompt templates, and response parsing.
- **Hugging Face Transformers**: Loads and runs the Gemma3-270M model for inference.

## Prerequisites
- Python 3.10 or higher
- Docker Desktop
- AWS CLI configured
- Basic understanding of REST APIs

## Getting Started
```bash
# Clone the repository
git clone <repository-url>
cd chatbot-beginner-task

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
```

## Development Flow Diagram
This diagram shows the complete flow from development to user interaction:
```mermaid
graph TD
    %% Runtime Phase
    G[User enters query in web interface & Displays non-streaming response to user]
    G -- GET /chat (user query) --> H[API Gateway & Routes query to Lambda]
    H -- Forward request --> I[AWS Lambda & Processes query and calls Gemma3-270M]
    I -- POST /invoke (LLM call) --> J[Gemma3-270M & Generates response for the query]
    J -- Response JSON --> I
    I -- Response JSON --> H
    H -- Response JSON --> G
```

## Deployment Pipeline
```
Source Code → Docker Build → AWS ECR → Lambda Deployment → API Gateway → Live Endpoint
```

## Development & Deployment Guide
### 1. Local Development
- Clone the repo and set up your Python environment as described.
- All model loading and pipeline setup is in `main.py` (outside the handler), ensuring fast Lambda cold starts.
- The Lambda handler in `lambda_handler.py` imports from `main.py` and processes API requests.

### 2. Docker Image Build
- Build your Docker image for Lambda (CPU-only torch):
  ```powershell
  docker buildx use lambda-builder
  docker buildx build `
    --platform linux/amd64 `
    --output type=docker `
    -t gemma-chatbot:lambda-amd64 .
  ```

### 3. Push to AWS ECR
- Tag and push your image:
  ```powershell
  docker tag gemma-chatbot:lambda-amd64 <your-ecr-uri>:lambda-amd64
  aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <your-ecr-uri>
  docker push <your-ecr-uri>:lambda-amd64
  ```

### 4. Deploy to AWS Lambda
- Create/update your Lambda function using the ECR image.
- Set memory to at least 1024 MB (increase if needed).
- Set timeout to 300 seconds or higher.

### 5. API Gateway Integration
- Create an HTTP API in API Gateway.
- Connect it to your Lambda function.
- Enable CORS for browser access.

### 6. Manual Testing
- **Lambda Console Test Event:**
  ```json
  {
    "body": "{\"query\": \"What is Gemma 3B?\"}"
  }
  ```
- **API Gateway Test (POST request):**
  ```json
  {
    "query": "What is Gemma 3B?"
  }
  ```
  - Set `Content-Type: application/json` header.

### 7. Troubleshooting
- If you see memory or timeout errors, increase Lambda memory and timeout.
- If you see import errors, check your `requirements.txt` and Dockerfile.

### 8. Monitoring
- Use AWS CloudWatch for logs and metrics.
- Monitor cold start times and memory usage.

## Success Criteria
- Functional chatbot with non-streaming responses
- Successful AWS Lambda deployment
- API Gateway integration working
- Monitoring and logging operational

---
**Technology Stack**: Python, LangChain, Gemma3-270M, AWS Lambda, Docker

