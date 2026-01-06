
from dataclasses import dataclass, replace
from typing import List

# Basit Türkçe odaklı normalize fonksiyonu
_TURKISH_MAP = str.maketrans({
    'İ': 'i', 'I': 'i', 'ı': 'i',
    'Ş': 'ş', 'Ğ': 'ğ', 'Ü': 'ü', 'Ö': 'ö', 'Ç': 'ç',
})

def norm_text(s: str) -> str:
    if s is None:
        return ''
    s = s.strip().translate(_TURKISH_MAP).lower()
    # birden fazla boşluğu teke indir
    return ' '.join(s.split())

@dataclass
class Book:
    id: int
    title: str
    author: str
    year: int
    tags: List[str]

    @staticmethod
    def from_raw(id: int, title: str, author: str, year: int, tags: List[str]):
        return Book(
            id=int(id),
            title=norm_text(title),
            author=norm_text(author),
            year=int(year),
            tags=[norm_text(t) for t in (tags or [])]
        )

    def clone_with(self, **changes):
        # Yardımcı: immutable güncelleme için
        return replace(self, **changes)
