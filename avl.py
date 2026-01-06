
from typing import Optional, Set, Tuple, List

class AVLNode:
    def __init__(self, key: str, book_ids=None):
        self.key: str = key
        self.book_ids: Set[int] = set(book_ids or [])
        self.left: Optional['AVLNode'] = None
        self.right: Optional['AVLNode'] = None
        self.height: int = 1

def _h(n: Optional[AVLNode]) -> int:
    return n.height if n else 0

def _bal(n: Optional[AVLNode]) -> int:
    return _h(n.left) - _h(n.right) if n else 0

def _upd(n: AVLNode):
    n.height = 1 + max(_h(n.left), _h(n.right))

def _rot_right(y: AVLNode) -> AVLNode:
    x = y.left
    T2 = x.right if x else None
    x.right = y
    y.left = T2
    _upd(y)
    _upd(x)
    return x

def _rot_left(x: AVLNode) -> AVLNode:
    y = x.right
    T2 = y.left if y else None
    y.left = x
    x.right = T2
    _upd(x)
    _upd(y)
    return y

class AuthorAVL:
    def __init__(self):
        self.root: Optional[AVLNode] = None

    # --- Insert ---
    def insert(self, key: str, book_id: int):
        self.root = self._insert(self.root, key, book_id)

    def _insert(self, node: Optional[AVLNode], key: str, book_id: int) -> AVLNode:
        if not node:
            n = AVLNode(key)
            n.book_ids.add(book_id)
            return n
        if key < node.key:
            node.left = self._insert(node.left, key, book_id)
        elif key > node.key:
            node.right = self._insert(node.right, key, book_id)
        else:
            node.book_ids.add(book_id)
            return node
        _upd(node)
        return self._rebalance(node, key)

    def _rebalance(self, node: AVLNode, key_for_direction: Optional[str] = None) -> AVLNode:
        b = _bal(node)
        if b > 1:
            # Left heavy
            if key_for_direction is not None and key_for_direction > node.left.key:
                node.left = _rot_left(node.left)
            return _rot_right(node)
        if b < -1:
            # Right heavy
            if key_for_direction is not None and key_for_direction < node.right.key:
                node.right = _rot_right(node.right)
            return _rot_left(node)
        return node

    # --- Search ---
    def search(self, key: str) -> Set[int]:
        n = self._search_node(self.root, key)
        return set(n.book_ids) if n else set()

    def _search_node(self, node: Optional[AVLNode], key: str) -> Optional[AVLNode]:
        if not node:
            return None
        if key < node.key:
            return self._search_node(node.left, key)
        if key > node.key:
            return self._search_node(node.right, key)
        return node

    # --- Remove single id; delete node if empty ---
    def remove_id(self, key: str, book_id: int):
        self.root = self._remove_id(self.root, key, book_id)

    def _remove_id(self, node: Optional[AVLNode], key: str, book_id: int) -> Optional[AVLNode]:
        if not node:
            return None
        if key < node.key:
            node.left = self._remove_id(node.left, key, book_id)
        elif key > node.key:
            node.right = self._remove_id(node.right, key, book_id)
        else:
            # key eşleşti
            node.book_ids.discard(book_id)
            if not node.book_ids:
                # node'u BST delete ile kaldır
                if not node.left or not node.right:
                    node = node.left or node.right
                else:
                    # successor'u bul
                    succ = self._min_node(node.right)
                    node.key, node.book_ids = succ.key, set(succ.book_ids)
                    # successor'daki id'leri node'a kopyaladık, şimdi successor'ı tamamen sil
                    node.right = self._remove_node_by_key(node.right, succ.key)
        if not node:
            return None
        _upd(node)
        return self._rebalance_after_delete(node)

    def _remove_node_by_key(self, node: Optional[AVLNode], key: str) -> Optional[AVLNode]:
        if not node:
            return None
        if key < node.key:
            node.left = self._remove_node_by_key(node.left, key)
        elif key > node.key:
            node.right = self._remove_node_by_key(node.right, key)
        else:
            # bu node'u tamamen sil
            if not node.left or not node.right:
                return node.left or node.right
            succ = self._min_node(node.right)
            node.key, node.book_ids = succ.key, set(succ.book_ids)
            node.right = self._remove_node_by_key(node.right, succ.key)
        _upd(node)
        return self._rebalance_after_delete(node)

    def _min_node(self, node: AVLNode) -> AVLNode:
        cur = node
        while cur.left:
            cur = cur.left
        return cur

    def _rebalance_after_delete(self, node: AVLNode) -> AVLNode:
        b = _bal(node)
        if b > 1:
            if _bal(node.left) < 0:
                node.left = _rot_left(node.left)
            return _rot_right(node)
        if b < -1:
            if _bal(node.right) > 0:
                node.right = _rot_right(node.right)
            return _rot_left(node)
        return node

    # Yardımcı: inorder anahtar listesi (debug/test)
    def inorder_keys(self) -> List[Tuple[str, Set[int]]]:
        res = []
        def _in(n):
            if not n: return
            _in(n.left)
            res.append((n.key, set(n.book_ids)))
            _in(n.right)
        _in(self.root)
        return res

