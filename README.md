# Financial Document Q&A Assistant

A Streamlit-based web application that processes financial documents (PDF and Excel) and provides an interactive question-answering system using Ollama and local Small Language Models.

## Features

- 📄 **Document Processing**: Upload and process PDF and Excel financial documents
- 🤖 **AI-Powered Q&A**: Ask natural language questions about your financial data
- 💹 **Financial Analysis**: Extract and analyze revenue, expenses, profits, and other metrics
- 🔍 **Interactive Interface**: Clean, intuitive web interface with chat functionality
- 🏠 **Local Deployment**: Runs entirely on your local machine using Ollama

## Supported Document Types

- Income Statements
- Balance Sheets  
- Cash Flow Statements
- Financial Reports (PDF/Excel formats)

## Installation

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Install and set up Ollama:
   ```bash
   # Install Ollama from https://ollama.ai/
   # Pull a suitable model (e.g., llama2, mistral)
   ollama pull llama2
   ```

## Usage

1. Start the Streamlit application:
   ```bash
   streamlit run app.py
   ```
2. Upload your financial documents (PDF or Excel)
3. Ask questions about your financial data in natural language
4. Get instant insights and analysis

## Example Questions

- "What was the total revenue for Q3?"
- "Show me the operating expenses breakdown"
- "What's the profit margin for this period?"
- "Compare revenue between quarters"

## Requirements

- Python 3.8+
- Ollama installed locally
- At least 4GB RAM for model inference

## Project Structure

```
financial-qa-assistant/
├── app.py                 # Main Streamlit application
├── document_processor.py  # Document processing utilities
├── financial_analyzer.py  # Financial data extraction and analysis
├── qa_system.py          # Question-answering system
├── utils.py              # Helper utilities
├── requirements.txt      # Python dependencies
└── README.md            # This file
```
