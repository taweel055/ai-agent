#!/bin/bash
# GitHub Upload Script for AI Agent
# This script helps you upload the AI Agent project to GitHub

# Text colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== GitHub Upload Script ===${NC}"
echo "This script will help you upload the AI Agent project to GitHub."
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

# Step 1: Check for Git and install if needed
echo -e "${BLUE}Step 1: Checking for Git...${NC}"
if command_exists git; then
    echo -e "${GREEN}Git is already installed.${NC}"
else
    echo "Installing Git..."
    if command_exists brew; then
        brew install git
    else
        echo -e "${RED}Error: Homebrew is not installed. Please install Homebrew first.${NC}"
        echo "You can run the setup.sh script to install Homebrew."
        exit 1
    fi
    echo -e "${GREEN}Git installed successfully.${NC}"
fi

# Step 2: Initialize Git repository
echo -e "${BLUE}Step 2: Initializing Git repository...${NC}"
if [ -d ".git" ]; then
    echo -e "${YELLOW}Git repository already exists.${NC}"
else
    echo "Initializing Git repository..."
    git init
    echo -e "${GREEN}Git repository initialized.${NC}"
fi

# Step 3: Configure Git user (if not already configured)
echo -e "${BLUE}Step 3: Configuring Git user...${NC}"
if [ -z "$(git config --global user.name)" ] || [ -z "$(git config --global user.email)" ]; then
    echo -e "${YELLOW}Git user not fully configured.${NC}"
    
    # Get user name if not set
    if [ -z "$(git config --global user.name)" ]; then
        read -p "Enter your name for Git commits: " git_name
        git config --global user.name "$git_name"
    fi
    
    # Get user email if not set
    if [ -z "$(git config --global user.email)" ]; then
        read -p "Enter your email for Git commits: " git_email
        git config --global user.email "$git_email"
    fi
    
    echo -e "${GREEN}Git user configured.${NC}"
else
    echo -e "${GREEN}Git user already configured.${NC}"
    echo "Name: $(git config --global user.name)"
    echo "Email: $(git config --global user.email)"
fi

# Step 4: Add files to Git
echo -e "${BLUE}Step 4: Adding files to Git...${NC}"
git add .
echo -e "${GREEN}Files added to Git.${NC}"

# Step 5: Commit changes
echo -e "${BLUE}Step 5: Committing changes...${NC}"
git commit -m "Initial commit: AI Agent project"
echo -e "${GREEN}Changes committed.${NC}"

# Step 6: Create GitHub repository
echo -e "${BLUE}Step 6: Creating GitHub repository...${NC}"

# Check if GitHub CLI is installed
if command_exists gh; then
    echo "GitHub CLI is installed."
    echo "Would you like to create a new GitHub repository using GitHub CLI?"
    read -p "Create repository? (y/n): " create_repo
    
    if [[ $create_repo == "y" || $create_repo == "Y" ]]; then
        # Get repository name
        read -p "Enter repository name (default: ai-agent): " repo_name
        repo_name=${repo_name:-ai-agent}
        
        # Get repository visibility
        read -p "Make repository public? (y/n, default: y): " repo_public
        repo_public=${repo_public:-y}
        
        if [[ $repo_public == "y" || $repo_public == "Y" ]]; then
            visibility="--public"
        else
            visibility="--private"
        fi
        
        # Get repository description
        read -p "Enter repository description (optional): " repo_description
        if [ -n "$repo_description" ]; then
            description="--description \"$repo_description\""
        else
            description=""
        fi
        
        # Create repository
        echo "Creating GitHub repository..."
        gh repo create $repo_name $visibility $description
        
        # Add remote
        git remote add origin "https://github.com/$(gh api user | jq -r .login)/$repo_name.git"
        echo -e "${GREEN}GitHub repository created and remote added.${NC}"
    else
        echo -e "${YELLOW}Skipping GitHub repository creation.${NC}"
        echo "You'll need to manually create a repository and add the remote."
    fi
else
    echo -e "${YELLOW}GitHub CLI not installed. You'll need to manually create a repository.${NC}"
    echo "To install GitHub CLI, run: brew install gh"
    echo ""
    echo "After creating a repository on GitHub, run the following commands:"
    echo "git remote add origin https://github.com/yourusername/your-repo-name.git"
    echo "git push -u origin main"
    
    # Ask for manual remote addition
    read -p "Would you like to add a remote now? (y/n): " add_remote
    
    if [[ $add_remote == "y" || $add_remote == "Y" ]]; then
        read -p "Enter your GitHub username: " github_username
        read -p "Enter repository name: " repo_name
        
        git remote add origin "https://github.com/$github_username/$repo_name.git"
        echo -e "${GREEN}Remote added.${NC}"
    fi
fi

# Step 7: Push to GitHub
echo -e "${BLUE}Step 7: Pushing to GitHub...${NC}"
echo "Would you like to push the code to GitHub now?"
read -p "Push to GitHub? (y/n): " push_code

if [[ $push_code == "y" || $push_code == "Y" ]]; then
    # Check if remote exists
    if git remote -v | grep -q origin; then
        echo "Pushing to GitHub..."
        git push -u origin main || git push -u origin master
        echo -e "${GREEN}Code pushed to GitHub.${NC}"
    else
        echo -e "${RED}No remote repository configured.${NC}"
        echo "Please add a remote repository first."
    fi
else
    echo -e "${YELLOW}Skipping push to GitHub.${NC}"
    echo "You can push the code later with: git push -u origin main"
fi

# Final instructions
echo ""
echo -e "${BLUE}=== GitHub Upload Complete ===${NC}"
echo ""
echo -e "Your AI Agent project is now on GitHub!"
echo -e "Repository URL: $(git remote -v | grep push | awk '{print $2}')"
echo ""
echo -e "To clone this repository on another machine:"
echo -e "git clone $(git remote -v | grep push | awk '{print $2}')"
echo ""
echo -e "${GREEN}Happy coding!${NC}"
