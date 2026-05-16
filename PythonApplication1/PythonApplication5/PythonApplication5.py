import tkinter as tk
from tkinter import ttk, messagebox
import threading
import requests
import time
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import timedelta

class FileDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("Многопоточный загрузчик файлов")
        self.root.geometry("900x620")
        
        self.urls = [tk.StringVar() for _ in range(3)]
        self.progress_vars = [tk.DoubleVar() for _ in range(3)]
        self.percent_vars = [tk.StringVar(value="0%") for _ in range(3)]
        self.status_vars = [tk.StringVar(value="Готов") for _ in range(3)]
        
        self.download_threads = []
        self.start_times = [0] * 3
        self.end_times = [0] * 3
        self.file_sizes = [0] * 3
        self.filenames = [""] * 3
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="URL файла для загрузки", font=("Arial", 10, "bold")).pack(anchor="w", pady=(10,5))
        
        for i in range(3):
            frame = ttk.LabelFrame(main_frame, text=f"Файл {i+1}", padding=10)
            frame.pack(fill=tk.X, pady=8)
            
            # Поле URL
            ttk.Label(frame, text="URL:").grid(row=0, column=0, sticky="w")
            ttk.Entry(frame, textvariable=self.urls[i], width=80).grid(row=0, column=1, padx=5, sticky="ew")
            
            # Прогресс
            ttk.Label(frame, text="Прогресс:").grid(row=1, column=0, sticky="w", pady=5)
            progress = ttk.Progressbar(frame, variable=self.progress_vars[i], maximum=100, length=400)
            progress.grid(row=1, column=1, padx=5, sticky="ew")
            
            # Процент и статус
            info_frame = ttk.Frame(frame)
            info_frame.grid(row=2, column=1, sticky="w", pady=3)
            
            ttk.Label(info_frame, textvariable=self.percent_vars[i], font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
            ttk.Label(info_frame, textvariable=self.status_vars[i]).pack(side=tk.LEFT)
            
            frame.columnconfigure(1, weight=1)
        
        # Кнопка запуска
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        self.start_btn = ttk.Button(btn_frame, text="▶ Start downloading!", command=self.start_downloads)
        self.start_btn.pack()
        
        # Статус
        self.overall_status = ttk.Label(main_frame, text="Ожидание...", font=("Arial", 10))
        self.overall_status.pack(pady=10)
    
    def download_file(self, index, url):
        try:
            self.start_times[index] = time.time()
            self.status_vars[index].set("Загрузка...")
            
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            filename = url.split('/')[-1] or f"file_{index+1}.dat"
            self.filenames[index] = filename
            
            downloaded = 0
            chunk_size = 4096  # 4 КБ
            
            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            self.progress_vars[index].set(percent)
                            self.percent_vars[index].set(f"{percent:.1f}%")
            
            self.end_times[index] = time.time()
            self.file_sizes[index] = downloaded
            
            self.status_vars[index].set("✅ Завершено")
            
        except Exception as e:
            self.status_vars[index].set("❌ Ошибка")
            print(f"Ошибка при скачивании {url}: {e}")
    
    def start_downloads(self):
        self.start_btn.config(state="disabled")
        self.overall_status.config(text="Загрузка файлов...")
        
        # Сброс
        for i in range(3):
            self.progress_vars[i].set(0)
            self.percent_vars[i].set("0%")
            self.status_vars[i].set("Готов")
        
        self.download_threads.clear()
        
        active_downloads = 0
        for i in range(3):
            url = self.urls[i].get().strip()
            if url:
                active_downloads += 1
                thread = threading.Thread(target=self.download_file, args=(i, url))
                thread.daemon = True
                thread.start()
                self.download_threads.append(thread)
        
        if active_downloads == 0:
            messagebox.showwarning("Предупреждение", "Введите хотя бы один URL!")
            self.start_btn.config(state="normal")
            return
        
        # Мониторинг завершения
        threading.Thread(target=self.check_completion, daemon=True).start()
    
    def check_completion(self):
        for thread in self.download_threads:
            thread.join()
        
        self.root.after(0, self.show_results)
    
    def format_time(self, seconds):
        if seconds < 1:
            return f"{int(seconds*1000)}ms"
        td = timedelta(seconds=int(seconds))
        if td.seconds < 60:
            sec = td.seconds
            ms = int((seconds - sec) * 1000)
            return f"{sec}s {ms}ms" if ms > 0 else f"{sec}s"
        return str(td)
    
    def show_results(self):
        self.start_btn.config(state="normal")
        self.overall_status.config(text="Загрузка завершена!")
        
        # Подготовка данных
        times = []
        labels = []
        sizes_mb = []
        
        for i in range(3):
            if self.end_times[i] > 0:
                duration = self.end_times[i] - self.start_times[i]
                times.append(duration)
                labels.append(self.filenames[i] or f"Файл {i+1}")
                sizes_mb.append(self.file_sizes[i] / (1024*1024))
        
        if not times:
            return
        
        # Создаём окно с графиками
        result_win = tk.Toplevel(self.root)
        result_win.title("Результаты загрузки")
        result_win.geometry("1000x600")
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Столбчатая диаграмма времени
        bars = ax1.bar(labels, times, color=['blue', 'green', 'red'])
        ax1.set_title('Время загрузки файлов')
        ax1.set_ylabel('Время (секунды)')
        ax1.set_xlabel('Файлы')
        
        for bar, t in zip(bars, times):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    self.format_time(t), ha='center', va='bottom')
        
        # Круговая диаграмма размеров
        ax2.pie(sizes_mb, labels=labels, autopct='%1.1f%%', startangle=90)
        ax2.set_title('Размер файлов')
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, result_win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Кнопка сохранения графиков
        btn_frame = ttk.Frame(result_win)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Сохранить графики как изображение", 
                  command=lambda: fig.savefig("download_results.png")).pack()


if __name__ == "__main__":
    root = tk.Tk()
    app = FileDownloader(root)
    root.mainloop()
