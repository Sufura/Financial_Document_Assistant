"""
Financial data analysis module for extracting and analyzing financial metrics.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import re


class FinancialAnalyzer:
    """Analyzes financial data and extracts key metrics."""
    
    def __init__(self):
        self.financial_keywords = {
            'revenue': ['revenue', 'sales', 'income', 'turnover', 'gross sales'],
            'expenses': ['expenses', 'costs', 'expenditure', 'operating expenses', 'cost of goods sold', 'cogs'],
            'profit': ['profit', 'net income', 'earnings', 'net profit', 'operating profit'],
            'assets': ['assets', 'total assets', 'current assets', 'fixed assets'],
            'liabilities': ['liabilities', 'debt', 'total liabilities', 'current liabilities'],
            'equity': ['equity', 'shareholders equity', 'owners equity', 'stockholders equity'],
            'cash': ['cash', 'cash flow', 'operating cash flow', 'free cash flow']
        }
    
    def analyze_financial_data(self, processed_doc: Dict) -> Dict:
        """
        Analyze processed document for financial insights.
        
        Args:
            processed_doc: Processed document data
            
        Returns:
            Dict containing financial analysis results
        """
        if not processed_doc.get('success', False):
            return {'error': 'Document processing failed', 'success': False}
        
        financial_data = processed_doc.get('financial_data', {})
        
        analysis = {
            'key_metrics': self._extract_key_metrics(financial_data),
            'ratios': self._calculate_ratios(financial_data),
            'trends': self._identify_trends(processed_doc),
            'summary_stats': self._generate_summary_stats(financial_data),
            'insights': self._generate_insights(financial_data),
            'success': True
        }
        
        return analysis
    
    def _extract_key_metrics(self, financial_data: Dict) -> Dict:
        """Extract key financial metrics from the data."""
        metrics = {}
        
        for category, items in financial_data.items():
            if category == 'numbers':
                continue
                
            if items:
                values = [item['value'] for item in items if isinstance(item, dict)]
                if values:
                    metrics[category] = {
                        'total': sum(values),
                        'average': np.mean(values),
                        'max': max(values),
                        'min': min(values),
                        'count': len(values)
                    }
        
        return metrics
    
    def _calculate_ratios(self, financial_data: Dict) -> Dict:
        """Calculate common financial ratios."""
        ratios = {}
        
        # Get totals for ratio calculations
        revenue_total = sum([item['value'] for item in financial_data.get('revenue', []) if isinstance(item, dict)])
        expense_total = sum([item['value'] for item in financial_data.get('expenses', []) if isinstance(item, dict)])
        profit_total = sum([item['value'] for item in financial_data.get('profit', []) if isinstance(item, dict)])
        assets_total = sum([item['value'] for item in financial_data.get('assets', []) if isinstance(item, dict)])
        liabilities_total = sum([item['value'] for item in financial_data.get('liabilities', []) if isinstance(item, dict)])
        
        # Profit Margin
        if revenue_total > 0 and profit_total > 0:
            ratios['profit_margin'] = (profit_total / revenue_total) * 100
        
        # Expense Ratio
        if revenue_total > 0 and expense_total > 0:
            ratios['expense_ratio'] = (expense_total / revenue_total) * 100
        
        # Debt-to-Asset Ratio
        if assets_total > 0 and liabilities_total > 0:
            ratios['debt_to_assets'] = (liabilities_total / assets_total) * 100
        
        # Return on Assets (ROA)
        if assets_total > 0 and profit_total > 0:
            ratios['return_on_assets'] = (profit_total / assets_total) * 100
        
        return ratios
    
    def _identify_trends(self, processed_doc: Dict) -> Dict:
        """Identify trends in financial data."""
        trends = {}
        
        # For Excel files, try to identify time-series data
        if processed_doc['type'] == 'excel':
            sheets = processed_doc.get('sheets', {})
            for sheet_name, sheet_data in sheets.items():
                df = sheet_data['dataframe']
                
                # Look for date columns
                date_columns = []
                for col in df.columns:
                    if any(keyword in str(col).lower() for keyword in ['date', 'month', 'quarter', 'year', 'period']):
                        date_columns.append(col)
                
                # Look for numeric columns that might represent financial data over time
                numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
                
                if date_columns and numeric_columns:
                    trends[sheet_name] = {
                        'has_time_series': True,
                        'date_columns': date_columns,
                        'numeric_columns': numeric_columns[:5]  # Limit to first 5
                    }
        
        return trends
    
    def _generate_summary_stats(self, financial_data: Dict) -> Dict:
        """Generate summary statistics for financial data."""
        stats = {}
        
        all_values = []
        for category, items in financial_data.items():
            if category != 'numbers' and items:
                values = [item['value'] for item in items if isinstance(item, dict)]
                all_values.extend(values)
        
        if all_values:
            stats = {
                'total_entries': len(all_values),
                'total_value': sum(all_values),
                'average_value': np.mean(all_values),
                'median_value': np.median(all_values),
                'std_deviation': np.std(all_values),
                'min_value': min(all_values),
                'max_value': max(all_values)
            }
        
        return stats
    
    def _generate_insights(self, financial_data: Dict) -> List[str]:
        """Generate textual insights from financial data."""
        insights = []
        
        # Revenue insights
        revenue_items = financial_data.get('revenue', [])
        if revenue_items:
            total_revenue = sum([item['value'] for item in revenue_items if isinstance(item, dict)])
            insights.append(f"Total revenue identified: ${total_revenue:,.2f}")
        
        # Expense insights
        expense_items = financial_data.get('expenses', [])
        if expense_items:
            total_expenses = sum([item['value'] for item in expense_items if isinstance(item, dict)])
            insights.append(f"Total expenses identified: ${total_expenses:,.2f}")
        
        # Profit insights
        profit_items = financial_data.get('profit', [])
        if profit_items:
            total_profit = sum([item['value'] for item in profit_items if isinstance(item, dict)])
            insights.append(f"Total profit identified: ${total_profit:,.2f}")
        
        # Profitability insight
        if revenue_items and profit_items:
            total_revenue = sum([item['value'] for item in revenue_items if isinstance(item, dict)])
            total_profit = sum([item['value'] for item in profit_items if isinstance(item, dict)])
            if total_revenue > 0:
                margin = (total_profit / total_revenue) * 100
                insights.append(f"Profit margin: {margin:.2f}%")
        
        # Asset insights
        asset_items = financial_data.get('assets', [])
        if asset_items:
            total_assets = sum([item['value'] for item in asset_items if isinstance(item, dict)])
            insights.append(f"Total assets identified: ${total_assets:,.2f}")
        
        # General insights
        all_categories = [k for k, v in financial_data.items() if v and k != 'numbers']
        if all_categories:
            insights.append(f"Document contains {len(all_categories)} types of financial data: {', '.join(all_categories)}")
        
        return insights
    
    def search_financial_data(self, processed_doc: Dict, query: str) -> Dict:
        """
        Search for specific financial information based on query.
        
        Args:
            processed_doc: Processed document data
            query: Search query
            
        Returns:
            Dict containing search results
        """
        query_lower = query.lower()
        results = {
            'matches': [],
            'relevant_data': {},
            'query': query
        }
        
        financial_data = processed_doc.get('financial_data', {})
        
        # Search in financial data
        for category, items in financial_data.items():
            if category == 'numbers':
                continue
                
            # Check if query matches category
            if any(keyword in query_lower for keyword in self.financial_keywords.get(category, [])):
                results['relevant_data'][category] = items
                
            # Search in individual items
            for item in items:
                if isinstance(item, dict):
                    if query_lower in item.get('raw_text', '').lower():
                        results['matches'].append({
                            'category': category,
                            'text': item['raw_text'],
                            'value': item['value']
                        })
        
        # Search in document text
        document_text = processed_doc.get('text', '')
        if query_lower in document_text.lower():
            # Find sentences containing the query
            sentences = document_text.split('.')
            matching_sentences = [s.strip() for s in sentences if query_lower in s.lower()]
            results['text_matches'] = matching_sentences[:5]  # Limit to 5 matches
        
        return results
    
    def format_financial_summary(self, analysis: Dict) -> str:
        """Format financial analysis into readable summary."""
        if not analysis.get('success', False):
            return "Financial analysis failed."
        
        summary = "=== FINANCIAL ANALYSIS SUMMARY ===\n\n"
        
        # Key Metrics
        key_metrics = analysis.get('key_metrics', {})
        if key_metrics:
            summary += "KEY METRICS:\n"
            for category, metrics in key_metrics.items():
                summary += f"  {category.title()}:\n"
                summary += f"    Total: ${metrics['total']:,.2f}\n"
                summary += f"    Average: ${metrics['average']:,.2f}\n"
                summary += f"    Count: {metrics['count']}\n\n"
        
        # Ratios
        ratios = analysis.get('ratios', {})
        if ratios:
            summary += "FINANCIAL RATIOS:\n"
            for ratio_name, value in ratios.items():
                summary += f"  {ratio_name.replace('_', ' ').title()}: {value:.2f}%\n"
            summary += "\n"
        
        # Insights
        insights = analysis.get('insights', [])
        if insights:
            summary += "KEY INSIGHTS:\n"
            for insight in insights:
                summary += f"  • {insight}\n"
        
        return summary
