"""
Financial Document Q&A Assistant - Main Streamlit Application
"""

import streamlit as st
import pandas as pd
from document_processor import DocumentProcessor
from financial_analyzer import FinancialAnalyzer
from qa_system import FinancialQASystem
from utils import (
    create_financial_chart, create_metrics_dashboard, display_document_info,
    display_financial_data_table, validate_file_upload, create_sample_data_info,
    display_ollama_status, format_qa_response
)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'processed_doc' not in st.session_state:
        st.session_state.processed_doc = None
    if 'analysis' not in st.session_state:
        st.session_state.analysis = None
    if 'qa_system' not in st.session_state:
        st.session_state.qa_system = FinancialQASystem()
    if 'context_prompt' not in st.session_state:
        st.session_state.context_prompt = ""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []


def main():
    """Main application function."""
    # Page configuration
    st.set_page_config(
        page_title="Financial Document Q&A Assistant",
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Main header
    st.title("💰 Financial Document Q&A Assistant")
    st.markdown("Upload financial documents and ask questions using AI-powered analysis")
    
    # Sidebar
    with st.sidebar:
        st.header("📋 Navigation")
        
        # Check Ollama status
        ollama_connected = display_ollama_status(st.session_state.qa_system)
        
        st.markdown("---")
        
        # File upload section
        st.header("📁 Document Upload")
        uploaded_file = st.file_uploader(
            "Choose a financial document",
            type=['pdf', 'xlsx', 'xls'],
            help="Upload PDF or Excel files containing financial data"
        )
        
        if uploaded_file is not None:
            # Validate file
            is_valid, message = validate_file_upload(uploaded_file)
            
            if is_valid:
                st.success("✅ File uploaded successfully!")
                
                # Process document button
                if st.button("🔄 Process Document", type="primary"):
                    process_document(uploaded_file)
            else:
                st.error(f"❌ {message}")
        
        st.markdown("---")
        
        # Sample data info
        create_sample_data_info()
    
    # Main content area
    if st.session_state.processed_doc is None:
        # Welcome screen
        display_welcome_screen()
    else:
        # Document analysis and Q&A interface
        display_analysis_interface(ollama_connected)


def display_welcome_screen():
    """Display welcome screen with instructions."""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        ## 🚀 Welcome to Financial Document Q&A Assistant
        
        This application helps you analyze financial documents and get insights through natural language questions.
        
        ### How to Use:
        1. **Upload** a financial document (PDF or Excel)
        2. **Process** the document to extract financial data
        3. **Ask questions** about your financial data using AI
        
        ### Supported Documents:
        - 📊 Income Statements
        - 📈 Balance Sheets
        - 💸 Cash Flow Statements
        - 📋 Financial Reports
        - 📑 Budget Documents
        
        ### AI-Powered Features:
        - Natural language question answering
        - Financial metric extraction
        - Ratio calculations
        - Trend analysis
        - Interactive insights
        
        **Get started by uploading a document in the sidebar!**
        """)


def process_document(uploaded_file):
    """Process the uploaded document."""
    with st.spinner("Processing document..."):
        try:
            # Initialize processors
            doc_processor = DocumentProcessor()
            financial_analyzer = FinancialAnalyzer()
            
            # Process document
            processed_doc = doc_processor.process_document(uploaded_file)
            st.session_state.processed_doc = processed_doc
            
            if processed_doc.get('success', False):
                # Analyze financial data
                analysis = financial_analyzer.analyze_financial_data(processed_doc)
                st.session_state.analysis = analysis
                
                # Generate context for Q&A
                context = st.session_state.qa_system.generate_context_prompt(
                    processed_doc, analysis
                )
                st.session_state.context_prompt = context
                
                st.success("✅ Document processed successfully!")
                st.rerun()
            else:
                st.error(f"❌ Document processing failed: {processed_doc.get('error', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"❌ Error processing document: {str(e)}")


def display_analysis_interface(ollama_connected: bool):
    """Display the main analysis interface."""
    # Document information
    display_document_info(st.session_state.processed_doc)
    
    # Create tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Analysis", "💬 Q&A Chat", "📈 Visualizations", "📋 Raw Data"])
    
    with tab1:
        display_analysis_tab()
    
    with tab2:
        display_qa_tab(ollama_connected)
    
    with tab3:
        display_visualization_tab()
    
    with tab4:
        display_raw_data_tab()


def display_analysis_tab():
    """Display financial analysis results."""
    if st.session_state.analysis and st.session_state.analysis.get('success', False):
        # Metrics dashboard
        create_metrics_dashboard(st.session_state.analysis)
        
        # Insights
        insights = st.session_state.analysis.get('insights', [])
        if insights:
            st.subheader("💡 Key Insights")
            for insight in insights:
                st.info(f"• {insight}")
        
        # Summary statistics
        summary_stats = st.session_state.analysis.get('summary_stats', {})
        if summary_stats:
            st.subheader("📈 Summary Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Entries", summary_stats.get('total_entries', 0))
                st.metric("Average Value", f"${summary_stats.get('average_value', 0):,.2f}")
            
            with col2:
                st.metric("Total Value", f"${summary_stats.get('total_value', 0):,.2f}")
                st.metric("Median Value", f"${summary_stats.get('median_value', 0):,.2f}")
            
            with col3:
                st.metric("Max Value", f"${summary_stats.get('max_value', 0):,.2f}")
                st.metric("Min Value", f"${summary_stats.get('min_value', 0):,.2f}")
    else:
        st.info("No analysis data available. Please process a document first.")


def display_qa_tab(ollama_connected: bool):
    """Display Q&A chat interface."""
    if not ollama_connected:
        st.warning("⚠️ Ollama is not connected. Please start Ollama to use the Q&A feature.")
        return
    
    st.subheader("💬 Ask Questions About Your Financial Data")
    
    # Suggested questions
    if st.session_state.processed_doc:
        suggested_questions = st.session_state.qa_system.get_suggested_questions(
            st.session_state.processed_doc, 
            st.session_state.analysis or {}
        )
        
        if suggested_questions:
            st.markdown("**💡 Suggested Questions:**")
            cols = st.columns(2)
            for i, question in enumerate(suggested_questions):
                with cols[i % 2]:
                    if st.button(question, key=f"suggest_{i}"):
                        ask_question(question)
    
    # Chat interface
    st.markdown("---")
    
    # Display chat history
    for i, exchange in enumerate(st.session_state.chat_history):
        with st.container():
            st.markdown(f"**🙋 You:** {exchange['question']}")
            st.markdown(f"**🤖 AI:** {exchange['answer']}")
            st.markdown("---")
    
    # Question input
    question = st.text_input(
        "Ask a question about your financial data:",
        placeholder="e.g., What was the total revenue?",
        key="question_input"
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Ask Question", type="primary"):
            if question.strip():
                ask_question(question)
            else:
                st.warning("Please enter a question.")
    
    with col2:
        if st.button("Clear Chat History"):
            st.session_state.chat_history = []
            st.session_state.qa_system.clear_conversation_history()
            st.rerun()


def ask_question(question: str):
    """Process a question and get AI response."""
    if not st.session_state.context_prompt:
        st.error("No document context available. Please process a document first.")
        return
    
    with st.spinner("Getting AI response..."):
        response = st.session_state.qa_system.ask_question(
            question, 
            st.session_state.context_prompt
        )
        
        # Add to chat history
        st.session_state.chat_history.append({
            'question': question,
            'answer': response.get('answer', 'No response'),
            'success': response.get('success', False)
        })
        
        st.rerun()


def display_visualization_tab():
    """Display data visualizations."""
    if st.session_state.processed_doc and st.session_state.processed_doc.get('success', False):
        financial_data = st.session_state.processed_doc.get('financial_data', {})
        
        if financial_data:
            st.subheader("📈 Financial Data Visualizations")
            
            # Chart type selection
            chart_type = st.selectbox(
                "Select Chart Type:",
                ["bar", "pie"],
                index=0
            )
            
            # Create and display chart
            fig = create_financial_chart(financial_data, chart_type)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data available for visualization.")
        else:
            st.info("No financial data available for visualization.")
    else:
        st.info("Please process a document first to see visualizations.")


def display_raw_data_tab():
    """Display raw extracted data."""
    if st.session_state.processed_doc and st.session_state.processed_doc.get('success', False):
        financial_data = st.session_state.processed_doc.get('financial_data', {})
        display_financial_data_table(financial_data)
        
        # Document text preview
        with st.expander("📄 Document Text Preview", expanded=False):
            doc_text = st.session_state.processed_doc.get('text', '')
            if doc_text:
                st.text_area(
                    "Extracted Text:",
                    doc_text[:2000] + "..." if len(doc_text) > 2000 else doc_text,
                    height=300
                )
            else:
                st.info("No text content available.")
    else:
        st.info("Please process a document first to see raw data.")


if __name__ == "__main__":
    main()
