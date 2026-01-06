
from state import LibraryState
from models import Book

HELP = """
Komutlar:
  load <path>                 : JSON yükle (append)
  load! <path>                : JSON yükle (replace)
  save <path>                 : JSON kaydet
  add id;title;author;year;tags1,tags2
  remove <id>
  update <id> title=... author=... year=... tags=a,b,c
  list [title|author|year] [merge|quick|builtin]
  find title <prefix>
  find author <name>
  find tags and <t1> <t2> ...
  find tags or  <t1> <t2> ...
  exact <title>               : tam başlık (binary search)
  undo
  help
  quit
"""

def parse_kv(parts):
    d = {}
    for p in parts:
        if '=' in p:
            k, v = p.split('=', 1)
            if k == 'tags':
                d[k] = [t.strip() for t in v.split(',') if t.strip()]
            elif k == 'year':
                d[k] = int(v)
            else:
                d[k] = v
    return d

def main():
    s = LibraryState()
    print("CLI hazır. 'help' yazabilirsin.")
    while True:
        try:
            cmd = input('> ').strip()
        except (EOFError, KeyboardInterrupt):
            print('\nÇıkılıyor...')
            break
        if not cmd:
            continue
        if cmd == 'help':
            print(HELP)
        elif cmd == 'quit':
            break
        elif cmd.startswith('load! '):
            path = cmd.split(' ', 1)[1]
            try:
                s.load_from_json(path, replace=True)
                print('Yüklendi (replace).')
            except Exception as e:
                print('Hata:', e)
        elif cmd.startswith('load '):
            path = cmd.split(' ', 1)[1]
            try:
                s.load_from_json(path, replace=False)
                print('Yüklendi (append).')
            except Exception as e:
                print('Hata:', e)
        elif cmd.startswith('save '):
            path = cmd.split(' ', 1)[1]
            try:
                s.save_to_json(path)
                print('Kaydedildi.')
            except Exception as e:
                print('Hata:', e)
        elif cmd.startswith('add '):
            try:
                payload = cmd.split(' ', 1)[1]
                parts = payload.split(';')
                id_ = int(parts[0])
                title = parts[1]
                author = parts[2]
                year = int(parts[3])
                tags = parts[4].split(',') if len(parts) > 4 and parts[4].strip() else []
                s.add_book(Book.from_raw(id_, title, author, year, tags))
                print('Eklendi.')
            except Exception as e:
                print('Hata:', e)
        elif cmd.startswith('remove '):
            try:
                book_id = int(cmd.split(' ', 1)[1])
                s.remove_book(book_id)
                print('Silindi.')
            except Exception as e:
                print('Hata:', e)
        elif cmd.startswith('update '):
            try:
                rest = cmd.split(' ', 1)[1]
                id_str, kvs = rest.split(' ', 1)
                book_id = int(id_str)
                changes = parse_kv(kvs.split())
                s.update_book(book_id, **changes)
                print('Güncellendi.')
            except ValueError:
                print('Kullanım: update <id> title=... author=... year=... tags=a,b,c')
            except Exception as e:
                print('Hata:', e)
        elif cmd.startswith('list'):
            parts = cmd.split()
            sort_by = parts[1] if len(parts) > 1 else 'title'
            algo = parts[2] if len(parts) > 2 else 'merge'
            items = s.list_books(sort_by=sort_by, algo=algo)
            for b in items:
                print(f"[{b.id}] {b.title} — {b.author} ({b.year}) tags={','.join(b.tags)}")
        elif cmd.startswith('find title '):
            prefix = cmd[len('find title '):]
            items = s.search_by_title_prefix(prefix)
            if not items:
                print('Sonuç yok.')
            else:
                for b in items:
                    print(f"[{b.id}] {b.title} — {b.author} ({b.year})")
        elif cmd.startswith('find author '):
            name = cmd[len('find author '):]
            items = s.search_by_author(name)
            if not items:
                print('Sonuç yok.')
            else:
                for b in items:
                    print(f"[{b.id}] {b.title} — {b.author} ({b.year})")
        elif cmd.startswith('find tags '):
            sub = cmd[len('find tags '):].strip()
            if sub.startswith('and '):
                tags = sub[4:].split()
                items = s.search_by_tags(tags, op='AND')
            elif sub.startswith('or '):
                tags = sub[3:].split()
                items = s.search_by_tags(tags, op='OR')
            else:
                print('Kullanım: find tags and <t1> <t2> ... | find tags or <t1> <t2> ...')
                continue
            if not items:
                print('Sonuç yok.')
            else:
                for b in items:
                    print(f"[{b.id}] {b.title} — {b.author} ({b.year})")
        elif cmd.startswith('exact '):
            title = cmd[len('exact '):]
            b = s.exact_title_search(title)
            print(f"Bulundu: [{b.id}] {b.title} — {b.author} ({b.year})" if b else 'Bulunamadı.')
        elif cmd == 'undo':
            ok = s.undo()
            print('Geri alındı.' if ok else 'Geri alınacak işlem yok.')
        else:
            print('Bilinmeyen komut. help yaz.')

if __name__ == '__main__':
    main()
