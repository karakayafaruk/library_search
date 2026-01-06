
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from state import LibraryState
from models import Book

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Kütüphane Arama Motoru')
        self.geometry('900x600')
        self.state = LibraryState()
        self._build_ui()

    def _build_ui(self):
        # Menu
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label='Yükle...', command=self.on_load)
        filemenu.add_command(label='Kaydet...', command=self.on_save)
        menubar.add_cascade(label='Dosya', menu=filemenu)
        self.config(menu=menubar)

        # Search frame
        nb = ttk.Notebook(self)
        nb.pack(fill='x', padx=10, pady=5)

        # Title tab
        frm_title = ttk.Frame(nb)
        nb.add(frm_title, text='Başlık')
        ttk.Label(frm_title, text='Prefix:').pack(side='left')
        self.ent_title = ttk.Entry(frm_title, width=40)
        self.ent_title.pack(side='left', padx=5)
        ttk.Button(frm_title, text='Ara', command=self.search_title).pack(side='left')

        # Author tab
        frm_author = ttk.Frame(nb)
        nb.add(frm_author, text='Yazar')
        ttk.Label(frm_author, text='Yazar:').pack(side='left')
        self.ent_author = ttk.Entry(frm_author, width=40)
        self.ent_author.pack(side='left', padx=5)
        ttk.Button(frm_author, text='Ara', command=self.search_author).pack(side='left')

        # Tags tab
        frm_tags = ttk.Frame(nb)
        nb.add(frm_tags, text='Etiketler')
        ttk.Label(frm_tags, text='Etiketler (boşlukla ayrılmış):').pack(side='left')
        self.ent_tags = ttk.Entry(frm_tags, width=40)
        self.ent_tags.pack(side='left', padx=5)
        self.op_var = tk.StringVar(value='AND')
        ttk.Radiobutton(frm_tags, text='AND', variable=self.op_var, value='AND').pack(side='left', padx=5)
        ttk.Radiobutton(frm_tags, text='OR', variable=self.op_var, value='OR').pack(side='left')
        ttk.Button(frm_tags, text='Ara', command=self.search_tags).pack(side='left', padx=5)

        # Actions
        act = ttk.Frame(self)
        act.pack(fill='x', padx=10, pady=5)
        ttk.Button(act, text='Ekle', command=self.on_add).pack(side='left')
        ttk.Button(act, text='Sil', command=self.on_remove).pack(side='left', padx=5)
        ttk.Button(act, text='Güncelle', command=self.on_update).pack(side='left')
        ttk.Button(act, text='Undo', command=self.on_undo).pack(side='left', padx=5)
        self.sort_var = tk.StringVar(value='title')
        self.algo_var = tk.StringVar(value='merge')
        ttk.Label(act, text='Sırala:').pack(side='left', padx=(20,5))
        ttk.Combobox(act, textvariable=self.sort_var, values=['title','author','year'], width=8, state='readonly').pack(side='left')
        ttk.Combobox(act, textvariable=self.algo_var, values=['merge','quick','builtin'], width=8, state='readonly').pack(side='left', padx=5)
        ttk.Button(act, text='Listele', command=self.refresh_list).pack(side='left')

        # Results
        self.tree = ttk.Treeview(self, columns=('id','title','author','year','tags'), show='headings')
        for col, txt, w in (
            ('id','ID',50), ('title','Başlık',280), ('author','Yazar',180), ('year','Yıl',60), ('tags','Etiketler',240)
        ):
            self.tree.heading(col, text=txt)
            self.tree.column(col, width=w, anchor='w')
        self.tree.pack(fill='both', expand=True, padx=10, pady=(0,10))

    # --- Actions ---
    def on_load(self):
        path = filedialog.askopenfilename(filetypes=[('JSON','*.json')])
        if not path: return
        try:
            self.state.load_from_json(path, replace=True)
            self.refresh_list()
        except Exception as e:
            messagebox.showerror('Hata', str(e))

    def on_save(self):
        path = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON','*.json')])
        if not path: return
        try:
            self.state.save_to_json(path)
            messagebox.showinfo('Bilgi','Kaydedildi.')
        except Exception as e:
            messagebox.showerror('Hata', str(e))

    def on_add(self):
        dlg = BookDialog(self, title='Kitap Ekle')
        self.wait_window(dlg)
        if dlg.result:
            try:
                b = Book.from_raw(*dlg.result)
                self.state.add_book(b)
                self.refresh_list()
            except Exception as e:
                messagebox.showerror('Hata', str(e))

    def on_remove(self):
        sel = self.tree.focus()
        if not sel: return
        iid = self.tree.item(sel)['values'][0]
        try:
            self.state.remove_book(int(iid))
            self.refresh_list()
        except Exception as e:
            messagebox.showerror('Hata', str(e))

    def on_update(self):
        sel = self.tree.focus()
        if not sel: return
        vals = self.tree.item(sel)['values']
        dlg = BookDialog(self, title='Kitap Güncelle', initial=vals)
        self.wait_window(dlg)
        if dlg.result:
            try:
                id_, title, author, year, tags_str = dlg.result
                tags = [t.strip() for t in (tags_str or '').split(',') if t.strip()]
                self.state.update_book(int(id_), title=title, author=author, year=int(year), tags=tags)
                self.refresh_list()
            except Exception as e:
                messagebox.showerror('Hata', str(e))

    def on_undo(self):
        if not self.state.undo():
            messagebox.showinfo('Bilgi','Geri alınacak işlem yok.')
        self.refresh_list()

    def search_title(self):
        prefix = self.ent_title.get()
        items = self.state.search_by_title_prefix(prefix)
        self._show(items)

    def search_author(self):
        name = self.ent_author.get()
        items = self.state.search_by_author(name)
        self._show(items)

    def search_tags(self):
        tags = [t for t in self.ent_tags.get().split() if t]
        items = self.state.search_by_tags(tags, op=self.op_var.get())
        self._show(items)

    def refresh_list(self):
        items = self.state.list_books(sort_by=self.sort_var.get(), algo=self.algo_var.get())
        self._show(items)

    def _show(self, items):
        self.tree.delete(*self.tree.get_children())
        for b in items:
            self.tree.insert('', 'end', values=(b.id, b.title, b.author, b.year, ','.join(b.tags)))

class BookDialog(tk.Toplevel):
    def __init__(self, master, title='Kitap', initial=None):
        super().__init__(master)
        self.title(title)
        self.resizable(False, False)
        self.result = None
        # Fields: id, title, author, year, tags
        labels = ['ID','Başlık','Yazar','Yıl','Etiketler (virgülle)']
        self.entries = []
        for i, lab in enumerate(labels):
            ttk.Label(self, text=lab).grid(row=i, column=0, sticky='e', padx=6, pady=6)
            ent = ttk.Entry(self, width=40)
            ent.grid(row=i, column=1, padx=6, pady=6)
            self.entries.append(ent)
        if initial:
            id_, title, author, year, tags = initial
            vals = [id_, title, author, year, tags]
            for ent, v in zip(self.entries, vals):
                ent.insert(0, v)
        btns = ttk.Frame(self)
        btns.grid(row=len(labels), column=0, columnspan=2, pady=8)
        ttk.Button(btns, text='Tamam', command=self.on_ok).pack(side='left', padx=5)
        ttk.Button(btns, text='İptal', command=self.destroy).pack(side='left')
        self.grab_set()
        self.entries[0].focus_set()

    def on_ok(self):
        try:
            id_ = int(self.entries[0].get())
            title = self.entries[1].get()
            author = self.entries[2].get()
            year = int(self.entries[3].get())
            tags = self.entries[4].get()
            self.result = (id_, title, author, year, [t.strip() for t in tags.split(',') if t.strip()])
            self.destroy()
        except Exception as e:
            messagebox.showerror('Hata', f'Geçersiz giriş: {e}')

if __name__ == '__main__':
    app = App()
    app.mainloop()
