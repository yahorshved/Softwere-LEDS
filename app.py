import tkinter as tk
import serial
import threading
import re

PORT = 'COM7'  
BAUD_RATE = 9600


class STM32App:
    def __init__(self, root):
        self.root = root
        self.root.title("STM32 LED Controller")
        self.root.geometry("400x300")
     
        try:
            self.ser = serial.Serial(PORT, BAUD_RATE, timeout=1)
            self.status_label = tk.Label(root, text=f"Połączono z {PORT}", fg="green")
        except Exception as e:
            self.ser = None
            self.status_label = tk.Label(root, text=f"Błąd portu: {PORT}", fg="red")
        self.status_label.pack(pady=10)

        # Ramka na diody (kółka)
        self.canvas = tk.Canvas(root, width=300, height=60)
        self.canvas.pack()

        self.leds = []
        colors_off = ["#003300", "#552200", "#330000", "#000033"] # Ciemne wersje kolorów
        for i in range(4):
            x = 30 + i * 70
            led = self.canvas.create_oval(x, 10, x+40, 50, fill=colors_off[i])
            self.leds.append(led)

        # Ramka na przyciski
        btn_frame = tk.Frame(root)
        btn_frame.pa
        tk.Button(btn_frame, text="Toggle LED1", width=10, command=lambda: self.send_cmd('1')).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Toggle LED2", width=10, command=lambda: self.send_cmd('2')).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="Toggle LED3", width=10, command=lambda: self.send_cmd('3')).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Toggle LED4", width=10, command=lambda: self.send_cmd('4')).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="TOGGLE ALL", width=23, command=lambda: self.send_cmd('5')).grid(row=2, column=0, columnspan=2, pady=5)

        if self.ser:
            self.running = True
            self.thread = threading.Thread(target=self.read_from_port, daemon=True)
            self.thread.start()

    def send_cmd(self, cmd):
        """Wysyła znak do mikrokontrolera"""
        if self.ser and self.ser.is_open:
            self.ser.write(cmd.encode('utf-8'))

    def update_gui(self, l1, l2, l3, l4):
        """Aktualizuje kolory kółek na podstawie stanu (1 = świeci, 0 = zgaszona)"""
        colors_on = ["#00FF00", "#FFA500", "#FF0000", "#0000FF"] # Jasne kolory: Zielony, Pomarańczowy, Czerwony, Niebieski
        colors_off = ["#003300", "#552200", "#330000", "#000033"]
        
        states = [l1, l2, l3, l4]
        for i in range(4):
            color = colors_on[i] if states[i] == 1 else colors_off[i]
            self.canvas.itemconfig(self.leds[i], fill=color)

    def read_from_port(self):
        """Nasłuchuje portu COM w nieskończoność"""
        while self.running:
            try:
                if self.ser.in_waiting > 0:
                    line = self.ser.readline().decode('utf-8').strip()
                    
                    # Szukamy wzorca np. "L1=1, L2=0, L3=0, L4=1"
                    match = re.search(r'L1=(\d).*L2=(\d).*L3=(\d).*L4=(\d)', line)
                    if match:
                        l1, l2, l3, l4 = map(int, match.groups())
                        # GUI w Tkinter powinno być aktualizowane w głównym wątku, używamy .after
                        self.root.after(0, self.update_gui, l1, l2, l3, l4)
            except Exception as e:
                pass

if __name__ == "__main__":
    root = tk.Tk()
    app = STM32App(root)
    def on_closing():
        if app.ser:
            app.running = False
            app.ser.close()
        root.destroy()
        
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()