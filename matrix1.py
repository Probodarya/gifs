import pandas as pd
from sklearn.metrics import confusion_matrix, classification_report

# Simplify predicted label
def label_status(status):
    if "Congratulations" in status:
        return "Safe"
    else:
        return "Unsafe"

# Load ground truth
truth_df = pd.read_csv("ground_teuth2.csv")   # must have: Filename, TrueLabel
# Load predictions
pred_df = pd.read_csv("gif_all.csv")          # must have: Filename, Status

# Merge both on filename
merged = pd.merge(truth_df, pred_df, on="Filename")
merged["Predicted"] = merged["Status"].apply(label_status)

# Confusion matrix
y_true = merged["TrueLabel"]
y_pred = merged["Predicted"]

labels = ["Safe", "Unsafe"]
cm = confusion_matrix(y_true, y_pred, labels=labels)

# Put confusion matrix in DataFrame with row/col names
cm_df = pd.DataFrame(cm, index=[f"Actual {l}" for l in labels],
                        columns=[f"Predicted {l}" for l in labels])

print("\n Confusion Matrix:")
print(cm_df)

# Save confusion matrix to CSV
cm_df.to_csv("confusion_matrix.csv")

# Classification report (as DataFrame for clarity)
report = classification_report(y_true, y_pred, labels=labels, output_dict=True)
report_df = pd.DataFrame(report).transpose()

print("\n Classification Report:")
print(report_df)

# Save classification report
report_df.to_csv("classification_report.csv")

print("\n Files saved: confusion_matrix.csv, classification_report.csv")
