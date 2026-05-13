import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class MovieLibrary:
    """Главное приложение для управления кинотекой"""

    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("900x600")
        self.root.resizable(True, True)

        # Список фильмов
        self.movies = []

        # Предопределенные жанры
        self.genres = ["Боевик", "Комедия", "Драма", "Фантастика", "Ужасы",
                      "Романтика", "Триллер", "Документальный", "Анимация", "Криминал"]

        # Создание интерфейса
        self.setup_ui()

        # Загрузка данных
        self.load_movies()

        # Обновление таблицы
        self.refresh_table()
        self.update_stats()

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""

        # Основной контейнер
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(1, weight=1)

        # Заголовок
        title_label = ttk.Label(main_container, text="🎬 Личная кинотека",
                                font=('Arial', 20, 'bold'))
        title_label.grid(row=0, column=0, pady=10)

        # --- Форма добавления фильма ---
        form_frame = ttk.LabelFrame(main_container, text="Добавление нового фильма", padding="10")
        form_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        form_frame.columnconfigure(1, weight=1)

        # Поле: Название
        ttk.Label(form_frame, text="Название:*", font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        self.title_entry = ttk.Entry(form_frame, width=30, font=('Arial', 10))
        self.title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)

        # Поле: Жанр
        ttk.Label(form_frame, text="Жанр:*", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        self.genre_var = tk.StringVar()
        self.genre_combo = ttk.Combobox(form_frame, textvariable=self.genre_var,
                                        values=self.genres, width=27, font=('Arial', 10))
        self.genre_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)
        self.genre_combo.set("Выберите жанр")

        # Поле: Год выпуска
        ttk.Label(form_frame, text="Год выпуска:*", font=('Arial', 10)).grid(row=2, column=0, sticky=tk.W, pady=5, padx=5)
        self.year_entry = ttk.Entry(form_frame, width=30, font=('Arial', 10))
        self.year_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)

        # Поле: Рейтинг
        ttk.Label(form_frame, text="Рейтинг (0-10):*", font=('Arial', 10)).grid(row=3, column=0, sticky=tk.W, pady=5, padx=5)
        self.rating_entry = ttk.Entry(form_frame, width=30, font=('Arial', 10))
        self.rating_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5, padx=5)

        # Кнопка добавления
        self.add_btn = ttk.Button(form_frame, text="➕ Добавить фильм",
                                  command=self.add_movie, width=20)
        self.add_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # --- Секция фильтрации ---
        filter_frame = ttk.LabelFrame(main_container, text="Фильтрация", padding="10")
        filter_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        filter_frame.columnconfigure(1, weight=1)
        filter_frame.columnconfigure(3, weight=1)

        # Фильтр по жанру
        ttk.Label(filter_frame, text="Фильтр по жанру:", font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, padx=5)
        self.filter_genre_var = tk.StringVar(value="Все")
        self.filter_genre_combo = ttk.Combobox(filter_frame, textvariable=self.filter_genre_var,
                                               width=20, font=('Arial', 10))
        self.filter_genre_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        self.filter_genre_combo.bind('<<ComboboxSelected>>', self.apply_filters)

        # Фильтр по году
        ttk.Label(filter_frame, text="Фильтр по году:", font=('Arial', 10)).grid(row=0, column=2, sticky=tk.W, padx=5)
        self.filter_year_var = tk.StringVar(value="Все")
        self.filter_year_combo = ttk.Combobox(filter_frame, textvariable=self.filter_year_var,
                                              width=20, font=('Arial', 10))
        self.filter_year_combo.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=5)
        self.filter_year_combo.bind('<<ComboboxSelected>>', self.apply_filters)

        # Кнопка сброса фильтров
        self.reset_filter_btn = ttk.Button(filter_frame, text="🔄 Сбросить фильтры",
                                           command=self.reset_filters)
        self.reset_filter_btn.grid(row=0, column=4, padx=10)

        # --- Таблица с фильмами ---
        table_frame = ttk.LabelFrame(main_container, text="Список фильмов", padding="10")
        table_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        # Создание Treeview
        columns = ('ID', 'Название', 'Жанр', 'Год', 'Рейтинг')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)

        # Настройка заголовков
        self.tree.heading('ID', text='ID')
        self.tree.heading('Название', text='Название фильма')
        self.tree.heading('Жанр', text='Жанр')
        self.tree.heading('Год', text='Год выпуска')
        self.tree.heading('Рейтинг', text='Рейтинг')

        # Настройка ширины колонок
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Название', width=300)
        self.tree.column('Жанр', width=150, anchor='center')
        self.tree.column('Год', width=100, anchor='center')
        self.tree.column('Рейтинг', width=100, anchor='center')

        # Добавление скроллбара
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Контекстное меню для удаления
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Удалить фильм", command=self.delete_movie)
        self.tree.bind("<Button-3>", self.show_context_menu)

        # --- Статистика ---
        stats_frame = ttk.Frame(main_container)
        stats_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=5)

        self.stats_label = ttk.Label(stats_frame, text="", font=('Arial', 10))
        self.stats_label.pack()

        # --- Кнопки управления ---
        control_frame = ttk.Frame(main_container)
        control_frame.grid(row=5, column=0, pady=10)

        self.save_btn = ttk.Button(control_frame, text="💾 Сохранить в JSON",
                                   command=self.save_movies)
        self.save_btn.pack(side=tk.LEFT, padx=5)

        self.load_btn = ttk.Button(control_frame, text="📂 Загрузить из JSON",
                                   command=self.load_movies)
        self.load_btn.pack(side=tk.LEFT, padx=5)

        self.clear_btn = ttk.Button(control_frame, text="🗑️ Очистить всё",
                                   command=self.clear_all)
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        # Обновление списков фильтров
        self.update_filter_lists()

    def add_movie(self):
        """Добавление нового фильма"""
        # Получение данных из полей
        title = self.title_entry.get().strip()
        genre = self.genre_var.get()
        year_str = self.year_entry.get().strip()
        rating_str = self.rating_entry.get().strip()

        # Валидация названия
        if not title:
            messagebox.showerror("Ошибка", "Название фильма не может быть пустым!")
            return

        # Валидация жанра
        if not genre or genre == "Выберите жанр":
            messagebox.showerror("Ошибка", "Выберите жанр фильма!")
            return

        # Валидация года
        if not year_str:
            messagebox.showerror("Ошибка", "Введите год выпуска!")
            return

        try:
            year = int(year_str)
            current_year = datetime.now().year
            if year < 1888 or year > current_year:
                messagebox.showerror("Ошибка", f"Год должен быть между 1888 и {current_year}!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть целым числом!")
            return

        # Валидация рейтинга
        if not rating_str:
            messagebox.showerror("Ошибка", "Введите рейтинг!")
            return

        try:
            rating = float(rating_str)
            if rating < 0 or rating > 10:
                messagebox.showerror("Ошибка", "Рейтинг должен быть от 0 до 10!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом!")
            return

        # Проверка на дубликат
        for movie in self.movies:
            if movie['title'].lower() == title.lower() and movie['year'] == year:
                if messagebox.askyesno("Дубликат",
                    f"Фильм '{title}' ({year}) уже существует. Добавить все равно?"):
                    break
                return

        # Создание ID для фильма
        movie_id = max([m['id'] for m in self.movies], default=0) + 1

        # Добавление фильма
        movie = {
            'id': movie_id,
            'title': title,
            'genre': genre,
            'year': year,
            'rating': rating
        }

        self.movies.append(movie)

        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.genre_combo.set("Выберите жанр")
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)

        # Обновление интерфейса
        self.refresh_table()
        self.update_filter_lists()
        self.update_stats()

        messagebox.showinfo("Успех", f"Фильм '{title}' успешно добавлен!")

    def delete_movie(self):
        """Удаление выбранного фильма"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите фильм для удаления!")
            return

        # Получение ID фильма
        item = self.tree.item(selected[0])
        movie_id = int(item['values'][0])

        # Поиск фильма
        movie = next((m for m in self.movies if m['id'] == movie_id), None)

        if movie:
            if messagebox.askyesno("Подтверждение",
                f"Вы действительно хотите удалить фильм '{movie['title']}'?"):
                self.movies.remove(movie)
                self.refresh_table()
                self.update_filter_lists()
                self.update_stats()
                messagebox.showinfo("Успех", "Фильм удален!")

    def show_context_menu(self, event):
        """Показ контекстного меню"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def refresh_table(self):
        """Обновление таблицы с учетом фильтров"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получение отфильтрованных фильмов
        filtered_movies = self.get_filtered_movies()

        # Добавление фильмов в таблицу
        for movie in filtered_movies:
            self.tree.insert('', 'end', values=(
                movie['id'],
                movie['title'],
                movie['genre'],
                movie['year'],
                f"{movie['rating']:.1f}"
            ))

    def get_filtered_movies(self):
        """Получение отфильтрованного списка фильмов"""
        filtered = self.movies.copy()

        # Фильтр по жанру
        genre_filter = self.filter_genre_var.get()
        if genre_filter != "Все":
            filtered = [m for m in filtered if m['genre'] == genre_filter]

        # Фильтр по году
        year_filter = self.filter_year_var.get()
        if year_filter != "Все":
            try:
                year = int(year_filter)
                filtered = [m for m in filtered if m['year'] == year]
            except:
                pass

        # Сортировка по рейтингу (по убыванию)
        filtered.sort(key=lambda x: x['rating'], reverse=True)

        return filtered

    def apply_filters(self, event=None):
        """Применение фильтров"""
        self.refresh_table()
        self.update_stats()

    def reset_filters(self):
        """Сброс фильтров"""
        self.filter_genre_var.set("Все")
        self.filter_year_var.set("Все")
        self.refresh_table()
        self.update_stats()

    def update_filter_lists(self):
        """Обновление списков для фильтрации"""
        # Жанры
        genres = sorted(list(set([m['genre'] for m in self.movies])))
        self.filter_genre_combo['values'] = ["Все"] + genres
        if self.filter_genre_var.get() not in self.filter_genre_combo['values']:
            self.filter_genre_var.set("Все")

        # Года
        years = sorted(list(set([m['year'] for m in self.movies])), reverse=True)
        self.filter_year_combo['values'] = ["Все"] + [str(y) for y in years]
        if self.filter_year_var.get() not in self.filter_year_combo['values']:
            self.filter_year_var.set("Все")

    def update_stats(self):
        """Обновление статистики"""
        total = len(self.movies)
        filtered = len(self.get_filtered_movies())

        if total > 0:
            avg_rating = sum(m['rating'] for m in self.movies) / total
            stats_text = f"📊 Всего фильмов: {total} | Отображается: {filtered} | Средний рейтинг: {avg_rating:.1f}/10"
        else:
            stats_text = "📊 Нет фильмов в библиотеке"

        self.stats_label.config(text=stats_text)

    def save_movies(self):
        """Сохранение фильмов в JSON файл"""
        try:
            data = {
                'movies': self.movies,
                'last_saved': datetime.now().isoformat(),
                'total_movies': len(self.movies)
            }
            with open('movies.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            messagebox.showinfo("Успех", f"Сохранено {len(self.movies)} фильмов!")
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {str(e)}")
            return False

    def load_movies(self):
        """Загрузка фильмов из JSON файла"""
        try:
            if not os.path.exists('movies.json'):
                messagebox.showinfo("Информация", "Файл movies.json не найден. Будет создан новый при сохранении.")
                return

            with open('movies.json', 'r', encoding='utf-8') as f:
                data = json.load(f)

            if 'movies' in data and isinstance(data['movies'], list):
                self.movies = data['movies']
                self.refresh_table()
                self.update_filter_lists()
                self.update_stats()
                messagebox.showinfo("Успех", f"Загружено {len(self.movies)} фильмов!")
            else:
                messagebox.showwarning("Внимание", "Файл имеет неверную структуру!")

        except json.JSONDecodeError:
            messagebox.showerror("Ошибка", "Файл поврежден! Создайте резервную копию и удалите movies.json")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить: {str(e)}")

    def clear_all(self):
        """Очистка всех фильмов"""
        if messagebox.askyesno("Подтверждение",
            "Вы уверены, что хотите удалить ВСЕ фильмы? Это действие нельзя отменить!"):
            self.movies.clear()
            self.refresh_table()
            self.update_filter_lists()
            self.update_stats()
            messagebox.showinfo("Успех", "Библиотека очищена!")

    def on_closing(self):
        """Обработка закрытия окна"""
        if self.movies:
            if messagebox.askyesno("Выход", "Сохранить фильмы перед выходом?"):
                self.save_movies()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = MovieLibrary(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
