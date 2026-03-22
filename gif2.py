import os
import csv

folder = "gifs"               # your GIFs folder
output_csv = "gifs_list.csv"  # file to create

# Find all .gif files
gif_files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".gif")]

# Write to CSV
with open(output_csv, "w", newline='') as f:
    writer = csv.writer(f)
    for gif in gif_files:
        writer.writerow([gif])

print(f"✅ CSV file created: {output_csv} with {len(gif_files)} GIFs")
