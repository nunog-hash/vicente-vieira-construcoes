<?php
require __DIR__ . '/comum.php';
header('Content-Type: application/json; charset=utf-8');
function sai(array $d, int $s = 200): void { http_response_code($s); echo json_encode($d, JSON_UNESCAPED_UNICODE); exit; }
function limpa($v, int $m): string { return mb_substr(trim((string)$v), 0, $m); }
try {
  $conf = conf(); if (!$conf) sai(['erro' => 'inativo'], 503);
  if ($_SERVER['REQUEST_METHOD'] === 'GET') sai(['ativo' => true]);
  if (strpos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json') !== 0) sai(['erro' => 'formato'], 415);
  $e = json_decode((string)file_get_contents('php://input', false, null, 0, 200000), true); if (!is_array($e)) sai(['erro' => 'formato'], 400);
  $pub = db64($conf['publica']); $ac = $e['acao'] ?? '';
  if ($ac === 'criar') {
    travao('criar', 5, 3600); $d = ['relacao' => limpa($e['relacao'] ?? '', 80), 'tema' => limpa($e['tema'] ?? '', 120), 'quando' => limpa($e['quando'] ?? '', 200), 'factos' => limpa($e['factos'] ?? '', 20000), 'provas' => limpa($e['provas'] ?? '', 4000), 'nome' => limpa($e['nome'] ?? '', 160), 'contacto' => limpa($e['contacto'] ?? '', 200)];
    if (mb_strlen($d['factos']) < 20) sai(['erro' => 'curto'], 422);
    do { $cod = novoCodigo(); [$id, $kp] = doCodigo($cod); } while (caso($id));
    guardaCaso($id, ['criado' => gmdate('c'), 'estado' => 'recebida', 'chave' => b64(sodium_crypto_box_publickey($kp)), 'denuncia' => b64(sodium_crypto_box_seal(json_encode($d, JSON_UNESCAPED_UNICODE), $pub)), 'mensagens' => []]);
    if (!empty($conf['email'])) @mail($conf['email'], '=?UTF-8?B?' . base64_encode('Canal de denúncias: há um processo novo') . '?=', "Entrou uma denúncia. Abra a gestão do canal para a ler.\nPor segurança, este email não leva o conteúdo.\nPrazo legal para confirmar a receção: 7 dias.", "Content-Type: text/plain; charset=UTF-8\r\nFrom: " . $conf['email']);
    sai(['codigo' => $cod]);
  }
  if ($ac === 'ver' || $ac === 'juntar') {
    travao('ver', 20, 900); [$id, $kp] = doCodigo((string)($e['codigo'] ?? '')); $c = caso($id); if (!$c) sai(['erro' => 'codigo'], 404);
    if ($ac === 'juntar') { $t = limpa($e['texto'] ?? '', 8000); if ($t === '') sai(['erro' => 'curto'], 422); $c['mensagens'][] = ['de' => 'denunciante', 'data' => gmdate('c'), 'gestor' => b64(sodium_crypto_box_seal($t, $pub)), 'caso' => b64(sodium_crypto_box_seal($t, db64($c['chave'])))]; guardaCaso($id, $c); }
    sai(['estado' => $c['estado'], 'criado' => $c['criado'], 'mensagens' => array_map(fn($m) => ['de' => $m['de'], 'data' => $m['data'], 'texto' => (string)sodium_crypto_box_seal_open(db64($m['caso']), $kp)], $c['mensagens'])]);
  }
  sai(['erro' => 'acao'], 400);
} catch (InvalidArgumentException $x) { sai(['erro' => 'codigo'], 404);
} catch (Throwable $x) { sai(['erro' => $x->getMessage() === 'muitos' ? 'muitos' : 'servidor'], http_response_code() === 429 ? 429 : 500); }
