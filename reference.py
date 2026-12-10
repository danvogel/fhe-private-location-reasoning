PAIRS = ((0,1),(0,2),(1,2))
POLICY = ((1,1,1),(1,0,0),(0,1,0),(0,0,1))

def witness(w):
    for period in range(2):
        for t in range(32):
            k = (t + 5*w) % 16
            if period == 0:
                bits = (k < 8, k < 7 or k == 8, k < 7 or k == 9)
            else:
                bits = (k < 8, k == 0 or 8 <= k <= 14, k < 8)
            yield period, tuple(map(int,bits)), POLICY[w % 4]

def contribution(w):
    out = [[0]*3 for _ in range(2)]
    for e,x,p in witness(w):
        for j,(a,b) in enumerate(PAIRS):
            if p[j] and x[a] and x[b]:
                out[e][j] += 1
    return out

def twin(n):
    total = [[0]*3 for _ in range(2)]
    for w in range(n):
        part = contribution(w)
        for e in range(2):
            for j in range(3):
                total[e][j] += part[e][j]
    return total

if __name__ == "__main__":
    assert twin(2) == [[28,14,14],[4,16,2]]
    assert twin(16) == [[112,112,112],[16,128,16]]
    print(twin(2), twin(16))
