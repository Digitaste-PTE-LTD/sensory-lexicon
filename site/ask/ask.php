<?php
/* Ask the atlas, for the public site. The key stays on this server and never reaches the browser.
   The instructions and the list of look-ups are fixed here (setup.json, written by tools/ask_setup.js from app.js); the page only sends the question,
   the last turns and the results of the look-ups it ran on its own data. Answers are passed on as they are written, one JSON object a line:
   {"t": text} ... then {"calls": [...]} when the model wants a look-up, or {"end": 1}.
   Settings: a file ask-config.php next to the public folder, returning api_key, api_url, model, per_hour, per_day. */
declare(strict_types=1);
header('Cache-Control: no-store'); header('X-Content-Type-Options: nosniff');
function out(int $code, array $a): void { http_response_code($code); header('Content-Type: application/json; charset=utf-8'); echo json_encode($a); exit; }
$f = dirname(__DIR__, 2) . '/ask-config.php'; $cfg = is_file($f) ? (array)(require $f) : [];
$get = static fn(string $k, string $d = ''): string => trim((string)($cfg[$k] ?? $d));
$key = $get('api_key'); $url = $get('api_url'); $model = $get('model'); $ready = $key !== '' && $url !== '' && $model !== '';
if ($_SERVER['REQUEST_METHOD'] === 'GET') out(200, ['ready' => $ready]);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['error' => 'method']);
$o = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($o === '' || strcasecmp((string)parse_url($o, PHP_URL_HOST), (string)preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? '')) !== 0) out(403, ['error' => 'origin']);
if (!$ready) out(503, ['error' => 'not_configured']);
$in = json_decode((string)file_get_contents('php://input', false, null, 0, 400000), true);
$set = json_decode((string)@file_get_contents(__DIR__ . '/setup.json'), true);
if (!is_array($in) || !is_array($set)) out(400, ['error' => 'bad_request']);
$q = trim((string)(is_string($in['q'] ?? null) ? $in['q'] : '')); if ($q === '' || mb_strlen($q) > 600) out(400, ['error' => 'bad_question']);
$steps = array_slice(array_values((array)($in['steps'] ?? [])), 0, 7);

/* limits: questions per visitor per hour and for everyone per day; the follow-up requests of a question have a wider limit of their own */
function under(string $name, int $window, int $max): bool {
  $h = @fopen(sys_get_temp_dir() . '/lxa_' . hash('sha256', __DIR__ . $name), 'c+'); if (!$h) return false;
  flock($h, LOCK_EX); $a = json_decode((string)stream_get_contents($h), true); $t = time();
  if (!is_array($a) || $t - ($a[0] ?? 0) >= $window) $a = [$t, 0];
  $ok = $a[1] < $max; if ($ok) $a[1]++;
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($a)); flock($h, LOCK_UN); fclose($h); return $ok;
}
$ip = $_SERVER['REMOTE_ADDR'] ?? ''; $ph = (int)$get('per_hour', '20'); $pd = (int)$get('per_day', '600');
if ($steps ? !under('s' . $ip, 3600, $ph * 7) || !under('sall', 86400, $pd * 7) : !under('q' . $ip, 3600, $ph) || !under('qall', 86400, $pd)) out(429, ['error' => 'busy']);

$lang = isset($set['languages'][$in['lang'] ?? '']) ? $in['lang'] : 'eng';
$at = is_string($in['at'] ?? null) && preg_match('/^[\p{L}\p{M}\p{N}:._#\' -]{1,60}$/u', $in['at']) ? $in['at'] : 'nothing';
$msgs = [['role' => 'system', 'content' => strtr($set['prompt'], ['{code}' => $lang, '{lang}' => $set['languages'][$lang], '{at}' => $at])
  . "\n- Stay in this role: answer only questions about food, flavour, the senses, the words for them and this atlas, and say so in one sentence otherwise."]];
foreach (array_slice((array)($in['hist'] ?? []), -6) as $h) if (is_array($h) && is_string($h['text'] ?? null) && in_array($h['role'] ?? '', ['user', 'assistant'], true)) $msgs[] = ['role' => $h['role'], 'content' => mb_substr($h['text'], 0, 1500)];
$msgs[] = ['role' => 'user', 'content' => $q];
$names = array_column(array_column($set['tools'], 'function'), 'name');
foreach ($steps as $s) {
  $calls = []; $res = [];
  foreach (array_slice((array)($s['calls'] ?? []), 0, 8) as $c) if (is_array($c) && in_array($c['name'] ?? '', $names, true) && is_string($c['id'] ?? null)) $calls[] = ['id' => mb_substr($c['id'], 0, 80), 'type' => 'function', 'function' => ['name' => $c['name'], 'arguments' => mb_substr((string)($c['args'] ?? '{}'), 0, 1500)]];
  foreach ((array)($s['results'] ?? []) as $x) if (is_array($x) && is_string($x['id'] ?? null) && is_string($x['content'] ?? null)) $res[mb_substr($x['id'], 0, 80)] = mb_substr($x['content'], 0, 9000);
  if (!$calls) out(400, ['error' => 'bad_step']);
  $msgs[] = ['role' => 'assistant', 'content' => '', 'tool_calls' => $calls];
  foreach ($calls as $c) $msgs[] = ['role' => 'tool', 'tool_call_id' => $c['id'], 'content' => $res[$c['id']] ?? '{"error":"no result"}'];
}
$body = ['model' => $model, 'temperature' => .3, 'max_tokens' => 1200, 'stream' => true, 'messages' => $msgs, 'tools' => $set['tools']];
if (count($steps) >= 6) $body['tool_choice'] = 'none';
if (str_contains($url, 'deepseek')) $body['thinking'] = ['type' => 'disabled'];

@ini_set('zlib.output_compression', '0'); @ini_set('output_buffering', '0'); while (ob_get_level()) ob_end_clean();
$sent = false; $buf = ''; $calls = []; $err = '';
$say = static function (array $a) use (&$sent): void {
  if (!$sent) { header('Content-Type: text/event-stream; charset=utf-8'); header('X-Accel-Buffering: no'); header('Content-Encoding: none'); $sent = true; echo str_repeat(' ', 2048) . "\n"; }
  echo json_encode($a, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE) . "\n"; flush();
};
$c = curl_init($url);
curl_setopt_array($c, [CURLOPT_POST => true, CURLOPT_TIMEOUT => 90, CURLOPT_CONNECTTIMEOUT => 10, CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Accept: text/event-stream', 'Authorization: Bearer ' . $key],
  CURLOPT_POSTFIELDS => json_encode($body, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE),
  CURLOPT_WRITEFUNCTION => static function ($c, string $d) use (&$buf, &$calls, &$err, $say): int {
    if ((int)curl_getinfo($c, CURLINFO_HTTP_CODE) !== 200) { $err .= substr($d, 0, 300); return strlen($d); }
    $buf .= $d;
    while (($k = strpos($buf, "\n")) !== false) {
      $l = trim(substr($buf, 0, $k)); $buf = substr($buf, $k + 1); if (strncmp($l, 'data:', 5) !== 0) continue;
      $j = json_decode(trim(substr($l, 5)), true); $e = $j['choices'][0]['delta'] ?? null; if (!is_array($e)) continue;
      if (is_string($e['content'] ?? null) && $e['content'] !== '') $say(['t' => $e['content']]);
      foreach ((array)($e['tool_calls'] ?? []) as $t) { $i = (int)($t['index'] ?? 0); $calls[$i] ??= ['id' => '', 'name' => '', 'args' => '']; $calls[$i]['id'] .= $t['id'] ?? ''; $calls[$i]['name'] .= $t['function']['name'] ?? ''; $calls[$i]['args'] .= $t['function']['arguments'] ?? ''; }
    }
    return strlen($d);
  }]);
$okc = curl_exec($c); $st = (int)curl_getinfo($c, CURLINFO_HTTP_CODE);
if ($okc === false || $st !== 200) { error_log('ask: upstream status ' . $st . ' ' . curl_error($c) . ' ' . preg_replace('/sk-\S+/', '***', $err)); if ($sent) { $say(['error' => 'upstream']); exit; } out(502, ['error' => 'upstream']); }
if ($calls) $say(['calls' => array_values($calls)]);
$say(['end' => 1]);
