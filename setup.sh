#!/bin/bash
# AI Agent Setup Script for macOS
# This script automates the setup process for the AI Agent system

# Text colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== AI Agent Setup Script ===${NC}"
echo "This script will set up the AI Agent system on your Mac."
echo "It will install Homebrew (if needed), Ollama, pull the Llama3 model,"
echo "set up a Python virtual environment, and install dependencies."
echo ""
echo -e "${YELLOW}Note: You may be prompted for your password for some operations.${NC}"
echo ""

# Check if script is run from the ai-agent directory
if [ ! -f "main.py" ]; then
    echo -e "${RED}Error: This script must be run from the ai-agent directory.${NC}"
    echo "Please navigate to the ai-agent directory and try again."
    exit 1
fi

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Step 1: Check for Homebrew and install if needed
echo -e "${BLUE}Step 1: Checking for Homebrew...${NC}"
if command_exists brew; then
    echo -e "${GREEN}Homebrew is already installed.${NC}"
else
    echo "Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    
    # Add Homebrew to PATH if needed
    if ! command_exists brew; then
        echo -e "${YELLOW}Adding Homebrew to PATH...${NC}"
        if [[ $(uname -m) == 'arm64' ]]; then
            echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
            eval "$(/opt/homebrew/bin/brew shellenv)"
        else
            echo 'eval "$(/usr/local/bin/brew shellenv)"' >> ~/.zprofile
            eval "$(/usr/local/bin/brew shellenv)"
        fi
    fi
    
    echo -e "${GREEN}Homebrew installed successfully.${NC}"
fi

# Step 2: Install Ollama
echo -e "${BLUE}Step 2: Installing Ollama...${NC}"
if command_exists ollama; then
    echo -e "${GREEN}Ollama is already installed.${NC}"
else
    echo "Installing Ollama..."
    brew install ollama
    echo -e "${GREEN}Ollama installed successfully.${NC}"
fi

# Step 3: Start Ollama service
echo -e "${BLUE}Step 3: Starting Ollama service...${NC}"
# Check if Ollama is already running
if pgrep -x "ollama" > /dev/null; then
    echo -e "${GREEN}Ollama service is already running.${NC}"
else
    echo "Starting Ollama service in the background..."
    ollama serve &
    # Wait for Ollama to start
    sleep 5
    echo -e "${GREEN}Ollama service started.${NC}"
fi

# Step 4: Pull the Llama3 model
echo -e "${BLUE}Step 4: Pulling the Llama3 model...${NC}"
echo "This may take some time depending on your internet connection..."
ollama pull llama3
echo -e "${GREEN}Llama3 model pulled successfully.${NC}"

# Step 5: Set up Python virtual environment
echo -e "${BLUE}Step 5: Setting up Python virtual environment...${NC}"
if [ -d ".venv" ]; then
    echo -e "${GREEN}Virtual environment already exists.${NC}"
else
    echo "Creating virtual environment..."
    python3 -m venv .venv
    echo -e "${GREEN}Virtual environment created.${NC}"
fi

# Step 6: Activate virtual environment and install dependencies
echo -e "${BLUE}Step 6: Installing dependencies...${NC}"
echo "Activating virtual environment..."
source .venv/bin/activate
echo "Installing required packages..."
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}Dependencies installed successfully.${NC}"

# Step 7: Create necessary directories
echo -e "${BLUE}Step 7: Creating necessary directories...${NC}"
mkdir -p data/memory logs
echo -e "${GREEN}Directories created.${NC}"

# Step 8: Set up .env file
echo -e "${BLUE}Step 8: Setting up environment variables...${NC}"
if [ -f ".env" ]; then
    echo -e "${YELLOW}A .env file already exists. Skipping this step.${NC}"
    echo "You can manually edit the .env file to add your API keys."
else
    echo "Creating .env file from template..."
    cp .env.example .env
    echo -e "${GREEN}.env file created.${NC}"
    echo -e "${YELLOW}Please edit the .env file to add your API keys.${NC}"
fi

# Step 9: Verify Ollama is working
echo -e "${BLUE}Step 9: Verifying Ollama is working...${NC}"
echo "Testing Ollama with a simple query..."
RESPONSE=$(ollama run llama3 "Say hello" 2>&1)
if [[ $RESPONSE == *"error"* ]]; then
    echo -e "${RED}There was an issue with Ollama:${NC}"
    echo "$RESPONSE"
    echo -e "${YELLOW}Please check the Ollama service and try again.${NC}"
else
    echo -e "${GREEN}Ollama is working correctly.${NC}"
fi

# Final instructions
echo ""
echo -e "${BLUE}=== Setup Complete ===${NC}"
echo ""
echo -e "To use the AI Agent:"
echo -e "1. Make sure you've added your API keys to the ${YELLOW}.env${NC} file"
echo -e "2. Activate the virtual environment: ${YELLOW}source .venv/bin/activate${NC}"
echo -e "3. Run a task: ${YELLOW}python main.py --task \"Your task here\"${NC}"
echo ""
echo -e "For more detailed instructions, see the ${YELLOW}SETUP.md${NC} and ${YELLOW}README.md${NC} files."
echo ""
echo -e "${GREEN}Happy agent-ing!${NC}"
