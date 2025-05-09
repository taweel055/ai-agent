#!/usr/bin/env python3
"""
AI Agent Main Entry Point

This script serves as the main entry point for the AI agent system.
It initializes the necessary components, loads configuration, and starts the agent.
"""

import os
import sys
import logging
import argparse
import asyncio
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/agent.log", mode="a")
    ]
)
logger = logging.getLogger(__name__)

# Import agent modules
from agents.planner import PlannerAgent
from agents.researcher import ResearcherAgent
from agents.executor import ExecutorAgent

# Import tool modules
from tools.whatsapp_api import WhatsAppAPI, SendWhatsAppMessageTool, SendWhatsAppTemplateTool
from tools.calendar_api import GoogleCalendarAPI, ListCalendarEventsTool, CreateCalendarEventTool
from tools.whisper_transcriber import WhisperTranscriber, TranscribeAudioFileTool, TranscribeAudioFromURLTool
from tools.open_interpreter import OpenInterpreter, ExecuteCodeTool, ExecutePythonTool, ExecuteShellTool

# Import LLM modules
try:
    from langchain_openai import ChatOpenAI
    from langchain_anthropic import ChatAnthropic
    from langchain_community.llms import Ollama
except ImportError:
    logger.warning("Some LLM providers could not be imported. Make sure to install the required packages.")

# Import memory modules
try:
    from langchain_community.vectorstores import Chroma
    from langchain_community.vectorstores import Weaviate
    from langchain_community.embeddings import HuggingFaceEmbeddings
except ImportError:
    logger.warning("Some memory providers could not be imported. Make sure to install the required packages.")


class AIAgent:
    """Main AI Agent class that coordinates all components."""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        """
        Initialize the AI Agent.
        
        Args:
            config_path: Path to the configuration file
        """
        self.config_path = config_path
        self.config = self._load_config()
        
        # Create directories if they don't exist
        os.makedirs("logs", exist_ok=True)
        os.makedirs("data/memory", exist_ok=True)
        
        # Configure logging based on settings
        self._configure_logging()
        
        # Initialize components
        self.llm = self._initialize_llm()
        self.memory_client = self._initialize_memory()
        self.tools = self._initialize_tools()
        self.agents = self._initialize_agents()
        
        logger.info("AI Agent initialized successfully")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(self.config_path, "r") as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"Error loading configuration: {str(e)}")
            sys.exit(1)
    
    def _configure_logging(self) -> None:
        """Configure logging based on settings."""
        log_config = self.config.get("logging", {})
        log_level = getattr(logging, log_config.get("level", "INFO"))
        log_format = log_config.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
        log_file = log_config.get("file", "logs/agent.log")
        
        # Create a new logger with the specified configuration
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)
            
        logging.basicConfig(
            level=log_level,
            format=log_format,
            handlers=[
                logging.StreamHandler(sys.stdout),
                logging.FileHandler(log_file, mode="a")
            ]
        )
        
        logger.info(f"Logging configured with level {log_level}")
    
    def _initialize_llm(self):
        """Initialize the language model based on configuration."""
        llm_config = self.config.get("llm", {})
        provider = llm_config.get("provider", "ollama")
        model = llm_config.get("model", "llama3")
        temperature = llm_config.get("temperature", 0.7)
        max_tokens = llm_config.get("max_tokens", 4096)
        
        try:
            if provider == "ollama":
                api_base = llm_config.get("api_base", "http://localhost:11434/api")
                return Ollama(
                    model=model,
                    temperature=temperature,
                    base_url=api_base
                )
            elif provider == "openai":
                api_key = os.environ.get("OPENAI_API_KEY")
                if not api_key:
                    logger.warning("OPENAI_API_KEY not found in environment variables")
                return ChatOpenAI(
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    api_key=api_key
                )
            elif provider == "anthropic":
                api_key = os.environ.get("ANTHROPIC_API_KEY")
                if not api_key:
                    logger.warning("ANTHROPIC_API_KEY not found in environment variables")
                return ChatAnthropic(
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    api_key=api_key
                )
            else:
                logger.error(f"Unsupported LLM provider: {provider}")
                sys.exit(1)
        except Exception as e:
            logger.error(f"Error initializing LLM: {str(e)}")
            sys.exit(1)
    
    def _initialize_memory(self):
        """Initialize the memory system based on configuration."""
        memory_config = self.config.get("memory", {})
        provider = memory_config.get("provider", "chroma")
        persist_directory = memory_config.get("persist_directory", "./data/memory")
        collection_name = memory_config.get("collection_name", "agent_memory")
        embedding_model = memory_config.get("embedding_model", "all-MiniLM-L6-v2")
        
        try:
            # Initialize embeddings
            embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
            
            if provider == "chroma":
                return Chroma(
                    persist_directory=persist_directory,
                    embedding_function=embeddings,
                    collection_name=collection_name
                )
            elif provider == "weaviate":
                return Weaviate(
                    client=None,  # Initialize with actual client in production
                    index_name=collection_name,
                    text_key="text",
                    embedding=embeddings
                )
            else:
                logger.error(f"Unsupported memory provider: {provider}")
                return None
        except Exception as e:
            logger.error(f"Error initializing memory: {str(e)}")
            return None
    
    def _initialize_tools(self) -> Dict[str, Any]:
        """Initialize tools based on configuration."""
        tools = {}
        tool_config = self.config.get("tools", {})
        
        # Initialize WhatsApp API tools
        if tool_config.get("whatsapp", {}).get("enabled", False):
            try:
                whatsapp_api = WhatsAppAPI()
                tools["send_whatsapp_message"] = SendWhatsAppMessageTool(whatsapp_api)
                tools["send_whatsapp_template"] = SendWhatsAppTemplateTool(whatsapp_api)
                logger.info("WhatsApp API tools initialized")
            except Exception as e:
                logger.error(f"Error initializing WhatsApp API tools: {str(e)}")
        
        # Initialize Google Calendar API tools
        if tool_config.get("calendar", {}).get("enabled", False):
            try:
                calendar_config = tool_config.get("calendar", {})
                calendar_api = GoogleCalendarAPI(
                    credentials_path=calendar_config.get("credentials_path"),
                    token_path=calendar_config.get("token_path")
                )
                tools["list_calendar_events"] = ListCalendarEventsTool(calendar_api)
                tools["create_calendar_event"] = CreateCalendarEventTool(calendar_api)
                logger.info("Google Calendar API tools initialized")
            except Exception as e:
                logger.error(f"Error initializing Google Calendar API tools: {str(e)}")
        
        # Initialize Whisper transcriber tools
        if tool_config.get("whisper", {}).get("enabled", False):
            try:
                whisper_config = tool_config.get("whisper", {})
                transcriber = WhisperTranscriber(
                    model=whisper_config.get("model", "whisper-1")
                )
                tools["transcribe_audio_file"] = TranscribeAudioFileTool(transcriber)
                tools["transcribe_audio_from_url"] = TranscribeAudioFromURLTool(transcriber)
                logger.info("Whisper transcriber tools initialized")
            except Exception as e:
                logger.error(f"Error initializing Whisper transcriber tools: {str(e)}")
        
        # Initialize Open Interpreter tools
        if tool_config.get("open_interpreter", {}).get("enabled", False):
            try:
                interpreter_config = tool_config.get("open_interpreter", {})
                interpreter = OpenInterpreter(
                    timeout=interpreter_config.get("timeout", 60)
                )
                tools["execute_code"] = ExecuteCodeTool(interpreter)
                tools["execute_python"] = ExecutePythonTool(interpreter)
                tools["execute_shell"] = ExecuteShellTool(interpreter)
                logger.info("Open Interpreter tools initialized")
            except Exception as e:
                logger.error(f"Error initializing Open Interpreter tools: {str(e)}")
        
        return tools
    
    def _initialize_agents(self) -> Dict[str, Any]:
        """Initialize agents based on configuration."""
        agents = {}
        agent_config = self.config.get("agents", {})
        
        # Initialize Planner agent
        if agent_config.get("planner", {}).get("enabled", True):
            try:
                planner_tools = [
                    self.tools[tool_name]
                    for tool_name in agent_config.get("planner", {}).get("tools", [])
                    if tool_name in self.tools
                ]
                agents["planner"] = PlannerAgent(
                    llm=self.llm,
                    tools=planner_tools
                )
                logger.info("Planner agent initialized")
            except Exception as e:
                logger.error(f"Error initializing Planner agent: {str(e)}")
        
        # Initialize Researcher agent
        if agent_config.get("researcher", {}).get("enabled", True):
            try:
                researcher_tools = [
                    self.tools[tool_name]
                    for tool_name in agent_config.get("researcher", {}).get("tools", [])
                    if tool_name in self.tools
                ]
                agents["researcher"] = ResearcherAgent(
                    llm=self.llm,
                    tools=researcher_tools,
                    memory_client=self.memory_client
                )
                logger.info("Researcher agent initialized")
            except Exception as e:
                logger.error(f"Error initializing Researcher agent: {str(e)}")
        
        # Initialize Executor agent
        if agent_config.get("executor", {}).get("enabled", True):
            try:
                executor_tools = [
                    self.tools[tool_name]
                    for tool_name in agent_config.get("executor", {}).get("tools", [])
                    if tool_name in self.tools
                ]
                agents["executor"] = ExecutorAgent(
                    llm=self.llm,
                    tools=executor_tools
                )
                logger.info("Executor agent initialized")
            except Exception as e:
                logger.error(f"Error initializing Executor agent: {str(e)}")
        
        return agents
    
    async def process_task(self, task: str) -> Dict[str, Any]:
        """
        Process a task using the agent system.
        
        Args:
            task: The task to process
            
        Returns:
            The result of processing the task
        """
        logger.info(f"Processing task: {task}")
        
        try:
            # 1. Create a plan using the Planner agent
            if "planner" in self.agents:
                plan = await self.agents["planner"].plan(task)
                logger.info(f"Plan created with {len(plan.get('steps', []))} steps")
            else:
                plan = {"steps": [{"description": task, "agent": "executor", "status": "pending"}]}
            
            # 2. Execute each step in the plan
            results = []
            for step in plan.get("steps", []):
                step_description = step.get("description", "")
                agent_type = step.get("agent", "executor")
                
                logger.info(f"Executing step: {step_description} with agent: {agent_type}")
                
                if agent_type == "researcher" and "researcher" in self.agents:
                    # Use the Researcher agent for research tasks
                    step_result = await self.agents["researcher"].research(step_description)
                elif agent_type == "executor" and "executor" in self.agents:
                    # Use the Executor agent for execution tasks
                    step_result = await self.agents["executor"].execute(step_description)
                else:
                    # Default to Executor agent
                    if "executor" in self.agents:
                        step_result = await self.agents["executor"].execute(step_description)
                    else:
                        step_result = {
                            "status": "failed",
                            "error": f"No agent available for type: {agent_type}"
                        }
                
                # Update step status
                step["status"] = step_result.get("status", "failed")
                step["result"] = step_result
                
                results.append({
                    "description": step_description,
                    "agent": agent_type,
                    "status": step["status"],
                    "result": step_result
                })
            
            # 3. Compile the final result
            success_count = sum(1 for result in results if result.get("status") == "completed")
            total_count = len(results)
            
            return {
                "task": task,
                "success": success_count == total_count,
                "steps_completed": success_count,
                "total_steps": total_count,
                "results": results,
                "plan": plan
            }
            
        except Exception as e:
            logger.error(f"Error processing task: {str(e)}")
            return {
                "task": task,
                "success": False,
                "error": str(e)
            }


async def main():
    """Main entry point for the AI agent."""
    parser = argparse.ArgumentParser(description="AI Agent")
    parser.add_argument("--config", type=str, default="config/settings.yaml", help="Path to configuration file")
    parser.add_argument("--task", type=str, help="Task to process")
    args = parser.parse_args()
    
    # Initialize the AI agent
    agent = AIAgent(config_path=args.config)
    
    if args.task:
        # Process the specified task
        result = await agent.process_task(args.task)
        print("\nTask Result:")
        print(f"Task: {result['task']}")
        print(f"Success: {result['success']}")
        
        if "error" in result:
            print(f"Error: {result['error']}")
        else:
            print(f"Steps Completed: {result['steps_completed']}/{result['total_steps']}")
            
            print("\nResults:")
            for i, step_result in enumerate(result.get("results", []), 1):
                print(f"\nStep {i}: {step_result['description']}")
                print(f"Agent: {step_result['agent']}")
                print(f"Status: {step_result['status']}")
                
                if step_result.get("result", {}).get("summary"):
                    print(f"Summary: {step_result['result']['summary']}")
    else:
        print("No task specified. Use --task to specify a task to process.")


if __name__ == "__main__":
    asyncio.run(main())
