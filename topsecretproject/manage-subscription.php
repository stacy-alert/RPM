<?php
declare(strict_types=1);
// Confirm or unsubscribe a breed alert, from the link in the email
// subscribe.php sends. GET so it works as a plain link click, no form.

header('X-Robots-Tag: noindex, nofollow');
header('Content-Type: text/html; charset=utf-8');

function page(string $msg, int $code = 200): void {
    http_response_code($code);
    echo '<!doctype html><meta name="robots" content="noindex,nofollow">'
       . '<meta name="viewport" content="width=device-width,initial-scale=1">'
       . '<title>Breed alert</title><body style="font:18px system-ui;margin:2rem;max-width:32rem">'
       . htmlspecialchars($msg) . '</body>';
    exit;
}

$token = (string)($_GET['token'] ?? '');
$action = (string)($_GET['action'] ?? '');
if ($token === '' || !in_array($action, ['confirm', 'unsubscribe'], true)) {
    page('Invalid link.', 400);
}

$private = dirname(__DIR__) . '/topsecret_private';
$path = $private . '/subscriptions.json';
if (!is_readable($path)) {
    page('No subscription found.', 404);
}

$fp = fopen($path, 'c+');
if (!$fp || !flock($fp, LOCK_EX)) {
    page('Could not process this right now. Try again.', 500);
}
$raw = stream_get_contents($fp);
$subs = $raw ? json_decode($raw, true) : [];
if (!is_array($subs)) $subs = [];

if (!isset($subs[$token])) {
    flock($fp, LOCK_UN);
    fclose($fp);
    page('That link has already been used or is invalid.', 404);
}

$breed = (string)($subs[$token]['breed'] ?? 'this breed');

if ($action === 'confirm') {
    $subs[$token]['confirmed'] = true;
    $msg = "Confirmed. You'll get an email when a {$breed} shows up at Cincinnati Animal CARE.";
} else {
    unset($subs[$token]);
    $msg = "Unsubscribed. You won't get any more {$breed} alerts.";
}

ftruncate($fp, 0);
rewind($fp);
fwrite($fp, json_encode($subs, JSON_PRETTY_PRINT | JSON_FORCE_OBJECT));
flock($fp, LOCK_UN);
fclose($fp);

page($msg);
