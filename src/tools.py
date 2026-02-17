import pandas as pd
import re
from langchain.tools import tool
from langchain_experimental.utilities import PythonREPL
from langchain_core.prompts import ChatPromptTemplate

# Global reference to dataframe (updated dynamically in the app)
GLOBAL_DF = None

def set_global_dataframe(df):
    global GLOBAL_DF
    GLOBAL_DF = df

@tool
def analyze_audit_logs_tool(python_code: str) -> str:
    """
    Use this tool to analyze the loaded audit logs.
    
    CRITICAL INSTRUCTIONS:
    1. The variable 'df' is ALREADY LOADED in memory. 
    2. DO NOT create a new dataframe. 
    3. DO NOT run "df = pd.DataFrame(...)". 
    4. DO NOT import pandas.
    5. ONLY write code to filter or aggregate the existing 'df'.
    
    COLUMNS: timestamp, user, action, ip, resource.
    Example Input: print(df[df['user'] == 'Tester'])
    """
    global GLOBAL_DF
    if GLOBAL_DF is None:
        return "Error: No audit logs loaded. Please upload the CSV first."
    
    # Block keywords that allow the agent to create data or bypass the global DF
    forbidden_patterns = [
        r"pd\.DataFrame", r"read_csv", r"read_excel", 
        r"import\s+pandas", r"import\s+os", r"df\s*="
    ]
    
    for pattern in forbidden_patterns:
        if re.search(pattern, python_code):
            return f"Error: You attempted to use forbidden command '{pattern}'. Access the pre-loaded 'df' only."
        
    repl = PythonREPL()
    # We pass the real dataframe into the sandbox
    repl.globals = {"df": GLOBAL_DF}
    
    try:
        # We trim and check if the agent used print. 
        code_lines = python_code.strip().split('\n')
        if not code_lines[-1].startswith('print('):
            code_lines[-1] = f"print({code_lines[-1]})"
        
        final_code = "\n".join(code_lines)
        result = repl.run(final_code)
        
        return result if result.strip() else "No output returned. Ensure you print the result."
    except Exception as e:
        return f"Error executing code: {str(e)}"

def get_retriever_tool(retriever):
    from langchain_core.tools import create_retriever_tool
    
    return create_retriever_tool(
        retriever,
        "search_compliance_policy",
        "Searches and returns excerpts from the uploaded IT Security and Compliance Policy documents. Use this to understand the rules."
    )