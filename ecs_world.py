#!/usr/bin/env python3
"""ecs_world — Archetype-based ECS with sparse sets. Zero deps."""

class SparseSet:
    def __init__(self):
        self.dense = []
        self.sparse = {}
    def add(self, val):
        if val not in self.sparse:
            self.sparse[val] = len(self.dense)
            self.dense.append(val)
    def remove(self, val):
        if val in self.sparse:
            idx = self.sparse[val]
            last = self.dense[-1]
            self.dense[idx] = last
            self.sparse[last] = idx
            self.dense.pop()
            del self.sparse[val]
    def __contains__(self, val): return val in self.sparse
    def __iter__(self): return iter(self.dense)
    def __len__(self): return len(self.dense)

class World:
    def __init__(self):
        self._next = 0
        self._stores = {}
        self._entities = SparseSet()

    def spawn(self, **components):
        eid = self._next; self._next += 1
        self._entities.add(eid)
        for ctype, data in components.items():
            self._stores.setdefault(ctype, {})[eid] = data
        return eid

    def despawn(self, eid):
        self._entities.remove(eid)
        for store in self._stores.values():
            store.pop(eid, None)

    def get(self, eid, ctype):
        return self._stores.get(ctype, {}).get(eid)

    def set(self, eid, ctype, data):
        self._stores.setdefault(ctype, {})[eid] = data

    def query(self, *ctypes):
        if not ctypes: return
        stores = [self._stores.get(ct, {}) for ct in ctypes]
        for eid in self._entities:
            comps = tuple(s.get(eid) for s in stores)
            if all(c is not None for c in comps):
                yield eid, comps

    def count(self): return len(self._entities)

def main():
    w = World()
    e1 = w.spawn(pos=(0,0), vel=(1,2), hp=100, name="Hero")
    e2 = w.spawn(pos=(5,5), vel=(-1,0), hp=50, name="Goblin")
    e3 = w.spawn(pos=(3,3), name="Tree")  # static, no vel

    print(f"World: {w.count()} entities\n")
    # Movement system
    for _ in range(3):
        for eid, (pos, vel) in w.query("pos", "vel"):
            new_pos = (pos[0]+vel[0], pos[1]+vel[1])
            w.set(eid, "pos", new_pos)
    for eid, (name, pos) in w.query("name", "pos"):
        hp = w.get(eid, "hp")
        print(f"  {name}: pos={pos}" + (f" hp={hp}" if hp else ""))

    w.despawn(e2)
    print(f"\nAfter despawn Goblin: {w.count()} entities")
    for eid, (name,) in w.query("name"):
        print(f"  {name}")

if __name__ == "__main__":
    main()
