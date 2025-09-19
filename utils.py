"""
Utility functions for the Financial Document Q&A Assistant.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Optional
import re


def format_currency(amount: float) -> str:
    """Format number as currency."""
    if amount >= 1_000_000_000:
        return f"${amount/1_000_000_000:.2f}B"
    elif amount >= 1_000_000:
        return f"${amount/1_000_000:.2f}M"
    elif amount >= 1_000:
        return f"${amount/1_000:.2f}K"
    else:
        return f"${amount:.2f}"


def create_financial_chart(data: Dict, chart_type: str = "bar") -> Optional[go.Figure]:
    """Create financial data visualization."""
    if not data:
        return None
    
    categories = []
    values = []
    
    for category, items in data.items():
        if category == 'numbers' or not items:
            continue
        
        total_value = sum([item['value'] for item in items if isinstance(item, dict)])
        if total_value > 0:
            categories.append(category.title())
            values.append(total_value)
    
    if not categories:
        return None
    
    if chart_type == "bar":
        fig = px.bar(
            x=categories,
            y=values,
            title="Financial Data Overview",
            labels={'x': 'Category', 'y': 'Amount ($)'}
        )
    elif chart_type == "pie":
        fig = px.pie(
            values=values,
            names=categories,
            title="Financial Data Distribution"
        )
    else:
        fig = px.bar(x=categories, y=values, title="Financial Data Overview")
    
    fig.update_layout(
        height=400,
        showlegend=True if chart_type == "pie" else False
    )
    
    return fig


def create_metrics_dashboard(analysis: Dict) -> None:
    """Create a metrics dashboard using Streamlit."""
    if not analysis.get('success', False):
        st.error("No analysis data available")
        return
    
    key_metrics = analysis.get('key_metrics', {})
    ratios = analysis.get('ratios', {})
    
    if key_metrics:
        st.subheader("📊 Key Financial Metrics")
        
        # Create columns for metrics
        cols = st.columns(min(len(key_metrics), 4))
        
        for i, (category, metrics) in enumerate(key_metrics.items()):
            with cols[i % 4]:
                st.metric(
                    label=category.title(),
                    value=format_currency(metrics['total']),
                    delta=f"Avg: {format_currency(metrics['average'])}"
                )
    
    if ratios:
        st.subheader("📈 Financial Ratios")
        
        ratio_cols = st.columns(min(len(ratios), 3))
        
        for i, (ratio_name, value) in enumerate(ratios.items()):
            with ratio_cols[i % 3]:
                st.metric(
                    label=ratio_name.replace('_', ' ').title(),
                    value=f"{value:.2f}%"
                )


def display_document_info(processed_doc: Dict) -> None:
    """Display document information in Streamlit."""
    if not processed_doc.get('success', False):
        st.error(f"Document processing failed: {processed_doc.get('error', 'Unknown error')}")
        return
    
    doc_type = processed_doc['type']
    
    with st.expander("📄 Document Information", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Type:** {doc_type.upper()}")
            
            if doc_type == 'pdf':
                st.write(f"**Pages:** {processed_doc['pages']}")
            elif doc_type == 'excel':
                st.write(f"**Sheets:** {processed_doc['sheet_count']}")
                sheet_names = list(processed_doc['sheets'].keys())
                st.write(f"**Sheet Names:** {', '.join(sheet_names)}")
        
        with col2:
            financial_data = processed_doc.get('financial_data', {})
            data_types = [k for k, v in financial_data.items() if v and k != 'numbers']
            st.write(f"**Financial Data Types:** {len(data_types)}")
            if data_types:
                st.write(f"**Categories:** {', '.join(data_types)}")


def display_financial_data_table(financial_data: Dict) -> None:
    """Display financial data in a table format."""
    if not financial_data:
        st.info("No financial data extracted from the document.")
        return
    
    st.subheader("💰 Extracted Financial Data")
    
    # Create a comprehensive table
    all_data = []
    
    for category, items in financial_data.items():
        if category == 'numbers' or not items:
            continue
        
        for item in items:
            if isinstance(item, dict):
                all_data.append({
                    'Category': category.title(),
                    'Description': item.get('label', ''),
                    'Value': item.get('value', 0),
                    'Formatted Value': format_currency(item.get('value', 0)),
                    'Raw Text': item.get('raw_text', '')
                })
    
    if all_data:
        df = pd.DataFrame(all_data)
        st.dataframe(df, use_container_width=True)
        
        # Download button for the data
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Financial Data as CSV",
            data=csv,
            file_name="financial_data.csv",
            mime="text/csv"
        )
    else:
        st.info("No structured financial data found in the document.")


def validate_file_upload(uploaded_file) -> tuple[bool, str]:
    """Validate uploaded file."""
    if uploaded_file is None:
        return False, "No file uploaded"
    
    # Check file size (limit to 50MB)
    if uploaded_file.size > 50 * 1024 * 1024:
        return False, "File size too large. Please upload files smaller than 50MB."
    
    # Check file extension
    allowed_extensions = ['.pdf', '.xlsx', '.xls']
    file_extension = '.' + uploaded_file.name.lower().split('.')[-1]
    
    if file_extension not in allowed_extensions:
        return False, f"Unsupported file type. Please upload {', '.join(allowed_extensions)} files."
    
    return True, "File is valid"


def create_sample_data_info() -> None:
    """Display information about sample data and testing."""
    with st.expander("📋 Sample Data & Testing Guide", expanded=False):
        st.markdown("""
        ### Testing the Application
        
        To test this application, you can use financial documents such as:
        
        **PDF Documents:**
        - Annual reports
        - Quarterly financial statements
        - Income statements
        - Balance sheets
        - Cash flow statements
        
        **Excel Documents:**
        - Financial spreadsheets
        - Budget reports
        - P&L statements
        - Financial dashboards
        
        ### Sample Questions to Try:
        - "What was the total revenue?"
        - "Show me the operating expenses"
        - "What's the profit margin?"
        - "How much cash does the company have?"
        - "What are the main assets?"
        - "Compare revenue and expenses"
        - "Is the company profitable?"
        
        ### Tips for Better Results:
        1. Use clear, well-formatted financial documents
        2. Ensure numbers are properly formatted in your documents
        3. Ask specific questions about financial metrics
        4. Use follow-up questions for deeper analysis
        """)


def display_ollama_status(qa_system) -> bool:
    """Display Ollama connection status and return connection state."""
    st.subheader("🤖 AI Assistant Status")
    
    is_connected = qa_system.check_ollama_connection()
    
    if is_connected:
        st.success("✅ Ollama is connected and ready!")
        
        # Show available models
        models = qa_system.get_available_models()
        if models:
            selected_model = st.selectbox(
                "Select AI Model:",
                models,
                index=0 if models else None
            )
            qa_system.set_model(selected_model)
            st.info(f"Using model: **{selected_model}**")
        else:
            st.warning("No models found. Please pull a model using: `ollama pull llama2`")
            return False
    else:
        st.error("❌ Cannot connect to Ollama. Please make sure Ollama is running.")
        st.markdown("""
        **To start Ollama:**
        1. Install Ollama from https://ollama.ai/
        2. Run: `ollama serve`
        3. Pull a model: `ollama pull llama2`
        """)
        return False
    
    return is_connected


def format_qa_response(response: Dict) -> None:
    """Format and display Q&A response."""
    if response.get('success', False):
        st.markdown("### 🤖 AI Response:")
        st.markdown(response['answer'])
        
        # Show metadata
        with st.expander("Response Details", expanded=False):
            st.write(f"**Model Used:** {response.get('model_used', 'Unknown')}")
            st.write(f"**Tokens Used:** {response.get('tokens_used', 'Unknown')}")
    else:
        st.error(f"❌ Error: {response.get('answer', 'Unknown error occurred')}")
        
        error_details = response.get('error', '')
        if error_details:
            with st.expander("Error Details", expanded=False):
                st.code(error_details)
