<?php
// Canal de denúncias da Vicente Vieira Construções. Precisa de PHP 7.4 ou superior com a extensão sodium.
// O texto das denúncias fica cifrado: só abre com a palavra-passe da pessoa responsável.
declare(strict_types=1);
ini_set('display_errors', '0');
header('Cache-Control: no-store'); header('X-Content-Type-Options: nosniff'); header('Referrer-Policy: no-referrer'); header('X-Frame-Options: DENY');
function pasta(): string { $p = getenv('DENUNCIAS_DADOS') ?: dirname(rtrim($_SERVER['DOCUMENT_ROOT'] ?? __DIR__, '/')) . '/denuncias-dados'; return $p; }
function conf(): ?array { $f = pasta() . '/config.json'; return is_file($f) ? json_decode((string)file_get_contents($f), true) : null; }
function b64(string $x): string { return base64_encode($x); }
function db64(string $x): string { $r = base64_decode($x, true); if ($r === false) throw new RuntimeException('dados'); return $r; }
function grava(string $f, array $d): void { $t = $f . '.' . bin2hex(random_bytes(4)); file_put_contents($t, json_encode($d, JSON_UNESCAPED_UNICODE), LOCK_EX); chmod($t, 0600); rename($t, $f); }
function caso(string $id): ?array { if (!preg_match('/^[a-f0-9]{32}$/', $id)) return null; $f = pasta() . "/casos/$id.json"; return is_file($f) ? json_decode((string)file_get_contents($f), true) : null; }
function guardaCaso(string $id, array $c): void { grava(pasta() . "/casos/$id.json", $c); }
// o código fica só com o denunciante: dele saem o número do processo e o par de chaves que abre as respostas
function doCodigo(string $cod): array { $c = strtoupper(preg_replace('/[^A-Za-z0-9]/', '', $cod)); if (strlen($c) !== 20) throw new InvalidArgumentException('codigo');
  $s = sodium_crypto_pwhash(64, $c, substr(hash('sha256', 'vicente-vieira-denuncias', true), 0, 16), SODIUM_CRYPTO_PWHASH_OPSLIMIT_INTERACTIVE, SODIUM_CRYPTO_PWHASH_MEMLIMIT_INTERACTIVE);
  return [bin2hex(substr($s, 0, 16)), sodium_crypto_box_seed_keypair(substr($s, 32, 32))]; }
function novoCodigo(): string { $a = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; $r = ''; for ($i = 0; $i < 20; $i++) $r .= $a[random_int(0, 31)]; return implode('-', str_split($r, 5)); }
function travao(string $n, int $max, int $seg): void { $d = pasta() . '/travao'; $c = conf(); $k = hash_hmac('sha256', $n . ($_SERVER['REMOTE_ADDR'] ?? ''), db64($c['sal'])); $f = "$d/$k"; $l = is_file($f) ? array_filter(explode(',', (string)file_get_contents($f)), fn($t) => (int)$t > time() - $seg) : [];
  if (count($l) >= $max) { http_response_code(429); throw new RuntimeException('muitos'); } $l[] = time(); file_put_contents($f, implode(',', $l), LOCK_EX);
  if (random_int(0, 30) === 0) foreach (glob("$d/*") ?: [] as $x) if (filemtime($x) < time() - 86400) @unlink($x); }
