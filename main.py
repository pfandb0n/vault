import os
if os.path.exists("/var/mobile"):
    os.environ["HOME"] = "/var/mobile"
import flet as ft
from cards_ui import CARD_THEMES, load_cards, save_cards, build_card_widget
from hardware import play_sound, scan_nfc_uid, start_nfc_emulation, verify_touch_id

def main(page: ft.Page):
    page.title = "Vault"
    page.bgcolor = "#09090B"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = ft.Padding.only(top=52, left=20, right=20, bottom=20)

    cards = load_cards()

    # --- RUHIGE TERMINAL-STATUSLEISTE (OHNE FUNKWELLE) ---
    status_indicator = ft.Container(
        width=48,
        height=6,
        border_radius=3,
        bgcolor="#FF453A",
        animate=ft.Animation(450, ft.AnimationCurve.EASE_OUT_CUBIC),
    )
    status_icon = ft.Icon(ft.Icons.FINGERPRINT, size=44, color="#FF453A")
    status_title = ft.Text("Mit Touch ID bestätigen", size=17, weight=ft.FontWeight.W_600)
    status_sub = ft.Text("Home-Taste berühren", size=13, color=ft.Colors.WHITE54)

    status_box = ft.Container(
        opacity=1.0,
        offset=ft.Offset(0, 0),
        animate_opacity=350,
        animate_offset=ft.Animation(400, ft.AnimationCurve.EASE_OUT_CUBIC),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[status_indicator, status_icon, status_title, status_sub],
        ),
    )

    active_card_holder = ft.Container(
        scale=0.96,
        animate_scale=ft.Animation(400, ft.AnimationCurve.EASE_OUT_CUBIC),
    )

    pay_sheet = ft.BottomSheet(
        bgcolor="#121215",
        shape=ft.RoundedRectangleBorder(radius=ft.BorderRadius.only(top_left=28, top_right=28)),
        content=ft.Container(
            padding=24,
            height=470,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    active_card_holder,
                    status_box,
                    ft.TextButton(
                        "Schließen",
                        style=ft.ButtonStyle(color=ft.Colors.WHITE54),
                        on_click=lambda e: page.close(pay_sheet),
                    ),
                ],
            ),
        ),
    )

    def open_card_for_payment(card):
        play_sound("tap")
        status_indicator.width = 48
        status_indicator.bgcolor = "#FF453A"
        status_icon.name = ft.Icons.FINGERPRINT
        status_icon.color = "#FF453A"
        status_title.value = "Mit Touch ID bestätigen"
        status_sub.value = "Home-Taste berühren"
        status_box.offset = ft.Offset(0, 0)
        active_card_holder.content = build_card_widget(card)
        active_card_holder.scale = 1.0
        page.open(pay_sheet)

        def on_auth_success():
            play_sound("confirm")
            # Sanftes Einblenden in den aktiven Terminal-Modus
            status_indicator.width = 140
            status_indicator.bgcolor = "#30D158"
            status_icon.name = ft.Icons.CHECK_CIRCLE_ROUNDED
            status_icon.color = "#30D158"
            status_title.value = "An das Lesegerät halten"
            status_sub.value = "Bereit zur Übertragung"
            status_box.offset = ft.Offset(0, -0.05)
            page.update()
            start_nfc_emulation(card["uid"])

        def on_auth_fail():
            status_title.value = "Erneut versuchen"
            page.update()

        page.run_thread(verify_touch_id, on_auth_success, on_auth_fail)

    # --- KARTEN-EDITOR ---
    uid_field = ft.TextField(label="UID (Hex)", border_radius=12)
    name_field = ft.TextField(label="Name", hint_text="z. B. Max Mustermann", border_radius=12)
    number_field = ft.TextField(label="Kartennummer", hint_text="z. B. •••• •••• •••• 4821", border_radius=12)
    theme_dropdown = ft.Dropdown(
        label="Design",
        value="Obsidian Matt",
        border_radius=12,
        options=[ft.dropdown.Option(k) for k in CARD_THEMES.keys()],
    )

    def handle_scan(e):
        play_sound("tap")
        uid_field.value = "Scanne..."
        page.update()

        def set_uid(found_uid):
            play_sound("confirm")
            uid_field.value = found_uid
            page.update()

        page.run_thread(scan_nfc_uid, set_uid)

    def save_new_card(e):
        if not uid_field.value:
            return
        play_sound("confirm")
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
        bgcolor="#121215",
        is_scroll_controlled=True,
        shape=ft.RoundedRectangleBorder(radius=ft.BorderRadius.only(top_left=28, top_right=28)),
        content=ft.Container(
            padding=24,
            content=ft.Column(
                tight=True,
                spacing=14,
                controls=[
                    ft.Text("Karte hinzufügen", size=20, weight=ft.FontWeight.BOLD),
                    ft.Row([
                        ft.Container(expand=True, content=uid_field),
                        ft.ElevatedButton("NFC Scan", icon=ft.Icons.NFC, on_click=handle_scan),
                    ]),
                    theme_dropdown,
                    name_field,
                    number_field,
                    ft.ElevatedButton(
                        "Speichern",
                        width=400,
                        height=48,
                        bgcolor="#FFFFFF",
                        color="#000000",
                        on_click=save_new_card,
                    ),
                ],
            ),
        ),
    )

    # --- HAUPTANSICHT ---
    cards_column = ft.Column(spacing=18, scroll=ft.ScrollMode.AUTO, expand=True)

    def delete_card(card):
        cards.remove(card)
        save_cards(cards)
        refresh_wallet()

    def refresh_wallet():
        cards_column.controls.clear()
        if not cards:
            cards_column.controls.append(
                ft.Container(
                    margin=ft.Margin.only(top=130),
                    alignment=ft.Alignment(0, 0),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        controls=[
                            ft.Icon(ft.Icons.ADD_CARD_ROUNDED, size=56, color=ft.Colors.WHITE24),
                            ft.Text("Keine Karten hinterlegt", size=17, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE70),
                            ft.Text("Tippe oben rechts auf +, um eine Karte einzuscannen.", size=13, color=ft.Colors.WHITE38),
                        ],
                    ),
                )
            )
        else:
            for c in cards:
                cards_column.controls.append(
                    build_card_widget(c, on_tap=open_card_for_payment, on_delete=delete_card)
                )
        page.update()

    header = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[
            ft.Text("Vault", size=32, weight=ft.FontWeight.BOLD),
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE_OUTLINE_ROUNDED,
                icon_size=32,
                icon_color="#FFFFFF",
                on_click=lambda e: page.open(editor_sheet),
            ),
        ],
    )

    footer = ft.Container(
        padding=ft.Padding.only(top=8),
        alignment=ft.Alignment(0, 0),
        content=ft.Text(
            "© Pfandb0n",
            size=11,
            weight=ft.FontWeight.W_500,
            color=ft.Colors.WHITE24,
        ),
    )

    page.add(
        header,
        ft.Divider(height=12, color=ft.Colors.TRANSPARENT),
        cards_column,
        footer,
    )
    refresh_wallet()

ft.run(main)
