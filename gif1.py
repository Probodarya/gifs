import binascii  # for binary/ASCII conversion
import sys
import csv
import os

# warning function
def unsafe(filename):
    return f"{filename}: Warning!!! This Gif is not safe."

# Function to skip the extension blocks
def extension(idx, hexc):
    idx = idx + 2  # Skip 21h

    while True:
        if hexc[idx:idx+2] == 'f9':  # Graphics controller extension
            idx = idx + 14

        if hexc[idx:idx+2] == '01':  # Plain Text extension
            s = int(hexc[idx+2:idx+4], 16)
            idx = idx + 2
            idx = idx + (s*2)
            return idx

        if hexc[idx:idx+2] == 'ff':  # Application extension
            s = int(hexc[idx+2:idx+4], 16)
            idx = idx + 2
            idx = idx + (s*2)
            return idx

        if hexc[idx:idx+2] == 'fe':  # Comment extension
            idx = idx + 2
            return idx

        if hexc[idx:idx+2] == '2c':  # Image separator
            packed = hexc[idx+18:idx+20]
            packed = "{0:08b}".format(int(packed, 16))
            LCT = 0
            if packed[7] == '1':  # If Local Colour Table exists
                N = int(packed[0:3], 2)
                N = N + 1
                LCT = pow(2, N)

            idx = idx + 20
            idx = idx + (3*LCT)
            idx = idx + 2
            return idx


def check_gif(filename):
    try:
        with open(filename, 'rb') as f:
            content = f.read()
    except IOError:
        return f"{filename}: File not found!"

    hexc = binascii.hexlify(content).decode("utf-8")

    if hexc[0:4] != '4749':  # Not a GIF
        return f"{filename}: Not a GIF file"

    if hexc[8:12] != '3961':  # Not GIF89a
        return f"{filename}: Not a GIF89a"

    packed = hexc[20:22]
    packed = "{0:08b}".format(int(packed, 16))
    GCT = 0
    if packed[0] == '1':  # If Global Colour Table exists
        N = int(packed[5:8], 2)
        N = N + 1
        GCT = pow(2, N)

    skip = (6*2) + (7*2) + (3*GCT)
    idx = skip

    while True:
        if hexc[idx:idx+2] == '2c':  # Image separator
            packed = hexc[idx+18:idx+20]
            packed = "{0:08b}".format(int(packed, 16))
            LCT = 0
            if packed[7] == '1':
                N = int(packed[0:3], 2)
                N = N + 1
                LCT = pow(2, N)
            idx = idx + 20
            idx = idx + (3*LCT)
            idx = idx + 2

        if hexc[idx:idx+2] == '3b':  # Trailer
            break

        elif hexc[idx:idx+2] == '21':  # Extension block
            idx = extension(idx, hexc)

        else:  # Image data blocks
            while hexc[idx:idx+2] != '00':
                s = int(hexc[idx:idx+2], 16)
                idx = idx + 2
                idx = idx + (s*2)
            idx = idx + 2

    if len(hexc) != idx+2:  # If extra data exists
        return unsafe(filename)
    else:
        return f"{filename}: Safe ✅"


if __name__ == "__main__":
    input_csv = "gifs_list.csv"   # Input dataset (list of GIFs)
    output_csv = "results.csv"    # Save results here

    if not os.path.exists(input_csv):
        print("CSV file not found!")
        sys.exit()

    results = []
    with open(input_csv, newline='') as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                filename = row[0].strip()
                result = check_gif(filename)
                print(result)
                results.append([filename, result])

    # Save results to CSV
    with open(output_csv, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Filename", "Result"])
        writer.writerows(results)

    print(f"\n✅ Results saved to {output_csv}")
