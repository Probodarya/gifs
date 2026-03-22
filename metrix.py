import pandas as pd
from sklearn.metrics import confusion_matrix, classification_report

# Simplify predicted label
def label_status(status):
    if "Congratulations" in status:
        return "Safe"
    else:
        return "Unsafe"

# Load ground truth
truth_df = pd.read_csv("ground_teuth2.csv")

# Load predictions
pred_df = pd.read_csv("gif_all.csv")

# Merge both on filename
merged = pd.merge(truth_df, pred_df, on="Filename")
merged["Predicted"] = merged["Status"].apply(label_status)

# Confusion matrix
y_true = merged["TrueLabel"]
y_pred = merged["Predicted"]

cm = confusion_matrix(y_true, y_pred, labels=["Safe", "Unsafe"])
report = classification_report(y_true, y_pred, labels=["Safe", "Unsafe"])

print("Confusion Matrix:")
print(cm)
print("\nClassification Report:")
print(report)
