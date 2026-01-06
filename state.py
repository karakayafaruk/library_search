
from typing import List, Dict, Optional
import json
from models import Book, norm_text
from trie import TitleTrie
from avl import AuthorAVL
from tags import TagIndex
from sort_search import mergesort, quicksort, binary_search_sorted

class LibraryState:
    def __init__(self):
        self.books: List[Book] = []              # ana depolama (liste)
        self._by_id: Dict[int, Book] = {}        # hızlı erişim
        self.title_trie = TitleTrie()            # başlık prefix arama
        self.author_avl = AuthorAVL()            # yazar arama
        self.tag_index = TagIndex()              # etiket arama
        self.undo_stack = []                     # komut stack'i

    # --- İç (undo'suz) işlemler ---
    def _add_book_no_undo(self, book: Book):
        if book.id in self._by_id:
            raise ValueError(f"Aynı id zaten var: {book.id}")
        self.books.append(book)
        self._by_id[book.id] = book
        self.title_trie.insert(book.title, book.id)
        self.author_avl.insert(book.author, book.id)
        for t in book.tags:
            self.tag_index.add(t, book.id)

    def _remove_book_no_undo(self, book_id: int):
        book = self._by_id.get(book_id)
        if not book:
            raise ValueError(f"Böyle bir id yok: {book_id}")
        # indekslerden çıkar
        self.title_trie.remove(book.title, book_id)
        self.author_avl.remove_id(book.author, book_id)
        self.tag_index.remove_all_for_book(book.tags, book_id)
        # listeden ve map'ten çıkar
        self.books = [b for b in self.books if b.id != book_id]
        del self._by_id[book_id]

    def _update_book_no_undo(self, book_id: int, new_book: Book):
        old = self._by_id.get(book_id)
        if not old:
            raise ValueError(f"Böyle bir id yok: {book_id}")
        # Eski indeks kayıtlarını sil
        self.title_trie.remove(old.title, book_id)
        self.author_avl.remove_id(old.author, book_id)
        self.tag_index.remove_all_for_book(old.tags, book_id)
        # Liste içindeki nesneyi değiştir
        for i, b in enumerate(self.books):
            if b.id == book_id:
                self.books[i] = new_book
                break
        # Map güncelle
        self._by_id[book_id] = new_book
        # Yeni indeks kayıtları
        self.title_trie.insert(new_book.title, new_book.id)
        self.author_avl.insert(new_book.author, new_book.id)
        for t in new_book.tags:
            self.tag_index.add(t, new_book.id)

    # --- Kamu (undo'lu) işlemler ---
    def add_book(self, book: Book):
        from undo import AddBookCommand
        cmd = AddBookCommand(book)
        cmd.apply(self)
        self.undo_stack.append(cmd)

    def remove_book(self, book_id: int):
        from undo import RemoveBookCommand
        book = self._by_id.get(book_id)
        if not book:
            raise ValueError(f"Böyle bir id yok: {book_id}")
        cmd = RemoveBookCommand(book)
        cmd.apply(self)
        self.undo_stack.append(cmd)

    def update_book(self, book_id: int, **changes):
        from undo import UpdateBookCommand
        before = self._by_id.get(book_id)
        if not before:
            raise ValueError(f"Böyle bir id yok: {book_id}")
        # normalize edilmiş değişiklikler
        title = norm_text(changes.get('title', before.title))
        author = norm_text(changes.get('author', before.author))
        year = int(changes.get('year', before.year))
        tags = [norm_text(t) for t in changes.get('tags', before.tags)]
        after = Book(id=before.id, title=title, author=author, year=year, tags=tags)
        cmd = UpdateBookCommand(book_id, before, after)
        cmd.apply(self)
        self.undo_stack.append(cmd)

    def undo(self) -> bool:
        if not self.undo_stack:
            return False
        cmd = self.undo_stack.pop()
        cmd.undo(self)
        return True

    # --- Sorgular ---
    def search_by_title_prefix(self, prefix: str) -> List[Book]:
        p = norm_text(prefix)
        ids = self.title_trie.search_prefix(p)
        return sorted([self._by_id[i] for i in ids if i in self._by_id], key=lambda b: b.title)

    def search_by_author(self, author: str) -> List[Book]:
        a = norm_text(author)
        ids = self.author_avl.search(a)
        return sorted([self._by_id[i] for i in ids if i in self._by_id], key=lambda b: b.title)

    def search_by_tags(self, tags, op: str = 'AND') -> List[Book]:
        t = [norm_text(x) for x in tags]
        ids = self.tag_index.query_and(t) if op.upper() == 'AND' else self.tag_index.query_or(t)
        return sorted([self._by_id[i] for i in ids if i in self._by_id], key=lambda b: b.title)

    def exact_title_search(self, title: str) -> Optional[Book]:
        # sıralı kopya üzerinde binary search
        t = norm_text(title)
        sorted_books = mergesort(self.books, key=lambda b: b.title)
        idx = binary_search_sorted(sorted_books, t, key=lambda b: b.title)
        return sorted_books[idx] if idx != -1 else None

    def list_books(self, sort_by: str = 'title', algo: str = 'merge') -> List[Book]:
        key_map = {
            'title':  lambda b: b.title,
            'author': lambda b: b.author,
            'year':   lambda b: b.year,
        }
        key_fn = key_map.get(sort_by, key_map['title'])
        if algo == 'merge':
            return mergesort(self.books, key=key_fn)
        if algo == 'quick':
            return quicksort(self.books, key=key_fn)
        # Python yerleşik (Timsort)
        return sorted(self.books, key=key_fn)

    # --- Kalıcılık ---
    def load_from_json(self, path: str, replace: bool = False):
        with open(path, 'r', encoding='utf-8') as f:
            raw = json.load(f)
        if replace:
            # her şeyi sıfırla
            self.books.clear(); self._by_id.clear()
            self.title_trie = TitleTrie(); self.author_avl = AuthorAVL(); self.tag_index = TagIndex()
            self.undo_stack.clear()
        for rec in raw:
            self.add_book(Book.from_raw(rec['id'], rec['title'], rec['author'], rec['year'], rec.get('tags', [])))

    def save_to_json(self, path: str):
        data = [
            {
                'id': b.id,
                'title': b.title,
                'author': b.author,
                'year': b.year,
                'tags': b.tags,
            }
            for b in self.books
        ]
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
