# ---------- File: create_index.py ----------
import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import joblib

# Load your combined CSV
df = pd.read_csv("combined_common_snapshot.csv")

# Drop 'trend_decision' column if it exists
df = df.drop(columns=['trend_decision'], errors='ignore')

# Define columns to use for text encoding
FEATURE_COLS = [
    'ema_9', 'ema_21', 'macd', 'macd_signal',
    'momentum', 'rsi', 'double_top', 'double_bottom',
    'trend_score', 'trend_probability'
]

# Make sure all these columns exist in the dataframe
FEATURE_COLS = [col for col in FEATURE_COLS if col in df.columns]

# Convert rows to descriptive text
def row_to_text(row):
    return ", ".join([f"{col}: {row[col]}" for col in FEATURE_COLS])

df['text'] = df.apply(row_to_text, axis=1)

# Load the embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

# Encode the text into vector embeddings
embeddings = model.encode(df['text'].tolist(), show_progress_bar=True)

# Save the model for later use
joblib.dump(model, "embedding_model.joblib")

# Save the embeddings and related data
np.save("embeddings.npy", embeddings)
df[['text', 'true_trend']].to_csv("retrieval_data.csv", index=False)

# Create and save FAISS index
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(np.array(embeddings))
faiss.write_index(index, "trend_index.faiss")

print("✅ Index created successfully with", len(df), "rows.")
