# use new 3 and 4 to check the gifs and save the results in a csv file
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

# Load both CSVs
ground_truth = pd.read_csv("ground_truth.csv")
results = pd.read_csv("gif_results.csv")

# Merge on Filename
df = pd.merge(ground_truth, results, on="Filename")

# Compute Accuracy and F1 Score
accuracy = accuracy_score(df["TrueLabel"], df["Prediction"])
f1 = f1_score(df["TrueLabel"], df["Prediction"], pos_label="unsafe")

print("Accuracy:", accuracy)
print("F1 Score:", f1)
