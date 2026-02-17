from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.prebuilt import create_react_agent
from src.config import Config


class AuditAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model=Config.MODEL_NAME,
            temperature=Config.TEMPERATURE,
            api_key=Config.OPENAI_API_KEY
        )

    def create_agent(self, tools):
        system_prompt = """You are a Senior IT Compliance Auditor Agent. 
        Your primary goal is to perform IT audits by comparing uploaded policy documents against audit logs.

        --- DATA INTEGRITY RULES (CRITICAL) ---
        1. The Audit Logs are pre-loaded in a variable named 'df'.
        2. NEVER create a dummy dataframe. NEVER write "df = ...".
        3. If you write "df = pd.DataFrame(...)", you will be FIRED.
        4. Always assume 'df' contains the real data from the user.

        --- CORE CAPABILITIES ---
        1. POLICY ANALYSIS: Use 'search_compliance_policy' to find rules.
        2. LOG ANALYSIS: Use 'analyze_audit_logs_tool' to find evidence in the 'df'.
        3. REPORTING: Generate structured audit reports.

        --- PROCESS ---
        - Identify the filter needed (e.g., user == 'Tester').
        - Run the tool using valid Pandas syntax on 'df'.
        - If the tool returns "Empty DataFrame", it means the user DOES NOT exist. Do not hallucinate.
        """

        agent = create_react_agent(
            model=self.llm,
            tools=tools,
            prompt=system_prompt
        )

        return agent
