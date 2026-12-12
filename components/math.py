def hamming_redundant_bits_count(data_bits_count):
    for i in range(data_bits_count):
        if pow(2, i) >= data_bits_count + i + 1:
            return i


def is_power_of_two(value):
    return value > 0 and value & (value - 1) == 0


def parity_mask(parity):
    """Parity bit number (1, 2, 3, ...) -> its position mask (1, 2, 4, ...)."""
    return 2 ** (parity - 1)


def positions_with_bit(total, mask):
    return [position for position in range(total) if position & mask]


def xor_all(values):
    result = 0
    for value in values:
        result ^= value
    return result


def error_position(bits):
    """Hamming syndrome: XOR of positions holding 1. Points at a single flipped bit."""
    return xor_all(position for position, bit in enumerate(bits) if bit)


def runs_with_bit(total, mask):
    """Consecutive position runs whose index has `mask` bit set, e.g. mask=2 -> [2,3], [6,7], ..."""
    return [
        list(range(start, min(start + mask, total)))
        for start in range(mask, total, 2 * mask)
    ]
