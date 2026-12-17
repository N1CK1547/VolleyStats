# VolleyStats

[English](README.en.md) | Türkçe | [Русский](README.md)

Okul takımları ve bütçesi sınırlı kulüpler için ücretsiz voleybol skorlama ve maç istatistiği uygulaması. Skoru ve kadroları takip edin, oyuncu hareketlerini kaydedin, istatistikleri inceleyin ve veri girişi sırasında maç videosunu izleyin.

## Windows kurulumu

`VolleyStats-Setup-1.0.0.exe` dosyasını [Sürümler](https://github.com/N1CK1547/VolleyStats/releases/latest) bölümünden indirin. Video için FFmpeg gerekir; yükleyici winget ile kurulum seçeneği sunar. FFmpeg'i ayrıca kurup PATH'e ekleyebilir veya `ffmpeg.exe` dosyasını uygulamanın yanına koyabilirsiniz.

Yükleyiciyi oluşturmak için Inno Setup 6 ve `requirements.txt` içindeki bağımlılıkları kurun, ardından `powershell -ExecutionPolicy Bypass -File installer/build.ps1` komutunu çalıştırın.

## Kaynak koddan çalıştırma

Python 3 ve arayüz için Tk gerekir. Çalıştırılabilir dosyayı oluşturmak için Windows gerekir. Proje klasöründe PowerShell ile:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe volley_scout_improved.py
```

Windows uygulamasını oluşturmak için:

```powershell
.\.venv\Scripts\python.exe build_capture.py
```

Çalıştırılabilir dosya proje klasöründe oluşur. Derleme, bağımlılıkları ve FFmpeg'i içerir. İkili dosyayı dağıtmadan önce bunların dağıtım koşullarını inceleyin.

## Video

Bir maç açıp “Kaynak…” seçeneğini seçin. Doğrudan IP kamera akış adresini girin, yerel OBS kaynağını kullanın veya deneme için bir video dosyası seçin. Kamera yönetim sayfası yerine RTSP veya HTTP(S) akış adresi gerekir. OBS için önce uygulamada alıcıyı ayarlayın, ardından penceredeki yönergelere göre OBS'den yayını başlatın.

Veri girişi sırasında videoyu izleyebilir ve diske kaydedebilirsiniz. Yerel ağ yayını açıldığında bir izleme bağlantısı oluşturulur. Ağ erişimi varsayılan olarak kapalıdır. Bağlantıyı yalnızca güvendiğiniz kişilerle paylaşın: bağlantıya ve ağ erişimine sahip herkes oturum bitene kadar yayını izleyebilir.

## Dosya biçimleri

Uygulama Data Volley maçlarını `.dvw` biçiminde içe ve dışa aktarır, VolleyStation `.vsm` dosyalarını okur. Bazı biçim uzantılarının uyumluluğu dosyayı oluşturan yazılım sürümüne bağlı olabilir. Maç dosyalarını paylaşmadan önce yedekleyin.

## Gizlilik

Maç verileri ve kayıtlar kullanıcının seçtiği dosyalara yerel olarak kaydedilir. Kaynak kodda yerleşik bir analiz hizmeti veya istatistikleri geliştiriciye gönderen bir mekanizma yoktur. Kamera bağlantıları, OBS ve isteğe bağlı yayın ağı kullanır. Ağdaki cihazlar bağlantıları görebilir; yerel süreçler kamera adresini FFmpeg'in komut satırı bağımsız değişkenlerinde görebilir.

Katılımcıların izni olmadan kayıtları, maç dosyalarını, günlükleri veya yayın bağlantılarını yayımlamayın. `capture.log` dosyası kaydın yanında oluşturulur. Kaynak adresleri filtrelenir, ancak günlüğü paylaşmadan önce kontrol edin.

Yayımlamadan önce Git geçmişini ve commit yazarı bilgilerini inceleyin. Bir takma ad ve GitHub hesap ayarlarındaki `noreply` e-posta adresini kullanabilirsiniz. GitHub bağlantı verilerini alır; herkese açık depolar ve commit bilgileri başkaları tarafından görülebilir.

## Kontroller

Entegrasyon kontrolleri FFmpeg ile sentetik video oluşturur. Arayüz kontrolleri grafik masaüstü gerektirir:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

## Lisanslar

Proje kaynak kodu MIT Lisansı ile dağıtılır. Oynatıcı, Apache License 2.0 kapsamında hls.js kullanır; lisans metni `video_assets/HLS-LICENSE.txt` dosyasındadır. Python bağımlılıklarının ve FFmpeg'in kendi lisans koşulları vardır.
