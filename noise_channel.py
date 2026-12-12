"""Send binary data through a Binary Symmetric Channel (BSC).

Every bit of the input is flipped independently with probability `noise`.

Usage:
    python noise_channel.py input.bin -n 0.01 -o noisy.bin
    python noise_channel.py encoded.bin -n 0.001 > noisy.bin
    cat encoded.bin | python noise_channel.py - -n 0.01 | python hamming_encoder.py decode -
"""

import argparse
import random
import sys

from components.channel import *

MIN_NOISE_P = 0.0
MAX_NOISE_P = 1.0
DEFAULT_SKIP_BYTES = 8


def noise_argument(value):
    number = float(value)
    if not MIN_NOISE_P <= number <= MAX_NOISE_P:
        raise argparse.ArgumentTypeError(f"must be between {MIN_NOISE_P} and {MAX_NOISE_P}")
    return number


def parse_args():
    parser = argparse.ArgumentParser(description="Flip random bits of the input (binary symmetric channel).")
    parser.add_argument("input", help="input file, '-' reads from stdin")
    parser.add_argument("-n", "--noise", type=noise_argument, required=True,
        help="chance of flipping each bit (0.0 - 1.0)",
        default=0.0001)
    parser.add_argument("-s", "--skip", type=int, default=DEFAULT_SKIP_BYTES,
        help=f"number of leading bytes left untouched (default: {DEFAULT_SKIP_BYTES})")
    parser.add_argument("-o", "--output", help="output file (default: stdout)")
    parser.add_argument("--seed", type=int, help="random seed for reproducible results")
    args = parser.parse_args()
    if args.skip < 0:
        parser.error("--skip can't be negative")
    return args


def read_input(path):
    if path == "-":
        return sys.stdin.buffer.read()
    with open(path, "rb") as file:
        return file.read()


def write_output(path, data):
    if path is None:
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()
        return
    with open(path, "wb") as file:
        file.write(data)


def main():
    args = parse_args()
    rng = random.Random(args.seed)
    data = read_input(args.input)
    write_output(args.output, apply_noise(rng, data, args.noise, args.skip))


if __name__ == "__main__":
    main()
