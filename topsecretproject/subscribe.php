<?php
declare(strict_types=1);
// Visitor-facing "Get notified" signup: email + one breed. Double opt-in --
// this only creates an UNCONFIRMED entry and emails a confirm link; nothing
// is ever sent to a subscriber's address until they click it. Confirmed
// subscriptions are read (never written) by .github/pipeline/notify.py,
// which emails a subscriber when a dog matching their breed newly appears.
// manage-subscription.php handles the confirm/unsubscribe links.

use PHPMailer\PHPMailer\PHPMailer;
use PHPMailer\PHPMailer\Exception as PHPMailerException;

header('Content-Type: application/json');
header('X-Robots-Tag: noindex, nofollow');

require __DIR__ . '/config.php';

function respond(bool $ok, string $error = ''): void {
    echo json_encode(['ok' => $ok, 'error' => $error]);
    exit;
}

// SMTP_CONFIGURED, not MAIL_CONFIGURED: this endpoint only ever emails the
// visitor's own address, never NOTIFY_EMAIL_TO, so it shouldn't depend on
// that being set -- see deploy_server_files.py for why the two flags exist.
if (!defined('SMTP_CONFIGURED') || !SMTP_CONFIGURED) {
    http_response_code(503);
    respond(false, 'Breed alerts are not available right now.');
}

require __DIR__ . '/vendor/phpmailer/Exception.php';
require __DIR__ . '/vendor/phpmailer/PHPMailer.php';
require __DIR__ . '/vendor/phpmailer/SMTP.php';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    respond(false, 'Method not allowed.');
}

$email = trim((string)($_POST['email'] ?? ''));
$breed = trim((string)($_POST['breed'] ?? ''));

if ($email === '' || $breed === '') {
    respond(false, 'Please fill in all fields.');
}
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    respond(false, 'That email address doesn\'t look right.');
}
$email = preg_replace('/[\r\n]+/', ' ', $email);

// Validate against the breed list breeds.json actually publishes --
// never trust a breed name typed into the request.
$breedsPath = __DIR__ . '/breeds.json';
$knownBreeds = [];
if (is_readable($breedsPath)) {
    $decoded = json_decode((string)file_get_contents($breedsPath), true);
    if (is_array($decoded)) {
        foreach (($decoded['breeds'] ?? []) as $b) {
            if (isset($b['display'])) $knownBreeds[] = (string)$b['display'];
        }
    }
}
if ($knownBreeds === [] || !in_array($breed, $knownBreeds, true)) {
    respond(false, 'Unrecognized breed.');
}

// Private folder: same one the daily workflow's FTP login reads/writes,
// never web-reachable (denied by .htaccess -- see ftp_sync.ensure_private_dir()
// and upload.php, which already protect this exact folder).
$private = dirname(__DIR__) . '/topsecret_private';
if (!is_dir($private) && !mkdir($private, 0750)) {
    respond(false, 'Server not set up (could not create data folder).');
}

$path = $private . '/subscriptions.json';
$fp = fopen($path, 'c+');
if (!$fp || !flock($fp, LOCK_EX)) {
    respond(false, 'Could not save right now. Try again.');
}
$raw = stream_get_contents($fp);
$subs = $raw ? json_decode($raw, true) : [];
if (!is_array($subs)) $subs = [];

$token = null;
foreach ($subs as $existingToken => $existing) {
    if (($existing['email'] ?? '') === $email && ($existing['breed'] ?? '') === $breed) {
        if (!empty($existing['confirmed'])) {
            // Already active. Don't resend, don't reveal state either way.
            flock($fp, LOCK_UN);
            fclose($fp);
            respond(true);
        }
        $token = (string)$existingToken;
        break;
    }
}
if ($token === null) {
    $token = bin2hex(random_bytes(20));
    $subs[$token] = ['email' => $email, 'breed' => $breed, 'confirmed' => false, 'created_at' => gmdate('c')];
    ftruncate($fp, 0);
    rewind($fp);
    fwrite($fp, json_encode($subs, JSON_PRETTY_PRINT | JSON_FORCE_OBJECT));
}
flock($fp, LOCK_UN);
fclose($fp);

$base = 'https://rpmhabitatconservation.org/topsecretproject/manage-subscription.php?token=' . urlencode($token);
$confirmUrl = $base . '&action=confirm';
$unsubscribeUrl = $base . '&action=unsubscribe';

$body = "You asked to be notified when a {$breed} shows up at Cincinnati Animal CARE's " .
    "adoptable dog list (breed guesses are automated and often wrong, especially for mixed breeds).\n\n" .
    "Confirm this alert:\n{$confirmUrl}\n\n" .
    "If you didn't request this, you can ignore this email -- nothing is sent unless you click confirm.\n\n" .
    "Unsubscribe any time:\n{$unsubscribeUrl}\n";

$mail = new PHPMailer(true);
try {
    $mail->isSMTP();
    $mail->Host = SMTP_HOST;
    $mail->Port = SMTP_PORT;
    $mail->SMTPAuth = true;
    $mail->Username = SMTP_USERNAME;
    $mail->Password = SMTP_PASSWORD;
    $mail->SMTPSecure = (SMTP_PORT === 465)
        ? PHPMailer::ENCRYPTION_SMTPS
        : PHPMailer::ENCRYPTION_STARTTLS;

    $mail->setFrom(SMTP_USERNAME, 'Shelter Breed Preview');
    $mail->addAddress($email);

    $mail->Subject = "Confirm your {$breed} alert";
    $mail->Body = $body;

    $mail->send();
    respond(true);
} catch (PHPMailerException $e) {
    error_log('subscribe mail failure: ' . $mail->ErrorInfo);
    respond(false, 'Could not send the confirmation email right now. Try again shortly.');
}
