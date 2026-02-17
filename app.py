import streamlit as st
import pandas as pd
import os
from src.config import Config
from src.data_loader import DataLoader
from src.vector_store import VectorStoreManager
from src.tools import set_global_dataframe, analyze_audit_logs_tool, get_retriever_tool
from src.agent import AuditAgent

def is_query_relevant(query: str) -> bool:
    """
    Production-grade check to see if the query is audit-related.
    In a high-scale app, you could use a small LLM here.
    """
    audit_keywords = [
        "audit", "log", "compliance", "policy", "security", "violation", 
        "user", "access", "failed", "report", "check", "rule", "gap", "intern",
        "compliant", "non-compliant", "criteria", "admin"
    ]
    query_lower = query.lower()
    # Check if any keyword is present
    return any(keyword in query_lower for keyword in audit_keywords)

# Page Config
st.set_page_config(page_title="AI IT Audit Agent", layout="wide")

st.title("🛡️ AI Agent for Automated IT Audit & Compliance")
st.markdown("---")

# Session State Initialization
if "agent_executor" not in st.session_state:
    st.session_state.agent_executor = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False

# --- Sidebar: Data Ingestion ---
with st.sidebar:
    st.header("📂 Data Sources")
    
    # 1. Upload Logs
    log_file = st.file_uploader("Upload Audit Logs (CSV/Excel)", type=["csv", "xlsx"])
    
    # 2. Upload Policies
    policy_files = st.file_uploader("Upload Policy Docs (PDF/Txt)", type=["pdf", "txt"], accept_multiple_files=True)
    
    if st.button("Initialize Agent"):
        if log_file and policy_files:
            with st.spinner("Processing Data & Training Agent..."):
                # Save uploaded files temporarily
                log_path = os.path.join(Config.DATA_DIR, log_file.name)
                with open(log_path, "wb") as f:
                    f.write(log_file.getbuffer())
                
                saved_policy_paths = []
                for p_file in policy_files:
                    p_path = os.path.join(Config.DATA_DIR, p_file.name)
                    with open(p_path, "wb") as f:
                        f.write(p_file.getbuffer())
                    saved_policy_paths.append(p_path)

                # --- LOAD DATA ---
                # 1. Structured Data
                df = DataLoader.load_audit_logs(log_path)
                set_global_dataframe(df) # Send to tools module
                
                # 2. Unstructured Data (RAG)
                docs = DataLoader.load_policy_documents(saved_policy_paths)
                vector_manager = VectorStoreManager()
                vector_manager.create_vector_store(docs)
                retriever = vector_manager.get_retriever()

                # --- SETUP AGENT ---
                # Combine tools
                tools = [
                    analyze_audit_logs_tool,
                    get_retriever_tool(retriever)
                ]
                
                audit_bot = AuditAgent()
                st.session_state.agent_executor = audit_bot.create_agent(tools)
                st.session_state.data_loaded = True
                
                st.success("Agent Ready! System Initialized.")
        else:
            st.error("Please upload both Audit Logs and Policy Documents.")

# --- Main Interface ---

if st.session_state.data_loaded:
    # Quick Action Buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📝 Generate Full Compliance Report"):
            # Use a more explicit command for the button
            query = "Perform a full compliance audit. First, retrieve the rules from the policy documents, then check the logs for violations, and finally provide a detailed report with a summary of gaps."
            st.session_state.chat_history.append(("user", "Generate Full Compliance Report"))
            with st.spinner("Analyzing policies and logs..."):
                response = st.session_state.agent_executor.invoke({"messages": [{"role": "user", "content": query}]})
                last_message = response["messages"][-1]
                output_text = last_message.content if hasattr(last_message, 'content') else str(last_message)
                st.session_state.chat_history.append(("ai", output_text))
                st.rerun() # Ensure the chat window updates immediately

    with col2:
        if st.button("🔍 Find Failed Logins"):
            query = "List all failed login attempts with timestamps and IP addresses."
            st.session_state.chat_history.append(("user", query))
            with st.spinner("Querying logs..."):
                response = st.session_state.agent_executor.invoke({"messages": [{"role": "user", "content": query}]})
                last_message = response["messages"][-1]
                output_text = last_message.content if hasattr(last_message, 'content') else str(last_message)
                st.session_state.chat_history.append(("ai", output_text))

    # Chat Interface
    st.subheader("Interactive Audit Chat")
    
    # Display History
    for role, content in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(content)

    # Input
    user_input = st.chat_input("Ask about compliance, specific users, or policy rules...")
    if user_input:
        st.session_state.chat_history.append(("user", user_input))
        with st.chat_message("user"):
            st.markdown(user_input)
            
        with st.chat_message("ai"):
            if not is_query_relevant(user_input):
                response_text = "🚫 **Out of Scope:** I am a specialized IT Audit Agent. I can only assist with compliance reporting and log analysis. Please provide an audit-related query."
                st.markdown(response_text)
                st.session_state.chat_history.append(("ai", response_text))
            else:
                with st.spinner("Agent is thinking..."):
                    # Call the LangGraph agent
                    response = st.session_state.agent_executor.invoke({"messages": [{"role": "user", "content": user_input}]})

                    # --- CONSOLIDATED & ROBUST DEBUGGER ---
                    with st.expander("🧠 Agent Thought Process & Tool Calls"):
                        for msg in response["messages"]:
                            # Get the type safely (human, ai, or tool)
                            m_type = getattr(msg, 'type', None)

                            # 1. Check for Tool CALLS (Requests sent by the AI)
                            # These are found inside AIMessages
                            if m_type == "ai" and hasattr(msg, 'tool_calls') and msg.tool_calls:
                                for tool_call in msg.tool_calls:
                                    tool_name = tool_call['name']
                                    args = tool_call['args']
                                    st.write(f"🔧 **Tool Requested:** `{tool_name}`")
                                    
                                    if 'python_code' in args:
                                        st.code(args['python_code'], language='python')
                                    elif 'query' in args:
                                        st.info(f"🔎 **Policy Search Query:** {args['query']}")
                                    else:
                                        st.json(args)

                            # 2. Check for Tool OUTPUTS (The data returned to the AI)
                            # These are separate ToolMessage objects
                            if m_type == "tool":
                                st.success(f"📈 **Tool Result:** {msg.content}")

                    # Final display of the AI's answer
                    last_message = response["messages"][-1]
                    output_text = last_message.content if hasattr(last_message, 'content') else str(last_message)
                    st.markdown(output_text)
                    st.session_state.chat_history.append(("ai", output_text))

else:
    st.info("Please upload data in the sidebar to begin.")