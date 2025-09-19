"""
Document processing module for handling PDF and Excel financial documents.
"""

import pandas as pd
import PyPDF2
import io
import re
from typing import Dict, List, Tuple, Optional
import streamlit as st


class DocumentProcessor:
    """Handles processing of PDF and Excel financial documents."""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.xlsx', '.xls']
        
    def process_document(self, uploaded_file) -> Dict:
        """
        Process uploaded document and extract text/data.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            Dict containing extracted text, tables, and metadata
        """
        file_extension = uploaded_file.name.lower().split('.')[-1]
        
        if file_extension == 'pdf':
            return self._process_pdf(uploaded_file)
        elif file_extension in ['xlsx', 'xls']:
            return self._process_excel(uploaded_file)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def _process_pdf(self, uploaded_file) -> Dict:
        """Extract text and tables from PDF files."""
        try:
            # Read PDF content
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
            
            text_content = ""
            for page in pdf_reader.pages:
                text_content += page.extract_text() + "\n"
            
            # Extract potential financial data using regex patterns
            financial_data = self._extract_financial_patterns(text_content)
            
            return {
                'type': 'pdf',
                'text': text_content,
                'financial_data': financial_data,
                'pages': len(pdf_reader.pages),
                'success': True
            }
            
        except Exception as e:
            return {
                'type': 'pdf',
                'error': str(e),
                'success': False
            }
    
    def _process_excel(self, uploaded_file) -> Dict:
        """Extract data from Excel files."""
        try:
            # Read all sheets from Excel file
            excel_data = pd.read_excel(uploaded_file, sheet_name=None)
            
            sheets_data = {}
            all_text = ""
            
            for sheet_name, df in excel_data.items():
                # Convert DataFrame to text representation
                sheet_text = self._dataframe_to_text(df, sheet_name)
                all_text += sheet_text + "\n"
                
                sheets_data[sheet_name] = {
                    'dataframe': df,
                    'text': sheet_text,
                    'shape': df.shape
                }
            
            # Extract financial patterns from all text
            financial_data = self._extract_financial_patterns(all_text)
            
            return {
                'type': 'excel',
                'sheets': sheets_data,
                'text': all_text,
                'financial_data': financial_data,
                'sheet_count': len(excel_data),
                'success': True
            }
            
        except Exception as e:
            return {
                'type': 'excel',
                'error': str(e),
                'success': False
            }
    
    def _dataframe_to_text(self, df: pd.DataFrame, sheet_name: str) -> str:
        """Convert DataFrame to readable text format."""
        text = f"\n=== {sheet_name} ===\n"
        
        # Handle NaN values
        df_clean = df.fillna('')
        
        # Convert to string representation
        text += df_clean.to_string(index=False)
        
        return text
    
    def _extract_financial_patterns(self, text: str) -> Dict:
        """Extract financial data patterns from text."""
        financial_data = {
            'revenue': [],
            'expenses': [],
            'profit': [],
            'assets': [],
            'liabilities': [],
            'equity': [],
            'cash_flow': [],
            'numbers': []
        }
        
        # Common financial keywords and patterns
        patterns = {
            'revenue': r'(?i)(revenue|sales|income|turnover)[\s:$]*([0-9,]+\.?[0-9]*)',
            'expenses': r'(?i)(expense|cost|expenditure)[\s:$]*([0-9,]+\.?[0-9]*)',
            'profit': r'(?i)(profit|earnings|net income)[\s:$]*([0-9,]+\.?[0-9]*)',
            'assets': r'(?i)(assets|total assets)[\s:$]*([0-9,]+\.?[0-9]*)',
            'liabilities': r'(?i)(liabilities|debt)[\s:$]*([0-9,]+\.?[0-9]*)',
            'equity': r'(?i)(equity|shareholders equity)[\s:$]*([0-9,]+\.?[0-9]*)',
            'cash_flow': r'(?i)(cash flow|cash)[\s:$]*([0-9,]+\.?[0-9]*)'
        }
        
        for category, pattern in patterns.items():
            matches = re.findall(pattern, text)
            for match in matches:
                if len(match) >= 2:
                    try:
                        # Clean and convert number
                        number_str = match[1].replace(',', '')
                        number = float(number_str)
                        financial_data[category].append({
                            'label': match[0],
                            'value': number,
                            'raw_text': f"{match[0]} {match[1]}"
                        })
                    except ValueError:
                        continue
        
        # Extract all numbers for general analysis
        number_pattern = r'\$?([0-9,]+\.?[0-9]*)'
        all_numbers = re.findall(number_pattern, text)
        for num_str in all_numbers:
            try:
                number = float(num_str.replace(',', ''))
                if number > 1000:  # Filter out small numbers
                    financial_data['numbers'].append(number)
            except ValueError:
                continue
        
        return financial_data
    
    def get_document_summary(self, processed_doc: Dict) -> str:
        """Generate a summary of the processed document."""
        if not processed_doc.get('success', False):
            return f"Error processing document: {processed_doc.get('error', 'Unknown error')}"
        
        doc_type = processed_doc['type']
        summary = f"Document Type: {doc_type.upper()}\n"
        
        if doc_type == 'pdf':
            summary += f"Pages: {processed_doc['pages']}\n"
        elif doc_type == 'excel':
            summary += f"Sheets: {processed_doc['sheet_count']}\n"
            sheet_names = list(processed_doc['sheets'].keys())
            summary += f"Sheet Names: {', '.join(sheet_names)}\n"
        
        # Financial data summary
        financial_data = processed_doc.get('financial_data', {})
        for category, items in financial_data.items():
            if items and category != 'numbers':
                summary += f"\n{category.title()} entries found: {len(items)}\n"
                for item in items[:3]:  # Show first 3 items
                    if isinstance(item, dict):
                        summary += f"  - {item['raw_text']}\n"
        
        return summary
