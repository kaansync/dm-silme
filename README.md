# 🧹 Hedef DM Mesaj Silici

**Yapımcı:** Kaan  
**Versiyon:** v1.0  
**Amaç:** Discord hesabınızdaki belirli bir kullanıcıya gönderdiğiniz özel mesajları (DM) toplu olarak ve hızlıca silmek.

---

## 📌 Özellikler

- ✅ Sadece **sizin gönderdiğiniz** mesajları siler.
- ✅ Hedef kullanıcıyla DM kanalınız yoksa otomatik oluşturup tarar.
- ✅ Kaç mesaj silineceğini siz belirlersiniz (0 = tüm mesajlar).
- ✅ Çoklu thread ile **hızlı silme**.
- ✅ Rate limit (429) koruması – ban yeme riskini azaltır.
- ✅ Renkli ve menülü CMD arayüzü.
- ✅ Token ve kullanıcı ID'si ile kolay kullanım.

---

## ⚠️ Uyarı

Discord'un self-bot kullanımı **Kullanım Şartları'na (ToS) aykırıdır**. Hesabınızın banlanma riski vardır. Bu aracı yalnızca **eğitim amaçlı** veya **kendi sorumluluğunuzda** kullanın. Yapımcı (Kaan) hiçbir sorumluluk kabul etmez.

---

## 🔧 Kurulum

### Gereksinimler

- Python 3.8 veya üzeri
- pip (Python paket yöneticisi)

### Adımlar

1. **Depoyu klonlayın veya betiği indirin.**  
   `dmclear.py` dosyasını bilgisayarınıza kaydedin.

2. **Gerekli kütüphaneleri yükleyin:**  
   ```bash
   pip install colorama pyfiglet requests
Discord token'ınızı edinin:

Discord'u tarayıcıda açın.

F12 ile geliştirici araçlarını açın.

Network sekmesine gidin.

Herhangi bir Discord isteğine tıklayın, Headers kısmında Authorization başlığını bulun. Oradaki uzun karakter dizisi sizin token'ınızdır.

Token'ınızı kimseyle paylaşmayın!

🚀 Başlatma ve Kullanım
Betiği çalıştırın:

bash
python dmclear.py
Ana menüden 1 seçeneği ile token'ınızı girin.
Geçerliyse onay mesajı alırsınız.

2 seçeneği ile silme işlemini başlatın:

Hedef kullanıcı ID'sini girin (Discord'da sağ tık → "ID'yi Kopyala" yoksa ayarlardan geliştirici modunu açın).

Kaç mesaj silmek istediğinizi yazın.
Örn. 50 → son 50 mesajınızı siler.
0 (sıfır) girerseniz → tüm mesaj geçmişinizi silmeye çalışır.

İşlem onayı için E yazıp ENTER'a basın.

Silme işlemi başlayacak, ilerleme anlık olarak gösterilecektir.
Bittiğinde ana menüye dönmek için ENTER'a basın.

📷 Ekran Görüntüsü (Örnek)
text
    ╔══════════════════════════════════════════╗
    ║       RedLineShare - DM Clear / DM Silme  ║
    ╚══════════════════════════════════════════╝
    
 Token: mfa.abcdef... | Kullanıcı ID: 123456789
――――――――――――――――――――――――――――――――――――――――
[1] Token Gir
[2] Hedef Kullanıcı ID'si Gir ve Silme Başlat
[3] Çıkış
(Not: Konsol çıktısında "RedLineShare" ibaresi yerine "Kaan" yazması için kod içindeki pyfiglet satırını "Kaan" olarak değiştirebilirsiniz.)

🛠️ Sorun Giderme
Token geçersiz hatası: Token'ın başında tırnak veya boşluk olmasın. Tamamını kopyaladığınızdan emin olun.

Hedef ID bulunamadı: Kullanıcıyla daha önce hiç mesajlaşmadıysanız DM kanalı oluşmaz. Betik otomatik oluşturmayı dener, başarısız olursa kullanıcı ID'sini kontrol edin.

Rate limit (429) sık sık alınıyorsa: rate_limit_delay değişkenini biraz artırın (örn. 1.0).

📧 İletişim
Yapımcı: Kaan
(Profil veya iletişim bilgisi eklemek isterseniz buraya yazabilirsiniz.)

Unutmayın, bu araç tamamen eğitim amaçlıdır. Kötüye kullanım halinde Discord hesabınız askıya alınabilir
