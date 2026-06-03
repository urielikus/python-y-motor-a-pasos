import serial
import tkinter as tk
from tkinter import ttk, messagebox
import time

class MotorController:
    def __init__(self):
        self.arduino = None
        self.running = True
        self.last_speed = "0"
        self.setup_serial()
        self.setup_gui()
        
    def setup_serial(self):
        """Configurar conexión serie con anti-trabado"""
        try:
            # Cambia 'COM3' por tu puerto
            self.arduino = serial.Serial('COM3', 9600, timeout=0.1)
            time.sleep(2)  # Esperar inicialización
            
            # IMPORTANTE: Limpiar buffer inicial
            self.arduino.flushInput()
            self.arduino.flushOutput()
            
            print("✅ Conexión serie establecida")
            return True
        except serial.SerialException as e:
            messagebox.showerror("Error", f"No se pudo conectar al Arduino: {e}")
            return False
    
    def send_command(self, cmd):
        """Enviar comando al Arduino (anti-trabado)"""
        if self.arduino and self.arduino.is_open:
            try:
                # Limpiar buffer antes de enviar
                self.arduino.flushInput()
                
                self.arduino.write((cmd + '\n').encode())
                self.arduino.flush()  # Asegurar envío
                
                print(f"📤 Comando enviado: {cmd}")
                
                # Pequeña pausa para evitar spam
                time.sleep(0.05)
                
            except serial.SerialException as e:
                print(f"❌ Error enviando comando: {e}")
    
    def update_speed(self):
        """Actualizar velocidad (versión anti-trabado)"""
        if not self.running:
            return
            
        if self.arduino and self.arduino.is_open:
            try:
                # Leer TODOS los datos disponibles para evitar acumulación
                while self.arduino.in_waiting > 0:
                    try:
                        line = self.arduino.readline().decode('utf-8').strip()
                        
                        # Validar que sea un número
                        if line and line.isdigit():
                            speed_num = int(line)
                            if 1 <= speed_num <= 20:  # Validar rango
                                self.last_speed = line
                                self.speed_var.set(f"Velocidad: {line} RPM")
                                
                                # Actualizar barra de progreso
                                progress_value = (speed_num - 1) / 19 * 100
                                self.progress_var.set(progress_value)
                                
                    except (UnicodeDecodeError, ValueError) as e:
                        # Ignorar datos corruptos
                        print(f"⚠️ Dato corrupto ignorado: {e}")
                        continue
                        
            except serial.SerialException as e:
                print(f"❌ Error leyendo datos: {e}")
                self.reconnect()
        
        # Programar próxima lectura (más frecuente para vaciar buffer)
        self.root.after(50, self.update_speed)  # Cambiado de 100 a 50ms
    
    def reconnect(self):
        """Intentar reconectar en caso de error"""
        try:
            if self.arduino:
                self.arduino.close()
            time.sleep(1)
            self.arduino = serial.Serial('/dev/cu.usbserial-110', 9600, timeout=0.1)
            self.arduino.flushInput()
            self.arduino.flushOutput()
            print("🔄 Reconectado exitosamente")
        except:
            print("❌ Fallo en reconexión")
    
    def clear_buffers(self):
        """Limpiar buffers manualmente (botón de emergencia)"""
        if self.arduino and self.arduino.is_open:
            self.arduino.flushInput()
            self.arduino.flushOutput()
            print("🧹 Buffers limpiados")
    
    def setup_gui(self):
        """Interfaz gráfica mejorada"""
        self.root = tk.Tk()
        self.root.title("Control Motor a Pasos - Versión Anti-Trabado")
        self.root.geometry("650x350")
        self.root.resizable(False, False)
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
    
        title_label = ttk.Label(main_frame, text="Control Motor a Pasos", font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Frame de estado
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(pady=(0, 15))
        
        # Velocidad
        self.speed_var = tk.StringVar(value="Velocidad: -- RPM")
        speed_label = ttk.Label(status_frame, textvariable=self.speed_var, font=("Arial", 14, "bold"))
        speed_label.pack()
        
        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, 
                                     maximum=100, length=350, mode='determinate')
        progress_bar.pack(pady=(5, 0))
        
        # Frame botones principales
        control_frame = ttk.LabelFrame(main_frame, text="Control de Movimiento", padding=15)
        control_frame.pack(pady=15, fill=tk.X)
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack()
        
        # Botones de control
        ttk.Button(button_frame, text="⟲ Izquierda", 
                  command=lambda: self.send_command("LEFT"),
                  width=12).grid(row=0, column=0, padx=5, pady=5)
        
        ttk.Button(button_frame, text="⏹ Detener", 
                  command=lambda: self.send_command("STOP"),
                  width=12).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Button(button_frame, text="⟳ Derecha", 
                  command=lambda: self.send_command("RIGHT"),
                  width=12).grid(row=0, column=2, padx=5, pady=5)
        
        # Frame herramientas
        tools_frame = ttk.LabelFrame(main_frame, text="Herramientas", padding=10)
        tools_frame.pack(pady=10, fill=tk.X)
        
        tools_button_frame = ttk.Frame(tools_frame)
        tools_button_frame.pack()
        
        ttk.Button(tools_button_frame, text="🧹 Limpiar Buffer", 
                  command=self.clear_buffers,
                  width=15).grid(row=0, column=0, padx=5)
        
        ttk.Button(tools_button_frame, text=" Reconectar", 
                  command=self.reconnect,
                  width=15).grid(row=0, column=1, padx=5)
        
        # Estado conexión
        self.status_var = tk.StringVar()
        status_text = "Conectado" if self.arduino and self.arduino.is_open else "🔴 Desconectado"
        self.status_var.set(status_text)
        
        status_label = ttk.Label(main_frame, textvariable=self.status_var,
                               font=("Arial", 10))
        status_label.pack(pady=(10, 0))
        
        # Protocolo de cierre
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def on_closing(self):
        """Cierre seguro"""
        print("🔚 Cerrando aplicación...")
        self.running = False
        
        if self.arduino and self.arduino.is_open:
            try:
                self.send_command("STOP")
                time.sleep(0.1)
                self.arduino.close()
                print("Arduino desconectado correctamente")
            except:
                print("Error al cerrar conexión")
        
        self.root.destroy()
    
    def run(self):
        """Ejecutar aplicación"""
        if self.arduino and self.arduino.is_open:
            print("🚀 Iniciando interfaz...")
            self.update_speed()
            self.root.mainloop()
        else:
            messagebox.showerror("Error", "No se pudo establecer conexión con Arduino")

# Ejecutar aplicación
if __name__ == "__main__":
    print("Iniciando Control de Motor...")
    app = MotorController()
    app.run()