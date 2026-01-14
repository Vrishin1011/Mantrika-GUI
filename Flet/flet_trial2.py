import flet as ft

def main(page: ft.Page):
    page.title = "Simple GenAI"
    page.padding = 10

    output = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO)

    prompt = ft.TextField(
        hint_text="Enter prompt",
        expand=True,
        on_submit=lambda e: generate(e)
    )

    def generate(e):
        text = prompt.value
        if not text.strip():
            return
        output.controls.append(ft.Text(f"> {text}", weight=ft.FontWeight.BOLD))
        prompt.value = ""
        page.update()

    def clear_output(e):
        output.controls.clear()
        page.update()

    add_btn = ft.Button("Add", on_click=generate)
    clear_btn = ft.Button("Clear", on_click=clear_output)

    page.add(
        ft.Row([prompt, add_btn, clear_btn]),
        output
    )

ft.run(main)
