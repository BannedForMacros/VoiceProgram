import tkinter as tk
from tkinter import scrolledtext
import threading
import speech_recognition as sr

recognizer = sr.Recognizer()
listening = False

def transcribe():
    global listening
    with sr.Microphone() as source:
        # Actualizamos la interfaz de forma segura desde el hilo secundario
        root.after(0, status_var.set, "Calibrando...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        
        while listening:
            root.after(0, status_var.set, "Escuchando...")
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
                root.after(0, status_var.set, "Procesando...")
                
                # Reconocimiento de voz con Google
                text = recognizer.recognize_google(audio, language="es-ES")
                
                # Función auxiliar para actualizar el texto en la caja principal
                def update_text(t):
                    text_box.insert(tk.END, t + " ")
                    text_box.see(tk.END) # Auto-scroll hacia abajo
                
                root.after(0, update_text, text)
                
            except sr.WaitTimeoutError:
                pass # Pasa de largo si nadie habla
            except sr.UnknownValueError:
                pass # Pasa de largo si no entiende lo que se dijo
            except Exception as e:
                root.after(0, status_var.set, f"Error: {e}")
                listening = False
                root.after(0, lambda: btn.config(text="Iniciar"))
                return
                
    root.after(0, status_var.set, "Detenido")

def toggle():
    global listening
    if not listening:
        listening = True
        btn.config(text="Detener", bg="#f44336") # Cambia a rojo cuando graba
        threading.Thread(target=transcribe, daemon=True).start()
    else:
        listening = False
        btn.config(text="Iniciar", bg="#4CAF50") # Cambia a verde cuando se detiene

def clear():
    text_box.delete("1.0", tk.END)

# --- Configuración de la Interfaz (Tkinter) ---
root = tk.Tk()
root.title("Voz a Texto")

# Ventana un poco más alta y redimensionable para que se vean los botones
root.geometry("500x500") 
root.resizable(True, True)

status_var = tk.StringVar(value="Listo")
tk.Label(root, textvariable=status_var, font=("Arial", 11), fg="gray").pack(pady=(10, 0))

# Altura de la caja de texto ajustada a 12
text_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 12), width=50, height=12)
text_box.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

frame = tk.Frame(root)
frame.pack(pady=(0, 10))

# Botones
btn = tk.Button(frame, text="Iniciar", command=toggle, width=12, bg="#4CAF50", fg="white", font=("Arial", 11))
btn.pack(side=tk.LEFT, padx=5)

tk.Button(frame, text="Limpiar", command=clear, width=12, font=("Arial", 11)).pack(side=tk.LEFT, padx=5)

root.mainloop()