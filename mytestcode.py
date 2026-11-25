import tkinter as tk

root = tk.Tk()
root.title("Habit Tracker")
root.geometry("1920x1080")


label = tk.Label(
    root,
    text="Ваші звички та завдання",
    font=("Inter", 16, "bold"),

)
label.pack(pady=30)


root.mainloop()