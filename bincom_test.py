import os
import random
import statistics
from collections import Counter

# pip install psycopg2-binary
try:
    import psycopg2
except ImportError:
    psycopg2 = None

DATA = {
    "MONDAY": "GREEN, YELLOW, GREEN, BROWN, BLUE, PINK, BLUE, YELLOW, ORANGE, CREAM, ORANGE, RED, WHITE, BLUE, WHITE, BLUE, BLUE, BLUE, GREEN",
    "TUESDAY": "ARSH, BROWN, GREEN, BROWN, BLUE, BLUE, BLEW, PINK, PINK, ORANGE, ORANGE, RED, WHITE, BLUE, WHITE, WHITE, BLUE, BLUE, BLUE",
    "WEDNESDAY": "GREEN, YELLOW, GREEN, BROWN, BLUE, PINK, RED, YELLOW, ORANGE, RED, ORANGE, RED, BLUE, BLUE, WHITE, BLUE, BLUE, WHITE, WHITE",
    "THURSDAY": "BLUE, BLUE, GREEN, WHITE, BLUE, BROWN, PINK, YELLOW, ORANGE, CREAM, ORANGE, RED, WHITE, BLUE, WHITE, BLUE, BLUE, BLUE, GREEN",
    "FRIDAY": "GREEN, WHITE, GREEN, BROWN, BLUE, BLUE, BLACK, WHITE, ORANGE, RED, RED, RED, WHITE, BLUE, WHITE, BLUE, BLUE, BLUE, WHITE",
}

colours = [c.strip() for row in DATA.values() for c in row.split(",")]
freq = Counter(colours)

DATABASE_URL = os.environ.get("DATABASE_URL", "")


# 1. mean colour: colour whose frequency is closest to the mean frequency
def mean_colour():
    mean = sum(freq.values()) / len(freq)
    gap = min(abs(n - mean) for n in freq.values())
    return [c for c, n in freq.items() if abs(n - mean) == gap]


# 2. most worn colour
def most_worn():
    top = max(freq.values())
    return [c for c, n in freq.items() if n == top]


# 3. median colour: sort colours by frequency, take the middle one(s)
def median_colour():
    ordered = sorted(freq, key=lambda c: (freq[c], c))
    mid = len(ordered) // 2
    return [ordered[mid - 1], ordered[mid]] if len(ordered) % 2 == 0 else [ordered[mid]]


# 4. variance of the colour frequencies
def variance():
    return statistics.pvariance(freq.values())


# 5. probability a random colour is red
def prob_red():
    return freq["RED"] / len(colours)


# 6. save colours and frequencies in postgresql
def save_to_db():
    if psycopg2 is None or not DATABASE_URL:
        print("No psycopg2 or DATABASE_URL, skipping DB step")
        return
    conn = psycopg2.connect(DATABASE_URL)
    with conn, conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS colour_frequency ("
            "colour VARCHAR(20) PRIMARY KEY, frequency INTEGER NOT NULL)"
        )
        for colour, n in freq.items():
            cur.execute(
                "INSERT INTO colour_frequency (colour, frequency) VALUES (%s, %s) "
                "ON CONFLICT (colour) DO UPDATE SET frequency = EXCLUDED.frequency",
                (colour, n),
            )
    conn.close()
    print("Saved to colour_frequency table")


# 7. recursive search
def search(numbers, target, i=0):
    if i >= len(numbers):
        return -1
    if numbers[i] == target:
        return i
    return search(numbers, target, i + 1)


# 8. random 4 digit binary number -> base 10
def random_binary():
    bits = "".join(random.choice("01") for _ in range(4))
    return bits, int(bits, 2)


# 9. sum of the first 50 fibonacci numbers (0, 1, 1, 2, ...)
def fib_sum(n=50):
    a, b, total = 0, 1, 0
    for _ in range(n):
        total += a
        a, b = b, a + b
    return total


# extra from the web page: output 1 for every third consecutive 1, else 0
def three_ones(seq):
    out, run = [], 0
    for ch in seq:
        run = run + 1 if ch == "1" else 0
        if run == 3:
            out.append("1")
            run = 0
        else:
            out.append("0")
    return "".join(out)


if __name__ == "__main__":
    print("Frequencies:", dict(freq))
    print("1. Mean colour:", mean_colour())
    print("2. Most worn:", most_worn())
    print("3. Median colour:", median_colour())
    print("4. Variance:", round(variance(), 2))
    print("5. P(red):", f"{prob_red():.4f}", f"({freq['RED']}/{len(colours)})")
    save_to_db()

    nums = [4, 8, 15, 16, 23, 42]
    n = int(input("7. Number to search for: "))
    idx = search(nums, n)
    print(f"   Found at index {idx}" if idx != -1 else "   Not found")

    bits, dec = random_binary()
    print(f"8. {bits} -> {dec}")
    print("9. Fibonacci sum:", fib_sum())

    sample = "0101101011101011011101101000111"
    print("Page example:", three_ones(sample))
