"""Упрощённая эмуляция tkinter для headless-прогона gui.py (НЕ настоящий tkinter)."""


class Widget:
    def __init__(self, master=None, **kw):
        self.master, self.kw, self.children, self.destroyed = master, kw, [], False
        if master is not None:
            master.children.append(self)

    def pack(self, **kw): self.pack_opts = kw
    def grid(self, **kw): pass
    def bind(self, *a, **kw): pass
    def configure(self, **kw): self.kw.update(kw)
    config = configure
    def focus_set(self): pass
    def winfo_children(self): return list(self.children)

    def destroy(self):
        self.destroyed = True
        if self.master is not None and self in self.master.children:
            self.master.children.remove(self)


class Tk(Widget):
    def __init__(self):
        super().__init__(None)
        self.handlers = {}
    def title(self, t=None): self.window_title = t
    def geometry(self, g=None): pass
    def minsize(self, w, h): pass
    def protocol(self, name, fn): self.handlers[name] = fn
    def withdraw(self): pass
    def mainloop(self): pass


class _Var:
    def __init__(self, value=None): self._v = value
    def get(self): return self._v
    def set(self, v): self._v = v


class StringVar(_Var):
    def __init__(self, value=""): super().__init__(value)


class IntVar(_Var):
    def __init__(self, value=0): super().__init__(value)
