<p align="center">
  <img src="branding/logo-master.png" alt="Gaddar" width="160"/>
</p>

<h1 align="center">Gaddar</h1>

<p align="center">
  Android için DPI atlatma ve VPN uygulaması. Engellenen siteleri ve uygulamaları (Discord, YouTube, Telegram vb.) tek dokunuşla açar.
</p>

<p align="center">
  <a href="https://t.me/SanalBest"><b>Telegram kanalımıza katıl: @SanalBest</b></a>
</p>

### Özellikler

- Tek dokunuşla DPI atlatma (VPN izniyle, kök gerektirmez)
- Tam VPN modu ve bölünmüş tünel (uygulama bazlı)
- Yerleşik DNS-over-HTTPS / DNS-over-TLS
- Türkçe ve İngilizce arayüz
- Android TV desteği

### Kurulum

`Releases` sayfasından en son APK'yı indirip telefonunuza kurun. Uygulama, yeni sürümleri aynı depodan otomatik kontrol eder.

### Derleme

```bash
cd android
ANDROID_HOME=<sdk-yolu> ./gradlew assembleDebug
```

### Otomatik güncelleme

`.github/workflows/gaddar-sync-upstream.yml` iş akışı altı saatte bir üst kaynağı çeker, `scripts/gaddar-rebrand.py` ile Gaddar markasına dönüştürür (logo, Telegram kanalı, paket adı) ve yeni bir sürüm yayınlar.

### Lisans

MIT. Ayrıntılar için `LICENSE` dosyasına bakın.
