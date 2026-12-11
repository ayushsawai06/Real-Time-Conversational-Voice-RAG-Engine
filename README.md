# Real-Time Conversational Voice RAG Engine

An end-to-end voice question-answering service built with FastAPI, Whisper ASR,
vector search, Mistral, ElevenLabs text-to-speech, Docker, and AWS ECS.

## 1. Project overview

The application provides a browser interface and REST API for the following
workflow:

1. A user pastes knowledge text or records a microphone question.
2. Text is split into overlapping chunks and stored in the in-memory vector
   index.
3. The question is embedded with the same deterministic local token hashing
   strategy.
4. Relevant chunks are returned from vector search and passed to Mistral as
   grounded context.
5. The answer is rendered in the chat and can be converted to speech with
   ElevenLabs when configured.

The source tree is:

```text
voice-rag-engine/
├── src/voice_rag/
│   ├── api/routes.py          # REST endpoints
│   ├── services/asr.py        # Whisper ASR
│   ├── services/rag.py        # Chunking and vector search
│   ├── services/llm.py        # Mistral generation
│   ├── services/tts.py        # ElevenLabs synthesis
│   └── static/               # Browser microphone and chat UI
├── tests/                    # API and RAG tests
├── scripts/                  # Windows setup and run scripts
├── infra/ecs-task.yaml       # AWS ECS/Fargate CloudFormation stack
├── Dockerfile
└── docker-compose.yml
```

## 2. Requirements

- Windows 10 or 11
- Python 3.10 or newer
- PowerShell
- A modern browser with microphone support
- Optional: Docker Desktop
- Optional: Mistral API key
- Optional: ElevenLabs API key and voice ID
- Optional: AWS CLI for ECS deployment

For Whisper, install the optional dependencies and FFmpeg. The Docker image
installs FFmpeg automatically. For a native Windows setup, FFmpeg must be
available on `PATH`.

## 3. First-time local setup

Open PowerShell in the project directory:

```powershell
Set-Location "E:\Projects\Generative AI and Voice AI"
.\scripts\setup.ps1
Copy-Item .env.example .env
```

The setup script creates `.venv`, upgrades pip, and installs the project in
editable mode. Activate the virtual environment manually if needed:

```powershell
.\.venv\Scripts\Activate.ps1
python --version
python -m pip show voice-rag-engine
```

If PowerShell blocks script execution, activate with:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
```

Do not commit `.env`; it is excluded by `.gitignore`.

## 4. Configure providers

Open `.env` and configure the providers you have:

```dotenv
APP_NAME=Conversational Voice RAG
APP_ENV=development
MISTRAL_API_KEY=
MISTRAL_MODEL=mistral-small-latest
ELEVENLABS_API_KEY=
ELEVENLABS_VOICE_ID=
WHISPER_MODEL=base
CHUNK_SIZE=800
CHUNK_OVERLAP=100
TOP_K=4
```

With no API keys, the project remains usable in development fallback mode:

- ASR reports fallback and transcription asks the user to configure Whisper.
- Mistral reports fallback and returns concise source context.
- ElevenLabs reports fallback and no speech is generated until configured.

Install optional provider packages:

```powershell
.\.venv\Scripts\python.exe -m pip install `
  openai-whisper `
  mistralai `
  elevenlabs `
  langchain `
  langchain-community `
  faiss-cpu
```

Whisper models are downloaded on first use. Start with `base` for a balance of
speed and accuracy.

## 5. Run the complete workflow locally

Start the API and browser UI:

```powershell
.\scripts\run.ps1
```

Or run the server directly:

```powershell
.\.venv\Scripts\python.exe -m uvicorn voice_rag.main:app `
  --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

Use the UI in this order:

1. Enter a document title.
2. Paste knowledge text into the document area.
3. Select **Index document**.
4. Ask a question in the chat box, or select **Mic** to record.
5. Review the answer and source score/citation shown below it.

Microphone access requires `localhost` or HTTPS. Stop the server with `Ctrl+C`.

## 6. REST API workflow

Check provider readiness:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/api/health"
```

Index a source document:

```powershell
$body = @{
  title = "Architecture FAQ"
  text  = "The application uses Python, Whisper, vector search, Mistral, ElevenLabs, Docker, and AWS."
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/ingest" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

Ask a grounded question:

```powershell
$body = @{
  question = "Which cloud platform is used?"
  history  = @()
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/ask" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

Transcribe an audio file:

```powershell
$form = @{ file = Get-Item ".\recording.wav" }
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/transcribe" `
  -Method Post `
  -Form $form
```

Synthesize speech:

```powershell
$body = @{ text = "This is a test answer." } | ConvertTo-Json
$response = Invoke-WebRequest `
  -Uri "http://127.0.0.1:8000/api/speak" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

This endpoint returns `503` until ElevenLabs credentials are configured.

## 7. Testing

Run the complete test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The tests cover:

- API health readiness
- Text ingestion and chunk indexing
- Grounded question answering
- Vector-store search behavior

The local API can also be smoke-tested while running:

```powershell
curl.exe http://127.0.0.1:8000/api/health
curl.exe http://127.0.0.1:8000/
```

## 8. Docker workflow

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Build and run:

```powershell
docker compose up --build
```

Open `http://localhost:8000`. Stop and remove containers:

```powershell
docker compose down
```

Build only:

```powershell
docker build -t voice-rag-engine:latest .
```

Run the built image:

```powershell
docker run --rm -p 8000:8000 --env-file .env voice-rag-engine:latest
```

The Compose configuration mounts `./data` into `/app/data` so uploaded audio
and future persisted data remain available across container restarts.

## 9. AWS ECS deployment workflow

The [ECS CloudFormation template](infra/ecs-task.yaml) creates an ECS cluster,
task execution role, CloudWatch log group, task definition, and Fargate service.

Create an ECR repository and push the image:

```powershell
aws sts get-caller-identity
aws ecr create-repository --repository-name voice-rag-engine

$ACCOUNT = aws sts get-caller-identity --query Account --output text
$REGION = "us-east-1"
$IMAGE = "$ACCOUNT.dkr.ecr.$REGION.amazonaws.com/voice-rag-engine:latest"

aws ecr get-login-password --region $REGION |
  docker login --username AWS --password-stdin "$ACCOUNT.dkr.ecr.$REGION.amazonaws.com"

docker build -t $IMAGE .
docker push $IMAGE
```

Deploy with existing subnets and security groups:

```powershell
$SUBNETS = "subnet-12345678,subnet-87654321"
$SECURITY_GROUPS = "sg-12345678"

aws cloudformation deploy `
  --template-file infra/ecs-task.yaml `
  --stack-name voice-rag-engine `
  --capabilities CAPABILITY_IAM `
  --parameter-overrides `
    ContainerImage=$IMAGE `
    SubnetIds=$SUBNETS `
    SecurityGroupIds=$SECURITY_GROUPS
```

The security group must allow inbound TCP port `8000` from the expected client
network or load balancer. For public access, assign a load balancer and
certificate, and restrict direct ECS task access.

Retrieve stack outputs:

```powershell
aws cloudformation describe-stacks `
  --stack-name voice-rag-engine `
  --query "Stacks[0].Outputs"
```

Use AWS Secrets Manager or ECS task secrets for API keys. Do not place real
credentials in the CloudFormation template or container environment file.

## 10. Troubleshooting

| Problem | Resolution |
| --- | --- |
| Virtual environment cannot activate | Run `Set-ExecutionPolicy -Scope Process Bypass`, then activate again |
| Port 8000 is in use | Run on another port, such as `--port 8001` |
| Browser microphone is unavailable | Use `localhost` or HTTPS and allow microphone permission |
| ASR status is fallback | Install Whisper and FFmpeg, then set `WHISPER_MODEL` |
| LLM status is fallback | Set `MISTRAL_API_KEY` in `.env` |
| TTS status is fallback | Set `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID` |
| Docker cannot find `.env` | Run `Copy-Item .env.example .env` |
| ECS task fails to start | Verify ECR image URI, subnet connectivity, security group, and CloudWatch logs |
