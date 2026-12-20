import posix
from itertools import compress, groupby

_TABLE = bytes(0 if i == 0 else 1 for i in range(256))


class _Counts(dict):
    def __missing__(self, key):
        value = str(key + 1)
        self[key] = value
        return value


_COUNT = _Counts({k: str(k + 1) for k in range(128)})


def main():
    in_dir = (posix.environ.get(b"MAKEFUN_INPUT_DIR") or b"/input").decode()
    out_dir = (posix.environ.get(b"MAKEFUN_OUTPUT_DIR") or b"/output").decode()
    names = posix.listdir(in_dir)
    name = names[0]
    for candidate in names:
        if candidate.endswith(".in"):
            name = candidate
            break
    stem = name[:-3] if name.endswith(".in") else name
    out_path = out_dir + "/" + stem + ".out"

    with open(in_dir + "/" + name, "rb") as fh:
        data = fh.read().rstrip(b"\r\n")

    if not data:
        with open(out_path, "wb") as fh:
            fh.write(b"")
        posix.chmod(out_path, 0o644)
        return

    if not data.isascii():
        text = data.decode("utf-8")
        parts = []
        for ch, group in groupby(text):
            parts.append(ch)
            parts.append(str(len(list(group))))
        with open(out_path, "wb") as fh:
            fh.write("".join(parts).encode("utf-8"))
        posix.chmod(out_path, 0o644)
        return

    n = len(data)
    if data[0] == data[-1] and data.count(data[:1]) == n:
        with open(out_path, "wb") as fh:
            fh.write(data[:1] + str(n).encode("ascii"))
        posix.chmod(out_path, 0o644)
        return

    value = int.from_bytes(data, "little")
    mask = (value ^ (value >> 8)).to_bytes(n, "little").translate(_TABLE)

    if b"\x00" not in mask:
        out = bytearray(n * 2)
        out[0::2] = data
        out[1::2] = b"1" * n
        with open(out_path, "wb") as fh:
            fh.write(out)
        posix.chmod(out_path, 0o644)
        return

    chunks = mask.split(b"\x01")
    del chunks[-1]
    runs = len(chunks)
    text = data.decode("ascii")
    parts = [None] * (runs * 2)
    parts[0::2] = compress(text, mask)
    parts[1::2] = map(_COUNT.__getitem__, map(len, chunks))
    result = "".join(parts)
    with open(out_path, "wb") as fh:
        fh.write(result.encode("ascii"))
    posix.chmod(out_path, 0o644)


main()
