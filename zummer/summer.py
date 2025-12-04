import pyglet
import time
from pyglet import shapes

#Список будильников
alarm_list = []
next_alarm = None

class Button:
    def __init__(self, x, y, width, height, text="Кнопка", color=(100, 100, 200),text_color=(0, 0, 0,255)):

        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.color = color
        self.on_click = None
        self.is_hovered = False
        self.original_color = color
        self.hover_color = (color[0], color[1] + 20, color[2] + 20)

        self.rect_button = shapes.Rectangle(x, y, width, height, color=self.color)
        self.text = pyglet.text.Label(text,
                                      font_name="Times New Roman",
                                      font_size=20,
                                      x=x + width // 2, y=y + height // 2,
                                      anchor_x="center", anchor_y="center",
                                      color=text_color)

    def draw(self):
        self.color = self.hover_color if self.is_hovered else self.original_color
        self.rect_button = shapes.Rectangle(self.x, self.y, self.width, self.height, color=self.color)

        if self.rect_button:
            self.rect_button.draw()
            self.text.draw()

    def check_hover(self, x, y):
        """Проверяет, находится ли курсор над кнопкой"""
        self.is_hovered = (self.x <= x <= self.x + self.width and
                           self.y <= y <= self.y + self.height)
        return self.is_hovered

    def set_on_click(self, x, y):
        """Устанавливает функцию, которая будет выполняться при нажатии на кнопку"""
        if self.check_hover(x, y) and self.on_click:
            self.on_click()
            return True
        return False

class Alarm_Set_Window:
    def __init__(self, width, height, alarms):
        self.width = width
        self.height = height
        self.alarms = alarms
        self.window = pyglet.window.Window(width=width, height=height, caption="Установить время будильника", resizable=False)
        self.set_button = Button(50, 20, 130, 50, text="Установить", color=(100, 200, 100))
        self.cancel_button = Button(200, 20, 130, 50, text="Отмена", color=(200, 100, 100))
        self.alarms_button = Button(10, 230, 380, 50, text=f"Установленные будильники: {len(alarms)}")
        self.bg_image = pyglet.image.load('res/bg.jpg')
        # Храним спрайты
        self.sprites_clock = []
        for i in range(10):
            try:
                # Пробуем загрузить спрайт
                img = pyglet.image.load(f'res/{i}.png')
                self.sprites_clock.append(pyglet.sprite.Sprite(img))
            except:
                # Если нет файла, создаем текстовую метку
                label = pyglet.text.Label(
                    str(i), font_name="Times New Roman", font_size=36,
                    x=0, y=0, anchor_x="center", anchor_y="center")
                self.sprites_clock.append(label)
          # Список спрайтов/меток цифр 0-9
        self.colon_sprite = pyglet.sprite.Sprite(pyglet.image.load('res/wpn.png'))   # Спрайт двоеточия

        # Текущее время [час1, час2, мин1, мин2]
        self.time_sprite = [0, 0, 0, 0]

        # Координаты для отображения цифр
        self.sprites_positions = [
            (10, 70),   # час1
            (100, 70),   # час2
            (220, 70),   # мин1
            (310, 70)    # мин2
        ]

        self.button_clock = []
        self.set_button.on_click = self.set_alarm
        self.cancel_button.on_click = self.close_window
        self.alarms_button.on_click = print("Открыто окно списка будильников")

        for i in range(4):
            btn = Button(self.sprites_positions[i][0], self.sprites_positions[i][1],
                         50, 75,
                         text=str(self.time_sprite[i]))
            btn.digit_index = i  # Сохраняем индекс цифры
            btn.on_click = lambda idx=i: self.increment_sprite(idx)
            self.button_clock.append(btn)






        @self.window.event
        def on_draw():
            self.window.clear()
            self.set_button.draw()
            self.cancel_button.draw()
            self.alarms_button.draw()

            for i in range(4):
                digit = self.time_sprite[i]
                sprite = self.sprites_clock[digit]
                sprite.x = self.sprites_positions[i][0]
                sprite.y = self.sprites_positions[i][1]
                sprite.draw()
            # Двоеточие
            self.colon_sprite.x = 190
            self.colon_sprite.y = 70
            self.colon_sprite.draw()

        @self.window.event
        def on_mouse_motion(x, y, dx, dy):
            self.set_button.check_hover(x, y)
            self.cancel_button.check_hover(x, y)
            self.alarms_button.check_hover(x, y)

        @self.window.event
        def on_mouse_press(x, y, button, modifiers):
            if button == pyglet.window.mouse.LEFT:
                self.set_button.set_on_click(x, y)
                self.cancel_button.set_on_click(x, y)
                self.alarms_button.set_on_click(x, y)

            for i in range(4):
                sprite_x, sprite_y = self.sprites_positions[i]
                # Проверяем попал ли клик в область спрайта (примерно 40x40)
                if sprite_x <= x <= sprite_x + 80 and sprite_y <= y <= sprite_y + 80:
                    self.increment_sprite(i)
                    return

    def increment_sprite(self, idx):
        max_values = [2, 9, 5, 9]  # Максимумы: [час1, час2, мин1, мин2]
        # Если первая цифра часов = 2, то вторая может быть только 0-3
        if idx == 0 and self.time_sprite[0] == 2:
            max_values[1] = 3
        # Если меняем вторую цифру часов, проверяем ограничение
        if idx == 1 and self.time_sprite[0] == 2:
            max_values[1] = 3
        if self.time_sprite[idx] >= max_values[idx]:
            self.time_sprite[idx] = 0  # Сброс
        else:
            self.time_sprite[idx] += 1

    def set_alarm(self):
        global next_alarm
        print("Установлен будильник")
        #Здесь будет код для установки будильника

        # Формируем время из цифр
        hours = self.time_sprite[0] * 10 + self.time_sprite[1]
        minutes = self.time_sprite[2] * 10 + self.time_sprite[3]

        # Проверяем корректность
        if 0 <= hours <= 23 and 0 <= minutes <= 59:
            if len(self.alarms) < 5:  # Не больше 5 будильников
                time_str = f"{hours:02d}:{minutes:02d}"

                self.alarms.append({
                    'time': time_str,
                    'triggered': False
                })
                if not next_alarm:
                    next_alarm = time_str

                print(f"Будильник добавлен на {time_str}")

                # Сбрасываем цифры
                self.time_sprite = [0, 0, 0, 0]
            else:
                print("Максимум 5 будильников!")

        self.window.close()

    def close_window(self):
        print("Закрыто окно установки будильника")
        self.window.close()

def on_button_click():
    print("Открыто окно установки будильника")
    alarm_set_window = Alarm_Set_Window(400, 300, alarm_list)



window = pyglet.window.Window(width=800,height=600, caption="Summer", resizable=False)
bg_image = pyglet.image.load('res/bg.jpg')
button_summer_set = Button(100, 100, 300, 50, text="Установить будильник", color=(100, 200, 100))
button_summer_set.on_click = on_button_click

current_day = time.localtime().tm_mday

label = pyglet.text.Label("С добрым утром!",
                          font_name="Times New Roman",
                          font_size=36,
                          x=window.width//2, y=500,
                          anchor_x="center")

time_label = pyglet.text.Label(f"Текущее время: {time.strftime('%H:%M:%S')}",
                               font_name="Times New Roman",
                               font_size=36,
                               x=window.width//2, y=450,
                               anchor_x="center")

data_label = pyglet.text.Label(f"Текущая дата: {time.strftime('%d.%m.%Y')}",
                               font_name="Times New Roman",
                               font_size=36,
                               x=window.width//2, y=400,
                               anchor_x="center")

current_аlarm = pyglet.text.Label(f"Будильник сработает:  {next_alarm if alarm_list else 'не установлен'}",
                                  font_name="Times New Roman",
                                  font_size=36,
                                  x=window.width//2,y=350,
                                  anchor_x="center")


def update_time(dt):
    global current_day
    now = time.localtime()
    time_label.text = f"Текущее время: {time.strftime('%H:%M:%S')}"

    if now.tm_mday != current_day:
        data_label.text = f"Текущая дата: {time.strftime('%d.%m.%Y')}"
        current_day = now.tm_mday

pyglet.clock.schedule_interval(update_time, 1.0)

@window.event
def on_draw():
    window.clear()
    bg_image.blit(0, 0)
    label.draw()
    time_label.draw()
    data_label.draw()
    current_аlarm.draw()
    button_summer_set.draw()

@window.event
def on_mouse_press(x, y, button, modifiers):
    print(f"Mouse button {button} pressed at ({x}, {y})")
    if button == pyglet.window.mouse.LEFT:
        button_summer_set.set_on_click(x, y)


@window.event
def on_mouse_motion(x, y, dx, dy):
    button_summer_set.check_hover(x, y)



pyglet.app.run()

