
from abc import ABC, abstractmethod

class Command(ABC):
    @abstractmethod
    def apply(self, state): ...

    @abstractmethod
    def undo(self, state): ...

class AddBookCommand(Command):
    def __init__(self, book):
        self.book = book

    def apply(self, s):
        s._add_book_no_undo(self.book)

    def undo(self, s):
        s._remove_book_no_undo(self.book.id)

class RemoveBookCommand(Command):
    def __init__(self, book):
        self.book = book

    def apply(self, s):
        s._remove_book_no_undo(self.book.id)

    def undo(self, s):
        s._add_book_no_undo(self.book)

class UpdateBookCommand(Command):
    def __init__(self, book_id, before_book, after_book):
        self.book_id = book_id
        self.before = before_book
        self.after = after_book

    def apply(self, s):
        s._update_book_no_undo(self.book_id, self.after)

    def undo(self, s):
        s._update_book_no_undo(self.book_id, self.before)
