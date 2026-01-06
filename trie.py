
from typing import Optional, Set

class TrieNode:
    def __init__(self):
        self.children = {}            # char -> TrieNode
        self.book_ids: Set[int] = set()

class TitleTrie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, title: str, book_id: int):
        node = self.root
        for ch in title:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
            node.book_ids.add(book_id)

    def _walk(self, prefix: str) -> Optional[TrieNode]:
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def search_prefix(self, prefix: str):
        node = self._walk(prefix)
        if not node:
            return set()
        return set(node.book_ids)

    def remove(self, title: str, book_id: int):
        # id'yi prefix boyunca çıkar, gerekiyorsa budama yap
        path = []
        node = self.root
        for ch in title:
            if ch not in node.children:
                return
            path.append((node, ch))
            node = node.children[ch]
            node.book_ids.discard(book_id)
        # Budama: sondan başlayarak boş düğümleri sil
        for parent, ch in reversed(path):
            child = parent.children[ch]
            if not child.book_ids and not child.children:
                del parent.children[ch]
            else:
                break
