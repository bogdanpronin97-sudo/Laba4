import hashlib
import json
import xml.etree.ElementTree as ET
from tkinter import *
from tkinter import ttk, messagebox, filedialog
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# ====================== ПОДКЛЮЧЕНИЕ К MONGODB ======================
try:
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
    client.server_info()  # Проверка соединения
    db = client['library_db']
    print("✅ Подключено к MongoDB")
except Exception as e:
    print("❌ Не удалось подключиться к MongoDB. Запустите MongoDB сервер!")
    messagebox.showerror("Ошибка", "MongoDB не запущен!\nЗапустите MongoDB и перезапустите программу.")
    exit()

# ====================== АВТОРИЗАЦИЯ ======================
def check_login(login, password):
    hashed = hashlib.sha256(password.encode()).hexdigest()
    user = db.users.find_one({"login": login, "password": hashed})
    return user is not None

def init_admin():
    if not db.users.find_one({"login": "admin"}):
        hashed = hashlib.sha256('admin'.encode()).hexdigest()
        db.users.insert_one({"login": "admin", "password": hashed})

# ====================== ГЛАВНЫЙ КЛАСС ======================
class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Библиотека — MongoDB (NoSQL)")
        self.root.geometry("1200x720")
        
        init_admin()
        
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        self.create_authors_tab()
        self.create_books_tab()
        self.create_queries_tab()
        self.create_add_author_tab()
        self.create_add_book_tab()

    # ==================== ВКЛАДКИ ====================
    def create_authors_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Авторы")
        
        columns = ("ID", "Имя", "Страна", "Годы жизни")
        self.authors_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col, w in zip(columns, [70, 300, 150, 150]):
            self.authors_tree.heading(col, text=col)
            self.authors_tree.column(col, width=w)
        self.authors_tree.pack(fill=BOTH, expand=True)
        
        btn_frame = Frame(frame)
        btn_frame.pack(pady=8)
        Button(btn_frame, text="Обновить", command=self.load_authors).pack(side=LEFT, padx=5)
        Button(btn_frame, text="Экспорт JSON", command=self.export_json).pack(side=LEFT, padx=5)
        Button(btn_frame, text="Экспорт XML", command=self.export_xml).pack(side=LEFT, padx=5)
        
        self.load_authors()

    def create_books_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Книги")
        
        columns = ("ID", "Автор", "Название", "Страниц", "Издательство", "Год")
        self.books_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col, w in zip(columns, [60, 200, 350, 80, 180, 80]):
            self.books_tree.heading(col, text=col)
            self.books_tree.column(col, width=w)
        self.books_tree.pack(fill=BOTH, expand=True)
        Button(frame, text="Обновить", command=self.load_books).pack(pady=8)
        self.load_books()

    def create_queries_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Запросы")
        
        # 1. Авторы по годам
        f1 = Frame(frame)
        f1.pack(fill=X, pady=8, padx=10)
        Label(f1, text="Авторы родившиеся между").pack(side=LEFT)
        self.x_var = StringVar(value="1800")
        Entry(f1, textvariable=self.x_var, width=8).pack(side=LEFT, padx=5)
        Label(f1, text="и").pack(side=LEFT)
        self.y_var = StringVar(value="1900")
        Entry(f1, textvariable=self.y_var, width=8).pack(side=LEFT, padx=5)
        Button(f1, text="Выполнить", command=self.query_birth_years).pack(side=LEFT, padx=10)

        Button(frame, text="Книги авторов из России", command=self.query_russian_books, width=40).pack(pady=8)
        
        f3 = Frame(frame)
        f3.pack(fill=X, pady=8, padx=10)
        Label(f3, text="Книги с >").pack(side=LEFT)
        self.pages_var = StringVar(value="300")
        Entry(f3, textvariable=self.pages_var, width=10).pack(side=LEFT, padx=5)
        Label(f3, text="страниц").pack(side=LEFT)
        Button(f3, text="Выполнить", command=self.query_books_pages).pack(side=LEFT, padx=10)

        f4 = Frame(frame)
        f4.pack(fill=X, pady=8, padx=10)
        Label(f4, text="Авторы с более чем").pack(side=LEFT)
        self.count_var = StringVar(value="2")
        Entry(f4, textvariable=self.count_var, width=8).pack(side=LEFT, padx=5)
        Label(f4, text="книгами").pack(side=LEFT)
        Button(f4, text="Выполнить", command=self.query_authors_many_books).pack(side=LEFT, padx=10)

    # ==================== ФОРМЫ ДОБАВЛЕНИЯ ====================
    def create_add_author_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Добавить автора")
        
        Label(frame, text="Имя автора:").grid(row=0, column=0, sticky=W, padx=10, pady=5)
        self.name_entry = Entry(frame, width=50)
        self.name_entry.grid(row=0, column=1, pady=5)
        
        Label(frame, text="Страна:").grid(row=1, column=0, sticky=W, padx=10, pady=5)
        self.country_entry = Entry(frame, width=50)
        self.country_entry.grid(row=1, column=1, pady=5)
        
        Label(frame, text="Годы жизни:").grid(row=2, column=0, sticky=W, padx=10, pady=5)
        self.years_entry = Entry(frame, width=50)
        self.years_entry.grid(row=2, column=1, pady=5)
        
        Button(frame, text="Добавить автора", command=self.add_author).grid(row=3, column=1, pady=10)
        Button(frame, text="Импорт JSON", command=self.import_json).grid(row=4, column=1, pady=5)
        Button(frame, text="Импорт XML", command=self.import_xml).grid(row=5, column=1, pady=5)

    def create_add_book_tab(self):
        frame = Frame(self.notebook)
        self.notebook.add(frame, text="Добавить книгу")
        
        Label(frame, text="ID автора:").grid(row=0, column=0, sticky=W, padx=10, pady=5)
        self.author_id_entry = Entry(frame, width=20)
        self.author_id_entry.grid(row=0, column=1, pady=5)
        
        Label(frame, text="Название:").grid(row=1, column=0, sticky=W, padx=10, pady=5)
        self.title_entry = Entry(frame, width=60)
        self.title_entry.grid(row=1, column=1, pady=5)
        
        Label(frame, text="Страниц:").grid(row=2, column=0, sticky=W, padx=10, pady=5)
        self.pages_entry = Entry(frame, width=20)
        self.pages_entry.grid(row=2, column=1, pady=5)
        
        Label(frame, text="Издательство:").grid(row=3, column=0, sticky=W, padx=10, pady=5)
        self.publisher_entry = Entry(frame, width=50)
        self.publisher_entry.grid(row=3, column=1, pady=5)
        
        Label(frame, text="Год:").grid(row=4, column=0, sticky=W, padx=10, pady=5)
        self.year_entry = Entry(frame, width=20)
        self.year_entry.grid(row=4, column=1, pady=5)
        
        Button(frame, text="Добавить книгу", command=self.add_book).grid(row=5, column=1, pady=15)

    # ==================== CRUD ====================
    def add_author(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Ошибка", "Имя обязательно!")
            return
        db.authors.insert_one({
            "name": name,
            "country": self.country_entry.get().strip(),
            "years_life": self.years_entry.get().strip()
        })
        messagebox.showinfo("Успех", "Автор добавлен!")
        self.load_authors()

    def add_book(self):
        try:
            db.books.insert_one({
                "author_id": int(self.author_id_entry.get()),
                "title": self.title_entry.get().strip(),
                "pages": int(self.pages_entry.get()),
                "publisher": self.publisher_entry.get().strip(),
                "year": int(self.year_entry.get())
            })
            messagebox.showinfo("Успех", "Книга добавлена!")
            self.load_books()
        except:
            messagebox.showerror("Ошибка", "Проверьте данные!")

    def load_authors(self):
        for i in self.authors_tree.get_children():
            self.authors_tree.delete(i)
        for author in db.authors.find():
            self.authors_tree.insert("", END, values=(
                str(author['_id']), author.get('name'), author.get('country'), author.get('years_life')
            ))

    def load_books(self):
        for i in self.books_tree.get_children():
            self.books_tree.delete(i)
        for book in db.books.find():
            author = db.authors.find_one({"_id": book.get("author_id")})
            author_name = author['name'] if author else "Неизвестен"
            self.books_tree.insert("", END, values=(
                str(book['_id']), author_name, book.get('title'), 
                book.get('pages'), book.get('publisher'), book.get('year')
            ))

    # ==================== ЗАПРОСЫ ====================
    def query_birth_years(self):
        try:
            x = int(self.x_var.get())
            y = int(self.y_var.get())
        except:
            messagebox.showerror("Ошибка", "Неверные годы!")
            return

        result = []
        for a in db.authors.find():
            if a.get('years_life'):
                try:
                    birth = int(a['years_life'].split('-')[0])
                    if x <= birth <= y:
                        result.append((str(a['_id']), a['name'], a.get('country'), a.get('years_life')))
                except:
                    pass
        self.show_result("Авторы в диапазоне лет", result)

    def query_russian_books(self):
        pipeline = [
            {"$match": {"country": "Russia"}},
            {"$lookup": {"from": "books", "localField": "_id", "foreignField": "author_id", "as": "books"}}
        ]
        # Простая реализация:
        result = []
        for book in db.books.find():
            author = db.authors.find_one({"_id": book["author_id"]})
            if author and author.get("country") == "Russia":
                result.append((str(book['_id']), author['name'], book['title'], book.get('pages'), book.get('publisher'), book.get('year')))
        self.show_result("Книги авторов из России", result)

    def query_books_pages(self):
        try:
            n = int(self.pages_var.get())
        except:
            messagebox.showerror("Ошибка", "Введите число!")
            return
        result = []
        for book in db.books.find({"pages": {"$gt": n}}):
            author = db.authors.find_one({"_id": book["author_id"]})
            result.append((str(book['_id']), author['name'] if author else "-", book['title'], book.get('pages'), book.get('publisher'), book.get('year')))
        self.show_result(f"Книги с более чем {n} страниц", result)

    def query_authors_many_books(self):
        try:
            n = int(self.count_var.get())
        except:
            messagebox.showerror("Ошибка", "Введите число!")
            return
        result = []
        for author in db.authors.find():
            count = db.books.count_documents({"author_id": author["_id"]})
            if count > n:
                result.append((str(author['_id']), author['name'], author.get('country'), author.get('years_life'), count))
        self.show_result(f"Авторы с более чем {n} книгами", result)

    def show_result(self, title, rows):
        win = Toplevel(self.root)
        win.title(title)
        win.geometry("1000x500")
        tree = ttk.Treeview(win, show="headings")
        if rows:
            cols = [f"Кол.{i+1}" for i in range(len(rows[0]))]
            tree["columns"] = cols
            for i, col in enumerate(cols):
                tree.heading(col, text=col)
                tree.column(col, width=180)
            for row in rows:
                tree.insert("", END, values=row)
        tree.pack(fill=BOTH, expand=True)

    # ==================== ИМПОРТ / ЭКСПОРТ ====================
    def export_json(self):
        selected = self.authors_tree.selection()
        if not selected: 
            messagebox.showwarning("Ошибка", "Выберите автора!")
            return
        values = self.authors_tree.item(selected[0])['values']
        data = {"name": values[1], "country": values[2], "years": values[3]}
        
        path = filedialog.asksaveasfilename(defaultextension=".json")
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Готово", "Экспорт в JSON выполнен!")

    def export_xml(self):
        selected = self.authors_tree.selection()
        if not selected: 
            messagebox.showwarning("Ошибка", "Выберите автора!")
            return
        values = self.authors_tree.item(selected[0])['values']
        
        root = ET.Element("author")
        ET.SubElement(root, "name").text = values[1]
        ET.SubElement(root, "country").text = values[2]
        ET.SubElement(root, "years").text = values[3]
        
        path = filedialog.asksaveasfilename(defaultextension=".xml")
        if path:
            ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)
            messagebox.showinfo("Готово", "Экспорт в XML выполнен!")

    def import_json(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if path:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            db.authors.insert_one(data)
            messagebox.showinfo("Успех", "Импорт из JSON выполнен!")
            self.load_authors()

    def import_xml(self):
        path = filedialog.askopenfilename(filetypes=[("XML", "*.xml")])
        if path:
            tree = ET.parse(path)
            root = tree.getroot()
            data = {
                "name": root.find("name").text,
                "country": root.find("country").text,
                "years_life": root.find("years").text
            }
            db.authors.insert_one(data)
            messagebox.showinfo("Успех", "Импорт из XML выполнен!")
            self.load_authors()

# ====================== ЗАПУСК ======================
if __name__ == "__main__":
    root = Tk()
    app = LibraryApp(root)
    root.mainloop()
