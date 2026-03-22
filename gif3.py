import binascii
import sys
import csv
import os

# Function to skip extension blocks
def extension(idx, hexc):
    idx = idx+2  # Skip 21h
    while True:
        if hexc[idx:idx+2] == 'f9':  # Graphics Control Extension
            idx = idx+14
        elif hexc[idx:idx+2] == '01':  # Plain Text extension
            s = int(hexc[idx+2:idx+4],16)
            idx = idx+2+(s*2)
            return idx
        elif hexc[idx:idx+2] == 'ff':  # Application extension
            s = int(hexc[idx+2:idx+4],16)
            idx = idx+2+(s*2)
            return idx
        elif hexc[idx:idx+2] == 'fe':  # Comment extension
            idx = idx+2
            return idx
        elif hexc[idx:idx+2] == '2c':  # Image separator
            packed = hexc[idx+18:idx+20]
            packed = "{0:08b}".format(int(packed, 16))
            LCT = 0
            if packed[7] == '1':
                N = int(packed[0:3],2)+1
                LCT = pow(2,N)
            idx = idx+20+(3*LCT)+2
            return idx

# Function to check a single GIF file
def check_gif(filename):
    if not os.path.exists(filename):
        return "File Not Found"

    with open(filename, 'rb') as f:
        content = f.read()

    hexc = binascii.hexlify(content).decode("utf-8")

    if hexc[0:4] != '4749':  # Not GIF
        return "Not a GIF"

    if hexc[8:12] != '3961':  # Not GIF89a
        return "Not GIF89a"

    packed = hexc[20:22]
    packed = "{0:08b}".format(int(packed, 16))
    GCT = 0
    if packed[0] == '1':
        N = int(packed[5:8],2)+1
        GCT = pow(2,N)

    skip = (6*2)+(7*2)+(3*GCT)
    idx = skip

    while True:
        if hexc[idx:idx+2] == '2c':  # Image separator
            packed = hexc[idx+18:idx+20]
            packed = "{0:08b}".format(int(packed, 16))
            LCT = 0
            if packed[7] == '1':
                N = int(packed[0:3],2)+1
                LCT = pow(2,N)
            idx = idx+20+(3*LCT)+2

        elif hexc[idx:idx+2] == '3b':  # Trailer
            break

        elif hexc[idx:idx+2] == '21':  # Extension block
            idx = extension(idx, hexc)

        else:  # Image data blocks
            while hexc[idx:idx+2] != '00':
                s = int(hexc[idx:idx+2],16)
                idx = idx+2+(s*2)
            idx = idx+2

    if len(hexc) != idx+2:   # Extra data after trailer
        return "Unsafe"
    else:
        return "Safe"

if __name__ == "__main__":
    input_csv = "gifs_list.csv"   # Input CSV with list of GIF paths
    output_csv = "gif_results.csv"  # Output results CSV

    if not os.path.exists(input_csv):
        print("CSV file not found!")
        sys.exit()

    results = []
    with open(input_csv, newline='') as f:
        reader = csv.reader(f)
        for row in reader:
            if row:  # skip empty rows
                filename = row[0].strip()
                status = check_gif(filename)
                print(f"{filename}: {status}")
                results.append([filename, status])

    # Save results to CSV
    with open(output_csv, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["filename", "status"])
        writer.writerows(results)

    print(f"\n✅ Results saved to {output_csv}")
