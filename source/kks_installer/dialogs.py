"""Modal KKS prompts. The active, verified plate supplies the artwork only."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk

from .dialog_copy import CAPTIONS, DISCLOSURE

INK = "#202b2b"
NAVY = "#102e3c"
GREEN = "#425c39"
PAPER = "#f3e6d2"
RUST = "#913d21"
MUTED = "#514c40"


def set_window_icon(root):
    """A small cream K on the plate’s dark blue, inherited by child windows."""
    icon = tk.PhotoImage(master=root, width=16, height=16)
    icon.put(NAVY, to=(0, 0, 16, 16))
    icon.put("#fff2db", to=(3, 3, 6, 13))
    for row in range(10):
        x = 6 + abs(row - 4)
        icon.put("#fff2db", to=(x, 3+row, x+3, 4+row))
    root.iconphoto(True, icon, icon.zoom(2, 2))


def default_plate(root):
    path = Path(__file__).resolve().parent / "assets" / "new-year-plate.png"
    original = tk.PhotoImage(master=root, file=str(path))
    return original.zoom(2, 2).subsample(3, 3)


def _backdrop(canvas, plate, width, height, large):
    # Scale only the illustrated spine. Keep the corner decoration out of the text.
    spine = tk.PhotoImage(master=canvas, width=186, height=plate.height())
    spine.tk.call(spine, "copy", plate, "-from", 0, 0, 186, plate.height())
    art = spine.zoom(5, 5).subsample(6, 6) if large else spine.zoom(2, 2).subsample(3, 3)
    left = art.width()
    paper = tk.PhotoImage(master=canvas, width=width-left, height=height)
    # Repeat only the plain paper in taller translations.
    paper.tk.call(paper, "copy", plate, "-from", 210, 180, 745, 380,
                  "-to", 0, 0, paper.width(), height)
    corner = tk.PhotoImage(master=canvas, width=180, height=180)
    corner.tk.call(corner, "copy", plate, "-from", plate.width()-180, 0, plate.width(), 180)
    corner = corner.zoom(2, 2).subsample(3, 3)
    canvas.images = (paper, art, corner)
    canvas.create_image(left, 0, anchor="nw", image=paper)
    canvas.create_image(width, 0, anchor="ne", image=corner)
    if height > art.height():
        sky = tk.PhotoImage(master=canvas, width=left, height=height)
        sky.tk.call(sky, "copy", art, "-from", 0, 100, left, 148,
                    "-to", 0, 0, left, height)
        canvas.images += (sky,)
        canvas.create_image(0, 0, anchor="nw", image=sky)
    canvas.create_image(0, (height-art.height()) // 2, anchor="nw", image=art)
    x, y = (24, 39) if large else (19, 20)
    canvas.create_text(x, y, anchor="nw", text="KKS", fill="#fff2db",
                       font=("Bahnschrift", -49 if large else -39, "bold"))
    line = y + (62 if large else 52)
    canvas.create_line(x+2, line, x+48, line, width=2, fill="#eba151")
    if large and height >= 530:
        canvas.create_text(x+2, line+12, anchor="nw", fill="#fff2db",
                           font=("Bahnschrift", -14, "bold"), text="KIT’S KILLER\nSYSTEM")


def _body(canvas, section, text, details):
    # Selectable and read-only. Long translations, hashes and paths wrap and scroll.
    body = tk.Text(canvas, width=1, height=1, font=("Segoe UI", -16), wrap="word",
                   bg=PAPER, fg=INK, borderwidth=0, highlightthickness=0, padx=0, pady=0,
                   selectbackground=NAVY, selectforeground="white", spacing2=2, takefocus=True)
    body.tag_configure("heading", font=("Bahnschrift", -19, "bold"), foreground=NAVY, spacing1=7)
    body.tag_configure("note", foreground=MUTED, font=("Segoe UI", -14))
    body.tag_configure("warning", foreground=RUST, font=("Segoe UI Semibold", -16))
    body.tag_configure("detail", font=("Consolas", -14), foreground=NAVY, spacing1=4)
    body.tag_configure("gap", font=("Segoe UI", -7))
    body.tag_configure("section", foreground=NAVY, font=("Bahnschrift", -19, "bold"), spacing1=6, spacing3=1)
    _fill_body(body, section, text, details)
    return body


def _fill_body(body, section, text, details):
    body.configure(state="normal")
    body.delete("1.0", "end")
    for index, paragraph in enumerate(text.split("\n\n")):
        if index:
            body.insert("end", "\n")
            body.insert("end", "\n", "gap")
        tag = "normal"
        if section == "license":
            if index in (1, 3):
                tag = "heading"
            elif index == 7:
                tag = "note"
        elif section == "full" and paragraph.startswith(("1. ", "2. ", "3. ")):
            tag = "section"
        elif section == "update" and index == 2:
            tag = "warning"
        body.insert("end", paragraph, tag)
    if details:
        body.insert("end", "\n")
        body.insert("end", details, "detail")
    body.configure(state="disabled")


def _action(canvas, label, command, primary):
    fill = GREEN if primary else PAPER
    button = tk.Button(canvas, text=label, command=command, bg=fill, fg="white" if primary else INK,
                       activebackground="#30472a" if primary else "#e2d4bd",
                       activeforeground="white" if primary else INK,
                       font=("Segoe UI Semibold", -16), takefocus=True, cursor="hand2",
                       padx=8, pady=0, borderwidth=0, highlightthickness=0, relief="flat")
    def activate(event):
        button.invoke()
        return "break"

    button.bind("<Return>", activate)
    return button


def _place_action(canvas, button, x, y, width):
    # Keep a real keyboard-focusable button inside the rounded border.
    fill = button.cget("bg")
    edge = GREEN if fill == GREEN else "#596555"
    outline = canvas.create_polygon(
        x+8, y, x+width-8, y, x+width, y, x+width, y+8, x+width, y+35,
        x+width, y+43, x+width-8, y+43, x+8, y+43, x, y+43, x, y+35,
        x, y+8, x, y, smooth=True, fill=fill, outline=edge, width=1,
    )
    button.place(x=x+4, y=y+4, width=width-8, height=35)
    button.bind("<FocusIn>", lambda event: canvas.itemconfigure(outline, outline=RUST, width=3))
    button.bind("<FocusOut>", lambda event: canvas.itemconfigure(outline, outline=edge, width=1))


def _agreement_layout(dialog, plate, language, title, summary, full_terms, details, hint, actions):
    """Two views of one agreement, with the decision controls outside the scroll area."""
    show_full, back, short_label, full_label = DISCLOSURE[language]
    width = min(844, dialog.winfo_screenwidth()-48)
    height = min(704, dialog.winfo_screenheight()-94)
    left, right = 190, width-36
    column = right-left
    canvas = tk.Canvas(dialog, width=width, height=height, bg=PAPER, highlightthickness=0, borderwidth=0)
    canvas.pack()
    _backdrop(canvas, plate, width, height, True)
    caption = canvas.create_text(left, 27, anchor="nw", fill=RUST, font=("Consolas", -14, "bold"))
    heading = canvas.create_text(left, 50, anchor="nw", width=column-46, text=title, fill=NAVY,
                                 font=("Bahnschrift", -28 if language in ("fr", "ptbr") else -31, "bold"))
    row = max(99, canvas.bbox(heading)[3]+8)
    top = row+56
    outline = canvas.create_rectangle(left, row, right, row+40, fill="#eadbc0", outline="#bea47b")
    toggle = tk.Button(canvas, name="disclosure", anchor="w", font=("Segoe UI Semibold", -16),
                       fg=NAVY, bg="#eadbc0", activebackground="#e3ceb0", activeforeground=NAVY,
                       bd=0, highlightthickness=0, relief="flat", padx=6, cursor="hand2", takefocus=True)
    toggle.place(x=left+2, y=row+2, width=column-4, height=36)
    toggle.bind("<FocusIn>", lambda e: canvas.itemconfigure(outline, outline=RUST, width=2))
    toggle.bind("<FocusOut>", lambda e: canvas.itemconfigure(outline, outline="#bea47b", width=1))
    body = _body(canvas, "license", "", "")
    scroll = ttk.Scrollbar(canvas, command=body.yview, takefocus=False)
    body.configure(yscrollcommand=scroll.set)

    buttons = [_action(canvas, label, callback, primary) for label, callback, primary in actions]
    widths = [max(108, button.winfo_reqwidth()+26) for button in buttons]
    start = right-sum(widths)-12*(len(widths)-1)
    footer = height-93
    if hint:
        note = canvas.create_text(left, footer+46, anchor="w", width=start-left-16, font=("Segoe UI", -14),
                                  text=hint, fill=MUTED)
        bounds = canvas.bbox(note)
        if bounds[3]-bounds[1] > 75:
            canvas.itemconfigure(note, width=column, anchor="nw")
            bounds = canvas.bbox(note)
            footer -= bounds[3]-bounds[1]+8
            canvas.coords(note, left, footer+10)
    canvas.create_line(left, footer, right, footer, fill="#bba889")
    for button, size in zip(buttons, widths):
        _place_action(canvas, button, start, height-69, size)
        start += size+12

    viewport = footer-top-13
    positions = {False: 0.0, True: 0.0}
    expanded = False

    def display():
        label = full_label if expanded else short_label
        canvas.itemconfigure(caption, text="KKS INSTALLER   /   " + CAPTIONS[language]["license"]
                             + "   /   " + label.upper())
        toggle.configure(text="  ▴   " + back if expanded else "  ▾   " + show_full)
        _fill_body(body, "full" if expanded else "license", full_terms if expanded else summary, details)
        body.place(x=left, y=top, width=column-2, height=viewport)
        dialog.update_idletasks()
        required = int(body.tk.call(body, "count", "-update", "-ypixels", "1.0", "end"))+3
        if required > viewport:
            body.place_configure(width=column-18)
            scroll.place(x=right-12, y=top, width=13, height=viewport)
        else:
            scroll.place_forget()
        dialog.update_idletasks()
        # Finish measuring wrapped lines at the final width before restoring the view.
        body.tk.call(body, "count", "-update", "-ypixels", "1.0", "end")
        body.yview_moveto(positions[expanded])

    def switch():
        nonlocal expanded
        first, last = body.yview()
        # A fraction rounded before reflow can hide the last line on return.
        positions[expanded] = 1.0 if first > 0 and last >= 0.999999 else first
        expanded = not expanded
        display()

    toggle.configure(command=switch)
    toggle.bind("<Return>", lambda e: (toggle.invoke(), "break")[1])
    for key, direction in (("Prior", -1), ("Next", 1)):
        dialog.bind("<" + key + ">", lambda event, d=direction: body.yview_scroll(d, "pages")
                    if event.widget != body else None)
    dialog.bind("<MouseWheel>", lambda event: body.yview_scroll(-int(event.delta/120)*3, "units")
                if event.widget != body else None)
    display()
    return buttons[0]


def _layout(dialog, plate, caption, section, title, text, details, hint, actions):
    large = section in ("license", "conflict")
    width = min(820 if large else 708, dialog.winfo_screenwidth()-48)
    left = (155 if large else 124) + 35
    right = width-36
    column = right-left
    canvas = tk.Canvas(dialog, width=width, height=1, bg=PAPER, highlightthickness=0, borderwidth=0)
    canvas.pack()
    eyebrow = canvas.create_text(left, 31, anchor="nw", text="KKS INSTALLER  /  " + caption,
                                  fill=RUST, font=("Consolas", -14, "bold"))
    heading = canvas.create_text(left, 55, anchor="nw", width=column-48, text=title,
                                 font=("Bahnschrift", -32, "bold"), fill=NAVY)
    top = max(109, canvas.bbox(heading)[3]+13)
    body = _body(canvas, section, text, details)
    buttons = [_action(canvas, label, callback, primary) for label, callback, primary in actions]
    widths = [max(108, button.winfo_reqwidth()+26) for button in buttons]
    start = right-sum(widths)-12*(len(widths)-1)
    hint_item = None
    footer = 89
    if hint:
        available = start-left-18
        hint_item = canvas.create_text(left, 0, anchor="nw", width=available if available >= 175 else column,
                                       text=hint, font=("Segoe UI", -14), fill=MUTED)
        box = canvas.bbox(hint_item)
        hint_height = box[3]-box[1]
        footer += hint_height+10 if available < 175 else max(0, hint_height-43)
    body.place(x=left, y=top, width=column, height=50)
    dialog.update_idletasks()
    required = int(body.tk.call(body, "count", "-update", "-ypixels", "1.0", "end")) + 4
    height = min(dialog.winfo_screenheight()-94, max(300, top+required+22+footer))
    viewport = height-top-22-footer
    canvas.configure(height=height)
    body.place_configure(height=viewport)
    if required > viewport:
        scroll = ttk.Scrollbar(canvas, command=body.yview, takefocus=False)
        body.configure(yscrollcommand=scroll.set)
        scroll.place(x=right+5, y=top, width=14, height=viewport)
        for key, direction in (("Prior", -1), ("Next", 1)):
            dialog.bind("<" + key + ">", lambda event, d=direction: body.yview_scroll(d, "pages")
                        if event.widget != body else None)
        dialog.bind("<MouseWheel>", lambda event: body.yview_scroll(-int(event.delta/120)*3, "units")
                    if event.widget != body else None)
    _backdrop(canvas, plate, width, height, large)
    canvas.tag_raise(eyebrow)
    canvas.tag_raise(heading)
    canvas.create_line(left, height-footer, right, height-footer, fill="#bba889")
    y = height-70
    if hint_item:
        canvas.coords(hint_item, left, height-footer+17)
        canvas.tag_raise(hint_item)
        if available >= 175:
            y = height-footer+18+max(0, hint_height-43)//2
    for button, size in zip(buttons, widths):
        _place_action(canvas, button, start, y, size)
        start += size+12
    return buttons[0]


def show(root, language, section, title, body, *, accept=None, cancel=None, hint="", revision="", details="",
         full_terms=None):
    """Only explicit activation of the affirmative button grants consent."""
    labels = CAPTIONS[language]
    dialog = tk.Toplevel(root)
    dialog.withdraw()
    dialog.title(f"{title} · {revision}" if revision else title)
    dialog.resizable(False, False)
    if root.winfo_viewable():
        dialog.transient(root)
    granted = False

    def agree():
        nonlocal granted
        granted = True
        dialog.destroy()

    dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
    dialog.bind("<Escape>", lambda event: dialog.destroy())
    actions = [(cancel or labels["close"], dialog.destroy, not accept)]
    if accept:
        actions.append((accept, agree, True))
    previous = root.focus_get()
    try:
        poster = getattr(root, "kks_poster", None)
        plate = poster.base if poster else default_plate(root)
        if section == "license":
            if not full_terms:
                raise ValueError("Missing runtime terms")
            safe = _agreement_layout(dialog, plate, language, title, body, full_terms, details, hint, actions)
        else:
            safe = _layout(dialog, plate, labels[section], section, title, body, details, hint, actions)
        dialog.update_idletasks()
        width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
        if root.winfo_viewable():
            x = root.winfo_rootx() + (root.winfo_width()-width)//2
            y = root.winfo_rooty() + (root.winfo_height()-height)//2
        else:
            x = (root.winfo_screenwidth()-width)//2
            y = (root.winfo_screenheight()-height)//2
        # Keep the whole prompt visible when the owner sits near a desktop edge.
        if 0 <= root.winfo_rootx() < root.winfo_screenwidth():
            x = max(0, min(x, root.winfo_screenwidth()-width-10))
        if 0 <= root.winfo_rooty() < root.winfo_screenheight():
            y = max(32, min(y, root.winfo_screenheight()-height-54))
        dialog.geometry(f"+{x}+{y}")
        dialog.deiconify()
        dialog.grab_set()
        safe.focus_set()
        root.wait_window(dialog)
        return granted
    finally:
        if dialog.winfo_exists():
            dialog.destroy()
        if previous is not None and previous.winfo_exists():
            previous.focus_set()


def standalone(language, section, title, body, **options):
    """A windowed command without a terminal or JSON report has no main window."""
    root = tk.Tk()
    root.withdraw()
    try:
        set_window_icon(root)
        ttk.Style(root).theme_use("clam")
        show(root, language, section, title, body, **options)
    finally:
        root.destroy()
