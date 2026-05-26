#!/bin/bash

set -e

echo "==========================================="
echo "LOCAL AI AGENTS SETUP"
echo "==========================================="

echo "Creating Python virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "==========================================="
echo "Recommended Ollama Models"
echo "==========================================="

echo "ollama pull qwen3-coder:30b"
echo "ollama pull qwen3.6:35b"
echo "ollama pull deepseek-r1:32b"
echo "ollama pull gemma4:e4b"

echo "==========================================="
echo "Recommended Ollama Settings"
echo "==========================================="

echo "launchctl setenv OLLAMA_CONTEXT_LENGTH 4096"
echo "launchctl setenv OLLAMA_KEEP_ALIVE 30m"
echo "launchctl setenv OLLAMA_NUM_PARALLEL 1"
echo "launchctl setenv OLLAMA_MAX_LOADED_MODELS 1"

echo "Restart Ollama afterward."

echo "==========================================="
echo "Setup Complete"
echo "==========================================="
