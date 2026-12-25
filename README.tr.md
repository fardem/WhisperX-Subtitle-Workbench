# WhisperX Subtitle Workbench

[English](README.md) · [Deutsch](README.de.md) · **Türkçe**

**Sürüm 0.10.0** · [Değişiklikler](CHANGELOG.md)

**Konuşmalardan altyazı** (WhisperX), **şarkıya göre hizalanmış şarkı sözleri** (MMS_FA) ve **transkriptlerin kelime kelime karşılaştırılması** için bir Windows programı. Buna bir **DaVinci Resolve eklentisi** de dahildir. Arayüz Türkçe, İngilizce ve Almanca olarak kullanılabilir.

![Ana pencere](docs/images/main-window.png)

Video veya ses dosyalarını pencereye sürüklersiniz, Workbench `.srt` altyazıları oluşturur. Kuralları cümle sonunda tek kalan kelimeleri, satır sonunda kalan bağlaçları ve fazla uzun altyazıları önler. Boşluk kontrolü metinsiz yüksek sesli yerleri, skor kontrolü sese kötü uyan kelimeleri bulur. Karşılaştırma raporu hangi modelin veya ayarın daha iyi tanıdığını gösterir.

> Ekran görüntüleri İngilizce arayüzü gösterir; *Ayarlar → Genel* altında Türkçeye geçebilirsiniz.

---

## İçindekiler

- [Kurulum (Windows)](#kurulum-windows)
- [Özellikler](#özellikler)
- [Güvenli güncelleme](#güvenli-güncelleme)
- [Kaldırma](#kaldırma)
- [Kullanım](#kullanım)
- [Transkriptleri karşılaştırma](#transkriptleri-karşılaştırma)
- [DaVinci Resolve](#davinci-resolve)
- [Ayarlar](#ayarlar)
- [Arayüz dili ve çeviriler](#arayüz-dili-ve-çeviriler)
- [Komut satırı](#komut-satırı)
- [Sorun giderme](#sorun-giderme)
- [Gereksinimler ve bağımlılıklar](#gereksinimler-ve-bağımlılıklar)
- [Proje yapısı](#proje-yapısı)
- [Lisans ve teşekkür](#lisans-ve-teşekkür)

---

## Kurulum (Windows)

1. **İndirin:** [WhisperX-Subtitle-Workbench.zip](https://github.com/fardem/WhisperX-Subtitle-Workbench/releases/latest/download/WhisperX-Subtitle-Workbench.zip) (en yeni sürüm).
2. **Ayıklayın:** ZIP dosyasına sağ tıklayın → *Tümünü ayıkla*. Çift tıklama ZIP dosyasını yalnızca açar; `install.bat` oradan çalışmaz.
3. Ayıklanan klasörde **`install.bat` dosyasına çift tıklayın**. Dosya internetten geldiği için Windows uyarabilir: *Daha fazla bilgi* → *Yine de çalıştır*.
4. Python eksikse siyah pencere Python 3.13'ün winget ile kurulup kurulmayacağını sorar: `E` ile yanıtlayın. Yönetici hakları gerekmez.
5. Yükleyici penceresi neyi bulduğunu ve ne yapacağını listeler. Mavi düğmeye basmadan önce hiçbir şeyi değiştirmez.

![Yükleyici](docs/images/installer.png)

Yükleyici:
- `C:\WhisperX-Subtitle-Workbench` klasörüne kurar (*Değiştir …* başka bir klasör seçer). İçinde zaten `venv` ile bir Workbench bulunan klasörü olduğu yerde onarır.
- ffmpeg'i ve gerekirse Microsoft Visual C++ Runtime'ı winget ile kurar; her biri listedeki bir işaretten sonra.
- ekran kartı için PyTorch sürümünü seçer: RTX 20xx–50xx ve GTX 16xx için `cu128`, GTX 9xx/10xx ve Titan V için `cu126`, NVIDIA kartı yoksa CPU sürümü. `cu126` için *Hassasiyet*'i `int8`'e, CPU sürümü için *Cihaz*'ı `cpu`'ya ayarlar – yalnızca orada hâlâ varsayılan değer duruyorsa.
- `constraints.txt` içindeki test edilmiş paket sürümlerini kurar.
- masaüstünde ve Başlat menüsünde kısayollar oluşturur, Whisper modelini indirir ve DaVinci Resolve eklentisini kurar – her biri bir işaretten sonra.

Başka bir klasöre kurulumdan sonra ayıklanmış klasöre gerek kalmaz. Kurulum durursa `install.bat`'ı yeniden başlatın: Kaldığı yerden devam eder. Ayrıntılar `install.log` içindedir.

`install.bat` olmadan kurulum için bkz. [El ile kurulum](#el-ile-kurulum).

---

## Özellikler

- **Konuşma → SRT**, WhisperX ile, her kelimenin başlangıcı ve sonuyla.
- **Üç mod:** *Cümle cümle*, *Kelime kelime* ve *Ham* (WhisperX bölümleri).
- **Flickerfree:** DaVinci Resolve'daki altyazı izinde kısa duraklamalarda boş kare olmaz.
- **Her dil için:** ayrı prompt, dolgu kelimeleri, değiştirmeler, kısaltmalar ve isteğe bağlı ayrı bir model.
- **Şarkı sözleri:** var olan bir şarkı metnini satır satır veya kelime kelime sese hizalar.
- **JSON → SRT:** altyazıları yeni bir transkripsiyon olmadan farklı bir düzenle yeniden oluşturur.
- **Boşluk kontrolü:** metinsiz yüksek sesli yerleri listeler.
- **Skor kontrolü:** büyük olasılıkla yanlış tanınmış kelimeleri listeler.
- **Karşılaştırma raporu** (HTML): iki transkript ve bir referanstan, dinlenebilir yerlerle.
- **DaVinci Resolve:** zaman çizelgesini yazıya döker ve altyazıları bir altyazı izine koyar.
- **Kurulum, güncelleme ve kaldırma** çift tıklamayla; ayrıca her başlatmada bir sistem kontrolü.
- **Arayüz** Türkçe, İngilizce ve Almanca; başka bir dil tek bir JSON dosyasıdır.

---

## Güvenli güncelleme

**install.bat ile:** *Ayarlar → Genel → Güncellemeleri ara …* GitHub'a yeni bir sürüm sorar; Workbench kapanır ve `install.bat` devralır. Ya da yeni ZIP dosyasını indirin, ayıklayın ve içindeki `install.bat`'ı başlatın: Kurulu Workbench'i bulur. Yükleyici bir şeyi değiştirmeden önce hangi paketleri güncelleyeceğini veya geri alacağını listeler. Eski sürümün program dosyaları `update-backup\` içinde kalır; güncelleme başarısız olursa *Eski sürümü geri yükle* onları geri getirir. `whisper_tool.ini` asla değiştirilmez.

Workbench başlangıçta GitHub'a günde en fazla bir kez yeni bir sürüm sorar ve bunu günlükte belirtir; *Ayarlar → Genel* bunu kapatır.

**Git klonu:** Workbench'i kapatın ve `git pull` çalıştırın. `install.bat` bir klonun üzerine yazmaz. `requirements.txt` veya `constraints.txt` değiştiyse klasördeki `install.bat`'ı başlatın; paketleri uyarlar.

**Python paketleri, el ile:** Önce Workbench'i kapatın ve `venv` klasörünü `venv-backup` olarak kopyalayın. Geri almak için adını yeniden değiştirin; kopya yalnızca orijinal yolunda çalışır. Sonra bir deneme çalıştırması yapın, hiçbir şey kurmaz:

```bash
venv\Scripts\python.exe -m pip install --dry-run -U whisperx
```

Çıktıda “Would install” altında `torch`, `torchaudio`, `torchvision`, `torchcodec` veya `ctranslate2` görünüyorsa iptal edin: Bu güncelleme test edilmiş kombinasyonun paketlerini değiştirirdi.

---

## Kaldırma

Workbench klasöründeki `uninstall.bat`'ı başlatın veya *Ayarlar → Uygulamalar → WhisperX Subtitle Workbench → Kaldır*. Bir pencere neyin kaldırılacağını listeler, her grup işareti ve boyutuyla: Python ortamı, program dosyaları, kendi modelleriniz, son aktarımların SRT'leri, eklenti ve indirilmiş modeller.

`whisper_tool.ini`, `whisper_tool.ini.bak` ve Workbench'e ait olmayan tüm dosyalar kalır; Python, ffmpeg ve sürücüler de. Rapor neyin kaldığını belirtir ve `uninstall_report.txt` olarak kaydedilir.

---

## Kullanım

| Sürüklediğiniz … | Workbench'in yaptığı … | Sonuç |
|---|---|---|
| bir video veya ses dosyası (`.mp4 .mkv .mov .mxf .mts .mp3 .wav .m4a .aif …`) | WhisperX ile transkripsiyon | `<name>.srt` |
| yanında `<name>.lyric.txt` olan bir medya dosyası | şarkı sözü hizalama: her şarkı satırı için bir altyazı, *Kelime kelime* modunda her kelime için bir altyazı | `<name>.lyric.srt` |
| bir WhisperX `.json` dosyası (*JSON'u sakla* ile kaydedilmiş) | yalnızca altyazıları yeniden oluşturur | `<name>.srt` |
| bir klasör | içindeki tüm medya dosyaları | |
| bir DaVinci Resolve işinin WAV dosyası – eklenti Workbench'i bununla başlatır | yazıya dökme, ardından **→ DaVinci'ye aktar** | altyazılar Resolve'da bir altyazı izinde |

Dosyaları masaüstü kısayolunun veya `Whisper_Tool.bat` dosyasının üzerine de sürükleyebilirsiniz. Bunlar bir geri sayımdan sonra başlar; pencereye sürüklediğiniz dosyalar *Başlat*'ı bekler. Fareyi bir öğenin üzerinde tutarsanız bir açıklama görünür.

- **Başlat** seçili dosyaları işler. Seçim yoksa henüz bitmemiş tüm dosyaları işler. Hepsi bittiyse hepsini yeniden işler, örn. farklı bir düzenle. Yeni dosyalar seçimi kaldırır. Bir çalışma sırasında seçenekler kilitlidir ve bilgisayar bekleme moduna geçmez.
- **Var olan bir SRT** yenisinden farklıysa `<name>.srt.<tarih-saat>.bak` olarak saklanır. Metin vermeyen bir çalışma onu değiştirmez. Klasöre yazılamıyorsa SRT, Workbench klasörüne kaydedilir; günlük yolu belirtir.
- **Modlar:**
  - *Cümle cümle*, *Karakter* ve *Satır* sınırları içinde tam cümleler oluşturur. `Dr. Ayşe` veya `6. Kasım` gibi kısaltmalar ve tarihler bir arada kalır.
  - *Kelime kelime* her kelime için bir altyazı verir, örn. karaoke efektleri için.
  - *Ham* WhisperX bölümlerini korur ve yalnızca gerçek bir duraklamada böler.
- **Dil:** *Otomatik*, dili her dosya için ilk 30 saniyeye göre algılar. Sabit bir dil daha güvenilirdir; kayıt müzikle veya bir girişle başlıyorsa onu seçin.
- **Prompt:** Whisper'a nadir isimleri istenen yazımla veren kısa bir ipucu, sesin dilinde. Varsayılan olarak boştur. Yalnızca isimler yanlış yazılıyorsa kullanın, çünkü bir prompt ile Whisper bütün cümleleri atlayabilir. Her dilin prompt'unu *Ayarlar → Diller* altında ayarlarsınız.
- **Şarkı sözü dosyası:** her satıra bir şarkı satırı, UTF-8. `[Chorus]` gibi yalnızca köşeli parantezden oluşan satırlar atlanır. 20 dakikadan uzun kayıtlar ekran kartında 30 saniyelik bölümler halinde hesaplanır; sonrasında zamanları kontrol edin.
- **Boşluk kontrolü:** Metinsiz yüksek sesli yerleri olan dosyalar “⚠ boşluk” durumunu alır. Günlük bu yerleri listeler, `<name>.bosluklar.srt` onları altyazı olarak içerir. Her yere atlamak için dosyayı VLC'de veya Subtitle Edit'te ikinci altyazı izi olarak yükleyin.
- **Skor kontrolü** (*Ayarlar → Konuşma algılama*): Her kelimenin sese ne kadar iyi uyduğunu gösteren 0 ile 1 arasında bir skoru vardır. Eşiğin (öneri 0,40) altındaki kelimeler günlükte ve `<name>.belirsiz.srt` içinde yer alır. Adlar ve yabancı kelimeler doğru olsalar bile çoğu zaman bunun altındadır.
- **Bitince bilgisayarı kapat** son dosyadan sonra bilgisayarı kapatır. Önce bir pencere 60 saniye geri sayar. *İptal*, işareti kaldırmak veya yeni bir dosya bunu durdurur. Listede DaVinci Resolve'dan bir iş varken kullanılamaz.

---

## Transkriptleri karşılaştırma

Dosya listesindeki **Karşılaştır …** ile modelleri ve ayarları test edersiniz. Yalnızca düz metin sayılır; zaman damgaları ve satır sonları yok sayılır.

![Karşılaştırma penceresi](docs/images/compare-dialog.png)

| Dosyalar | Ne öğrenirsiniz |
|---|---|
| **A + B** | İki transkriptin nerede farklı olduğunu, örn. iki model, beam veya prompt |
| **A + referans** | A'nın tüm hatalarını. Referans, elle düzeltilmiş bir SRT'dir; 5–10 düzeltilmiş dakika yeterlidir |
| **A + B + referans** | Her farkta kimin haklı olduğunu, iki dosyanın hata oranını, ortak hataları ve değiştirme önerilerini |

Renkler her yerde aynıdır: **A mavi, B mor, referans yeşil (doğru)**. *eksik*, bir dosyada hiçbir şey olmayan yeri işaretler.

![Karşılaştırma raporu](docs/images/report-overview.png)

![Kararlarla farklar](docs/images/report-differences.png)

Rapor ayrıca şunları içerir:
- **Zaman:** tipik sapma ve art arda birkaç kelimenin 1 sn'den fazla saptığı bölümler. Referansın tamamı 5 saniyeden fazla kaymışsa, örn. başlangıç zaman kodu yüzünden, bu kayma çıkarılır ve belirtilir.
- **İkisinde de hata:** yalnızca bir prompt'un veya bir değiştirmenin düzeltebileceği hatalar.
- **Değiştirme önerileri:** kopyalama düğmeli `yanlış = doğru` satırları, *Ayarlar → Diller → Değiştirmeler* için hazır.
- **Yalnızca yazım:** noktalama veya büyük/küçük harf farkları; hata sayılmaz.
- **Tam metin:** tüm farkları işaretlenmiş metnin tamamı.

**Dinle:** Video veya sesi de verirseniz rapordaki her zaman tıklanabilir olur ve yeri 1,5 sn önceden çalar. Video için Workbench raporun yanına küçük bir ses izi koyar (`<video>.mp4.karsilastirma.m4a`). Raporu ve ses dosyasını birlikte tutun.

İpucu: *Konuşma uzantısı* değerini `.{model}.srt` yapın (*Ayarlar → Ses ve çıktı*). O zaman her model kendi SRT'sini yazar.

Rapor, sisteminizin açık veya koyu moduna uyar:

![Koyu mod](docs/images/report-dark.png)

---

## DaVinci Resolve

Bir eklenti Workbench'i **DaVinci Resolve Studio** ile bağlar: Resolve zaman çizelgesinin sesini render eder, Workbench yazıya döker ve altyazılar **yerel bir altyazı izine** geri gelir. Altyazıları Resolve'da düzeltir ve biçimlendirirsiniz.

### Eklentiyi kurma

1. Workbench'te: *Ayarlar → DaVinci Resolve → Eklentiyi kur / güncelle*. Bu, `WhisperX_Subtitles.lua` dosyasını `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\` klasörüne yazar.
2. Resolve'da: *Workspace → Scripts → WhisperX_Subtitles*. Orada görünmüyorsa Resolve'u bir kez yeniden başlatın.

Workbench'i güncelledikten, klasörünü taşıdıktan veya arayüz dilini değiştirdikten sonra eklentiyi yeniden kurun. Eklenti eskiyse Workbench açılışta sorar.

![Ayarlar – DaVinci Resolve](docs/images/settings-resolve.png)

> Workbench'in yolu yalnızca düz ASCII karakterler içerebilir, örn. `C:\WhisperX-Subtitle-Workbench` – ü, ş, ğ gibi harfler olmadan. Windows'ta Resolve'un Lua'sı başka yollardaki dosyaları açamaz; yükleyici bu durumda kurmak yerine bunu bildirir.

### İş akışı

1. **Eklentiyi başlatın**, zaman çizelgesi açıkken. Yalnızca bir bölüm yazıya dökülecekse In ve Out koyun. Dili, modu ve düzeni seçin ve **Yazıya dök** düğmesine basın. Eklenti bu seçimleri hatırlar; prompt ve altyazı kuralları Workbench'in ayarlarından gelir.
2. **Eklenti** zaman çizelgesinin ana miksini WAV olarak Workbench'in `resolve_temp\<iş>\` klasörüne **render eder**. Sonrasında sayfa, Deliver ayarları ve In/Out işaretleri eskisi gibidir. Ardından Workbench'i başlatır veya işi açık olan pencereye verir.
3. **Workbench** işi kendi geri sayımından sonra **yazıya döker** (*Ayarlar → DaVinci Resolve*, varsayılan 10 saniye). Eklenti penceresi ilerlemeyi gösterir. Oradaki *İptal* işi Workbench'te de durdurur.
4. **Altyazıları kontrol edin** ve **→ DaVinci'ye aktar** düğmesine basın. SRT `resolve_temp\<ZamanÇizelgesi>_<DİL>_<tarih-saat>.srt` olarak kaydedilir; klasör son 10 aktarımın SRT'lerini saklar. Ayarlarda otomatik aktarımı açabilirsiniz.
5. **Eklenti** SRT'yi *WhisperX* bin'ine **aktarır** ve ilk boş altyazı izine veya yeni bir ize koyar, örn. `WhisperX DE` adıyla. Uyarısız bir aktarımdan sonra eklenti penceresi 10 saniye içinde kapanır.
6. **Kontrol izleri** düzeltmeye yardım eder (*Ayarlar → DaVinci Resolve → Analiz*): **WhisperX boşluklar** metinsiz yüksek sesli yerleri, **WhisperX çok hızlı** saniyede 17 karakterden fazla olan altyazıları, **WhisperX belirsiz** skor kontrolünün kelimelerini işaretler. Bir iz yalnızca gösterilecek bir şey varsa eklenir. Sonra izleri silin.

![Workbench'te aktarılmaya hazır bir DaVinci Resolve işi](docs/images/resolve-job.png)

Workbench'i kapatırsanız veya bir işi aktarmadan önce listeden kaldırırsanız size sorar. Sonrasında eklenti hangi dosyayla devam edebileceğinizi belirtir. Bir iş beklerken eklenti de kapanmadan önce sorar.

Eklentideki **SRT içe aktar …** herhangi bir SRT'yi bir altyazı izine koyar, örn. bir çeviriyi veya düzeltilmiş bir dosyayı. İz adının dili dosya adından alınır (`…_EN.srt`), yoksa eklenti sorar.

Her adım *Workspace → Console* altında `[WhisperX]` ile başlayan satırlarda yer alır.

### Zaman çizelgesinden şarkı sözleri

Eklenti penceresinde **Mod** olarak **Şarkı sözü – satırlar** veya **Şarkı sözü – kelime kelime** seçin. Workbench o zaman aralıktaki şarkıların sözlerini hizalar; hiçbir şey render edilmez.

- Kaynak dosyasının yanında `<name>.lyric.txt` bulunan klip sayılır, örn. `D:\Muzik\Sarki.wav` ve `D:\Muzik\Sarki.lyric.txt`. Diğer klipler, devre dışı klipler ve devre dışı ses izleri dışarıda kalır.
- Workbench kaynak dosyanın tamamını hizalar. Bu yüzden kısaltılmış bir klip, parçalara bölünmüş bir klip ve In/Out doğru zamanları alır. Aynı yerde iki izde duran aynı şarkı bir kez sayılır.
- Hızı değiştirilmiş bir klip (örn. %110) dönüştürülür. Speed ramp varsa zamanlar tutmaz.
- *Ayarlar → Altyazılar → 3 · Şarkı sözleri* altındaki kurallar geçerlidir.
- Aralıktaki hiçbir klibin şarkı sözü dosyası yoksa iş, kontrol edilen kaynak dosyaları belirten bir hatayla durur.

### Bilinen sınırlar

- Eklenti DaVinci Resolve **Studio** gerektirir; ücretsiz sürüm betiklerin pencerelerini ve dosya erişimini engeller. Windows'ta 21.1.2, 21.2.0.5 ve 21.2.0.6 ile test edildi.
- Resolve'da yalnızca bir altyazı izi etkin olabilir. İçe aktarmadan sonra bu yeni izdir; kilitli bir iz atlanır.
- Altyazılar zaman çizelgesinin başına göre yerleştirilir. Eklenti ilk altyazının konumunu karşılaştırır ve bir sapmayı bildirir.
- *Yazıya dök*'ten önce oynatmayı durdurun; oynatma sırasında sayfa değişirse Resolve takılabilir. İçe aktarma, oynatma durana kadar bekler.
- `resolve_temp\` içindeki bir SRT son 10 dosyanın en eskisi olarak silindiyse medya havuzundaki öğesi çevrimdışıdır. Zaman çizelgesindeki altyazılar kalır.
- Bir Resolve güncellemesinden sonra `resolve/tools/` içindeki betikler Resolve'un SRT'leri, render ayarlarını ve ses kliplerini nasıl işlediğini kontrol eder.

---

## Ayarlar

- **Ana pencere:** dil, mod, düzen, ses filtresi ve prompt. *Varsayılan olarak kaydet* bunları INI'ye yazar.
- **Ayarlar …** yedi sekmeden oluşur. *Kaydet* yalnızca değişen değerleri `whisper_tool.ini` dosyasına yazar, önce bir `.bak` yedeği oluşturur ve tüm açıklamaları korur. Değişiklikler pencereyi kapatmadan bir sonraki başlatmada geçerli olur.
- `whisper_tool.ini` dosyasını elle de düzenleyebilirsiniz. Her değerin açıklaması vardır; şablon `whisper_tool.example.ini` dosyasıdır. Okunamayan bir satır atlanır ve günlük numarasını belirtir.

*Ayarlar → Altyazılar* üç bölümden oluşur: **1 · Bölme** – hangi kelimeler birlikte bir altyazıya girer, **2 · Duraklamalar** – bir altyazı ekranda ne kadar kalır, **3 · Şarkı sözleri** – şarkı satırları için ayrı kurallar.

![Ayarlar – Altyazılar](docs/images/settings-subtitles.png)

---

## Arayüz dili ve çeviriler

Arayüz, günlük ve karşılaştırma raporu **Türkçe, İngilizce ve Almanca** olarak kullanılabilir.

![Ayarlar – Genel](docs/images/settings-general.png)

*Ayarlar → Genel → Arayüz dili* bunu değiştirir. “Windows gibi”, bir dil dosyası varsa sistem dilini, yoksa İngilizceyi kullanır. INI'de: `[System] ui_language = auto | en | de | tr`.

**Dil ekleme:**
1. `lang/en.json` dosyasını `lang/<kod>.json` olarak kopyalayın, örn. `lang/fr.json`.
2. Değerleri çevirin ve `"_meta" → "name"` alanını ayarlayın. `{n}` ve `{path}` gibi yer tutucuları değiştirmeyin.
3. Workbench'i yeniden başlatın. Yeni dil listede otomatik olarak görünür.

Eksik girdiler İngilizce görünür. Yeni dillerle pull request'ler memnuniyetle karşılanır.

---

## Komut satırı

Pencere olmadan, örn. zamanlanmış bir görev için. Seçenekler INI'deki `[Menu]` bölümünden gelir; klasörlere izin verilir. Bir hatadan sonra dönüş değeri 1'dir:

```bash
venv\Scripts\python.exe whisper_tool.py --nogui dosya1.mp4 D:\Videolar
```

Pencere olmadan bir karşılaştırma raporu:

```bash
venv\Scripts\python.exe wt_compare.py A.srt B.srt referans.srt --media video.mp4
```

```bash
venv\Scripts\python.exe wt_compare.py A.srt --ref referans.srt --lang tr
```

---

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| `install.bat`: “Windows bilgisayarınızı korudu” | *Daha fazla bilgi* → *Yine de çalıştır*. Yükleyici dosyalardan internet işaretini kaldırır; sonrasında uyarı tekrar gelmez |
| Kurulum durdu | `install.bat`'ı yeniden başlatın; devam eder. Ayrıntılar `install.log` içindedir |
| Yükleyici, test edilenden daha yeni paketler bildiriyor | *Uyarla (önerilen)* onları test edilmiş sürümlere geri alır |
| Workbench başlamıyor | Bir mesaj kutusu nedeni gösterir. Aynı metin `whisper_tool_error.log` içindedir |
| Sistem kontrolünde bir satır kırmızı | Eksik parçayı ve etkilenen işlevi belirtir. Bkz. [Sık görülen kurulum hataları](#sık-görülen-kurulum-hataları) |
| “torch, CUDA'sız bir sürüm” | torch PyPI'dan gelmiş. `install.bat`'ı başlatın: torch'u ekran kartınız için olan sürümle değiştirir. El ile: el ile kurulumun 4. adımı |
| Ekran kartı belleği yetmiyor | Diğer programları kapatın veya Batch değerini düşürün (*Ayarlar → Whisper*) |
| Metin eksik | Boşluk kontrolüne bakın. Prompt'u *yok* yapın, sonra *Onset*'i düşürün veya *silero*'yu deneyin (*Ayarlar → Konuşma algılama*) |
| Altyazılarda yanlış kelimeler | Skor kontrolünü açın ve bildirilen yerleri dinleyin. Tekrarlayan hataları bir değiştirme ile düzeltin (*Ayarlar → Diller*) |
| Skor kontrolü doğru olan birçok adı işaretliyor | Eşiği düşürün, örn. 0,30'a |
| Tüm dosya için yanlış dil | *Otomatik* yerine dili belirleyin |
| Prompt kelimeleri sessizlikte veya müzikte çıkıyor | Prompt'u kısaltın veya bu dosya için *yok*'u seçin |
| Eklenti *Workspace → Scripts* altında yok | Resolve'u bir kez yeniden başlatın; olmazsa eklentiyi *Ayarlar → DaVinci Resolve* altında yeniden kurun |
| Eklenti Workbench'in bulunamadığını söylüyor | Workbench klasörü taşınmış: eklentiyi yeniden kurun |
| Altyazılar Resolve'da yanlış yerde | *Workspace → Console* altındaki çıktıyı gönderin (`[WhisperX]` ile başlayan satırlar) |
| Pencereye sürükle-bırak çalışmıyor | *Ayarlar → Genel → Sürükle-bırak → Etkinleştir …*, sonra pencereyi yeniden başlatın. Masaüstü kısayolunun üzerine sürüklemek her zaman çalışır |

---

## Gereksinimler ve bağımlılıklar

`install.bat` bu bölümdeki her şeyi yapar. Bu bölüme el ile kurulum ve paketlerdeki değişiklikler için ihtiyacınız olur.

### Neye ihtiyacınız var

| Ne | Test edilen | Not |
|---|---|---|
| Windows | Windows 10/11, 64 bit | Arm üzerinde Windows desteklenmez |
| NVIDIA ekran kartı | RTX 5080 (16 GB) | `large-v3` için 8 GB veya daha fazlası önerilir. GTX 10xx ve daha eskileri başka bir PyTorch derlemesi gerektirir (4. adım). CPU ile de çalışır ama çok yavaştır |
| NVIDIA sürücüsü | R570 veya daha yeni | Yalnızca sürücü; CUDA araç seti gerekmez |
| Python | **3.13** (izin verilen: 3.10–3.13) | python.org'dan, “tcl/tk and IDLE” (Tkinter) ile. WhisperX 3.8, 3.14 ile çalışmaz |
| ffmpeg | 6.x – 9.x | Ayrı bir program, örn. `winget install Gyan.FFmpeg` |
| İnternet | – | Modelleri indirmek için, her modelin ve her dilin ilk kullanımında: Whisper (~3 GB), her dil için bir hizalama modeli, şarkı sözleri için MMS_FA (~1,2 GB) |

Hugging Face token'ı gerekmez.

### Test edilmiş paket kombinasyonu

Paketler birbirlerinin tam sürümlerini ister. Tam liste `constraints.txt` içindedir.

| Paket | Sürüm | Neye bağlı |
|---|---|---|
| `torch` | **2.8.0+cu128** | PyTorch dizininden; PyPI'da Windows için yalnızca CPU sürümü vardır |
| `torchaudio`, `torchvision` | **2.8.0+cu128**, 0.23.0 | torch ile aynı derleme |
| `torchcodec` | 0.7.0 | WhisperX `<0.8`, pyannote-audio `≥0.7` ister |
| `whisperx` | **3.8.6** | `torch~=2.8.0` ister |
| `faster-whisper`, `ctranslate2` | 1.2.1, 4.8.5 | ctranslate2, 4.5'ten itibaren torch 2.8'in cuDNN 9'unu kullanır |
| `pyannote-audio` | 4.0.7 | Konuşma algılama (VAD) |
| `numpy` | ≥ 2.1 | `numpy<2` isteyen paketler başka bir venv gerektirir |
| `uroman` | 1.3.1.1 | Yalnızca şarkı sözleri için |
| `tkinterdnd2` | 0.7.0, isteğe bağlı | Pencereye sürükle-bırak |

### Sık görülen kurulum hataları

| Belirti | Çözüm |
|---|---|
| Sistem kontrolü: “torch, CUDA'sız bir sürüm” | Başka bir paket torch'u PyPI'dan almış. torch'u PyTorch dizininden kurun (4. adım) |
| torchaudio'da `DLL load failed`, `WinError 127` | torch ve torchaudio farklı sürümlerde: ikisini birlikte yeniden kurun (4. adım) |
| `Could not locate cudnn_ops_infer64_8.dll` | ctranslate2 4.5'ten eski: 4.8.5'i kurun |
| `no kernel image is available for execution on the device` | Ekran kartı için yanlış derleme: RTX 50xx `cu128`, GTX 10xx ve daha eskileri `cu126` gerektirir (4. adım) |
| Başka bir yapay zekâ programı kurulduktan sonra çeşitli hatalar | Diğer programlara kendi venv'lerini verin |
| “Tkinter eksik” | Python kurulum programı → Modify → “tcl/tk and IDLE” |

### El ile kurulum

Tüm komutlar `cmd.exe` içindir. `venv` **içinde** olduğu sürece her klasör olur.

**1. Python 3.13'ü kurun**, [python.org](https://www.python.org/downloads/windows/) adresinden (*Windows installer (64-bit)*). “tcl/tk and IDLE” seçili kalsın. “Add python.exe to PATH” gerekmez.

**2. ffmpeg'i kurun**, ardından **yeni** bir `cmd` penceresi açın:

```bash
winget install Gyan.FFmpeg
```

Ayıklanmış bir derleme de olur: içindeki `ffmpeg.exe` yolunu *Ayarlar → Ses ve çıktı* altına girin.

**3. Workbench'i alın**, git ile veya bu klasöre ayıklanmış ZIP olarak:

```bash
git clone https://github.com/fardem/WhisperX-Subtitle-Workbench C:\WhisperX-Subtitle-Workbench
```

**4. venv'i oluşturun ve CUDA'lı PyTorch'u kurun.** Bu adım diğer tüm paketlerden önce gelir. `nvidia-smi` sürücü sürümünü gösterir; 570 veya üstü olmalıdır:

```bash
nvidia-smi
```

```bash
cd /d C:\WhisperX-Subtitle-Workbench
```

```bash
py -3.13 -m venv venv
```

```bash
venv\Scripts\python.exe -m pip install --upgrade pip
```

```bash
venv\Scripts\python.exe -m pip install torch==2.8.0 torchaudio==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128
```

> GTX 10xx, GTX 9xx ve Titan V için komutun sonuna `cu128` yerine `cu126` yazın ve *Ayarlar → Whisper → Hassasiyet* değerini `int8` veya `float32` yapın. Yalnızca RTX 5080 üzerinde `cu128` test edildi.

**5. WhisperX'i ve gerisini kurun**, test edilmiş sürümlerle:

```bash
venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints.txt
```

**6. Kurulumu kontrol edin.** Beklenen çıktı `2.8.0+cu128 12.8 True` (`cu126` ile: `2.8.0+cu126 12.6 True`); `pip check` çakışma bulmaz:

```bash
venv\Scripts\python.exe -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

```bash
venv\Scripts\python.exe -m pip check
```

**7. İsteğe bağlı: pencereye sürükle-bırak**, daha sonra *Ayarlar → Genel* altında da kurulabilir:

```bash
venv\Scripts\python.exe -m pip install --no-deps tkinterdnd2==0.7.0
```

**8. Başlatın:** `Whisper_Tool.bat`. İlk başlatma `whisper_tool.ini` dosyasını oluşturur ve sistem kontrolünü çalıştırır. Masaüstü kısayolu için: `Whisper_Tool.bat` üzerinde sağ tık → *Kısayol oluştur*.

### Mevcut bir WhisperX venv'ini kullanma

Bu deponun dosyalarını `venv` klasörünün bulunduğu klasöre kopyalayın, örn. `C:\WhisperX`, bir alt klasöre değil. Hiçbir şey kurulmaz.

> **Bu venv'de `pip install` çalıştırmayın, özellikle de `requirements.txt` ile.** Orada 2.8.x dışında bir torch kuruluysa pip onu PyPI'daki CPU sürümüyle değiştirir ve mevcut WhisperX'iniz artık çalışmaz. Sistem kontrolü WhisperX'i çok eski olarak bildirirse Workbench'i kendi venv'i olan yeni bir klasöre kurun.

---

## Proje yapısı

| Dosya | Görevi |
|---|---|
| `Whisper_Tool.bat` | Başlatıcı: çift tıklayın veya dosyaları üzerine sürükleyin |
| `install.bat`, `uninstall.bat` | Kurulum, onarım, güncelleme ve kaldırma |
| `whisper_tool.ini` | Ayarlarınız, `whisper_tool.example.ini` dosyasından oluşturulur |
| `whisper_tool.py` | Arayüz, ayarlar, konsol modu |
| `wt_core.py` | Transkripsiyon, şarkı sözü hizalama, altyazı kuralları, kontroller |
| `wt_compare.py` | Karşılaştırma ve HTML raporu |
| `wt_resolve.py`, `resolve/WhisperX_Subtitles.lua` | DaVinci Resolve bağlantısı ve eklenti |
| `resolve/tools/` | Yeni Resolve sürümleri için test betikleri |
| `wt_i18n.py`, `lang/*.json` | Tüm dillerdeki metinler |
| `wt_setup.py`, `wt_setup_ui.py` | Yükleyici: mantık ve pencere |
| `wt_version.py`, `wt_files.txt` | Sürüm numarası, program dosyalarının listesi |
| `requirements.txt`, `constraints.txt` | Test edilmiş paket sürümleri |
| `tests/`, `tools/`, `CLAUDE.md` | Testler (pytest; eklentinin testleri `lupa` gerektirir), yardımcı betikler, metin ve yorum kuralları |
| `resolve_temp/`, `update-backup/`, `install.log` | Kullanım sırasında oluşur: DaVinci işleri, güncellemeden sonra eski sürüm, yükleyicinin günlüğü |

---

## Lisans ve teşekkür

[MIT Lisansı](LICENSE) © 2026 fardem

Workbench başkalarının emeği üzerine kuruludur:
- [WhisperX](https://github.com/m-bain/whisperX)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) ve [CTranslate2](https://github.com/OpenNMT/CTranslate2)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [pyannote.audio](https://github.com/pyannote/pyannote-audio)
- [PyTorch / torchaudio](https://pytorch.org/), MMS_FA zorlamalı hizalama hattı dahil
- [uroman](https://github.com/isi-nlp/uroman)
- [AutoSubs](https://github.com/tmoroney/auto-subs) (MIT) – Resolve'dan ses dışa aktarımı, eklentinin render bölümüne örnek oldu (kendi kodumuz)
- [FFmpeg](https://ffmpeg.org/)

Bu paketler için kendi lisansları geçerlidir. Ekran görüntüleri uydurma demo içerik gösterir.
