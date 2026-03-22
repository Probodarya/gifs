import pandas as pd
from sklearn.metrics import confusion_matrix, classification_report

# Example labels
y_true = ["Safe", "Unsafe", "Safe", "Unsafe", "Safe"]
y_pred = ["Safe", "Safe", "Unsafe", "Unsafe", "Safe"]

# Generate confusion matrix
labels = ["Safe", "Unsafe"]
cm = confusion_matrix(y_true, y_pred, labels=labels)

# Convert to DataFrame (table format)
cm_df = pd.DataFrame(cm, index=[f"Actual_{l}" for l in labels],
                        columns=[f"Predicted_{l}" for l in labels])

print("✅ Confusion Matrix Table:")
print(cm_df)
print("\n📊 Classification Report:")
print(classification_report(y_true, y_pred, labels=labels))
