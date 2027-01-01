"""Pure, testable Elliott/Fibonacci Wave 3 and Wave 5 rules."""
def wave3_target(c_price, direction, wave1_size, extension):
    if direction not in (-1, 1) or wave1_size <= 0 or extension <= 0:
        raise ValueError("invalid direction, wave1_size or extension")
    return c_price + direction * wave1_size * extension

def wave5_target(c_price, direction, wave1_size, extension):
    if direction not in (-1, 1) or wave1_size <= 0 or extension <= 0:
        raise ValueError("invalid direction, wave1_size or extension")
    return c_price + direction * wave1_size * extension

def wave5_combined_target(c_price, direction, wave1_size, wave3_size):
    if direction not in (-1, 1) or wave1_size <= 0 or wave3_size <= 0:
        raise ValueError("invalid direction or wave lengths")
    return c_price + direction * 0.618 * (wave1_size + wave3_size)

def target_r_from_entry(entry, stop, target, direction):
    if direction not in (-1, 1):
        raise ValueError("direction must be -1 or +1")
    risk = entry - stop if direction == 1 else stop - entry
    signed_distance = direction * (target - entry)
    if risk <= 0 or signed_distance <= 0:
        return None
    return signed_distance / risk

def overlap_zone(retracement_price, extension_price, tolerance):
    if tolerance < 0:
        raise ValueError("tolerance must be non-negative")
    low = max(retracement_price - tolerance, extension_price - tolerance)
    high = min(retracement_price + tolerance, extension_price + tolerance)
    return None if low > high else (low, high)
