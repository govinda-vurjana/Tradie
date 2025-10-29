# rag_agent.py

import pandas as pd
import numpy as np
import faiss
import joblib
from sentence_transformers import SentenceTransformer

FEATURE_COLS = [
    'ema_9', 'ema_21', 'macd', 'macd_signal',
    'momentum', 'rsi', 'double_top', 'double_bottom', 'trend_score', 'trend_probability'
]

class RagAgent:
    def __init__(self):
        self.model = joblib.load("embedding_model.joblib")
        self.retrieval_df = pd.read_csv("retrieval_data.csv")
        self.index = faiss.read_index("trend_index.faiss")

    def row_to_text(self, row):
        return ", ".join([f"{col}: {row[col]}" for col in FEATURE_COLS])

    def query(self, row_dict, k=3):
        row = pd.Series(row_dict)
        text = self.row_to_text(row)
        vector = self.model.encode([text])
        D, I = self.index.search(np.array(vector), k)
        results = self.retrieval_df.iloc[I[0]]
        predicted = results['true_trend'].value_counts().idxmax()
        return results, D[0], predicted
