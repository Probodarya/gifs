import os
import binascii
import sys
import zlib
import pandas as pd

# Warning function
def unsafe():
    return "Warning!!! This file is not safe."

# Skip GIF extension blocks
def extension(idx, hexc):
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

# PNG checker
def check_png(content_bytes, verify_crc=True):
    SIG = b"\x89PNG\r\n\x1a\n"
    if len(content_bytes) < len(SIG) or content_bytes[:8] != SIG:
        return False, "Invalid PNG signature."

    i = 8
    seen_IHDR, seen_IDAT, seen_IEND = False, False, False

    while i < len(content_bytes):
        if i + 12 > len(content_bytes):
            return False, "Truncated PNG chunk header/footer."

        length = int.from_bytes(content_bytes[i:i+4], "big")
        ctype = content_bytes[i+4:i+8]
        data_start = i + 8
        data_end = data_start + length
        crc_start = data_end
        crc_end = crc_start + 4

        if data_end > len(content_bytes) or crc_end > len(content_bytes):
            return False, "Truncated PNG chunk data/CRC."

        data = content_bytes[data_start:data_end]
        crc_read = int.from_bytes(content_bytes[crc_start:crc_end], "big")

        if verify_crc:
            calc = zlib.crc32(ctype)
            calc = zlib.crc32(data, calc) & 0xffffffff
            if calc != crc_read:
                return False, f"CRC mismatch in chunk {ctype.decode('ascii', 'replace')}."

        ctype_ascii = ctype.decode("ascii", "replace")

        if not seen_IHDR:
            if ctype_ascii != "IHDR":
                return False, "IHDR chunk must be first."
            if length != 13:
                return False, "IHDR chunk has invalid length."
            seen_IHDR = True
        else:
            if ctype_ascii == "IHDR":
                return False, "Multiple IHDR chunks are not allowed."

        if ctype_ascii == "IDAT":
            seen_IDAT = True

        if ctype_ascii == "IEND":
            seen_IEND = True
            if length != 0:
                return False, "IEND chunk must have zero length."
            i = crc_end
            break

        i = crc_end

    if not seen_IHDR:
        return False, "Missing IHDR chunk."
    if not seen_IDAT:
        return False, "Missing IDAT chunk."
    if not seen_IEND:
        return False, "Missing IEND chunk."
    if i != len(content_bytes):
        return False, "Extra bytes after IEND."

    return True, "Congratulations!! This PNG is safe to use."

# File checker
def check_file(filepath):
    try:
        with open(filepath, 'rb') as f:
            content = f.read()
    except IOError:
        return "File not found!"

    hexc = binascii.hexlify(content).decode("utf-8").lower()

    # GIF
    if hexc.startswith("4749"):
        if hexc[8:12] != '3961':
            return "The file is not a GIF89a."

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
                idx = extension(idx, hexc)

            else:  # Image data block
                while hexc[idx:idx+2] != '00':
                    s = int(hexc[idx:idx+2], 16)
                    idx += 2 + (s * 2)
                idx += 2

        if len(hexc) != idx + 2:
            return unsafe()
        else:
            return "Congratulations!! This GIF is safe to use."

    # JPEG
    elif hexc.startswith("ffd8"):
        if not hexc.endswith("ffd9"):
            return unsafe()
        end_marker_index = hexc.rfind("ffd9")
        if end_marker_index + 4 != len(hexc):
            return unsafe()
        else:
            return "Congratulations!! This JPEG is safe to use."

    # PNG
    elif hexc.startswith("8950"):
        ok, msg = check_png(content, verify_crc=True)
        return msg

    else:
        return "Unsupported file type."

# Main loop
if __name__ == "__main__":
    folder = "gifs"   # your folder path
    results = []

    for file in os.listdir(folder):
        filepath = os.path.join(folder, file)
        if os.path.isfile(filepath) and file.lower().endswith((".gif", ".png", ".jpg", ".jpeg")):
            status = check_file(filepath)
            results.append({"Filename": file, "Status": status})

    # Save results to CSV
    df = pd.DataFrame(results)
    df.to_csv("gif_all.csv", index=False)
    print("Results saved to gif_all.csv")
