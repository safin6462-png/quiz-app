calls = []          # журнал вызовов: (вид, заголовок, текст)
answers = {"askyesno": True}


def showwarning(title, message): calls.append(("warning", title, message))
def showinfo(title, message): calls.append(("info", title, message))
def showerror(title, message): calls.append(("error", title, message))
def askyesno(title, message):
    calls.append(("askyesno", title, message)); return answers["askyesno"]
