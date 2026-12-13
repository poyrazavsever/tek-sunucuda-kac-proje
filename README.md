# Tek bir sunucuda kaç proje çalıştırabilirim?

Portföy, ortak sayaç, SQLite not defteri, galeri ve görsel küçültücüyü tek panelden sırayla aç. Beşinci projeden sonra aynı sayaçtan 1, 2, 4 veya 8 ek örnek başlat. Her kart ayrı bir Python sürecidir. Ek sayaçların her biri kendi veritabanına yazar.

## Yerel prova

Python 3.11+ gerekir. Mac’te **Baslat.command** dosyasına çift tıkla. İlk açılış paketleri indirir. Terminalde panel adresini görünce [deney panelini](http://127.0.0.1:4040) aç. Linux’ta proje klasöründe:

```sh
./hazirla.sh
.venv/bin/python panel.py
```

1. **1** ile portföyü başlat, kartına tıklayıp ayrı sekmede aç. **2** ile sayacı ekle. **3** ile not yaz ve kaydettikten sonra sekmeyi yenile.
2. **4** ile galeriyi, **5** ile görsel küçültücüyü aç. İkisi de aynı fotoğrafı kullanır. Küçültücü her istekte fotoğrafı yeniden işler.
3. **+1 → +2 → +4 → +8** düğmeleri toplam ek kopya sayısını belirler. **+8** aşamasında 5 farklı proje ve 8 ek sayaç çalışır. Daha küçük aşama seçilirse fazla süreçler durur.
4. **Durdur** uygulamaları kapatır. Paneli kapatmak için terminalde Control+C kullan. Veriler data altında korunur.

## VPS’te çekim

Deney için ayrılmış Linux makinesine Python 3.11+ ve venv desteği kur. Mac’teki yerel paneli kapat. Mac terminalinde kendi SSH hedefini kullan:

```sh
ssh -o ExitOnForwardFailure=yes -L 4040:127.0.0.1:4040 kullanici@sunucu
```

İlk bağlantıda VPS’te:

```sh
git clone https://github.com/poyrazavsever/tek-sunucuda-kac-proje.git
cd tek-sunucuda-kac-proje
./hazirla.sh
.venv/bin/python panel.py
```

Sonraki bağlantılarda aynı dizinde son komut yeterli. SSH açıkken Mac’te [paneli aç](http://127.0.0.1:4040). Tarayıcıdaki istekler tünelden VPS’e gider. Yönetim yalnızca yerel adrese bağlıdır. Panel bir reverse proxy olarak /p/1/ gibi yolları 18401–18413 aralığındaki ayrı süreçlere yönlendirir. Alan adı gerekmez. RAM, CPU ve disk oranları panelin çalıştığı makinenin tamamına aittir.

## Ölçüm

Mac’te ikinci terminali bu reponun dizininde aç. Python ortamı için bir kez `./hazirla.sh` çalıştır. Bir tur seçtikten sonra hızlı prova için `.venv/bin/python olc.py --prova` kullan. Tam tur için **Olc.command** dosyasına çift tıkla veya `.venv/bin/python olc.py` çalıştır. Ölçüm sürerken aşamayı değiştirme ve kartlarla etkileşme.

- 15 saniye ısınma ve 60 saniye ölçüm. Portföy HTML’i, her sayacın artırılması, not listesinin okunması ve galeri görseli için saniyede bir istek. Küçültücü için on saniyede bir istek.
- Her uygulamada bir saniye içinde doğru cevap oranı en az %95 olmalı. Süreç değişimi turu başarısız kılar. Yavaş istekler ve hatalar toplamda kalır.
- Sonuçlar ölçümü çalıştıran bilgisayarda **data/results** altında JSON olarak kaydedilir. Süreler ağ ve SSH tünelini de kapsar. Bunlar tanımlı işlemlerin süreleridir. Tam tarayıcı yükleme süresi veya eşzamanlı kullanıcı sayısı ölçülmez.
- Başarısızlıkta son başarılı turu ve sorunlu turu tekrarla. Tüm turlar geçerse 13 örnek bu deneyde doğrulanan alt sınırdır.

[Orijinal sayaç](https://github.com/poyrazavsever/sunucu-nedir) · [Fotoğraf kaynağı, SpaceX / DSCOVR, scikit-image rocket](https://scikit-image.org/docs/0.20.x/api/skimage.data.html#skimage.data.rocket)
