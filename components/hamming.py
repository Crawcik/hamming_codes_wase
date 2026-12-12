# --- bit helpers -----------------------------------------------------------

# Little endian to Big Endian bits ordered array
def bytes_to_bits(data):
    return [(byte >> shift) & 1 for byte in data for shift in range(7, -1, -1)]


def bits_to_bytes(bits):
    padded = bits + [0] * (-len(bits) % 8)
    return bytes(
        int("".join(map(str, padded[i:i + 8])), 2) for i in range(0, len(padded), 8)
    )


def is_power_of_two(number):
    return number & (number - 1) == 0


def redundant_bits_count(data_bits_count):
    i = 0
    while pow(2, i) < data_bits_count + i + 1:
        i += 1
    return i


# --- chunking --------------------------------------------------------------

def chunk_data_size(parity_count):
    """Data bits that fit in a block with the given number of parity bits."""
    return 2 ** parity_count - parity_count - 1


# To zwraca podzielony kod na chunki jakby trzeba było użyć np 7,4 wiele razy
def chunk_sizes(data_bits_count, parity_count):
    size = chunk_data_size(parity_count)
    full, rest = divmod(data_bits_count, size)
    return [size] * full + ([rest] if rest else [])


def block_length(data_bits_count):
    """Block length in bits, including the overall parity bit."""
    return data_bits_count + redundant_bits_count(data_bits_count) + 1


# --- single block ----------------------------------------------------------

def syndrome(block):
    """XOR of the positions (1..n) of all set bits."""
    result = 0
    for position in range(1, len(block)):
        if block[position]:
            result ^= position
    return result


def overall_parity(block):
    return sum(block) % 2


def encode_block(data_bits):
    block = [0] * block_length(len(data_bits))
    data = iter(data_bits)
    for position in range(1, len(block)):
        if not is_power_of_two(position):
            block[position] = next(data)
    syn = syndrome(block)
    for position in range(1, len(block)):
        if is_power_of_two(position) and syn & position:
            block[position] = 1
    block[0] = overall_parity(block)
    return block


def correct_block(block):
    """Return status 'ok', 'fixed' or 'uncorrectable'; fixes the block in place."""
    syn = syndrome(block)
    if not overall_parity(block):
        return "uncorrectable" if syn else "ok"
    if syn >= len(block):
        return "uncorrectable"
    block[syn] ^= 1
    return "fixed"


def extract_data(block):
    return [block[p] for p in range(1, len(block)) if not is_power_of_two(p)]