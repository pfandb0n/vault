import flet as ft
from cards_ui import CARD_THEMES, load_cards, save_cards, build_card_widget
from hardware import scan_nfc_uid, start_nfc_emulation, verify_touch_id


def main(page: ft.Page):
    page.title = "Wallet"
    page.bgcolor = "#000000"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = ft.padding.only(top=50, left=18, right=18, bottom=20)

    cards = load_cards()

    # --- TOUCH ID & NFC EMULATIONS-SHEET ---
    touch_icon = ft.Icon(ft.Icons.FINGERPRINT, size=68, color="#FF3B30")
    status_text = ft.Text("Mit Touch ID bestätigen", size=17, weight=ft.FontWeight.W_500)
    sub_text = ft.Text("Lege deinen Finger auf die Home-Taste", size=13, color=ft.Colors.WHITE60)
    active_card_container = ft.Container()

    pay_sheet = ft.BottomSheet(
        bgcolor="#1C1C1E",
        shape=ft.RoundedRectangleBorder(radius=ft.border_radius.only(top_left=24, top_right=24)),
        content=ft.Container(
            padding=25,
            height=460,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    active_card_container,
                    ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                        controls=[touch_icon, status_text, sub_text],
                    ),
                    ft.TextButton("Abbrechen", on_click=lambda e: page.close(pay_sheet)),
                ],
            ),
        ),
    )

    def open_card_for_payment(card):
        touch_icon.name = ft.Icons.FINGERPRINT
        touch_icon.color = "#FF3B30"
        status_text.value = "Mit Touch ID bestätigen"
        sub_text.value = "Lege deinen Finger auf die Home-Taste"
        active_card_container.content = build_card_widget(card)
        page.open(pay_sheet)

        def on_auth_success():
            touch_icon.name = ft.Icons.CHECK_CIRCLE
            touch_icon.color = "#34C759"
            status_text.value = "An Lesegerät halten"
            sub_text.value = f"Sende UID {card['uid']}..."
            page.update()
            start_nfc_emulation(card["uid"])

        def on_auth_fail():
            status_text.value = "Fehlgeschlagen – erneut versuchen"
            page.update()

        page.run_thread(verify_touch_id, on_auth_success, on_auth_fail)

    # --- KARTEN-EDITOR & NFC-SCANNER ---
    uid_field = ft.TextField(label="Gescannte UID (Hex)", border_radius=12)
    name_field = ft.TextField(label="Name auf der Karte", hint_text="z. B. Max Mustermann", border_radius=12)
    number_field = ft.TextField(label="Kartennummer / Text", hint_text="z. B. •••• •••• •••• 4821", border_radius=12)
    theme_dropdown = ft.Dropdown(
        label="Kartendesign wählen",
        value="Girocard Blau",
        border_radius=12,
        options=[ft.dropdown.Option(k) for k in CARD_THEMES.keys()],
    )

    def handle_scan(e):
        uid_field.value = "Suche Tag..."
        page.update()

        def set_uid(found_uid):
            uid_field.value = found_uid
            page.update()

        page.run_thread(scan_nfc_uid, set_uid)

    def save_new_card(e):
        if not uid_field.value:
            return
        cards.append({
            "uid": uid_field.value.strip(),
            "name": name_field.value.strip() or "Karteninhaber",
            "number": number_field.value.strip() or "•••• •••• •••• 0000",
            "theme": theme_dropdown.value,
        })
        save_cards(cards)
        uid_field.value = ""
        name_field.value = ""
        number_field.value = ""
        page.close(editor_sheet)
        refresh_wallet()

    editor_sheet = ft.BottomSheet(
        bgcolor="#1C1C1E",
        is_scroll_controlled=True,
        shape=ft.RoundedRectangleBorder(radius=ft.border_radius.only(top_left=24, top_right=24)),
        content=ft.Container(
            padding=24,
            content=ft.Column(
                tight=True,
                spacing=14,
                controls=[
                    ft.Text("Neue Karte einscannen", size=20, weight=ft.FontWeight.BOLD),
                    ft.Row([
                        ft.Container(expand=True, content=uid_field),
                        ft.ElevatedButton("NFC Scannen", icon=ft.Icons.NFC, on_click=handle_scan),
                    ]),
                    theme_dropdown,
                    name_field,
                    number_field,
                    ft.ElevatedButton(
                        "Zur Wallet hinzufügen",
                        width=400,
                        height=48,
                        bgcolor="#0A84FF",
                        color=ft.Colors.WHITE,
                        on_click=save_new_card,
                    ),
                ],
            ),
        ),
    )

    # --- HAUPTANSICHT (STARTET KOMPLETT LEER) ---
    cards_column = ft.Column(spacing=16, scroll=ft.ScrollMode.AUTO, expand=True)

    def refresh_wallet():
        cards_column.controls.clear()
        if not cards:
            cards_column.controls.append(
                ft.Container(
                    margin=ft.margin.only(top=120),
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                        controls=[
                            ft.Icon(ft.Icons.CREDIT_CARD_OFF, size=64, color=ft.Colors.WHITE24),
                            ft.Text("Keine Karten vorhanden", size=18, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE70),
                            ft.Text("Tippe oben rechts auf +, um deine erste Karte\nper NFC einzuscannen und zu gestalten.", text_align=ft.TextAlign.CENTER, color=ft.Colors.WHITE38),
                        ],
                    ),
                )
            )
        else:
            for c in cards:
                cards_column.controls.append(build_card_widget(c, on_tap=open_card_for_payment))
        page.update()

    header = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[
            ft.Text("Wallet", size=34, weight=ft.FontWeight.BOLD),
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE,
                icon_size=34,
                icon_color="#FFFFFF",
                on_click=lambda e: page.open(editor_sheet),
            ),
        ],
    )

    page.add(header, ft.Divider(height=15, color=ft.Colors.TRANSPARENT), cards_column)
    refresh_wallet()


ft.app(main)
