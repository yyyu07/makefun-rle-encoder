import sys

# Pre-encoded decimal counts for the common multi-digit case;
# single-digit counts are appended as a raw byte (48 + count).
_COUNT = [str(i).encode() for i in range(1000)]


def main():
    data = sys.stdin.buffer.read().strip()
    if not data:
        sys.stdout.write("\n")
        return

    out = bytearray()
    ap = out.append
    ex = out.extend
    count_table = _COUNT
    n = len(data)

    # For long runs, a C regex scan (a+|b+|...|z+) is far faster than a
    # per-character Python loop; for short runs it is far slower, and
    # importing re costs several ms. Sample three chunks to estimate the
    # average run length and only take the regex path when the predicted
    # saving clearly beats the import cost.
    use_regex = False
    if n >= 200000:
        from operator import ne

        mid = n // 2
        boundaries = 0
        for chunk in (data[:4096], data[mid - 2048:mid + 2048], data[-4096:]):
            boundaries += sum(map(ne, chunk, chunk[1:]))
        avg_run = 12288 / (boundaries + 3)
        # Empirical model (ms saved per 1e6 chars vs the manual loop):
        # ~26 - 377 / avg_run. Require > ~10 ms predicted saving.
        if avg_run > 20 and n * (26 - 377 / avg_run) > 10000000:
            use_regex = True

    if use_regex:
        import re

        for run in re.findall(
            rb"a+|b+|c+|d+|e+|f+|g+|h+|i+|j+|k+|l+|m+"
            rb"|n+|o+|p+|q+|r+|s+|t+|u+|v+|w+|x+|y+|z+",
            data,
        ):
            c = len(run)
            ap(run[0])
            if c < 10:
                ap(48 + c)
            elif c < 1000:
                ex(count_table[c])
            else:
                ex(str(c).encode())
    else:
        # prev starts as the first byte with count 0, so the first
        # character "matches" and increments count to 1: no slicing,
        # no special-casing inside the loop.
        prev = data[0]
        count = 0
        for ch in data:
            if ch == prev:
                count += 1
            else:
                ap(prev)
                if count < 10:
                    ap(48 + count)
                elif count < 1000:
                    ex(count_table[count])
                else:
                    ex(str(count).encode())
                prev = ch
                count = 1
        ap(prev)
        if count < 10:
            ap(48 + count)
        elif count < 1000:
            ex(count_table[count])
        else:
            ex(str(count).encode())

    ap(10)  # trailing newline
    sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
