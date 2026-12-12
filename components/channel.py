import math

# --- binary symmetric channel ---------------------------------------------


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


def flip_bit(data, position):
    """Flip one bit of a bytearray in place (MSB first, like bytes_to_bits)."""
    data[position // 8] ^= 0x80 >> (position % 8)


def apply_noise(rng, data, noise, skip_bytes=0):
    """Return a copy of data with every bit after the first skip_bytes flipped with probability noise."""
    noisy = bytearray(data)
    start = min(skip_bytes, len(noisy)) * 8
    for position in flip_positions(rng, len(noisy) * 8 - start, noise):
        flip_bit(noisy, start + position)
    return bytes(noisy)
