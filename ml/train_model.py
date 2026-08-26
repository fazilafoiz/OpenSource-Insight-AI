import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

# Load dataset
data = pd.read_csv("dataset.csv")

# Features
X = data[
    [
        "stars",
        "forks",
        "contributors",
        "issues",
        "days_since_update"
    ]
]

# Target
y = data["status"]

# Train model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)

# Save model
with open("repo_health_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("Model trained successfully!")