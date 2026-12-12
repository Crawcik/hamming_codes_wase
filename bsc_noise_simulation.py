"""Binary Symmetric Channel (BSC) simulation for extended Hamming codes (SECDED).

For every configuration (parity bits count, noise probability) random data is
encoded once, then sent through a noisy channel `iterations` times. Every bit
of the encoded stream is flipped independently with probability `noise`.
An iteration is successful when the decoded data equals the original data.

Output CSV columns: test_id, parity_size, noise, success_rate

Usage:
    python bsc_noise_simulation.py -o report.csv
    python bsc_noise_simulation.py -p 3 -P 5 -n 0 -N 0.05 -s 0.01 -w 1 -i 50
"""

import argparse
import csv
import math
import random
import sys

from components.hamming import *

MIN_PARITY_BITS = 3
# Jest tylko 24 żeby nie spowalniać za bardzo program
MAX_PARITY_BITS = 24
MIN_NOISE_P = 0.0
# Nie polecam >0.1 bo to napewno będzie błąd
MAX_NOISE_P = 1.0
MIN_NOISE_STEP = 0.00001
MAX_NOISE_STEP = 1.0
CSV_DELIMITER = ";"
CSV_HEADER = ["test_id", "parity_size", "noise", "success_rate"]


# --- argument validation ---------------------------------------------------

def ranged_argument(cast, minimum, maximum):
    def check(value):
        number = cast(value)
        if not minimum <= number <= maximum:
            raise argparse.ArgumentTypeError(f"must be between {minimum} and {maximum}")
        return number
    return check


def positive_argument(cast):
    def check(value):
        number = cast(value)
        if number <= 0:
            raise argparse.ArgumentTypeError("must be greater than 0")
        return number
    return check


parity_argument = ranged_argument(int, MIN_PARITY_BITS, MAX_PARITY_BITS)
noise_p_argument = ranged_argument(float, MIN_NOISE_P, MAX_NOISE_P)
noise_step_argument = ranged_argument(float, MIN_NOISE_STEP, MAX_NOISE_STEP)


def parse_args():
    parser = argparse.ArgumentParser(description="Extended Hamming (SECDED) noise simulation report.")
    parser.add_argument("-o", "--output", help="output csv file (default: stdout)")
    parser.add_argument("-p", "--minparity", type=parity_argument, default=3,
        help="starting parity for simulation")
    parser.add_argument("-P", "--maxparity", type=parity_argument, default=20,
        help="ending parity for simulation")
    parser.add_argument("-n", "--minnoise", type=noise_p_argument, default=0.0,
        help="starting noise chance per bit")
    parser.add_argument("-N", "--maxnoise", type=noise_p_argument, default=0.01,
        help="ending noise chance per bit")
    parser.add_argument("-s", "--stepnoise", type=noise_step_argument, default=0.001,
        help="noise chance increment between tests")
    parser.add_argument("-w", "--datasize", type=positive_argument(float), default=64,
        help="size of the test data in KB")
    parser.add_argument("-i", "--iterations", type=positive_argument(int), default=1000,
        help="how many iterations should be performed for each test")
    parser.add_argument("--seed", type=int, help="random seed for reproducible results")
    parser.add_argument("-z", "--skipzero", action="store_true",
        help="once success rate drops to 0, fill higher noise tests of the same parity with 0 without running them")
    args = parser.parse_args()
    if args.minparity > args.maxparity:
        parser.error("--minparity can't be greater than --maxparity")
    if args.minnoise > args.maxnoise:
        parser.error("--minnoise can't be greater than --maxnoise")
    return args


# --- configurations --------------------------------------------------------

def noise_levels(minimum, maximum, step):
    count = int(round((maximum - minimum) / step, 9)) + 1
    return [round(minimum + i * step, 6) for i in range(count)]

def get_biggest_parity(args):
    return min(args.maxparity, redundant_bits_count(args.datasize * 8192))

def configurations(args):
    for parity in range(args.minparity, get_biggest_parity(args) + 1):
        for noise in noise_levels(args.minnoise, args.maxnoise, args.stepnoise):
            yield parity, noise


# --- encoding --------------------------------------------------------------

def random_data(rng, size_bytes):
    return bytes(rng.getrandbits(8) for _ in range(size_bytes))


def split_bits(bits, parity_count):
    chunks, start = [], 0
    for size in chunk_sizes(len(bits), parity_count):
        chunks.append(bits[start:start + size])
        start += size
    return chunks


def encode_chunks(chunks):
    return [encode_block(chunk) for chunk in chunks]


# --- channel ---------------------------------------------------------------

def flip_positions(rng, total_bits, noise):
    """Yield sorted positions of flipped bits (geometric gaps between flips)."""
    if noise <= 0.0:
        return
    if noise >= 1.0:
        yield from range(total_bits)
        return
    log_keep = math.log(1.0 - noise)
    position = -1
    while True:
        position += 1 + int(math.log(1.0 - rng.random()) / log_keep)
        if position >= total_bits:
            return
        yield position


def group_by_block(positions, block_size):
    """Yield (block_index, [offsets]) for consecutive flips in the same block."""
    current, offsets = None, []
    for position in positions:
        index, offset = divmod(position, block_size)
        if index != current and offsets:
            yield current, offsets
            offsets = []
        current = index
        offsets.append(offset)
    if offsets:
        yield current, offsets


# --- decoding --------------------------------------------------------------

def block_survives(block, offsets, original_data):
    received = block.copy()
    for offset in offsets:
        received[offset] ^= 1
    correct_block(received)
    return extract_data(received) == original_data


def run_iteration(rng, blocks, chunks, noise):
    """Blocks without flips decode trivially, so only hit blocks are checked."""
    block_size = len(blocks[0])
    total_bits = sum(len(block) for block in blocks)
    flips = flip_positions(rng, total_bits, noise)
    for index, offsets in group_by_block(flips, block_size):
        if not block_survives(blocks[index], offsets, chunks[index]):
            return False
    return True


def run_test(rng, parity, noise, data_bits, iterations):
    chunks = split_bits(data_bits, parity)
    blocks = encode_chunks(chunks)
    successes = sum(run_iteration(rng, blocks, chunks, noise) for _ in range(iterations))
    return successes / iterations


# --- report ----------------------------------------------------------------

def open_output(path):
    return open(path, "w", newline="") if path else sys.stdout


def format_float(value, precision=6):
    """Decimal comma instead of dot (e.g. 0,010000)."""
    return f"{value:.{precision}f}".replace(".", ",")


def can_skip(args, parity, zero_parities):
    """Noise grows within a parity, so after a 0 rate higher noise can't do better."""
    return args.skipzero and parity in zero_parities


def test_rate(args, rng, parity, noise, size_bytes):
    data_bits = bytes_to_bits(random_data(rng, size_bytes))
    return run_test(rng, parity, noise, data_bits, args.iterations)


def main():
    args = parse_args()
    main_rng = random.Random(args.seed)
    size_bytes = max(1, int(args.datasize * 1024))

    print("Test Range:", file=sys.stderr)
    print(f"- parity={args.minparity}-{get_biggest_parity(args)}", file=sys.stderr)
    print(f"- noise={args.minnoise}-{args.maxnoise} step={args.stepnoise}", file=sys.stderr)
    print("In total:", file=sys.stderr)

    with open_output(args.output) as output:
        writer = csv.writer(output, delimiter=CSV_DELIMITER)
        writer.writerow(CSV_HEADER)
        zero_parities = set()
        for test_id, (parity, noise) in enumerate(configurations(args)):
            skipped = can_skip(args, parity, zero_parities)
            rate = 0.0 if skipped else test_rate(args, main_rng, parity, noise, size_bytes)
            if rate == 0.0:
                zero_parities.add(parity)
            writer.writerow([test_id, parity, format_float(noise), format_float(rate)])
            output.flush()
            note = " (skipped)" if skipped else ""
            print(f"test {test_id}: parity={parity} noise={noise} rate={rate:.4f}{note}", file=sys.stderr)


if __name__ == "__main__":
    main()
