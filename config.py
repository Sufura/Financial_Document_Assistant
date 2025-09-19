"""
Configuration settings for Financial Document Q&A Assistant
"""

import os

# Ollama Configuration
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama2")

# File Upload Configuration
MAX_FILE_SIZE_MB = 50
ALLOWED_EXTENSIONS = ['.pdf', '.xlsx', '.xls']

# Processing Configuration
MAX_TEXT_LENGTH = 10000  # Maximum text length to process
MAX_FINANCIAL_ITEMS = 100  # Maximum financial items to extract

# UI Configuration
PAGE_TITLE = "Financial Document Q&A Assistant"
PAGE_ICON = "💰"

# Financial Keywords for Enhanced Detection
FINANCIAL_KEYWORDS = {
    'revenue': [
        'revenue', 'sales', 'income', 'turnover', 'gross sales', 'net sales',
        'total revenue', 'operating revenue', 'service revenue', 'product sales'
    ],
    'expenses': [
        'expenses', 'costs', 'expenditure', 'operating expenses', 'cost of goods sold',
        'cogs', 'administrative expenses', 'selling expenses', 'general expenses',
        'depreciation', 'amortization', 'interest expense'
    ],
    'profit': [
        'profit', 'net income', 'earnings', 'net profit', 'operating profit',
        'gross profit', 'ebitda', 'operating income', 'pretax income',
        'after tax profit', 'net earnings'
    ],
    'assets': [
        'assets', 'total assets', 'current assets', 'fixed assets', 'cash',
        'accounts receivable', 'inventory', 'property', 'equipment',
        'investments', 'goodwill', 'intangible assets'
    ],
    'liabilities': [
        'liabilities', 'debt', 'total liabilities', 'current liabilities',
        'long term debt', 'accounts payable', 'accrued expenses',
        'notes payable', 'bonds payable', 'deferred revenue'
    ],
    'equity': [
        'equity', 'shareholders equity', 'owners equity', 'stockholders equity',
        'retained earnings', 'common stock', 'preferred stock', 'capital stock',
        'additional paid in capital', 'treasury stock'
    ],
    'cash_flow': [
        'cash flow', 'operating cash flow', 'free cash flow', 'cash from operations',
        'cash from investing', 'cash from financing', 'net cash flow',
        'cash and cash equivalents'
    ]
}

# Chart Configuration
CHART_COLORS = [
    '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
    '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
]

# AI Model Configuration
AI_TEMPERATURE = 0.3  # Lower for more factual responses
AI_MAX_TOKENS = 500
AI_TOP_P = 0.9

# Error Messages
ERROR_MESSAGES = {
    'file_too_large': f'File size too large. Please upload files smaller than {MAX_FILE_SIZE_MB}MB.',
    'unsupported_format': f'Unsupported file type. Please upload {", ".join(ALLOWED_EXTENSIONS)} files.',
    'processing_failed': 'Document processing failed. Please try again with a different file.',
    'ollama_not_connected': 'Cannot connect to Ollama. Please make sure Ollama is running.',
    'no_financial_data': 'No financial data found in the document.',
    'analysis_failed': 'Financial analysis failed. Please check the document format.'
}
