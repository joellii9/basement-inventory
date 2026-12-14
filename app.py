from nicegui import ui
from models import Basement, Food, Article, Basement

FILENAME = "data/basement.json"
basement = Basement()
basement.load(FILENAME)

def take_one(article):
    try:
        article.remove_quantity(1)
        basement.save(FILENAME)
        ui.notify(f"1 {article.unit} {article.name} was removed")
    except ValueError as e:
        ui.notify(str(e), type="warning")
    article_list.refresh()

def add_one(article):
    try:
        article.add_quantity(1)
        basement.save(FILENAME)
        ui.notify(f"1 {article.unit} {article.name} was added")
    except ValueError as e:
        ui.notify(str(e), type="warning")
    article_list.refresh()

def delete_article(article):
    try:
        basement.remove_article(article.name)
        basement.save(FILENAME)
        ui.notify(f"{article.name} has been deleted")
    except ValueError as e:
        ui.notify(str(e), type="warning")
    article_list.refresh()

def add_new_article():
    try:
        name = name_input.value
        barcode = barcode_input.value.strip() or None
        quantity = int(quantity_input.value)
        unit = unit_input.value

        if is_food.value:
            article = Food(name, quantity, unit, date_input.value, barcode)
        else:
            article = Article(name, quantity, unit, barcode)
        basement.add_article(article)
        basement.save(FILENAME)
        ui.notify(f"{article.name} has been added")
    except ValueError as e:
        ui.notify(str(e), type="warning")
    article_list.refresh()

def handle_barcode():
    code = scan_input.value
    try:
        article = basement.find_by_barcode(code)
        show_article_dialog(article)
    except ValueError as e:
        ui.notify(str(e), type="warning")

def show_article_dialog(article):
    with ui.dialog() as dialog, ui.card():
        ui.label(str(article)).classes("text-lg")

        def add():
            add_one(article)
            dialog.close()

        def take():
            take_one(article)
            dialog.close()

        with ui.row():
            ui.button("+1", on_click=add)
            ui.button("-1", on_click=take)
            ui.button("Abbrechen", on_click=dialog.close)

    dialog.open()


@ui.refreshable
def article_list():
    if not basement.articles:
        ui.label("The basement is empty")
        return
    for article in basement.articles.values():
        with ui.card().classes("w-full"):
            with ui.row().classes("w-full items-center justify-between"):
                ui.label(str(article))
                with ui.row():
                    ui.button("+1", on_click=lambda a=article: add_one(a))
                    ui.button("-1", on_click=lambda a=article: take_one(a))
                    ui.button(icon="delete", color="red", on_click=lambda a=article: delete_article(a))

ui.label("Mein Keller").classes("text-2xl")

with ui.card().classes("w-full"):
    ui.label("Scannen").classes("text-lg")
    scan_input = ui.input("Barcode").classes("w-full")
    scan_input.on("keydown.enter", handle_barcode)

with ui.card().classes("w-full"):
    ui.label("Neuer Artikel").classes("text-lg")
    name_input = ui.input("Name")
    barcode_input = ui.input("Barcode")
    quantity_input = ui.number("Menge", value=1, min=1, precision=0)
    unit_input = ui.input("Einheit")
    is_food = ui.switch("Lebensmittel")
    date_input = ui.date().bind_visibility_from(is_food, "value")
    ui.button("Hinzufügen", on_click=add_new_article)

article_list()

ui.run()