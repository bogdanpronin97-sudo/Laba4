import sqlite3
import hashlib
import json
import xml.etree.ElementTree as ET
from tkinter import *
from tkinter import ttk, messagebox, filedialog
import os

# ====================== БАЗА ДАННЫХ ======================
def init_db():
    conn = sqlite3.connect('library.db')
    cur = conn.cursor()
    
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    login TEXT UNIQUE,
                    password TEXT)''')
    
    cur.execute('''CREATE TABLE IF NOT EXISTS authors (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    country TEXT,
                    years_life TEXT)''')
    
    cur.execute('''CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY,
                    author_id INTEGER,
                    title TEXT,
                    pages INTEGER,
                    publisher TEXT,
                    year INTEGER,
                    FOREIGN KEY(author_id) REFERENCES authors(id))''')
    
    # Создаём тестового пользователя admin / admin
    hashed = hashlib.sha256('admin'.encode()).hexdigest()
    cur.execute("INSERT OR IGNORE INTO users (login, password) VALUES (?, ?)", ('admin', hashed))
    
    conn.commit()
    conn.close()

# ====================== АВТОРИЗАЦИЯ ======================
def check_login(login, password):
    conn = sqlite3.connect('library.db')
    cur = conn.cursor()
    hashed = hashlib.sha256(password.encode()).hexdigest()
    cur.execute("SELECT * FROM users WHERE login=? AND password=?", (login, hashed))
    result = cur.fetchone()
    conn.close()
    return result is not None

# ====================== ОСНОВНОЕ ОКНО ======================
class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Информационная система библиотеки")
        self.root.geometry("1000x600")
        
        # Меню
        menubar = Menu(root)
        root.config(menu=menubar)
        
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выход", command=root.quit)
        
        # Вкладки
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        self.create_authors_tab()
        self.create_books_tab()
        self.create_add_author_tab()
        self.create_add_book_tab()
        
    def create_authors_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Авторы")
        
        columns = ("ID", "Имя", "Страна", "Годы жизни")
        self.authors_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.authors_tree.heading(col, text=col)
            self.authors_tree.column(col, width=150)
        
        self.authors_tree.pack(fill=BOTH, expand=True)
        
        btn_frame = Frame(frame)
        btn_frame.pack(pady=5)
        Button(btn_frame, text="Обновить", command=self.load_authors).pack(side=LEFT, padx=5)
        Button(btn_frame, text="Экспорт в JSON", command=self.export_author_json).pack(side=LEFT, padx=5)
        Button(btn_frame, text="Экспорт в XML", command=self.export_author_xml).pack(side=LEFT, padx=5)
        
        self.load_authors()
    
    def create_books_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Книги")
        
        columns = ("ID", "Автор", "Название", "Страниц", "Издательство", "Год")
        self.books_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.books_tree.heading(col, text=col)
            self.books_tree.column(col, width=120)
        
        self.books_tree.pack(fill=BOTH, expand=True)
        Button(frame, text="Обновить", command=self.load_books).pack(pady=5)
        self.load_books()
    
    def create_add_author_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Добавить автора")
        
        Label(frame, text="Имя:").grid(row=0, column=0, sticky=W, pady=5)
        self.name_entry = Entry(frame, width=40)
        self.name_entry.grid(row=0, column=1, pady=5)
        
        Label(frame, text="Страна:").grid(row=1, column=0, sticky=W, pady=5)
        self.country_entry = Entry(frame, width=40)
        self.country_entry.grid(row=1, column=1, pady=5)
        
        Label(frame, text="Годы жизни:").grid(row=2, column=0, sticky=W, pady=5)
        self.years_entry = Entry(frame, width=40)
        self.years_entry.grid(row=2, column=1, pady=5)
        
        Button(frame, text="Добавить автора", command=self.add_author).grid(row=3, column=1, pady=10)
        Button(frame, text="Импорт из JSON", command=self.import_author_json).grid(row=4, column=1, pady=5)
        Button(frame, text="Импорт из XML", command=self.import_author_xml).grid(row=5, column=1, pady=5)
    
    def create_add_book_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Добавить книгу")
        
        Label(frame, text="Автор (ID):").grid(row=0, column=0, sticky=W, pady=5)
        self.author_id_entry = Entry(frame, width=20)
        self.author_id_entry.grid(row=0, column=1, pady=5)
        
        Label(frame, text="Название:").grid(row=1, column=0, sticky=W, pady=5)
        self.title_entry = Entry(frame, width=50)
        self.title_entry.grid(row=1, column=1, pady=5)
        
        Label(frame, text="Кол-во страниц:").grid(row=2, column=0, sticky=W, pady=5)
        self.pages_entry = Entry(frame, width=20)
        self.pages_entry.grid(row=2, column=1, pady=5)
        
        Label(frame, text="Издательство:").grid(row=3, column=0, sticky=W, pady=5)
        self.publisher_entry = Entry(frame, width=40)
        self.publisher_entry.grid(row=3, column=1, pady=5)
        
        Label(frame, text="Год издания:").grid(row=4, column=0, sticky=W, pady=5)
        self.year_entry = Entry(frame, width=20)
        self.year_entry.grid(row=4, column=1, pady=5)
        
        Button(frame, text="Добавить книгу", command=self.add_book).grid(row=5, column=1, pady=10)
    
    # ====================== ФУНКЦИИ ======================
    def load_authors(self):
        for i in self.authors_tree.get_children():
            self.authors_tree.delete(i)
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM authors")
        for row in cur.fetchall():
            self.authors_tree.insert("", END, values=row)
        conn.close()
    
    def load_books(self):
        for i in self.books_tree.get_children():
            self.books_tree.delete(i)
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()
        cur.execute("""SELECT b.id, a.name, b.title, b.pages, b.publisher, b.year 
                       FROM books b JOIN authors a ON b.author_id = a.id""")
        for row in cur.fetchall():
            self.books_tree.insert("", END, values=row)
        conn.close()
    
    def add_author(self):
        name = self.name_entry.get().strip()
        country = self.country_entry.get().strip()
        years = self.years_entry.get().strip()
        
        if not name:
            messagebox.showwarning("Ошибка", "Имя автора обязательно!")
            return
        
        conn = sqlite3.connect('library.db')
        cur = conn.cursor()
        cur.execute("INSERT INTO authors (name, country, years_life) VALUES (?, ?, ?)", 
                   (name, country, years))
        conn.commit()
        conn.close()
        messagebox.showinfo("Успех", "Автор добавлен!")
        self.load_authors()
    
    def add_book(self):
        try:
            author_id = int(self.author_id_entry.get())
            title = self.title_entry.get().strip()
            pages = int(self.pages_entry.get())
            publisher = self.publisher_entry.get().strip()
            year = int(self.year_entry.get())
            
            conn = sqlite3.connect('library.db')
            cur = conn.cursor()
            cur.execute("INSERT INTO books (author_id, title, pages, publisher, year) VALUES (?,?,?,?,?)",
                       (author_id, title, pages, publisher, year))
            conn.commit()
            conn.close()
            messagebox.showinfo("Успех", "Книга добавлена!")
            self.load_books()
        except:
            messagebox.showerror("Ошибка", "Проверьте корректность данных!")
    
    # ====================== ИМПОРТ / ЭКСПОРТ ======================
    def export_author_json(self):
        selected = self.authors_tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите автора!")
            return
        author = self.authors_tree.item(selected[0])['values']
        
        data = {
            "name": author[1],
            "country": author[2],
            "years": author[3]
        }
        
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Готово", f"Автор сохранён в {path}")
    
    def export_author_xml(self):
        selected = self.authors_tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите автора!")
            return
        author = self.authors_tree.item(selected[0])['values']
        
        root = ET.Element("author")
        ET.SubElement(root, "name").text = author[1]
        ET.SubElement(root, "country").text = author[2]
        ET.SubElement(root, "years").text = author[3]
        
        path = filedialog.asksaveasfilename(defaultextension=".xml", filetypes=[("XML", "*.xml")])
        if path:
            tree = ET.ElementTree(root)
            tree.write(path, encoding='utf-8', xml_declaration=True)
            messagebox.showinfo("Готово", f"Автор сохранён в {path}")
    
    def import_author_json(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not path: return
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            conn = sqlite3.connect('library.db')
            cur = conn.cursor()
            cur.execute("INSERT INTO authors (name, country, years_life) VALUES (?,?,?)",
                       (data.get("name"), data.get("country"), data.get("years")))
            conn.commit()
            conn.close()
            messagebox.showinfo("Успех", "Автор импортирован из JSON!")
            self.load_authors()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def import_author_xml(self):
        path = filedialog.askopenfilename(filetypes=[("XML", "*.xml")])
        if not path: return
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            name = root.find("name").text
            country = root.find("country").text
            years = root.find("years").text
            
            conn = sqlite3.connect('library.db')
            cur = conn.cursor()
            cur.execute("INSERT INTO authors (name, country, years_life) VALUES (?,?,?)",
                       (name, country, years))
            conn.commit()
            conn.close()
            messagebox.showinfo("Успех", "Автор импортирован из XML!")
            self.load_authors()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

# ====================== ЗАПУСК ======================
if __name__ == "__main__":
    init_db()
    
    login_win = Tk()
    login_win.title("Авторизация")
    login_win.geometry("300x200")
    
    Label(login_win, text="Логин:").pack(pady=5)
    login_entry = Entry(login_win)
    login_entry.pack()
    
    Label(login_win, text="Пароль:").pack(pady=5)
    pass_entry = Entry(login_win, show="*")
    pass_entry.pack()
    
    def try_login():
        if check_login(login_entry.get(), pass_entry.get()):
            login_win.destroy()
            root = Tk()
            app = LibraryApp(root)
            root.mainloop()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль!")
    
    Button(login_win, text="Войти", command=try_login).pack(pady=10)
    login_win.mainloop()
