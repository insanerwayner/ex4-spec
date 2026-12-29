"""Read the name of the EX-4's current sound. It only asks; nothing on the pedal is changed.

python first_read.py            lists the MIDI ports
python first_read.py PORT       reads the name through that port, as amidi names it

Linux with alsa-utils, for its amidi program. With another MIDI library, keep request() and answer().
"""

import subprocess
import sys

HEAD = bytes.fromhex("F0 41 10 01 06 14")      # SysEx, Roland, device 10, model EX-4


def frame(command: int, body: bytes) -> bytes:
    return HEAD + bytes([command]) + body + bytes([-sum(body) & 0x7F, 0xF7])


def request(address: str, length: int) -> bytes:
    """RQ1: please send this many bytes from this address."""
    return frame(0x11, bytes.fromhex(address) + bytes([0, 0, length >> 7, length & 0x7F]))


def answer(received: bytes, address: str, length: int) -> bytes:
    """The data of the DT1 that answers a request. The pedal may send the request back first; that is not an answer."""
    start = HEAD + bytes([0x12]) + bytes.fromhex(address)
    for part in received.split(b"\xF7"):
        data = part[part.find(start) + len(start):] if start in part else b""
        if len(data) == length + 1 and (sum(bytes.fromhex(address)) + sum(data)) % 128 == 0:
            return data[:-1]
    raise ValueError("no valid answer")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(subprocess.run(["amidi", "-l"]).returncode)
    place, size = "30 00 00 00", 16
    sent = request(place, size).hex(" ").upper()
    reply = subprocess.run(["amidi", "-p", sys.argv[1], "-S", sent, "-d", "-t", "1"], capture_output=True, text=True, check=True).stdout
    print(answer(bytes.fromhex(reply), place, size).decode("ascii").rstrip())
