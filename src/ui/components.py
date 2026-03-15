# Импорт необходимых библиотек и модулей
import flet as ft                  # Фреймворк для создания пользовательского интерфейса
from ui.styles import AppStyles    # Импорт стилей приложения
import asyncio                     # Библиотека для асинхронного программирования

class MessageBubble(ft.Container):
    """
    Компонент "пузырька" сообщения в чате.
    
    Наследуется от ft.Container для создания стилизованного контейнера сообщения.
    Отображает сообщения пользователя и AI с разными стилями и позиционированием.
    
    Args:
        message (str): Текст сообщения для отображения
        is_user (bool): Флаг, указывающий, является ли это сообщением пользователя
    """
    def __init__(self, message: str, is_user: bool):
        # Инициализация родительского класса Container
        super().__init__()
        
        # Настройка отступов внутри пузырька
        self.padding = 10
        
        # Настройка скругления углов пузырька
        self.border_radius = 10
        
        # Установка цвета фона в зависимости от отправителя:
        # - Синий для сообщений пользователя
        # - Серый для сообщений AI
        self.bgcolor = ft.Colors.BLUE_700 if is_user else ft.Colors.GREY_700
        
        # Установка выравнивания пузырька:
        # - Справа для сообщений пользователя
        # - Слева для сообщений AI
        self.alignment = ft.alignment.center_right if is_user else ft.alignment.center_left
        
        # Настройка внешних отступов для создания эффекта диалога:
        # - Отступ слева для сообщений пользователя
        # - Отступ справа для сообщений AI
        # - Небольшие отступы сверху и снизу для разделения сообщений
        self.margin = ft.margin.only(
            left=50 if is_user else 0,      # Отступ слева
            right=0 if is_user else 50,      # Отступ справа
            top=5,                           # Отступ сверху
            bottom=5                         # Отступ снизу
        )
        
        # Создание содержимого пузырька
        self.content = ft.Column(
            controls=[
                # Текст сообщения с настройками отображения
                ft.Text(
                    value=message,                    # Текст сообщения
                    color=ft.Colors.WHITE,            # Белый цвет текста
                    size=16,                         # Размер шрифта
                    selectable=True,                 # Возможность выделения текста
                    weight=ft.FontWeight.W_400       # Нормальная толщина шрифта
                )
            ],
            tight=True  # Плотное расположение элементов в колонке
        )


class ModelSelector(ft.Dropdown):
    """
    Выпадающий список для выбора AI модели с функцией поиска.
    
    Наследуется от ft.Dropdown для создания кастомного выпадающего списка
    с дополнительным полем поиска для фильтрации моделей.
    
    Args:
        models (list): Список доступных моделей в формате:
                      [{"id": "model-id", "name": "Model Name"}, ...]
    """
    def __init__(self, models: list):
        # Инициализация родительского класса Dropdown
        super().__init__()
        
        # Применение стилей из конфигурации к компоненту
        for key, value in AppStyles.MODEL_DROPDOWN.items():
            setattr(self, key, value)
            
        # Настройка внешнего вида выпадающего списка
        self.label = None                    # Убираем текстовую метку
        self.hint_text = "Выбор модели"      # Текст-подсказка
        
        # Создание списка опций из предоставленных моделей
        self.options = [
            ft.dropdown.Option(
                key=model['id'],             # ID модели как ключ
                text=model['name']           # Название модели как отображаемый текст
            ) for model in models
        ]
        
        # Сохранение полного списка опций для фильтрации
        self.all_options = self.options.copy()
        
        # Установка начального значения (первая модель из списка)
        self.value = models[0]['id'] if models else None
        
        # Создание поля поиска для фильтрации моделей
        self.search_field = ft.TextField(
            on_change=self.filter_options,        # Функция обработки изменений
            hint_text="Поиск модели",            # Текст-подсказка в поле поиска
            **AppStyles.MODEL_SEARCH_FIELD       # Применение стилей из конфигурации
        )

    def filter_options(self, e):
        """
        Фильтрация списка моделей на основе введенного текста поиска.
        
        Args:
            e: Событие изменения текста в поле поиска
        """
        # Получение текста поиска в нижнем регистре
        search_text = self.search_field.value.lower() if self.search_field.value else ""
        
        # Если поле поиска пустое - показываем все модели
        if not search_text:
            self.options = self.all_options
        else:
            # Фильтрация моделей по тексту поиска
            # Ищем совпадения в названии или ID модели
            self.options = [
                opt for opt in self.all_options
                if search_text in opt.text.lower() or search_text in opt.key.lower()
            ]
        
        # Обновление интерфейса для отображения отфильтрованного списка
        e.page.update()


class LoginWindow(ft.UserControl):
    """
    Класс окна авторизации, которое запрашивает PIN-код или позволяет сбросить ключ.
    
    Этот компонент используется для управления процессом авторизации,
    включая проверку PIN-кода и сброс ключа API.
    """
    def __init__(self, on_auth_success_callback):
        """
        Инициализирует окно авторизации.
        
        :param on_auth_success_callback: Callback-функция, вызываемая при успешной авторизации.
        """
        super().__init__()
        self.on_auth_success_callback = on_auth_success_callback
        self.pin_input = ft.TextField(label='PIN-код:', password=True, can_reveal_password=True)
        self.reset_key_button = ft.ElevatedButton(text='Сбросить ключ', on_click=self.on_reset_key)
        self.login_button = ft.ElevatedButton(text='Войти', on_click=self.on_login)
        self.build_ui()

    def build_ui(self):
        """Строит графический интерфейс окна авторизации."""
        self.controls = [
            self.pin_input,
            self.login_button,
            self.reset_key_button
        ]

    async def on_login(self, event):
        """
        Обработчик события нажатия на кнопку "Войти".
        
        Осуществляет проверку введённого PIN-кода и вызывает callback при успехе.
        """
        entered_pin = self.pin_input.value.strip()
        if len(entered_pin) != 4 or not entered_pin.isdigit():
            await show_error_message(event.page, 'Некорректный PIN-код!')
            return
        
        # TODO: Реализуйте проверку PIN-кода против хранимого значения
        # Примечание: храните PIN-код безопасным способом, например, в зашифрованном виде
        valid_pin = True  # Подставьте реальную проверку PIN-кода
        
        if valid_pin:
            self.on_auth_success_callback()
        else:
            await show_error_message(event.page, 'Неправильный PIN-код!')

    async def on_reset_key(self, event):
        """
        Обработчик события нажатия на кнопку "Сбросить ключ".
        
        Предлагает пользователю ввести новый ключ и подтверждает операцию.
        """
        new_key_dialog = NewKeyDialog(on_confirm=self.on_new_key_confirmed)
        await event.page.dialog_async(new_key_dialog)

    async def on_new_key_confirmed(self, new_key):
        """
        Callback-метод, вызываемый при подтверждении ввода нового ключа.
        
        :param new_key: Новый API-ключ, введённый пользователем.
        """
        # TODO: Добавьте здесь логику проверки и сохранения нового ключа
        # Затем заново генерируйте PIN-код и перезагружайте окно авторизации
        pass


class NewKeyDialog(ft.AlertDialog):
    """
    Всплывающее окно для ввода нового API-ключа при сбрасывании старого.
    """
    def __init__(self, on_confirm):
        """
        Инициализирует диалог ввода нового ключа.
        
        :param on_confirm: Callback-функция, вызываемая при подтверждении ввода нового ключа.
        """
        super().__init__()
        self.on_confirm = on_confirm
        self.title = ft.Text('Введите новый ключ:')
        self.new_key_input = ft.TextField(label='Новый ключ:', autofocus=True)
        self.actions = [
            ft.TextButton('Подтвердить', on_click=self.confirm),
            ft.TextButton('Отмена', on_click=lambda _: self.close())
        ]
        self.build_ui()

    def build_ui(self):
        """Строит графический интерфейс диалога ввода нового ключа."""
        self.content = ft.Row([self.new_key_input])

    async def confirm(self, event):
        """
        Метод подтверждения ввода нового ключа.
        
        Передаёт значение нового ключа в callback-функцию и закрывает диалог.
        """
        new_key_value = self.new_key_input.value.strip()
        if new_key_value:
            await self.on_confirm(new_key_value)
        self.close()

async def show_error_message(page, error_msg):
    """
    Показывает всплывающее уведомление с сообщением об ошибке.
    
    :param page: Текущая страница Flet-приложения.
    :param error_msg: Текст сообщения об ошибке.
    """
    await page.snack_bar_async(ft.SnackBar(content=ft.Text(error_msg)))