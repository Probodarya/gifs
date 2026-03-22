import binascii  # for binary/ASCII conversion
import sys

# Warning function
def unsafe():
    print("Warning!!! This file is not safe.")
    sys.exit()

# Skip GIF extension blocks
def extension(idx):
    idx += 2  # Skip 0x21

    while True:
        if hexc[idx:idx+2] == 'f9':  # Graphics Control Extension
            idx += 14
        elif hexc[idx:idx+2] == '01':  # Plain Text Extension
            s = int(hexc[idx+2:idx+4], 16)
            idx += 2 + (s * 2)
            return idx
        elif hexc[idx:idx+2] == 'ff':  # Application Extension
            s = int(hexc[idx+2:idx+4], 16)
            idx += 2 + (s * 2)
            return idx
        elif hexc[idx:idx+2] == 'fe':  # Comment Extension
            idx += 2
            return idx
        elif hexc[idx:idx+2] == '2c':  # Image Descriptor
            packed = hexc[idx+18:idx+20]
            packed = "{0:08b}".format(int(packed, 16))
            LCT = 0
            if packed[7] == '1':
                N = int(packed[0:3], 2)
                LCT = pow(2, N + 1)
            idx += 20 + (3 * LCT) + 2
            return idx

# Main script
if __name__ == "__main__":
    filename = 'gifs/8.jpeg'  # Change to .gif or .jpeg

    try:
        with open(filename, 'rb') as f:
            content = f.read()
    except IOError:
        print("File not found!")
        sys.exit()

    hexc = binascii.hexlify(content).decode("utf-8").lower()

    if hexc.startswith("4749"):  # GIF
        if hexc[8:12] != '3961':
            print("The file is not a GIF89a.")
            sys.exit()

        packed = hexc[20:22]
        packed = "{0:08b}".format(int(packed, 16))
        GCT = 0
        if packed[0] == '1':
            N = int(packed[5:8], 2)
            GCT = pow(2, N + 1)

        skip = (6 * 2) + (7 * 2) + (3 * GCT)
        idx = skip

        while True:
            if hexc[idx:idx+2] == '2c':  # Image separator
                packed = hexc[idx+18:idx+20]
                packed = "{0:08b}".format(int(packed, 16))
                LCT = 0
                if packed[7] == '1':
                    N = int(packed[0:3], 2)
                    LCT = pow(2, N + 1)
                idx += 20 + (3 * LCT) + 2

            elif hexc[idx:idx+2] == '3b':  # Trailer
                break

            elif hexc[idx:idx+2] == '21':  # Extension block
                idx = extension(idx)

            else:  # Image data block
                while hexc[idx:idx+2] != '00':
                    s = int(hexc[idx:idx+2], 16)
                    idx += 2 + (s * 2)
                idx += 2

        if len(hexc) != idx + 2:
            unsafe()
        else:
            print("Congratulations!! This GIF is safe to use.")

    elif hexc.startswith("ffd8"):  # JPEG
        if not hexc.endswith("ffd9"):
            print("Invalid JPEG: Missing EOF marker.")
            sys.exit()

        end_marker_index = hexc.rfind("ffd9")
        if end_marker_index + 4 != len(hexc):
            unsafe()
        else:
            print("Congratulations!! This JPEG is safe to use.")

    else:
        print("Unsupported file type.")
        sys.exit()
