# AI Agent Setup Guide for macOS

This guide will walk you through setting up the AI Agent system on your Mac, including installing local LLMs, configuring APIs, and running your first task.

## 1. Prerequisites

Ensure you have the following installed on your Mac:

- Python 3.9+ (`python --version` to check)
- pip (Python package manager)
- Homebrew (for installing Ollama)

If you don't have Homebrew installed, run:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

## 2. Install Ollama for Local LLM Support

Ollama allows you to run large language models locally on your Mac.

```bash
# Install Ollama using Homebrew
brew install ollama

# Start the Ollama service
ollama serve

# In a new terminal, pull the Llama3 model (or another model of your choice)
ollama pull llama3
```

Verify Ollama is working:

```bash
ollama run llama3 "Hello, how are you?"
```

You should see a response from the model.

## 3. Set Up the Python Environment

Navigate to your AI Agent directory and set up a virtual environment:

```bash
cd /path/to/ai-agent
python -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 4. Configure Environment Variables

Create a `.env` file based on the provided example:

```bash
cp .env.example .env
```

Open the `.env` file in your favorite text editor and add your API keys:

```bash
# OpenAI API Key (for Whisper transcription)
OPENAI_API_KEY=your_openai_api_key_here

# WhatsApp Business API Credentials (if using WhatsApp)
WHATSAPP_API_KEY=your_whatsapp_api_key_here
WHATSAPP_PHONE_NUMBER_ID=your_whatsapp_phone_number_id_here
```

### 4.1 Get an OpenAI API Key

1. Go to [OpenAI's platform](https://platform.openai.com/signup)
2. Create an account or sign in
3. Navigate to API keys section
4. Create a new secret key
5. Copy the key to your `.env` file

### 4.2 Set Up WhatsApp Business API (Optional)

To use the WhatsApp integration:

1. Create a [Meta for Developers](https://developers.facebook.com/) account
2. Set up a WhatsApp Business App
3. Follow the instructions to get your API key and phone number ID
4. Add these to your `.env` file

### 4.3 Set Up Google Calendar API (Optional)

To use the Google Calendar integration:

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the Google Calendar API
4. Create OAuth 2.0 credentials
5. Download the credentials JSON file and save it as `config/credentials.json`

The first time you run a calendar operation, you'll be prompted to authorize the application.

## 5. Configure the AI Agent

Edit the `config/settings.yaml` file to customize your agent:

```yaml
# LLM Settings
llm:
  provider: "ollama"  # Using local Ollama
  model: "llama3"     # The model you pulled
  api_base: "http://localhost:11434/api"
```

You can enable or disable specific tools based on which APIs you've configured:

```yaml
# Tool Settings
tools:
  whatsapp:
    enabled: true  # Set to false if you haven't set up WhatsApp
  
  calendar:
    enabled: true  # Set to false if you haven't set up Google Calendar
  
  whisper:
    enabled: true  # Set to false if you haven't set up OpenAI
```

## 6. Create Required Directories

Ensure the necessary directories exist:

```bash
mkdir -p data/memory logs
```

## 7. Run Your First Task

Now you're ready to run your first task:

```bash
python main.py --task "What's the weather like in New York today?"
```

For a more complex task that uses the research and execution capabilities:

```bash
python main.py --task "Research the top 3 AI breakthroughs of 2023 and create a summary"
```

## 8. Troubleshooting

### Ollama Issues

If you encounter issues with Ollama:

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
pkill ollama
ollama serve
```

### API Connection Issues

If you have issues connecting to APIs:

1. Verify your API keys in the `.env` file
2. Check your internet connection
3. Look at the logs in the `logs` directory for specific error messages

### Python Dependency Issues

If you encounter dependency issues:

```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

## 9. Next Steps

- Try different LLMs by pulling them with Ollama: `ollama pull mistral` or `ollama pull phi`
- Customize the system prompts in `config/prompt_templates/system_prompts.yaml`
- Add your own tools by creating new files in the `tools` directory

## 10. Running in Production

For running the agent continuously:

```bash
nohup python main.py --task "Monitor my emails and summarize important ones" > agent.log 2>&1 &
```

This will run the agent in the background, with output logged to `agent.log`.
