"""
SİTEYİ BAŞLATMA
===============
WAMP ile:   WAMP açıkken tarayıcıda  http://localhost/miniyuva/  adresine gidin.
            Python kapalıysa wamp_ayari/baslat.php onu otomatik başlatır.
VS Code:    F5 tuşuna basın ("Mini Yuva'yı çalıştır") ya da terminalde:  venv\\Scripts\\python run.py
            Python dosyası kaydedilince sunucu kendini yeniden başlatır.

Site /miniyuva adresi altında çalışır (config.py -> URL_ON_EKI).
WAMP'ın Apache'si localhost/miniyuva/ isteklerini bu Python uygulamasına iletir
(ayar dosyası: wamp_ayari/miniyuva.conf, kopyası C:\\wamp64\\alias\\ içinde).
"""
import os
import sys

from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.utils import redirect

from app import create_app

ARKA_PLAN = "--arka-plan" in sys.argv  # WAMP (baslat.php) tarafından başlatıldıysa

if ARKA_PLAN:
    # Arka planda konsol penceresi yoktur; çıktılar bir dosyaya yazılır.
    kayit = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ozel_dosyalar", "sunucu.log"),
                 "a", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = kayit

app = create_app()
app.config["TEMPLATES_AUTO_RELOAD"] = True  # şablon değişiklikleri yeniden başlatmadan görünür
app.jinja_env.auto_reload = True  # (üstteki ayar, şablon motoru önceden kurulduğu için tek başına yetmiyor)
ON_EK = app.config["URL_ON_EKI"]


def _kok_yonlendir(environ, start_response):
    """127.0.0.1:5000/ adresine gelenleri /miniyuva/ adresine yönlendirir."""
    return redirect(ON_EK + "/")(environ, start_response)


# Uygulamayı /miniyuva altına yerleştir
app.wsgi_app = DispatcherMiddleware(_kok_yonlendir, {ON_EK: app.wsgi_app})

if __name__ == "__main__":
    print(f"\n  Mini Yuva çalışıyor:  http://localhost{ON_EK}/\n")
    app.run(host="127.0.0.1", port=5000, debug=not ARKA_PLAN, use_reloader=True)
    # use_reloader: .py dosyaları değişince sunucu kendini yeniden başlatır (WAMP modunda da).
