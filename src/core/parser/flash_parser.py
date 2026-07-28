
class FlashParser:

    def __init__(self, partition_file):
        self.partition_file = partition_file
        self.partitions = []

    def load(self):
        with open(self.partition_file, "rb") as f:
            data = f.read()

        for i in range(0, len(data), 32):
            entry = data[i:i+32]
            if len(entry) < 32:
                break

            magic = int.from_bytes(entry[0:2], "little")

            # Stop if entry is not valid
            if magic != 0x50AA:
                break

            ptype = entry[2]
            subtype = entry[3]
            offset = int.from_bytes(entry[4:8], "little")
            size = int.from_bytes(entry[8:12], "little")
            name = (
                entry[12:28]
                .split(b"\x00")[0]
                .decode(errors="ignore")
            )

            flags = int.from_bytes(entry[28:32], "little")
            self.partitions.append({
                "name": name,
                "offset": offset,
                "size": size,
                "type": ptype,
                "subtype": subtype,
                "flags": flags
            })

        return self.partitions