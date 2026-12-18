<?php
/*
 * MİNİ YUVA - WAMP BAŞLATICI (projedeki tek PHP dosyası)
 * -------------------------------------------------------
 * localhost/miniyuva/ açıldığında Python (Flask) uygulaması çalışmıyorsa
 * Apache bu sayfayı gösterir. Sayfa Python'u arka planda başlatır ve
 * birkaç saniye sonra siteyi yeniden yükler.
 */
$proje  = realpath(__DIR__ . DIRECTORY_SEPARATOR . '..');
$python = $proje . '\\venv\\Scripts\\pythonw.exe';
$durum  = 'baslatiliyor';

function calisiyor_mu() {
    $baglanti = @fsockopen('127.0.0.1', 5000, $no, $mesaj, 0.5);
    if ($baglanti) { fclose($baglanti); return true; }
    return false;
}

if (isset($_GET['modul'])) {
    $durum = 'modul_yok';
} elseif (calisiyor_mu()) {
    header('Location: /miniyuva/');
    exit;
} elseif (!file_exists($python)) {
    $durum = 'kurulum_yok';
} else {
    chdir($proje);
    pclose(popen('start "MiniYuva" /B "' . $python . '" "' . $proje . '\\run.py" --arka-plan', 'r'));
}
?>
<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <?php if ($durum === 'baslatiliyor'): ?><meta http-equiv="refresh" content="3;url=/miniyuva/"><?php endif; ?>
  <title>Mini Yuva</title>
  <style>
    body { margin: 0; min-height: 100vh; display: grid; place-items: center; background: #f9eeef;
           font-family: "Segoe UI", system-ui, sans-serif; color: #3a2f33; }
    .kutu { background: #fff; border: 1px solid #eedcde; border-radius: 14px; padding: 2.5rem; max-width: 520px; text-align: center; }
    h1 { font-family: Georgia, serif; margin: 0 0 .75rem; }
    p { color: #7d6d72; line-height: 1.6; }
    code { background: #f9eeef; padding: .15rem .4rem; border-radius: 4px; }
    .yukleniyor { width: 42px; height: 42px; margin: 1.25rem auto 0; border: 4px solid #f6e5e9;
                  border-top-color: #b07784; border-radius: 50%; animation: don 1s linear infinite; }
    @keyframes don { to { transform: rotate(360deg); } }
  </style>
</head>
<body>
  <div class="kutu">
    <?php if ($durum === 'baslatiliyor'): ?>
      <h1>Mini Yuva başlatılıyor</h1>
      <p>Birkaç saniye içinde site açılacak.</p>
      <div class="yukleniyor"></div>
    <?php elseif ($durum === 'kurulum_yok'): ?>
      <h1>İlk kurulum gerekli</h1>
      <p>Python sanal ortamı (<code>venv</code>) bulunamadı. Kurulum adımları için proje klasöründeki
         <code>README.md</code> dosyasına bakın, ardından bu sayfayı yenileyin.</p>
    <?php else: ?>
      <h1>Apache ayarı eksik</h1>
      <p>WAMP simgesine sol tıklayın &rarr; <strong>Apache</strong> &rarr; <strong>Apache modules</strong> menüsünden
         <code>proxy_module</code> ve <code>proxy_http_module</code> seçeneklerini işaretleyin.
         WAMP yeniden başladıktan sonra <a href="/miniyuva/">localhost/miniyuva/</a> adresini açın.</p>
    <?php endif; ?>
  </div>
</body>
</html>
