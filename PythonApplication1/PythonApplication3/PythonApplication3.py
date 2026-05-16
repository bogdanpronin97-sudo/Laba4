import sqlite3
import hashlib
import json
import xml.etree.ElementTree as ET
import os
from tkinter import *
from tkinter import ttk, messagebox, filedialog

# ====================== ФАЙЛ С ДАННЫМИ ======================
SEED_FILE = "seed_books.json"


def create_seed_file():
    if os.path.exists(SEED_FILE):
        return

    seed_data = {
        "authors": [
            ["Лев Толстой", "Russia", "1828-1910"],
            ["Фёдор Достоевский", "Russia", "1821-1881"],
            ["Антон Чехов", "Russia", "1860-1904"],
            ["Александр Пушкин", "Russia", "1799-1837"],
            ["Николай Гоголь", "Russia", "1809-1852"]
        ],
        "books": [
            ["Война и мир", 1225, "Эксмо", 1869, 1],
            ["Анна Каренина", 864, "АСТ", 1877, 1],
            ["Преступление и наказание", 671, "Эксмо", 1866, 2],
            ["Идиот", 640, "АСТ", 1869, 2],
            ["Братья Карамазовы", 824, "Эксмо", 1880, 2],
            ["Вишнёвый сад", 128, "Азбука", 1904, 3],
            ["Чайка", 110, "Азбука", 1896, 3],
            ["Евгений Онегин", 220, "Эксмо", 1833, 4],
            ["Капитанская дочка", 180, "АСТ", 1836, 4],
            ["Мёртвые души", 352, "Эксмо", 1842, 5],
            ["Ревизор", 144, "Азбука", 1836, 5]
        ]
    }

    for i in range(30):
        seed_data["books"].append([
            f"Сборник №{i + 1}",
            200 + i * 10,
            "Наследие",
            1800 + i,
            (i % 5) + 1
        ])

    with open(SEED_FILE, "w", encoding="utf-8") as f:
        json.dump(seed_data, f, ensure_ascii=False, indent=4)


def load_seed_data():
    with open(SEED_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# ====================== БАЗА ======================

def init_db():
    create_seed_file()
    seed = load_seed_data()

    conn = sqlite3.connect('library.db')
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            login TEXT UNIQUE,
            password TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS authors (
            id INTEGER PRIMARY KEY,
            name TEXT,
            country TEXT,
            years_life TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY,
            author_id INTEGER,
            title TEXT,
            pages INTEGER,
            publisher TEXT,
            year INTEGER
        )
    """)

    hashed = hashlib.sha256("admin".encode()).hexdigest()
    cur.execute("INSERT OR IGNORE INTO users VALUES (NULL,?,?)", ("admin", hashed))

    cur.execute("SELECT COUNT(*) FROM authors")
    if cur.fetchone()[0] == 0:
        for a in seed["authors"]:
            cur.execute("INSERT INTO authors VALUES (NULL,?,?,?)", a)

        for b in seed["books"]:
            cur.execute("""
                INSERT INTO books VALUES (NULL,?,?,?,?,?)
            """, b)

    conn.commit()
    conn.close()


def check_login(login, password):
    conn = sqlite3.connect('library.db')
    cur = conn.cursor()

    hashed = hashlib.sha256(password.encode()).hexdigest()

    cur.execute(
        "SELECT * FROM users WHERE login=? AND password=?",
        (login, hashed)
    )

    result = cur.fetchone()
    conn.close()
    return result is not None


# ====================== ПРИЛОЖЕНИЕ ======================

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Библиотека — ИС")
        self.root.geometry("1200x720")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=BOTH, expand=True)

        self.create_authors_tab()
        self.create_books_tab()
        self.create_queries_tab()
        self.create_add_author_tab()
        self.create_add_book_tab()

    # ---------------- AUTHORS ----------------
    def create_authors_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Авторы")

        columns = ("ID", "Имя", "Страна", "Годы")
        self.authors_tree = ttk.Treeview(frame, columns=columns, show="headings")

        for c, w in zip(columns, [50, 250, 150, 150]):
            self.authors_tree.heading(c, text=c)
            self.authors_tree.column(c, width=w)

        self.authors_tree.pack(fill=BOTH, expand=True)

        Button(frame, text="Обновить", command=self.load_authors).pack()

        # EXPORT BUTTONS (ТУТ!)
        Button(frame, text="Экспорт JSON", command=self.export_json).pack()
        Button(frame, text="Экспорт XML", command=self.export_xml).pack()

        self.load_authors()

    # ---------------- BOOKS ----------------
    def create_books_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Книги")

        columns = ("ID", "Автор", "Название", "Страниц", "Издательство", "Год")
        self.books_tree = ttk.Treeview(frame, columns=columns, show="headings")

        for c, w in zip(columns, [50, 200, 300, 80, 150, 80]):
            self.books_tree.heading(c, text=c)
            self.books_tree.column(c, width=w)

        self.books_tree.pack(fill=BOTH, expand=True)

        Button(frame, text="Обновить", command=self.load_books).pack()

        self.load_books()

    # ---------------- ADD AUTHOR ----------------
    def create_add_author_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Добавить автора")

        Label(frame, text="Имя").grid(row=0, column=0)
        self.name_entry = Entry(frame)
        self.name_entry.grid(row=0, column=1)

        Label(frame, text="Страна").grid(row=1, column=0)
        self.country_entry = Entry(frame)
        self.country_entry.grid(row=1, column=1)

        Label(frame, text="Годы").grid(row=2, column=0)
        self.years_entry = Entry(frame)
        self.years_entry.grid(row=2, column=1)

        Button(frame, text="Добавить", command=self.add_author).grid(row=3, column=1)

        # IMPORT BUTTONS (ТУТ!)
        Button(frame, text="Импорт JSON", command=self.import_json).grid(row=4, column=0)
        Button(frame, text="Импорт XML", command=self.import_xml).grid(row=4, column=1)

    # ---------------- ADD BOOK ----------------
    def create_add_book_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Добавить книгу")

        Label(frame, text="Author ID").grid(row=0, column=0)
        self.author_id_entry = Entry(frame)
        self.author_id_entry.grid(row=0, column=1)

        Label(frame, text="Название").grid(row=1, column=0)
        self.title_entry = Entry(frame)
        self.title_entry.grid(row=1, column=1)

        Label(frame, text="Страниц").grid(row=2, column=0)
        self.pages_entry = Entry(frame)
        self.pages_entry.grid(row=2, column=1)

        Label(frame, text="Издательство").grid(row=3, column=0)
        self.publisher_entry = Entry(frame)
        self.publisher_entry.grid(row=3, column=1)

        Label(frame, text="Год").grid(row=4, column=0)
        self.year_entry = Entry(frame)
        self.year_entry.grid(row=4, column=1)

        Button(frame, text="Добавить", command=self.add_book).grid(row=5, column=1)

    # ---------------- QUERIES ----------------
    def create_queries_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Запросы")

        Button(frame, text="Россия", command=self.q1).pack()
        Button(frame, text="1800-1900", command=self.q2).pack()
        Button(frame, text=">300 страниц", command=self.q3).pack()
        Button(frame, text=">2 книг", command=self.q4).pack()

    # ---------------- CRUD ----------------
    def add_author(self):
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO authors VALUES (NULL,?,?,?)
        """, (
            self.name_entry.get(),
            self.country_entry.get(),
            self.years_entry.get()
        ))

        conn.commit()
        conn.close()
        self.load_authors()

    def add_book(self):
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO books VALUES (NULL,?,?,?,?,?)
        """, (
            self.author_id_entry.get(),
            self.title_entry.get(),
            self.pages_entry.get(),
            self.publisher_entry.get(),
            self.year_entry.get()
        ))

        conn.commit()
        conn.close()
        self.load_books()

    # ---------------- LOAD ----------------
    def load_authors(self):
        self.authors_tree.delete(*self.authors_tree.get_children())
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM authors")

        for r in cur.fetchall():
            self.authors_tree.insert("", END, values=r)

        conn.close()

    def load_books(self):
        self.books_tree.delete(*self.books_tree.get_children())
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()

        cur.execute("""
            SELECT b.id, a.name, b.title, b.pages, b.publisher, b.year
            FROM books b JOIN authors a ON b.author_id=a.id
        """)

        for r in cur.fetchall():
            self.books_tree.insert("", END, values=r)

        conn.close()

    # ---------------- EXPORT / IMPORT ----------------

    def export_json(self):
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM authors")
        data = cur.fetchall()
        conn.close()

        path = filedialog.asksaveasfilename(defaultextension=".json")

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def import_json(self):
        path = filedialog.askopenfilename()

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        conn = sqlite3.connect('library.db')
        cur = conn.cursor()

        for a in data:
            cur.execute(
                "INSERT INTO authors VALUES (NULL,?,?,?)",
                (a[1], a[2], a[3])
            )

        conn.commit()
        conn.close()
        self.load_authors()

    def export_xml(self):
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM authors")
        data = cur.fetchall()
        conn.close()

        root = ET.Element("authors")

        for a in data:
            node = ET.SubElement(root, "author")
            ET.SubElement(node, "id").text = str(a[0])
            ET.SubElement(node, "name").text = a[1]
            ET.SubElement(node, "country").text = a[2]
            ET.SubElement(node, "years").text = a[3]

        path = filedialog.asksaveasfilename(defaultextension=".xml")

        tree = ET.ElementTree(root)
        tree.write(path, encoding="utf-8", xml_declaration=True)

    def import_xml(self):
        path = filedialog.askopenfilename()

        tree = ET.parse(path)
        root = tree.getroot()

        conn = sqlite3.connect('library.db')
        cur = conn.cursor()

        for a in root.findall("author"):
            cur.execute(
                "INSERT INTO authors VALUES (NULL,?,?,?)",
                (
                    a.find("name").text,
                    a.find("country").text,
                    a.find("years").text
                )
            )

        conn.commit()
        conn.close()
        self.load_authors()

    # ---------------- QUERIES ----------------

    def q1(self):
        self.show("Россия",
            self.fetch("""
                SELECT b.id,a.name,b.title
                FROM books b JOIN authors a ON b.author_id=a.id
                WHERE a.country='Russia'
            """))

    def q2(self):
        self.show("1800-1900",
            self.fetch("SELECT * FROM authors WHERE substr(years_life,1,4) BETWEEN '1800' AND '1900'"))

    def q3(self):
        self.show(">300",
            self.fetch("""
                SELECT b.id,a.name,b.title,b.pages
                FROM books b JOIN authors a ON b.author_id=a.id
                WHERE b.pages > 300
            """))

    def q4(self):
        self.show(">2 книг",
            self.fetch("""
                SELECT a.id,a.name,COUNT(b.id)
                FROM authors a JOIN books b ON a.id=b.author_id
                GROUP BY a.id HAVING COUNT(b.id)>2
            """))

    def fetch(self, q):
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()
        cur.execute(q)
        data = cur.fetchall()
        conn.close()
        return data

    def show(self, title, rows):
        win = Toplevel(self.root)
        win.title(title)

        tree = ttk.Treeview(win, show="headings")

        if rows:
            cols = [f"c{i}" for i in range(len(rows[0]))]
            tree["columns"] = cols

            for c in cols:
                tree.heading(c, text=c)
                tree.column(c, width=150)

            for r in rows:
                tree.insert("", END, values=r)

        tree.pack(fill=BOTH, expand=True)


# ====================== LOGIN ======================

def check_login(login, password):
    conn = sqlite3.connect('library.db')
    cur = conn.cursor()
    hashed = hashlib.sha256(password.encode()).hexdigest()

    cur.execute(
        "SELECT * FROM users WHERE login=? AND password=?",
        (login, hashed)
    )

    res = cur.fetchone()
    conn.close()
    return res is not None


# ====================== RUN ======================

if __name__ == "__main__":
    init_db()

    login_win = Tk()
    login_win.title("Авторизация")
    login_win.geometry("300x200")

    Label(login_win, text="Логин").pack()
    login_entry = Entry(login_win)
    login_entry.pack()
    login_entry.insert(0, "admin")

    Label(login_win, text="Пароль").pack()
    pass_entry = Entry(login_win, show="*")
    pass_entry.pack()
    pass_entry.insert(0, "admin")

    def do_login():
        if check_login(login_entry.get(), pass_entry.get()):
            login_win.destroy()
            root = Tk()
            LibraryApp(root)
            root.mainloop()
        else:
            messagebox.showerror("Ошибка", "Неверный логин")

    Button(login_win, text="Войти", command=do_login).pack()
    login_win.mainloop()