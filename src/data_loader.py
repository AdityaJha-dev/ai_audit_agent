import pandas as pd
from langchain_community.document_loaders import TextLoader, PDFPlumberLoader
from langchain_community.document_loaders import CSVLoader
import os

class DataLoader:
    @staticmethod
    def load_audit_logs(file_path: str) -> pd.DataFrame:
        """Loads structured audit logs (CSV/Excel) into a DataFrame."""
        if file_path.endswith('.csv'):
            return pd.read_csv(file_path)
        elif file_path.endswith('.xlsx'):
            return pd.read_excel(file_path)
        else:
            raise ValueError("Unsupported log format. Please use CSV or Excel.")

    @staticmethod
    def load_policy_documents(file_paths: list):
        """Loads unstructured policy documents (PDF/Text)."""
        documents = []
        for path in file_paths:
            if path.endswith('.txt'):
                loader = TextLoader(path)
            elif path.endswith('.pdf'):
                loader = PDFPlumberLoader(path)
            else:
                continue
            documents.extend(loader.load())
        return documents