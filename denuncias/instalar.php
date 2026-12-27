<?php
// Correr uma só vez, na linha de comandos do alojamento: php instalar.php /pasta/privada email@empresa.pt
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
[$_, $p, $m] = $argv + [null, null, null]; if (!$p) exit("Uso: php instalar.php /pasta/fora/do/site email-do-responsavel\n");
if (is_file("$p/config.json")) exit("O canal já está instalado em $p. Nada foi alterado.\n");
echo "Palavra-passe da pessoa responsável (mínimo 14 caracteres): "; $s = trim((string)fgets(STDIN)); if (mb_strlen($s) < 14) exit("\nDemasiado curta. Nada foi criado.\n");
foreach (['', '/casos', '/travao'] as $d) if (!is_dir($p . $d)) mkdir($p . $d, 0700, true);
$kp = sodium_crypto_box_keypair(); $sal = random_bytes(SODIUM_CRYPTO_PWHASH_SALTBYTES); $k = sodium_crypto_pwhash(32, $s, $sal, SODIUM_CRYPTO_PWHASH_OPSLIMIT_MODERATE, SODIUM_CRYPTO_PWHASH_MEMLIMIT_MODERATE); $n = random_bytes(24);
file_put_contents("$p/config.json", json_encode(['email' => $m, 'publica' => base64_encode(sodium_crypto_box_publickey($kp)), 'sal' => base64_encode($sal), 'nonce' => base64_encode($n), 'secreta' => base64_encode(sodium_crypto_secretbox($kp, $n, $k))])); chmod("$p/config.json", 0600); file_put_contents("$p/.htaccess", "Require all denied\n");
echo "\nCanal criado em $p\nGuarde a palavra-passe em lugar seguro: sem ela não há forma de abrir as denúncias.\n";
