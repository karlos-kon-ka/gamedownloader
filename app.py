import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from io import BytesIO
import webbrowser
import threading
import webbrowser
import asyncio
from playwright.async_api import async_playwright

# ---------- SCRAPERS ----------

def buscar_gamezfull(termino):
    url = f"https://www.gamezfull.com/?s={quote_plus(termino)}"
    juegos = []
    try:
        r = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        for card in soup.find_all("div", class_="gaming-card"):
            link = card.find("a", class_="gaming-title")
            img = card.find("img")
            if link:
                titulo = link.get_text(strip=True)
                href = link["href"]
                img_url = img["src"] if img else None
                juegos.append({
                    "titulo": titulo,
                    "url": href,
                    "img": img_url,
                    "origen": "Gamezfull"
                })
    except requests.exceptions.Timeout:
        juegos.append({"titulo": "Error: Timeout Gamezfull", "url": None, "img": None, "origen": "Gamezfull"})
    except requests.exceptions.RequestException as e:
        juegos.append({"titulo": f"Error HTTP Gamezfull: {e}", "url": None, "img": None, "origen": "Gamezfull"})
    except Exception as e:
        juegos.append({"titulo": f"Error inesperado Gamezfull: {e}", "url": None, "img": None, "origen": "Gamezfull"})
    return juegos

def buscar_igg(termino):
    url = f"https://igg-games.com/?s={quote_plus(termino)}"
    juegos = []
    try:
        r = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        for article in soup.find_all("article"):
            titulo_tag = article.find("h2", class_="uk-article-title")
            link_tag = titulo_tag.find("a") if titulo_tag else None
            img_tag = article.find("img")

            if titulo_tag and link_tag:
                titulo = link_tag.get_text(strip=True)
                href = link_tag["href"]
                img_url = img_tag["src"] if img_tag else None
                juegos.append({
                    "titulo": titulo,
                    "url": href,
                    "img": img_url,
                    "origen": "IGG-Games"
                })
    except requests.exceptions.Timeout:
        juegos.append({"titulo": "Error: Timeout IGG-Games", "url": None, "img": None, "origen": "IGG-Games"})
    except requests.exceptions.RequestException as e:
        juegos.append({"titulo": f"Error HTTP IGG-Games: {e}", "url": None, "img": None, "origen": "IGG-Games"})
    except Exception as e:
        juegos.append({"titulo": f"Error inesperado IGG-Games: {e}", "url": None, "img": None, "origen": "IGG-Games"})
    return juegos

# ---------- AUTOMATIZACIÓN DE DESCARGA ----------

def abrir_descarga_chrome(url):
    """
    Abre la página del juego, luego redirige al enlace de MediaFire
    usando el navegador por defecto (Chrome si es predeterminado).
    """
    # Abrir la página principal del juego
    webbrowser.open(url, new=2)  # new=2 -> abre en nueva pestaña

    # Intentar obtener el link de MediaFire desde la página con requests + BeautifulSoup
    try:
        import requests
        from bs4 import BeautifulSoup

        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")

        # localizar el botón de MediaFire
        boton = soup.select_one("a.download-button[href*='MediaFire']")
        if boton and boton.get("href"):
            mediafire_url = boton["href"]
            print("🔗 Abriendo MediaFire:", mediafire_url)
            webbrowser.open(mediafire_url, new=2)
    except Exception as e:
        print("Error al intentar abrir MediaFire:", e)


# ---------- LÓGICA DE BÚSQUEDA ----------

def buscar_y_mostrar(termino):
    set_status("Buscando...")
    resultados = buscar_gamezfull(termino) + buscar_igg(termino)
    mostrar_resultados(resultados)
    set_status("Búsqueda completada ✅")

def iniciar_busqueda():
    termino = entry.get().strip()
    if not termino:
        messagebox.showwarning("Aviso", "Escribe algo para buscar")
        return
    threading.Thread(target=buscar_y_mostrar, args=(termino,), daemon=True).start()

# ---------- UI ----------

def mostrar_resultados(resultados):
    for widget in frame_resultados.winfo_children():
        widget.destroy()
    imagenes.clear()

    if not resultados:
        tk.Label(frame_resultados, text="No se encontraron resultados").pack()
        return

    for juego in resultados:
        cont = tk.Frame(frame_resultados, borderwidth=1, relief="solid", padx=5, pady=5)
        cont.pack(fill="x", pady=3)

        # imagen miniatura
        if juego["img"]:
            try:
                img_data = requests.get(juego["img"], timeout=5).content
                img_pil = Image.open(BytesIO(img_data))
                img_pil = img_pil.resize((100, 100))
                img_tk = ImageTk.PhotoImage(img_pil)
                lbl_img = tk.Label(cont, image=img_tk, cursor="hand2")
                lbl_img.image = img_tk
                lbl_img.pack(side="left", padx=5)
                imagenes.append(img_tk)

                # clic en la imagen abre el flujo de descarga
                lbl_img.bind("<Button-1>", lambda e, url=juego["url"]: threading.Thread(target=abrir_descarga_chrome, args=(url,), daemon=True).start())

            except Exception:
                pass

        # info texto
        info = tk.Frame(cont)
        info.pack(side="left", fill="both", expand=True)

        tk.Label(info, text=f"[{juego['origen']}]", fg="gray").pack(anchor="w")
        tk.Label(info, text=juego["titulo"], font=("Arial", 12, "bold"), wraplength=400, justify="left").pack(anchor="w")

        if juego["url"]:
            enlace_label = tk.Label(info, text=juego["url"], fg="blue", cursor="hand2", wraplength=400, justify="left")
            enlace_label.pack(anchor="w")
            enlace_label.bind("<Button-1>", lambda e, url=juego["url"]: threading.Thread(target=abrir_descarga_chrome, args=(url,), daemon=True).start())

def set_status(msg):
    status_var.set(msg)

# ---------- MAIN APP ----------

ventana = tk.Tk()
ventana.title("Buscador de Juegos (Gamezfull + IGG-Games)")
ventana.geometry("800x600")  # un tamaño inicial más cómodo

entry = tk.Entry(ventana, width=40)
entry.pack(pady=5, padx=5)

btn_buscar = tk.Button(ventana, text="Buscar", command=iniciar_busqueda)
btn_buscar.pack(pady=5)

# contenedor scrolleable
canvas = tk.Canvas(ventana, highlightthickness=0)
scrollbar = ttk.Scrollbar(ventana, orient="vertical", command=canvas.yview)
frame_resultados = tk.Frame(canvas)

frame_resultados.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=frame_resultados, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

imagenes = []

# barra de estado
status_var = tk.StringVar(value="Listo")
status_bar = tk.Label(ventana, textvariable=status_var, bd=1, relief="sunken", anchor="w")
status_bar.pack(side="bottom", fill="x")

# ---------- soporte scroll con la rueda ----------

def _on_mousewheel(event):
    if ventana.tk.call("tk", "windowingsystem") == "aqua":  
        # macOS usa distinto delta
        canvas.yview_scroll(-1 * (event.delta), "units")
    else:
        canvas.yview_scroll(-1 * (event.delta // 120), "units")

# Windows y Linux
canvas.bind_all("<MouseWheel>", _on_mousewheel)
# macOS
canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

ventana.mainloop()
