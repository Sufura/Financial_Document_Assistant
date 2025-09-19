"""
Question-Answering system using Ollama for financial document analysis.
"""

import requests
import json
from typing import Dict, List, Optional
import streamlit as st


class FinancialQASystem:
    """Question-Answering system for financial documents using Ollama."""
    
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.ollama_url = ollama_url
        self.model_name = "llama2"  # Default model
        self.conversation_history = []
        
    def check_ollama_connection(self) -> bool:
        """Check if Ollama is running and accessible."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def get_available_models(self) -> List[str]:
        """Get list of available models from Ollama."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except requests.exceptions.RequestException:
            return []
    
    def set_model(self, model_name: str):
        """Set the model to use for Q&A."""
        self.model_name = model_name
    
    def generate_context_prompt(self, processed_doc: Dict, analysis: Dict) -> str:
        """Generate context prompt from document and analysis data."""
        context = "You are a financial analyst assistant. You have access to the following financial document data:\n\n"
        
        # Document summary
        if processed_doc.get('success', False):
            context += f"Document Type: {processed_doc['type'].upper()}\n"
            
            # Financial data summary
            financial_data = processed_doc.get('financial_data', {})
            for category, items in financial_data.items():
                if items and category != 'numbers':
                    context += f"\n{category.title()} Data:\n"
                    for item in items[:5]:  # Limit to first 5 items
                        if isinstance(item, dict):
                            context += f"  - {item['raw_text']}\n"
        
        # Analysis summary
        if analysis.get('success', False):
            key_metrics = analysis.get('key_metrics', {})
            if key_metrics:
                context += "\nKey Financial Metrics:\n"
                for category, metrics in key_metrics.items():
                    context += f"  {category.title()}: Total ${metrics['total']:,.2f}, Average ${metrics['average']:,.2f}\n"
            
            ratios = analysis.get('ratios', {})
            if ratios:
                context += "\nFinancial Ratios:\n"
                for ratio_name, value in ratios.items():
                    context += f"  {ratio_name.replace('_', ' ').title()}: {value:.2f}%\n"
            
            insights = analysis.get('insights', [])
            if insights:
                context += "\nKey Insights:\n"
                for insight in insights[:3]:  # Limit to first 3 insights
                    context += f"  - {insight}\n"
        
        context += "\nPlease answer questions about this financial data accurately and provide specific numbers when available. If you don't have the exact information, say so clearly.\n\n"
        
        return context
    
    def ask_question(self, question: str, context: str) -> Dict:
        """
        Ask a question about the financial data using Ollama.
        
        Args:
            question: User's question
            context: Financial data context
            
        Returns:
            Dict containing the response and metadata
        """
        try:
            # Prepare the prompt
            full_prompt = f"{context}\nUser Question: {question}\n\nAnswer:"
            
            # Prepare request payload
            payload = {
                "model": self.model_name,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,  # Lower temperature for more factual responses
                    "top_p": 0.9,
                    "max_tokens": 500
                }
            }
            
            # Make request to Ollama
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get('response', '').strip()
                
                # Add to conversation history
                self.conversation_history.append({
                    'question': question,
                    'answer': answer,
                    'model': self.model_name
                })
                
                return {
                    'answer': answer,
                    'success': True,
                    'model_used': self.model_name,
                    'tokens_used': result.get('eval_count', 0)
                }
            else:
                return {
                    'answer': f"Error: Ollama returned status code {response.status_code}",
                    'success': False,
                    'error': response.text
                }
                
        except requests.exceptions.Timeout:
            return {
                'answer': "Error: Request timed out. The model might be taking too long to respond.",
                'success': False,
                'error': 'timeout'
            }
        except requests.exceptions.RequestException as e:
            return {
                'answer': f"Error: Could not connect to Ollama. Make sure Ollama is running. ({str(e)})",
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            return {
                'answer': f"Unexpected error: {str(e)}",
                'success': False,
                'error': str(e)
            }
    
    def get_suggested_questions(self, processed_doc: Dict, analysis: Dict) -> List[str]:
        """Generate suggested questions based on the document content."""
        suggestions = []
        
        if not processed_doc.get('success', False):
            return suggestions
        
        financial_data = processed_doc.get('financial_data', {})
        
        # Revenue questions
        if financial_data.get('revenue'):
            suggestions.extend([
                "What was the total revenue?",
                "Show me the revenue breakdown",
                "How does revenue compare across periods?"
            ])
        
        # Expense questions
        if financial_data.get('expenses'):
            suggestions.extend([
                "What were the main expenses?",
                "What's the total expense amount?",
                "Show me the expense categories"
            ])
        
        # Profit questions
        if financial_data.get('profit'):
            suggestions.extend([
                "What was the net profit?",
                "What's the profit margin?",
                "How profitable is the company?"
            ])
        
        # Asset questions
        if financial_data.get('assets'):
            suggestions.extend([
                "What are the total assets?",
                "Show me the asset breakdown",
                "What are the main asset categories?"
            ])
        
        # General questions
        suggestions.extend([
            "Summarize the key financial metrics",
            "What are the main financial highlights?",
            "Is this company financially healthy?",
            "What trends do you see in the data?"
        ])
        
        # Limit to 8 suggestions
        return suggestions[:8]
    
    def clear_conversation_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
    
    def get_conversation_history(self) -> List[Dict]:
        """Get the conversation history."""
        return self.conversation_history
    
    def format_conversation_history(self) -> str:
        """Format conversation history as readable text."""
        if not self.conversation_history:
            return "No conversation history yet."
        
        formatted = "=== CONVERSATION HISTORY ===\n\n"
        for i, exchange in enumerate(self.conversation_history, 1):
            formatted += f"Q{i}: {exchange['question']}\n"
            formatted += f"A{i}: {exchange['answer']}\n"
            formatted += f"Model: {exchange['model']}\n\n"
        
        return formatted
