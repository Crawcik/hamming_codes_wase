"""Encode and decode binary data with an extended Hamming code (SECDED).

By default the whole input is a single Hamming block: the number of parity
bits is picked with redundant_bits_count() for the input size.
With -p/--parity you choose the number of parity bits yourself; when that is
not enough for the whole input, the data is split into chunks of
2^p - p - 1 bits and every chunk is encoded as its own block.

Block layout (positions 1..n are classic Hamming):
    position 0          - overall parity (detects double errors)
    powers of two       - parity bits (1, 2, 4, 8, ...)
    remaining positions - data bits

Encoded file layout:
    1 byte   - parity bits count per full chunk
    8 bytes  - original data length in bytes (big endian)
    rest     - concatenated blocks, padded with zeros to a full byte

Usage:
    python hamming_encoder.py encode input.bin -o encoded.bin
    python hamming_encoder.py encode input.bin -p 3 -o encoded.bin
    python hamming_encoder.py decode encoded.bin -o decoded.bin
    cat input.bin | python hamming_encoder.py encode - > encoded.bin
"""

import argparse
import sys

from components.hamming import *

HEADER_PARITY_SIZE = 1
HEADER_LENGTH_SIZE = 8
HEADER_SIZE = HEADER_PARITY_SIZE + HEADER_LENGTH_SIZE
MIN_PARITY_BITS = 2
MAX_PARITY_BITS = 32

# --- whole stream ----------------------------------------------------------

# To jest dla uproszczenia header żeby nie trzeba było podawać za każdym razem jaka była konfiguracja
def make_header(parity_count, data_length):
    return parity_count.to_bytes(HEADER_PARITY_SIZE, "big") + \
        data_length.to_bytes(HEADER_LENGTH_SIZE, "big")


def parse_header(data):
    if len(data) < HEADER_SIZE:
        raise ValueError("encoded data is too short to contain a header")
    parity_count = data[0]
    data_length = int.from_bytes(data[HEADER_PARITY_SIZE:HEADER_SIZE], "big")
    if parity_count < MIN_PARITY_BITS:
        raise ValueError(f"invalid parity bits count in header: {parity_count}")
    return parity_count, data_length


def encode(data, parity_count=None):
    bits = bytes_to_bits(data)
    if parity_count is None:
        parity_count = max(MIN_PARITY_BITS, redundant_bits_count(len(bits)))
    encoded_bits = []
    start = 0
    for size in chunk_sizes(len(bits), parity_count):
        encoded_bits += encode_block(bits[start:start + size])
        start += size
    return make_header(parity_count, len(data)) + bits_to_bytes(encoded_bits)


def report(status, block_index):
    if status == "fixed":
        print(f"warning: corrected single-bit error in block {block_index}", file=sys.stderr)
    elif status == "uncorrectable":
        print(f"warning: uncorrectable error in block {block_index}", file=sys.stderr)


def decode(data):
    parity_count, data_length = parse_header(data)
    bits = bytes_to_bits(data[HEADER_SIZE:])
    decoded_bits = []
    start = 0
    for index, size in enumerate(chunk_sizes(data_length * 8, parity_count)):
        length = block_length(size)
        if start + length > len(bits):
            raise ValueError("encoded data is truncated")
        block = bits[start:start + length]
        report(correct_block(block), index)
        decoded_bits += extract_data(block)
        start += length
    return bits_to_bytes(decoded_bits)


# --- I/O and CLI -----------------------------------------------------------

def read_input(filename):
    if filename == "-":
        return sys.stdin.buffer.read()
    with open(filename, "rb") as file:
        return file.read()


def write_output(filename, data):
    if filename is None:
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
        return
    with open(filename, "wb") as file:
        file.write(data)


def parity_argument(value):
    number = int(value)
    if not MIN_PARITY_BITS <= number <= MAX_PARITY_BITS:
        raise argparse.ArgumentTypeError(
            f"must be between {MIN_PARITY_BITS} and {MAX_PARITY_BITS}"
        )
    return number


def parse_args():
    parser = argparse.ArgumentParser(description="Extended Hamming (SECDED) encoder/decoder.")
    parser.add_argument("mode", choices=("encode", "decode"))
    parser.add_argument("input", help='input file, or "-" for stdin')
    parser.add_argument("-o", "--output", help="output file (default: stdout)")
    parser.add_argument("-p", "--parity", type=parity_argument,
        help="parity bits per block (encode only; default: enough for the whole input)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    data = read_input(args.input)
    try:
        if args.mode == "encode":
            result = encode(data, args.parity) 
        else:
            result = decode(data)
    except ValueError as error:
        sys.exit(f"error: {error}")
    write_output(args.output, result)


if __name__ == "__main__":
    main()
