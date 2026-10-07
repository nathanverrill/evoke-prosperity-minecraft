import socket, struct, time, sys
host, port, pw, path = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
if pw.startswith("@"): pw = open(pw[1:]).read().strip()
s = socket.create_connection((host, port), 10)
def pk(i, t, b):
    d = struct.pack("<ii", i, t) + b.encode() + b"\0\0"; s.sendall(struct.pack("<i", len(d)) + d)
    n = struct.unpack("<i", s.recv(4))[0]; r = b""
    while len(r) < n: r += s.recv(n - len(r))
    return r[8:-2].decode()
pk(1, 3, pw)
for c in open(path).read().split("\n"):
    if not c: continue
    if c == "SLEEP": time.sleep(10); continue
    r = pk(2, 2, c)
    if c.startswith(("save", "data", "loot", "execute", "function cavern", "fill", "ride", "tp", "tag", "kill", "summon", "execute", "function cavern", "yawp dim", "yawp local minecraft:overworld keelwest info", "kill", "data")): print(c[:110], "->", r[:400])
