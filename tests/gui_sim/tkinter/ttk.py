from tkinter import Widget


class Frame(Widget): pass
class Label(Widget): pass
class Entry(Widget): pass
class Combobox(Widget): pass
class Button(Widget): pass
class Progressbar(Widget): pass
class Radiobutton(Widget): pass
class Scrollbar(Widget):
    def set(self, *a): pass


class Treeview(Widget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw); self.items = []
    def heading(self, *a, **kw): pass
    def column(self, *a, **kw): pass
    def yview(self, *a): pass
    def get_children(self): return list(range(len(self.items)))
    def delete(self, i): self.items = []
    def insert(self, parent, index, values=()): self.items.append(tuple(values))
