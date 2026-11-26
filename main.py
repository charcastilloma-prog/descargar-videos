"""App Android (Kivy + yt-dlp). Descarga videos desde un enlace."""
import os
import threading

from kivy.app import App
from kivy.clock import mainthread
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import platform

import yt_dlp


def carpeta_descargas():
    if platform == "android":
        from android.storage import primary_external_storage_path
        ruta = os.path.join(primary_external_storage_path(), "Download")
    else:
        ruta = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(ruta, exist_ok=True)
    return ruta


class Raiz(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=16, spacing=12, **kw)
        self.add_widget(Label(text="Descargador de videos", font_size="22sp", size_hint_y=None, height=50))
        self.url = TextInput(hint_text="Pega el enlace aquí", multiline=False, size_hint_y=None, height=48)
        self.add_widget(self.url)
        self.formato = Spinner(text="Video (mejor calidad)", size_hint_y=None, height=48,
                               values=("Video (mejor calidad)", "Video 720p", "Solo audio"))
        self.add_widget(self.formato)
        self.barra = ProgressBar(max=100, size_hint_y=None, height=20)
        self.add_widget(self.barra)
        self.estado = Label(text="Listo", size_hint_y=None, height=40)
        self.add_widget(self.estado)
        self.boton = Button(text="Descargar", size_hint_y=None, height=56)
        self.boton.bind(on_release=self.iniciar)
        self.add_widget(self.boton)
        self.add_widget(Label(text="Úsalo solo con contenido propio o con permiso.", font_size="12sp"))

    def opciones(self):
        o = {
            "outtmpl": os.path.join(carpeta_descargas(), "%(title).80s.%(ext)s"),
            "progress_hooks": [self.progreso],
            "noplaylist": True,
            "quiet": True,
        }
        # En Android no hay ffmpeg: se usan formatos ya combinados
        f = self.formato.text
        if f == "Solo audio":
            o["format"] = "bestaudio[ext=m4a]/bestaudio"
        elif f == "Video 720p":
            o["format"] = "best[height<=720][ext=mp4]/best[height<=720]"
        else:
            o["format"] = "best[ext=mp4]/best"
        return o

    @mainthread
    def poner(self, texto, valor=None):
        self.estado.text = texto
        if valor is not None:
            self.barra.value = valor

    def progreso(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                self.poner("Descargando…", d["downloaded_bytes"] * 100 / total)
        elif d["status"] == "finished":
            self.poner("Guardando…", 100)

    def iniciar(self, *_):
        url = self.url.text.strip()
        if not url.startswith(("http://", "https://")):
            self.poner("Enlace no válido")
            return
        self.boton.disabled = True
        self.poner("Analizando enlace…", 0)
        threading.Thread(target=self.descargar, args=(url,), daemon=True).start()

    def descargar(self, url):
        try:
            with yt_dlp.YoutubeDL(self.opciones()) as ydl:
                ydl.download([url])
            self.poner("Guardado en la carpeta Descargas", 100)
        except Exception as e:
            self.poner(f"Error: {str(e)[:80]}")
        finally:
            self.reactivar()

    @mainthread
    def reactivar(self):
        self.boton.disabled = False


class DescargadorApp(App):
    def build(self):
        if platform == "android":
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.WRITE_EXTERNAL_STORAGE,
                                 Permission.READ_EXTERNAL_STORAGE])
        return Raiz()


if __name__ == "__main__":
    DescargadorApp().run()
