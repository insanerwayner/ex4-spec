"""Read any address of the EX-4, and see what a setting on the pedal changes there. It only asks.

python read.py PORT "10 00 60 04" 2            two bytes from that address
python read.py PORT "10 00 60 04" 2 --watch    again and again: change something on the pedal, press Enter, see which bytes moved
"""

import subprocess
import sys

from first_read import answer, request


def add(address: str, count: int) -> str:
    """The address so many bytes later: four digits that carry at 128."""
    number = sum(d * 128 ** (3 - i) for i, d in enumerate(bytes.fromhex(address))) + count
    return " ".join(f"{number // 128 ** p % 128:02X}" for p in (3, 2, 1, 0))


def changes(address: str, before: bytes, after: bytes) -> list[str]:
    return [f"{add(address, i)}  byte {i}: {a:02X} -> {b:02X}  ({a} -> {b})" for i, (a, b) in enumerate(zip(before, after)) if a != b]


def read(port: str, address: str, length: int) -> bytes:
    sent = request(address, length).hex(" ").upper()
    done = subprocess.run(["amidi", "-p", port, "-S", sent, "-d", "-t", "1"], capture_output=True, text=True, check=True)
    return answer(bytes.fromhex(done.stdout), address, length)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    port, address, length = sys.argv[1], sys.argv[2], int(sys.argv[3])
    now = read(port, address, length)
    print(address, "", now.hex(" ").upper())
    while "--watch" in sys.argv:
        try:
            input("Change something on the pedal, then press Enter. Ctrl+C ends. ")
        except (KeyboardInterrupt, EOFError):
            break
        before, now = now, read(port, address, length)
        print("\n".join(changes(address, before, now)) or "nothing changed here")
