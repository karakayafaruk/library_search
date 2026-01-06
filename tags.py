
from collections import defaultdict
from typing import List, Set

class TagIndex:
    def __init__(self):
        self.index = defaultdict(set)  # tag -> set(ids)

    def add(self, tag: str, book_id: int):
        self.index[tag].add(book_id)

    def remove(self, tag: str, book_id: int):
        s = self.index.get(tag)
        if s:
            s.discard(book_id)
            if not s:
                del self.index[tag]

    def remove_all_for_book(self, tags: List[str], book_id: int):
        for t in tags:
            self.remove(t, book_id)

    def query_and(self, tags: List[str]) -> Set[int]:
        sets = [self.index.get(t, set()) for t in tags]
        if not sets:
            return set()
        return set.intersection(*sets) if sets else set()

    def query_or(self, tags: List[str]) -> Set[int]:
        res = set()
        for t in tags:
            res |= self.index.get(t, set())
        return res
