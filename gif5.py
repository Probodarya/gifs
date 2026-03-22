import pandas as pd

# List of your GIF files
gif_files = ['1.gif', '2.gif', 'dog.gif', 'kitty.gif', 'kitty_m.gif', 'rainbow.gif', 'rainbow_m.gif', 'smirk-dog-smile.gif']

# Create a DataFrame with empty TrueLabel column
df = pd.DataFrame({
    "Filename": gif_files,
    "TrueLabel": [""] * len(gif_files)   # leave blank for now, fill with "safe"/"unsafe"
})

# Save to CSV
df.to_csv("ground_truth.csv", index=False)

print("✅ ground_truth.csv created successfully!")

