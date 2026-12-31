// capcut_yukle.js — CapCut Video Studio'ya yerel ilk kare yükleme (1e/1f/1g'de kullanılan yol, 2026-12-17)
// Kullanım (flow-operatoru):
//  1) javascript_tool ile BU DOSYANIN İÇERİĞİNİ sayfada bir kez çalıştır (window.__ccYukle kurulur).
//  2) file_upload ile dosyayı sayfadaki herhangi bir <input type=file>'a koy  ->  window.__ccYukle.yakala() File'ı saklar.
//  3) "Import > Upload from device" tıkla: CapCut input.click() çağırınca dosya seçme penceresi AÇILMAZ,
//     saklanan File DataTransfer ile o input'a verilir ve 'change' olayı atılır.
//  4) GÖNDER'DEN ÖNCE: ek küçük resmi sohbet kutusunda ekran görüntüsüyle doğrula (1f'de 15 kredi bu yüzden gitti).
// Gönderimi her zaman Studio sekmesinden yap (1g'de ana sayfadan gönderim iki kez tutmadı).
// Bu betik CapCut arayüzü değişirse bozulabilir: çalışan düzeltilmiş hali BU DOSYAYA geri yaz.
(() => {
  if (window.__ccYukle) return 'zaten kurulu';
  const st = { file: null };
  window.__ccYukle = {
    // file_upload'tan sonra çağır: sayfadaki dolu input'tan File'ı alır
    yakala() {
      for (const i of document.querySelectorAll('input[type=file]')) {
        if (i.files && i.files.length) { st.file = i.files[0]; return 'saklandı: ' + st.file.name + ' ' + st.file.size; }
      }
      return 'dosya bulunamadı';
    },
    durum() { return st.file ? st.file.name : 'boş'; },
  };
  const asil = HTMLInputElement.prototype.click;
  HTMLInputElement.prototype.click = function () {
    if (this.type === 'file' && st.file) {
      const dt = new DataTransfer();
      dt.items.add(st.file);
      this.files = dt.files;
      this.dispatchEvent(new Event('change', { bubbles: true }));
      st.file = null; // bir kez kullan
      return;
    }
    return asil.apply(this, arguments);
  };
  return 'kuruldu';
})();
