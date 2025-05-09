# AI Agent System

A modular, extensible AI agent system built with LangChain that combines multiple specialized agents and tools to accomplish complex tasks.

## Overview

This AI agent system is designed to break down complex tasks into manageable steps and execute them using specialized agents:

- **Planner Agent**: Creates detailed plans by breaking down tasks into logical steps
- **Researcher Agent**: Gathers and analyzes information from various sources
- **Executor Agent**: Carries out specific actions using available tools

The system integrates with various external services and tools:

- WhatsApp API for messaging
- Google Calendar API for calendar management
- OpenAI Whisper for audio transcription
- Open Interpreter for executing code in various languages

## Project Structure

```
ai-agent/
│
├── llm/                     # Local model controller (Ollama / LM Studio)
├── memory/                  # ChromaDB or Weaviate index setup
├── agents/                  # LangChain + CrewAI agents
│   ├── planner.py
│   ├── researcher.py
│   └── executor.py
├── tools/
│   ├── whatsapp_api.py
│   ├── calendar_api.py
│   ├── whisper_transcriber.py
│   └── open_interpreter.py
├── config/
│   ├── settings.yaml
│   └── prompt_templates/
├── main.py                  # Entry point
└── logs/
```

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/ai-agent.git
   cd ai-agent
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

## Configuration

The system is configured through YAML files in the `config` directory:

- `settings.yaml`: Main configuration file for LLM, memory, agents, and tools
- `prompt_templates/system_prompts.yaml`: System prompts for different agents

### API Keys and Credentials

The following API keys and credentials are required for full functionality:

- **OpenAI API Key**: For Whisper transcription and optional LLM
- **WhatsApp Business API**: For WhatsApp messaging
- **Google Calendar API**: For calendar operations (requires OAuth setup)

## Usage

Run the agent with a specific task:

```bash
python main.py --task "Research the latest advancements in AI and create a summary document"
```

Or specify a custom configuration file:

```bash
python main.py --config custom_config.yaml --task "Schedule a team meeting for next week"
```

## Extending the System

### Adding New Tools

1. Create a new tool file in the `tools` directory
2. Implement the tool class extending `BaseTool` from LangChain
3. Add the tool to the configuration in `settings.yaml`

### Adding New Agents

1. Create a new agent file in the `agents` directory
2. Implement the agent class with appropriate methods
3. Add the agent to the configuration in `settings.yaml`
4. Update the main processing logic in `main.py` if needed

## Examples

### Example 1: Schedule a Meeting

```bash
python main.py --task "Schedule a team meeting for next Tuesday at 2 PM with John, Sarah, and Mike about the Q3 planning"
```

### Example 2: Research and Summarize

```bash
python main.py --task "Research the impact of AI on healthcare in the last 5 years and create a summary document"
```

### Example 3: Execute Code and Analyze Data

```bash
python main.py --task "Download the latest COVID-19 data, create a visualization of trends by country, and send it to me via WhatsApp"
```

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
