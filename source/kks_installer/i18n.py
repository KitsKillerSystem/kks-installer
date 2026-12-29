"""Local interface language only; never selects or edits a game/content language."""

from pathlib import Path
import ctypes, json, os, re, uuid
from .i18n_ptbr import PTBR, PTBR_PREFIXES
from .i18n_fr_ru import FR, RU, FR_PREFIXES, RU_PREFIXES
from ._application import CONTENT_NAMES, NEW_CONTENT_LANGUAGES

LANGUAGE_NAMES = {"en": "English", "de": "Deutsch", "ru": "Русский", "fr": "Français", "ptbr": "Português (Brasil)"}
CONTENT_HINTS = {
    "ptbr": "Content language: Brazilian Portuguese. Set Fallout 76 to Português (Brasil).",
    "en": "Content language: English.",
    "de": "Content language: German. Set Fallout 76 to Deutsch.",
    "ru": "Content language: Russian. Set Fallout 76 to Русский.",
    "fr": "Content language: French. Set Fallout 76 to Français.",
}
CONTENT_HINTS.update({lang: f"Content language: {CONTENT_NAMES[lang]}. Select the same Fallout 76 language."
                      for lang in NEW_CONTENT_LANGUAGES})

MODE_TEXT = {
    "de": {"Food:": "Nahrung:", "Junk Components:": "Schrottbestandteile:",
           "KKS Default (Glyph Components)": "KKS-Standard (Komponentensymbole)", "Text Based": "Text", "None": "Keine",
           "Kit's Style": "Kit's Style", "Abby's Style": "Abby's Style"},
    "fr": {"Food:": "Nourriture :", "Junk Components:": "Composants :",
           "KKS Default (Glyph Components)": "KKS par défaut (glyphes)", "Text Based": "Texte", "None": "Aucun",
           "Kit's Style": "Kit's Style", "Abby's Style": "Abby's Style"},
    "ru": {"Food:": "Еда:", "Junk Components:": "Компоненты хлама:",
           "KKS Default (Glyph Components)": "KKS по умолчанию (символы)", "Text Based": "Текст", "None": "Нет",
           "Kit's Style": "Kit's Style", "Abby's Style": "Abby's Style"},
    "ptbr": {"Food:": "Comida:", "Junk Components:": "Componentes:",
             "KKS Default (Glyph Components)": "Padrão KKS (glifos)", "Text Based": "Texto", "None": "Nenhum",
             "Kit's Style": "Kit's Style", "Abby's Style": "Abby's Style"},
}

APPLY_TEXT = {
    "de": {"Apply Changes": "Änderungen anwenden", "No changes to apply.": "Keine Änderungen anzuwenden."},
    "fr": {"Apply Changes": "Appliquer les modifications", "No changes to apply.": "Aucune modification à appliquer."},
    "ru": {"Apply Changes": "Применить изменения", "No changes to apply.": "Нет изменений для применения."},
    "ptbr": {"Apply Changes": "Aplicar alterações", "No changes to apply.": "Nenhuma alteração para aplicar."},
}
for _language, _text in APPLY_TEXT.items():
    MODE_TEXT[_language].update(_text)

DE = {
    "KKS Weapon & Armor Treatment (Recommended)": "KKS-Waffen- und Rüstungsnamen (empfohlen)",
    "Vanilla Equipment Naming": "Originale Ausrüstungsnamen",
    "KKS Perk Cards On (Recommended)": "KKS-Perkkarten (empfohlen)",
    "KKS Perk Cards Off (Vanilla)": "Originale Perkkarten",
    "Vanilla Perk Cards": "Originale Perkkarten",
    "Russian optional features require Installer 1.6.0 or newer": "Russische Zusatzoptionen benötigen Installer 1.6.0 oder neuer.",
    "Language": "Sprache",
    "Vanilla files restored. Backups retained.": "Originaldateien wiederhergestellt. Sicherungen bleiben erhalten.",
    "KKS installed and verified.": "KKS installiert und geprüft.",
    "Recovery needs attention: ": "Wiederherstellung muss geprüft werden: ",
    "Backups and journals are retained.": "Sicherungen und Wiederherstellungsprotokolle bleiben erhalten.",
    "KKS is installed and verified.": "KKS ist installiert und geprüft.",
    "Known files were reset or removed. Repair can restore KKS.": "Bekannte Dateien wurden zurückgesetzt oder entfernt. „Reparieren“ kann KKS wiederherstellen.",
    "This installation is compatible and ready.": "Diese Installation ist kompatibel und bereit.",
    "Content language: German. Set Fallout 76 to Deutsch.": "Inhaltssprache: Deutsch. Stelle Fallout 76 auf Deutsch.",
    "Content language: English.": "Inhaltssprache: Englisch.",
    "CONTENT\nINSTALLER": "MOD-\nINSTALLER",
    "A BETTER-ORDERED WASTELAND.": "ORDNUNG FÜRS ÖDLAND.",
    "Make yourself at home.": "Willkommen im Ödland.",
    "Choose your game folder and a complete KKS content ZIP.": "Wähle den Spielordner und eine vollständige KKS-Inhalts-ZIP.",
    "01  /  GAME DIRECTORY": "01  /  SPIELORDNER",
    "02  /  CONTENT PACKAGE": "02  /  INHALTSPAKET",
    "03  /  INSTALLATION STATUS": "03  /  INSTALLATIONSSTATUS",
    "ACTIVITY": "PROTOKOLL",
    "Browse…": "Durchsuchen…",
    "Check": "Prüfen",
    "Choose package…": "Paket auswählen…",
    "Install content": "Installieren",
    "Repair": "Reparieren",
    "Restore vanilla": "Original wiederherstellen",
    "Install update": "Aktualisieren",
    "Recover previous state": "Zustand wiederherstellen",
    "Ready when you are.": "Bereit, wenn du es bist.",
    "Drop one content ZIP onto this window, or choose it below.": "Ziehe eine Inhalts-ZIP in dieses Fenster oder wähle sie unten aus.",
    "Drop a ZIP here or choose a package. Keep the ZIP unopened.": "Ziehe eine ZIP hierher oder wähle ein Paket. Die ZIP nicht entpacken.",
    "Select a package to check compatibility.": "Wähle ein Paket, um die Kompatibilität zu prüfen.",
    "Offline by design.  Your vanilla backups stay with your game.": "Funktioniert offline. Die Originalsicherungen bleiben im Spielordner.",
    "Use Choose package to select your content ZIP.": "Wähle deine Inhalts-ZIP über „Paket auswählen“.",
    "Choose the folder containing Fallout76.exe": "Wähle den Ordner mit Fallout76.exe",
    "Choose a complete KKS content ZIP": "Wähle eine vollständige KKS-Inhalts-ZIP",
    "KKS content package": "KKS-Inhaltspaket",
    "Choose one ZIP": "Eine ZIP auswählen",
    "Drop one complete KKS content ZIP.": "Ziehe genau eine vollständige KKS-Inhalts-ZIP hierher.",
    "Wait for the current operation, then drop the package again.": "Warte, bis der laufende Vorgang beendet ist, und ziehe das Paket dann erneut hierher.",
    "KKS is working": "KKS arbeitet",
    "Wait for the operation to finish. If it is interrupted, KKS keeps the recovery journal and backups.": "Warte, bis der Vorgang beendet ist. Bei einer Unterbrechung bleiben Wiederherstellungsprotokoll und Sicherungen erhalten.",
    "Checking package…": "Paket wird geprüft…",
    "Checking your installation…": "Installation wird geprüft…",
    "Working…": "Vorgang läuft…",
    "KKS is verifying the package, game files and restoration data. Keep Fallout 76 closed during changes.": "KKS prüft das Paket, die Spieldateien und die Wiederherstellungsdaten. Fallout 76 muss während der Änderungen geschlossen bleiben.",
    "Verifying the selected package…": "Ausgewähltes Paket wird geprüft…",
    "Checking saved installation and compatibility…": "Gespeicherte Installation und Kompatibilität werden geprüft…",
    "Installing the selected content package…": "Ausgewähltes Inhaltspaket wird installiert…",
    "Repairing installed content…": "Installierte Inhalte werden repariert…",
    "Restoring verified vanilla…": "Geprüfte Originaldateien werden wiederhergestellt…",
    "Recovering the interrupted operation…": "Unterbrochener Vorgang wird wiederhergestellt…",
    "Needs attention before continuing": "Vor dem Fortfahren prüfen",
    "Ready to install.": "Bereit zur Installation.",
    "Ready to update.": "Bereit zur Aktualisierung.",
    "KKS is installed.": "KKS ist installiert.",
    "KKS 1.0 installation found.": "KKS-1.0-Installation gefunden.",
    "KKS needs a repair.": "KKS muss repariert werden.",
    "Choose a content package.": "Wähle ein Inhaltspaket.",
    "Recover the interrupted change.": "Unterbrochene Änderung wiederherstellen.",
    "Verified.": "Geprüft.",
    "Verifying the supported game build…": "Unterstützte Spielversion wird geprüft…",
    "Previous file state restored. All backups are retained.": "Vorheriger Dateizustand wiederhergestellt. Alle Sicherungen bleiben erhalten.",
    "Saving and verifying restoration backups…": "Originalsicherungen werden erstellt und geprüft…",
    "Applying verified files…": "Geprüfte Dateien werden übernommen…",
    "Reopening and validating installed files…": "Installierte Dateien werden erneut geöffnet und geprüft…",
    "Close Fallout 76 before continuing": "Schließe Fallout 76, bevor du fortfährst.",
    "The game executable is in use. Close the game and pause game updates": "Die Spieldatei wird verwendet. Schließe Fallout 76 und pausiere Spielupdates.",
    "Another KKS operation is already running": "Ein anderer KKS-Vorgang läuft bereits.",
    "Choose the Fallout 76 folder containing Fallout76.exe and Data": "Wähle den Fallout-76-Ordner mit Fallout76.exe und Data.",
    "Restore vanilla before switching the KKS content language": "Stelle vor dem Wechsel der KKS-Inhaltssprache die Originaldateien wieder her.",
    "Restore vanilla before selecting a package that removes managed game targets": "Stelle zuerst die Originaldateien wieder her, bevor du zu diesem Paket wechselst.",
    "The selected package matches this game and is ready to install.": "Das ausgewählte Paket passt zu dieser Spielversion und kann installiert werden.",
    "This complete package can be installed directly; intermediate updates are not required.": "Dieses vollständige Paket kann direkt installiert werden. Zwischenupdates sind nicht erforderlich.",
    "Choose a complete KKS content ZIP to check compatibility and install.": "Wähle eine vollständige KKS-Inhalts-ZIP, um die Kompatibilität zu prüfen und zu installieren.",
    "An interrupted change needs recovery before another operation.": "Eine unterbrochene Änderung muss vor dem nächsten Vorgang wiederhergestellt werden.",
    "Recover the interrupted managed operation first.": "Stelle zuerst den unterbrochenen Installationsvorgang wieder her.",
    "An interrupted operation needs recovery before installation can continue.": "Ein unterbrochener Vorgang muss vor der weiteren Installation wiederhergestellt werden.",
    "Verified vanilla files restored. All restoration history is retained.": "Geprüfte Originaldateien wiederhergestellt. Der gesamte Wiederherstellungsverlauf bleibt erhalten.",
    "There is no pending recovery.": "Es steht keine Wiederherstellung aus.",
    "The managed file state was recovered. Run Check to see whether repair is still needed.": "Der verwaltete Dateizustand wurde wiederhergestellt. Klicke auf „Prüfen“, um einen möglichen Reparaturbedarf zu ermitteln.",
    "The completed installation was verified and its saved state recovered.": "Die abgeschlossene Installation wurde geprüft und ihr gespeicherter Zustand wiederhergestellt.",
    "The previous managed file state was recovered; retry the update when ready.": "Der vorherige verwaltete Dateizustand wurde wiederhergestellt. Du kannst die Aktualisierung erneut versuchen.",
    "Verified vanilla is the recovery checkpoint. Select the content package to install again.": "Die geprüften Originaldateien sind wiederhergestellt. Wähle das Inhaltspaket zur erneuten Installation.",
    "The interrupted managed operation was recovered.": "Der unterbrochene Installationsvorgang wurde wiederhergestellt.",
    "KKS 1.0 is installed. Select a content package to migrate, or restore vanilla without the old EXE.": "KKS 1.0 ist installiert. Wähle ein Inhaltspaket zur Aktualisierung oder stelle die Originaldateien wieder her. Die alte EXE ist dafür nicht nötig.",
    "This package is older than or conflicts with an installed release. Select a newer complete package": "Dieses Paket ist älter als eine bereits installierte Ausgabe oder steht mit ihr in Konflikt. Wähle ein neueres vollständiges Paket.",
    "This content package needs a newer KKS Installer": "Dieses Inhaltspaket benötigt einen neueren KKS Installer.",
    "Select a complete KKS content ZIP": "Wähle eine vollständige KKS-Inhalts-ZIP.",
    "This package is not signed by a trusted KKS publisher": "Dieses Paket ist nicht von einem vertrauenswürdigen KKS-Herausgeber signiert.",
    "The KKS package signature is invalid": "Die Signatur des KKS-Pakets ist ungültig.",
    "ZIP files do not match the signed asset profile": "Der ZIP-Inhalt stimmt nicht mit dem signierten Paketprofil überein.",
    "Content language must match the fixed Steam asset profile": "Die Inhaltssprache muss zum festgelegten Steam-Paketprofil passen.",
    "German packages require Installer 1.3.0 or newer": "Deutsche Pakete benötigen Installer 1.3.0 oder neuer.",
    "No managed KKS installation is available": "Es wurde keine verwaltete KKS-Installation gefunden.",
    "Supported vanilla files found.": "Unterstützte Originaldateien gefunden.",
    "KKS files are installed and verified.": "KKS-Dateien sind installiert und geprüft.",
    "KKS files need repair.": "KKS-Dateien müssen repariert werden.",
    "Vanilla files have been restored.": "Die Originaldateien wurden wiederhergestellt.",
    "Private beta: set Fallout 76 to German in Steam before installing Deutsch content.": "Private Beta: Stelle Fallout 76 in Steam auf Deutsch, bevor du deutsche Inhalte installierst.",
}

PREFIXES = {
    "Unsupported or changed game build: ": "Nicht unterstützte oder geänderte Spielversion: ",
    "A loose interface override conflicts with KKS: ": "Eine lose Interface-Datei steht mit KKS in Konflikt: ",
    "Building and validating ": "Erstellen und Prüfen: ",
    "A cached payload is missing or damaged. Select the same content ZIP again: ": "Eine zwischengespeicherte Datei fehlt oder ist beschädigt. Wähle dieselbe Inhalts-ZIP erneut: ",
    "Foreign or unsupported file: ": "Fremde oder nicht unterstützte Datei: ",
    "Not enough free space": "Nicht genügend freier Speicherplatz",
    "Operation stopped: ": "Vorgang gestoppt: ",
}


DE.update(
    {
        CONTENT_HINTS["ru"]: "Inhaltssprache: Russisch. Stelle Fallout 76 auf Русский.",
        CONTENT_HINTS[
            "fr"
        ]: "Inhaltssprache: Französisch. Stelle Fallout 76 auf Français.",
        "Russian and French packages require Installer 1.3.1 or newer": "Russische und französische Pakete benötigen Installer 1.3.1 oder neuer.",
    }
)


DE[CONTENT_HINTS["ptbr"]] = "Inhaltssprache: Brasilianisches Portugiesisch. Stelle Fallout 76 auf Português (Brasil)."
FR[CONTENT_HINTS["ptbr"]] = "Langue du contenu : portugais brésilien. Choisissez Português (Brasil) pour Fallout 76."
RU[CONTENT_HINTS["ptbr"]] = "Язык контента: бразильский португальский. Выберите Português (Brasil) для Fallout 76."


# Both storefronts use the same UI. Keys match Manager's English diagnostics
# so the CLI, signed manifests, file paths and saved installation stay unchanged.
STOREFRONT_TEXT = {
    "Checking Fallout 76 before launch…": {
        "de": "Fallout 76 wird vor dem Start geprüft…",
        "fr": "Vérification de Fallout 76 avant le lancement…",
        "ru": "Проверка Fallout 76 перед запуском…",
        "ptbr": "Verificando Fallout 76 antes de iniciar…",
    },
    "Fallout 76 launch requested through Xbox PC.": {
        "de": "Start von Fallout 76 über Xbox PC angefordert.",
        "fr": "Lancement de Fallout 76 demandé à Xbox PC.",
        "ru": "Запрос на запуск Fallout 76 передан Xbox PC.",
        "ptbr": "Inicialização do Fallout 76 solicitada pelo Xbox PC.",
    },
    "The selected installation changed. Check the game folder before launching.": {
        "de": "Die ausgewählte Installation hat sich geändert. Prüfe vor dem Start den Spielordner.",
        "fr": "L’installation sélectionnée a changé. Vérifiez le dossier du jeu avant le lancement.",
        "ru": "Выбранная установка изменилась. Перед запуском проверьте папку игры.",
        "ptbr": "A instalação selecionada mudou. Confira a pasta do jogo antes de iniciar.",
    },
    "Fallout 76 is already running": {
        "de": "Fallout 76 läuft bereits.",
        "fr": "Fallout 76 est déjà en cours d’exécution.",
        "ru": "Fallout 76 уже запущена.",
        "ptbr": "Fallout 76 já está em execução.",
    },
    "Windows could not start Fallout 76. Open the selected store and try again.": {
        "de": "Windows konnte Fallout 76 nicht starten. Öffne den ausgewählten Store und versuche es erneut.",
        "fr": "Windows n’a pas pu démarrer Fallout 76. Ouvrez la boutique sélectionnée et réessayez.",
        "ru": "Windows не удалось запустить Fallout 76. Откройте выбранный магазин и повторите попытку.",
        "ptbr": "O Windows não conseguiu iniciar Fallout 76. Abra a loja selecionada e tente novamente.",
    },
    "Check and finish installation or recovery before launching Fallout 76": {
        "de": "Prüfe und beende die Installation oder Wiederherstellung vor dem Start von Fallout 76.",
        "fr": "Vérifiez et terminez l’installation ou la récupération avant de lancer Fallout 76.",
        "ru": "Проверьте и завершите установку или восстановление перед запуском Fallout 76.",
        "ptbr": "Verifique e conclua a instalação ou a recuperação antes de iniciar Fallout 76.",
    },
    "Compatibility Mode": {
        "de": "Kompatibilitätsmodus",
        "fr": "Mode de compatibilité",
        "ru": "Режим совместимости",
        "ptbr": "Modo de compatibilidade",
    },
    "Check Nexus for a current KKS package first.": {
        "de": "Sieh zuerst auf Nexus nach, ob es ein aktuelles KKS-Paket gibt.",
        "fr": "Vérifiez d’abord si un paquet KKS à jour est disponible sur Nexus.",
        "ru": "Сначала проверьте, есть ли на Nexus актуальный пакет KKS.",
        "ptbr": "Primeiro, confira se há um pacote atualizado do KKS no Nexus.",
    },
    "Allow the selected signed package on a newer game build when required files pass verification?": {
        "de": "Das ausgewählte signierte Paket für eine neuere Spielversion zulassen, wenn die erforderlichen Dateien die Prüfung bestehen?",
        "fr": "Autoriser le paquet signé sélectionné sur une version plus récente du jeu si la vérification des fichiers requis réussit ?",
        "ru": "Разрешить использование выбранного подписанного пакета в более новой версии игры, если необходимые файлы пройдут проверку?",
        "ptbr": "Permitir o uso do pacote assinado selecionado em uma versão mais recente do jogo se os arquivos necessários passarem na verificação?",
    },
    "New content may lack KKS sorting or glyphs.": {
        "de": "Bei neuen Inhalten können die KKS-Sortierung oder KKS-Symbole fehlen.",
        "fr": "Le tri ou les glyphes de KKS peuvent manquer pour les nouveaux contenus.",
        "ru": "Для нового контента могут быть недоступны сортировка или символы KKS.",
        "ptbr": "O conteúdo novo pode ficar sem a ordenação ou os glifos do KKS.",
    },
    "Compatibility Mode verified the selected signed package and required game files.": {
        "de": "Der Kompatibilitätsmodus hat das ausgewählte signierte Paket und die erforderlichen Spieldateien geprüft.",
        "fr": "Le mode de compatibilité a vérifié le paquet signé sélectionné et les fichiers du jeu requis.",
        "ru": "В режиме совместимости проверены выбранный подписанный пакет и необходимые файлы игры.",
        "ptbr": "O modo de compatibilidade verificou o pacote assinado selecionado e os arquivos necessários do jogo.",
    },
    "The game folder path is too long for Windows. Keep the backups and use a shorter library path.": {
        "de": "Der Pfad zum Spielordner ist für Windows zu lang. Behalte die Sicherungen und verwende einen kürzeren Bibliothekspfad.",
        "fr": "Le chemin du dossier du jeu est trop long pour Windows. Conservez les sauvegardes et utilisez un chemin de bibliothèque plus court.",
        "ru": "Путь к папке игры слишком длинный для Windows. Сохраните резервные копии и выберите более короткий путь к библиотеке.",
        "ptbr": "O caminho da pasta do jogo é longo demais para o Windows. Guarde os backups e use um caminho mais curto para a biblioteca.",
    },
    "Choose the Fallout 76 Steam or Xbox PC Content folder": {
        "de": "Wähle den Fallout 76-Ordner für Steam oder den Ordner „Content“ für Xbox PC",
        "fr": "Choisissez le dossier Fallout 76 de Steam ou le dossier « Content » de Xbox PC",
        "ru": "Выберите папку Fallout 76 для Steam или папку «Content» для Xbox PC",
        "ptbr": "Selecione a pasta do Fallout 76 no Steam ou a pasta “Content” no Xbox PC",
    },
    "Choose an unambiguous Fallout 76 Steam or Xbox PC folder": {
        "de": "Wähle einen Fallout 76-Ordner, der eindeutig zu Steam oder Xbox PC gehört.",
        "fr": "Choisissez un dossier de Fallout 76 propre à une seule plateforme, Steam ou Xbox PC.",
        "ru": "Выберите папку Fallout 76 только для одной платформы — Steam или Xbox PC.",
        "ptbr": "Selecione uma pasta do Fallout 76 de uma única plataforma, Steam ou Xbox PC.",
    },
    "The selected folder contains both storefront executables": {
        "de": "Der ausgewählte Ordner enthält die Programmdateien für Steam und Xbox PC. Wähle den Ordner einer einzelnen Version.",
        "fr": "Le dossier sélectionné contient les exécutables de Steam et de Xbox PC. Choisissez le dossier d’une seule version.",
        "ru": "В выбранной папке есть исполняемые файлы Steam и Xbox PC. Выберите папку одной версии игры.",
        "ptbr": "A pasta selecionada contém os executáveis do Steam e do Xbox PC. Selecione a pasta de uma única versão.",
    },
    "Choose the registered Xbox PC Fallout 76 Content folder": {
        "de": "Wähle den Ordner „Content“ der registrierten Xbox PC-Installation von Fallout 76.",
        "fr": "Choisissez le dossier « Content » de l’installation de Fallout 76 enregistrée pour Xbox PC.",
        "ru": "Выберите папку «Content» зарегистрированной установки Fallout 76 для Xbox PC.",
        "ptbr": "Selecione a pasta “Content” da instalação registrada do Fallout 76 para Xbox PC.",
    },
    "Xbox registration or game install changed": {
        "de": "Die Xbox-Registrierung oder die Spielinstallation hat sich geändert.",
        "fr": "L’enregistrement Xbox ou l’installation du jeu a changé.",
        "ru": "Регистрация Xbox или установка игры изменилась.",
        "ptbr": "O registro do Xbox ou a instalação do jogo mudou.",
    },
    "Compatibility Mode needs a fully installed, registered Steam game": {
        "de": "Für den Kompatibilitätsmodus muss das Spiel in Steam vollständig installiert und registriert sein.",
        "fr": "Le mode de compatibilité exige que le jeu soit entièrement installé et enregistré sur Steam.",
        "ru": "Для режима совместимости игра должна быть полностью установлена и зарегистрирована в Steam.",
        "ptbr": "O modo de compatibilidade exige que o jogo esteja totalmente instalado e registrado no Steam.",
    },
    "Unsupported or changed game build: Fallout76.exe. Check Nexus for an updated package or enable Compatibility Mode.": {
        "de": "Nicht unterstützte oder geänderte Spielversion (Fallout76.exe). Suche auf Nexus nach einem aktualisierten Paket oder aktiviere den Kompatibilitätsmodus.",
        "fr": "Version du jeu non prise en charge ou modifiée (Fallout76.exe). Recherchez un paquet à jour sur Nexus ou activez le mode de compatibilité.",
        "ru": "Версия игры не поддерживается или изменилась (Fallout76.exe). Проверьте наличие обновлённого пакета на Nexus или включите режим совместимости.",
        "ptbr": "Versão do jogo incompatível ou alterada (Fallout76.exe). Procure um pacote atualizado no Nexus ou ative o modo de compatibilidade.",
    },
    "Xbox PC build changed. Check Nexus or enable Compatibility Mode.": {
        "de": "Die Xbox PC-Version hat sich geändert. Suche auf Nexus nach einem Update oder aktiviere den Kompatibilitätsmodus.",
        "fr": "La version Xbox PC a changé. Consultez Nexus ou activez le mode de compatibilité.",
        "ru": "Версия для Xbox PC изменилась. Проверьте обновления на Nexus или включите режим совместимости.",
        "ptbr": "A versão do Xbox PC mudou. Consulte o Nexus ou ative o modo de compatibilidade.",
    },
    "Compatibility Mode needs the signed original archive: ": {
        "de": "Der Kompatibilitätsmodus benötigt das im signierten Paket angegebene Originalarchiv: ",
        "fr": "Le mode de compatibilité exige l’archive d’origine indiquée dans le paquet signé : ",
        "ru": "Для режима совместимости нужен исходный архив, указанный в подписанном пакете: ",
        "ptbr": "O modo de compatibilidade exige o arquivo original indicado no pacote assinado: ",
    },
    "Fallout 76 started during installation; stop and recover": {
        "de": "Fallout 76 wurde während der Installation gestartet. Schließe das Spiel und führe die Wiederherstellung aus.",
        "fr": "Fallout 76 a démarré pendant l’installation. Fermez le jeu et lancez la récupération.",
        "ru": "Во время установки запустилась Fallout 76. Закройте игру и выполните восстановление.",
        "ptbr": "O Fallout 76 foi iniciado durante a instalação. Feche o jogo e execute a recuperação.",
    },
    "The registered game build changed; recovery is held for the recorded build": {
        "de": "Die registrierte Spielversion hat sich geändert. Die Wiederherstellung erfordert die zuvor aufgezeichnete Version.",
        "fr": "La version enregistrée du jeu a changé. La récupération reste bloquée tant que la version consignée n’est pas disponible.",
        "ru": "Зарегистрированная версия игры изменилась. Для восстановления требуется ранее записанная версия.",
        "ptbr": "A versão registrada do jogo mudou. A recuperação está suspensa até que a versão registrada anteriormente esteja disponível.",
    },
    "Recovery is held for the recorded game build": {
        "de": "Die Wiederherstellung ist nur mit der aufgezeichneten Spielversion möglich.",
        "fr": "La récupération nécessite la version du jeu consignée lors de l’opération.",
        "ru": "Для восстановления нужна версия игры, записанная при выполнении операции.",
        "ptbr": "A recuperação exige a versão do jogo registrada durante a operação.",
    },
    "The game master changed": {
        "de": "Die Hauptdatei des Spiels hat sich geändert.",
        "fr": "Le fichier principal du jeu a changé.",
        "ru": "Основной файл игры изменился.",
        "ptbr": "O arquivo principal do jogo foi alterado.",
    },
    "The saved Localization archive must match the certified game build": {
        "de": "Das gesicherte Localization-Archiv muss zur zertifizierten Spielversion passen.",
        "fr": "L’archive « Localization » sauvegardée doit correspondre à la version certifiée du jeu.",
        "ru": "Сохранённый архив Localization должен соответствовать сертифицированной версии игры.",
        "ptbr": "O arquivo “Localization” salvo deve corresponder à versão certificada do jogo.",
    },
    "Recover the interrupted protected operation first": {
        "de": "Führe zuerst die Wiederherstellung für den unterbrochenen geschützten Vorgang aus.",
        "fr": "Récupérez d’abord l’opération protégée interrompue.",
        "ru": "Сначала восстановите прерванную защищённую операцию.",
        "ptbr": "Primeiro, recupere a operação protegida interrompida.",
    },
    "The pending operation needs its recorded build identity": {
        "de": "Der ausstehende Vorgang benötigt die gespeicherte Kennung der Spielversion.",
        "fr": "L’opération en attente nécessite l’identifiant de version du jeu consigné à son démarrage.",
        "ru": "Для незавершённой операции нужен записанный идентификатор версии игры.",
        "ptbr": "A operação pendente exige a identificação da versão do jogo registrada no início da operação.",
    },
    "The protected move has no matching recovery journal": {
        "de": "Für die geschützte Dateiverschiebung fehlt das passende Wiederherstellungsprotokoll.",
        "fr": "Aucun journal de récupération ne correspond au déplacement protégé du fichier.",
        "ru": "Для защищённого перемещения файла нет соответствующего журнала восстановления.",
        "ptbr": "Não há um registro de recuperação correspondente à movimentação protegida do arquivo.",
    },
    "File changed before protected move: ": {
        "de": "Die Datei wurde vor dem geschützten Verschieben geändert: ",
        "fr": "Le fichier a été modifié avant son déplacement protégé : ",
        "ru": "Файл изменился до защищённого перемещения: ",
        "ptbr": "O arquivo mudou antes da movimentação protegida: ",
    },
    "Invalid protected move target": {
        "de": "Ungültiges Ziel für die geschützte Dateiverschiebung.",
        "fr": "Destination non valide pour le déplacement protégé du fichier.",
        "ru": "Недопустимое место назначения для защищённого перемещения файла.",
        "ptbr": "Destino inválido para a movimentação protegida do arquivo.",
    },
    "Invalid protected move identifier": {
        "de": "Ungültige Kennung der geschützten Dateiverschiebung.",
        "fr": "Identifiant du déplacement protégé du fichier non valide.",
        "ru": "Недопустимый идентификатор защищённого перемещения файла.",
        "ptbr": "Identificador inválido da movimentação protegida do arquivo.",
    },
    "Invalid protected move hashes": {
        "de": "Ungültige Prüfsummen für die geschützte Dateiverschiebung.",
        "fr": "Sommes de contrôle non valides pour le déplacement protégé du fichier.",
        "ru": "Недопустимые контрольные суммы защищённого перемещения файла.",
        "ptbr": "Somas de verificação inválidas para a movimentação protegida do arquivo.",
    },
    "Protected recovery original changed": {
        "de": "Die geschützte Originaldatei für die Wiederherstellung wurde geändert.",
        "fr": "Le fichier d’origine protégé destiné à la récupération a été modifié.",
        "ru": "Защищённый исходный файл для восстановления изменён.",
        "ptbr": "O arquivo original protegido para recuperação foi alterado.",
    },
    "Missing protected recovery original": {
        "de": "Die geschützte Originaldatei für die Wiederherstellung fehlt.",
        "fr": "Le fichier d’origine protégé destiné à la récupération est manquant.",
        "ru": "Защищённый исходный файл для восстановления отсутствует.",
        "ptbr": "O arquivo original protegido para recuperação está ausente.",
    },
    "Recover the unfinished protected move first": {
        "de": "Führe zuerst die Wiederherstellung für die unvollständige geschützte Dateiverschiebung aus.",
        "fr": "Récupérez d’abord le déplacement protégé du fichier resté en attente.",
        "ru": "Сначала восстановите незавершённое защищённое перемещение файла.",
        "ptbr": "Primeiro, recupere a movimentação protegida do arquivo que ficou pendente.",
    },
    "Protected move target changed; recovery is required": {
        "de": "Das Ziel der geschützten Dateiverschiebung wurde geändert. Eine Wiederherstellung ist erforderlich.",
        "fr": "La destination du déplacement protégé du fichier a changé. Une récupération est nécessaire.",
        "ru": "Целевой файл изменился при защищённом перемещении. Требуется восстановление.",
        "ptbr": "O destino da movimentação protegida do arquivo mudou. É necessário executar a recuperação.",
    },
    "The protected move is not part of the recorded transaction": {
        "de": "Die geschützte Dateiverschiebung gehört nicht zum protokollierten Vorgang.",
        "fr": "Le déplacement protégé du fichier ne fait pas partie de la transaction enregistrée.",
        "ru": "Защищённое перемещение файла не входит в записанную транзакцию.",
        "ptbr": "A movimentação protegida do arquivo não faz parte da transação registrada.",
    },
    "Another program changed ": {
        "de": "Ein anderes Programm hat diese Datei geändert: ",
        "fr": "Un autre programme a modifié ",
        "ru": "Другая программа изменила файл ",
        "ptbr": "Outro programa alterou ",
    },
    "; its file was retained": {
        "de": ". Die geänderte Datei wurde beibehalten",
        "fr": ". Le fichier modifié a été conservé",
        "ru": ". Изменённый файл сохранён",
        "ptbr": ". O arquivo alterado foi mantido",
    },
    "FALLOUT 76\nSTEAM / XBOX PC\n13 CONTENT LANGUAGES": {
        "de": "FALLOUT 76\nSTEAM / XBOX PC\n13 INHALTSSPRACHEN",
        "fr": "FALLOUT 76\nSTEAM / XBOX PC\n13 LANGUES DE CONTENU",
        "ru": "FALLOUT 76\nSTEAM / XBOX PC\n13 ЯЗЫКОВ КОНТЕНТА",
        "ptbr": "FALLOUT 76\nSTEAM / XBOX PC\nCONTEÚDO EM 13 IDIOMAS",
    },
    "A game file changed after compatibility verification; nothing was installed": {
        "de": "Eine Spieldatei hat sich nach der Kompatibilitätsprüfung geändert. Es wurde nichts installiert.",
        "fr": "Un fichier du jeu a changé après la vérification de compatibilité. Rien n’a été installé.",
        "ru": "После проверки совместимости изменился файл игры. Ничего не установлено.",
        "ptbr": "Um arquivo do jogo mudou após a verificação de compatibilidade. Nada foi instalado.",
    },
    "A game file changed during preparation; nothing was installed": {
        "de": "Eine Spieldatei hat sich während der Vorbereitung geändert. Es wurde nichts installiert.",
        "fr": "Un fichier du jeu a changé pendant la préparation. Rien n’a été installé.",
        "ru": "Во время подготовки изменился файл игры. Ничего не установлено.",
        "ptbr": "Um arquivo do jogo mudou durante a preparação. Nada foi instalado.",
    },
    "Unable to verify the locked game executable": {
        "de": "Die gesperrte Programmdatei des Spiels konnte nicht geprüft werden.",
        "fr": "Impossible de vérifier l’exécutable verrouillé du jeu.",
        "ru": "Не удалось проверить заблокированный исполняемый файл игры.",
        "ptbr": "Não foi possível verificar o executável bloqueado do jogo.",
    },
    "Game executable changed before the write lock was acquired": {
        "de": "Die Programmdatei des Spiels wurde vor der Schreibsperre geändert.",
        "fr": "L’exécutable du jeu a été modifié avant le verrouillage en écriture.",
        "ru": "Исполняемый файл игры изменился до блокировки записи.",
        "ptbr": "O executável do jogo mudou antes do bloqueio de gravação.",
    },
    "Game identity size changed": {
        "de": "Die Größe einer zur Erkennung der Spielversion verwendeten Datei hat sich geändert.",
        "fr": "La taille d’un fichier servant à identifier la version du jeu a changé.",
        "ru": "Изменился размер файла, по которому определяется версия игры.",
        "ptbr": "O tamanho de um arquivo que identifica a versão do jogo mudou.",
    },
    "A linked game folder is not supported": {
        "de": "Ein verknüpfter Spielordner wird nicht unterstützt.",
        "fr": "Les dossiers de jeu liés ne sont pas pris en charge.",
        "ru": "Ссылки на папку игры не поддерживаются.",
        "ptbr": "Não há suporte para pastas do jogo vinculadas.",
    },
    "Required archive is missing: ": {
        "de": "Erforderliches Archiv fehlt: ",
        "fr": "Archive requise manquante : ",
        "ru": "Отсутствует необходимый архив: ",
        "ptbr": "Arquivo obrigatório ausente: ",
    },
    "A managed file changed outside KKS: ": {
        "de": "Eine von KKS verwaltete Datei wurde außerhalb von KKS geändert: ",
        "fr": "Un fichier géré par KKS a été modifié en dehors de KKS : ",
        "ru": "Управляемый файл был изменён вне KKS: ",
        "ptbr": "Um arquivo gerenciado foi alterado fora do KKS: ",
    },
    "Unexpected embedded asset: ": {
        "de": "Unerwartete eingebettete Ressource: ",
        "fr": "Ressource intégrée inattendue : ",
        "ru": "Неожиданный встроенный ресурс: ",
        "ptbr": "Recurso incorporado inesperado: ",
    },
    "The game update left an archive from a different build in place: ": {
        "de": "Nach dem Spielupdate ist ein Archiv einer anderen Version vorhanden: ",
        "fr": "La mise à jour du jeu a laissé une archive d’une autre version : ",
        "ru": "После обновления остался архив от другой версии игры: ",
        "ptbr": "A atualização do jogo deixou um arquivo de outra versão: ",
    },
    "Retained archive does not match the previous installation receipt: ": {
        "de": "Das verbliebene Archiv stimmt nicht mit dem Nachweis der vorherigen Installation überein: ",
        "fr": "L’archive conservée ne correspond pas au relevé de l’installation précédente : ",
        "ru": "Оставшийся архив не соответствует записи о предыдущей установке: ",
        "ptbr": "O arquivo mantido não corresponde ao registro da instalação anterior: ",
    },
    "The game update left an old archive in place: ": {
        "de": "Nach dem Spielupdate ist ein altes Archiv vorhanden: ",
        "fr": "La mise à jour du jeu a laissé une ancienne archive : ",
        "ru": "После обновления игры остался старый архив: ",
        "ptbr": "A atualização do jogo deixou um arquivo antigo: ",
    },
    "Old KKS resources remain in an updated archive. Verify the game before establishing a new baseline: ": {
        "de": "Ein aktualisiertes Archiv enthält noch alte KKS-Ressourcen. Prüfe die Spieldateien, bevor du einen neuen Ausgangszustand festlegst: ",
        "fr": "Une archive mise à jour contient encore d’anciennes ressources KKS. Vérifiez les fichiers du jeu avant de définir un nouvel état initial : ",
        "ru": "В обновлённом архиве остались старые ресурсы KKS. Проверьте файлы игры перед сохранением нового исходного состояния: ",
        "ptbr": "Um arquivo atualizado ainda contém recursos antigos do KKS. Verifique os arquivos do jogo antes de definir um novo estado inicial: ",
    },
    "A loose string table is neither new vanilla nor the receipt-owned old KKS file. It was left untouched: ": {
        "de": "Die separate Texttabelle entspricht weder der neuen Originaldatei noch der erfassten alten KKS-Datei. Sie wurde nicht verändert: ",
        "fr": "La table de textes externe ne correspond ni au nouveau fichier d’origine ni à l’ancien fichier KKS enregistré. Elle est restée intacte : ",
        "ru": "Отдельная таблица строк не совпадает ни с новым исходным файлом, ни с ранее записанным файлом KKS. Она оставлена без изменений: ",
        "ptbr": "A tabela de textos avulsa não corresponde ao novo arquivo original nem ao arquivo anterior registrado pelo KKS. Ela foi mantida intacta: ",
    },
    "The new game baseline is verified. Install will retire ": {
        "de": "Der neue Ausgangszustand des Spiels wurde geprüft. Die Installation entfernt alte KKS-Textdateien (Anzahl: ",
        "fr": "Le nouvel état initial du jeu a été vérifié. L’installation supprimera les anciens fichiers de texte de KKS (nombre : ",
        "ru": "Новое исходное состояние игры проверено. При установке будут удалены старые файлы замены строк KKS (количество: ",
        "ptbr": "O novo estado inicial do jogo foi verificado. O instalador removerá os arquivos antigos de substituição de textos do KKS (quantidade: ",
    },
    " old KKS string overrides, preserve the old backups, and install this complete package.": {
        "de": "), behält die bisherigen Sicherungen und installiert dieses vollständige Paket.",
        "fr": "), conservera les anciennes sauvegardes et installera ce paquet complet.",
        "ru": "), сохранены прежние резервные копии и установлен этот полный пакет.",
        "ptbr": "), manterá os backups anteriores e instalará este pacote completo.",
    },
    "Retained KKS archives with unchanged native identity will return to their recorded pre-KKS state first.": {
        "de": "Verbliebene KKS-Archive mit unveränderter Originalversion werden zunächst auf den gespeicherten Stand vor KKS zurückgesetzt.",
        "fr": "Les archives KKS conservées dont la version d’origine est inchangée seront d’abord rétablies dans l’état enregistré avant KKS.",
        "ru": "Сначала оставшиеся архивы KKS с неизменившейся исходной версией будут возвращены в сохранённое состояние до установки KKS.",
        "ptbr": "Os arquivos do KKS mantidos cuja versão original não mudou voltarão primeiro ao estado registrado antes da instalação do KKS.",
    },
    "The new game baseline is verified and old KKS overrides are retired. Select the new package to install.": {
        "de": "Der neue Ausgangszustand wurde geprüft und alte KKS-Ersetzungen wurden entfernt. Wähle das neue Paket zur Installation.",
        "fr": "Le nouvel état initial est vérifié et les anciens remplacements KKS sont supprimés. Sélectionnez le nouveau paquet à installer.",
        "ru": "Новое исходное состояние проверено, старые замены KKS удалены. Выберите новый пакет для установки.",
        "ptbr": "O novo estado inicial foi verificado e as substituições antigas do KKS foram removidas. Selecione o novo pacote para instalar.",
    },
    "The verified installation baseline is the recovery checkpoint. Select the content package to install again.": {
        "de": "Der geprüfte Ausgangszustand ist der Wiederherstellungspunkt. Wähle das Inhaltspaket zur erneuten Installation.",
        "fr": "L’état initial vérifié de l’installation sert de point de récupération. Sélectionnez le paquet de contenu pour le réinstaller.",
        "ru": "Проверенное исходное состояние установки сохранено как точка восстановления. Выберите пакет контента для повторной установки.",
        "ptbr": "O estado inicial verificado da instalação é o ponto de recuperação. Selecione o pacote de conteúdo para instalar novamente.",
    },
    "The repair cache is incomplete; select the same content ZIP to repair.": {
        "de": "Der Reparaturcache ist unvollständig. Wähle für die Reparatur dieselbe Inhalts-ZIP aus.",
        "fr": "Le cache de réparation est incomplet. Sélectionnez le même ZIP de contenu pour réparer l’installation.",
        "ru": "Кэш восстановления неполон. Для исправления выберите тот же ZIP-архив с контентом.",
        "ptbr": "O cache de reparo está incompleto. Selecione o mesmo ZIP de conteúdo para fazer o reparo.",
    },
    "Operation interrupted: ": {
        "de": "Vorgang unterbrochen: ",
        "fr": "Opération interrompue : ",
        "ru": "Операция прервана: ",
        "ptbr": "Operação interrompida: ",
    },
    "A target changed during installation": {
        "de": "Eine Zieldatei wurde während der Installation geändert",
        "fr": "Un fichier cible a été modifié pendant l’installation",
        "ru": "Во время установки изменился целевой файл",
        "ptbr": "Um arquivo de destino mudou durante a instalação",
    },
    "Target changed immediately before replacement": {
        "de": "Die Zieldatei wurde unmittelbar vor dem Ersetzen geändert",
        "fr": "Le fichier cible a été modifié juste avant son remplacement",
        "ru": "Целевой файл изменился непосредственно перед заменой",
        "ptbr": "O arquivo de destino mudou logo antes da substituição",
    },
    "Post-write file hash mismatch": {
        "de": "Die Prüfsumme der geschriebenen Datei stimmt nicht überein",
        "fr": "La somme de contrôle du fichier ne correspond pas après l’écriture",
        "ru": "После записи контрольная сумма файла не совпала с ожидаемой",
        "ptbr": "A soma de verificação do arquivo não confere após a gravação",
    },
    "Post-write embedded asset validation failed": {
        "de": "Die Prüfung einer eingebetteten Ressource ist nach dem Schreiben fehlgeschlagen",
        "fr": "La vérification d’une ressource intégrée a échoué après l’écriture",
        "ru": "После записи не удалось проверить встроенный ресурс",
        "ptbr": "A verificação de um recurso incorporado falhou após a gravação",
    },
    "Recovery stopped because another program changed ": {
        "de": "Die Wiederherstellung wurde gestoppt. Ein anderes Programm hat diese Datei geändert: ",
        "fr": "La récupération s’est arrêtée car un autre programme a modifié ",
        "ru": "Восстановление остановлено. Другая программа изменила файл ",
        "ptbr": "A recuperação foi interrompida porque outro programa alterou ",
    },
    ". Backups and the journal are retained.": {
        "de": ". Sicherungen und Wiederherstellungsprotokoll bleiben erhalten.",
        "fr": ". Les sauvegardes et le journal sont conservés.",
        "ru": ". Резервные копии и журнал сохранены.",
        "ptbr": ". Os backups e o registro foram mantidos.",
    },
    "Target changed during recovery": {
        "de": "Die Zieldatei wurde während der Wiederherstellung geändert",
        "fr": "Le fichier cible a été modifié pendant la récupération",
        "ru": "Во время восстановления изменился целевой файл",
        "ptbr": "O arquivo de destino mudou durante a recuperação",
    },
    "Recovery verification failed": {
        "de": "Die Prüfung der Wiederherstellung ist fehlgeschlagen",
        "fr": "La vérification de la récupération a échoué",
        "ru": "Не удалось проверить результат восстановления",
        "ptbr": "A verificação da recuperação falhou",
    },
    "A required restoration backup is missing or damaged": {
        "de": "Eine für die Wiederherstellung benötigte Sicherung fehlt oder ist beschädigt",
        "fr": "Une sauvegarde nécessaire à la restauration est manquante ou endommagée",
        "ru": "Резервная копия, необходимая для восстановления, отсутствует или повреждена",
        "ptbr": "Um backup necessário para a restauração está ausente ou danificado",
    },
    "Operation failed and was rolled back: ": {
        "de": "Vorgang fehlgeschlagen und rückgängig gemacht: ",
        "fr": "L’opération a échoué et les modifications ont été annulées : ",
        "ru": "Операция завершилась ошибкой, изменения отменены: ",
        "ptbr": "A operação falhou e as alterações foram desfeitas: ",
    },
    "Do not launch the game until recovery succeeds.": {
        "de": "Starte das Spiel erst nach erfolgreicher Wiederherstellung.",
        "fr": "Ne lancez pas le jeu tant que la récupération n’a pas réussi.",
        "ru": "Не запускайте игру до успешного завершения восстановления.",
        "ptbr": "Não inicie o jogo até concluir a recuperação com sucesso.",
    },
}
for _content_code in NEW_CONTENT_LANGUAGES:
    # Hints also appear after the file count in the selected package caption.
    _name = CONTENT_NAMES[_content_code]
    STOREFRONT_TEXT[CONTENT_HINTS[_content_code]] = {
        "de": f"Inhaltssprache: {_name}. Wähle dieselbe Sprache für Fallout 76.",
        "fr": f"Langue du contenu : {_name}. Choisissez la même langue pour Fallout 76.",
        "ru": f"Язык контента: {_name}. Выберите тот же язык для Fallout 76.",
        "ptbr": f"Idioma do conteúdo: {_name}. Selecione o mesmo idioma de Fallout 76.",
    }
for _source, _translations in STOREFRONT_TEXT.items():
    for _code, _catalog in (("de", DE), ("fr", FR), ("ru", RU), ("ptbr", PTBR)):
        _catalog[_source] = _translations[_code]


def translate(text, language):
    from . import i18n_baseline
    if text in MODE_TEXT.get(language, {}):
        return MODE_TEXT[language][text]
    catalog = {"de": DE, "fr": FR, "ru": RU, "ptbr": PTBR}.get(language)
    if catalog is None:
        return text
    catalog = dict(catalog, **getattr(i18n_baseline, language.upper(), {}))
    if text in catalog:
        return catalog[text]
    # Translate the framing text only. A path can itself contain words from
    # the language catalog, and must always be displayed verbatim.
    prefix, separator, path = text.partition(": ")
    if separator and prefix + separator in STOREFRONT_TEXT and not prefix.startswith("Operation "):
        return catalog[prefix + separator] + path
    for changed, retained in (
        ("Another program changed ", "; its file was retained"),
        ("Recovery stopped because another program changed ", ". Backups and the journal are retained."),
    ):
        if text.startswith(changed) and text.endswith(retained):
            return catalog[changed] + text[len(changed):-len(retained)] + catalog[retained]
    # Manager can wrap an engine interruption in its own recovery failure.
    # Split the outermost frame first so paths never enter fragment replacement.
    for heading, warning in (
        ("Operation stopped: ", "Backups and journals are retained."),
        ("Operation interrupted: ", "Do not launch the game until recovery succeeds."),
    ):
        if text.startswith(heading) and text.endswith(". " + warning):
            attention = "Recovery needs attention: "
            detail = text[len(heading):-(len(warning) + 2)]
            cause, split, recovery = detail.rpartition(". " + attention)
            if split:
                return (translate(heading, language) + translate(cause, language).removesuffix(".")
                        + ". " + catalog[attention] + translate(recovery, language).removesuffix(".")
                        + ". " + catalog[warning])
    rolled_back = "Operation failed and was rolled back: "
    if text.startswith(rolled_back):
        return catalog[rolled_back] + translate(text[len(rolled_back):], language)
    # Complete user-facing sentence fragments; paths and package names stay exact.
    for source, target in sorted(catalog.items(), key=lambda p: len(p[0]), reverse=True):
        if len(source) > 18:
            text = text.replace(source, target)
    for source, target in {"de": PREFIXES, "fr": FR_PREFIXES, "ru": RU_PREFIXES, "ptbr": PTBR_PREFIXES}[language].items():
        text = text.replace(source, target)
    if language in ("fr", "ru", "ptbr"):
        patterns = {
            "ptbr": (r" · assinatura e todos os \1 arquivos verificados",
                     r"\1 de \2 arquivos de conteúdo diferem.",
                     r"Pacote de conteúdo \1 verificado.",
                     " Selecionado: ", " Instalado: ", " instalado e verificado."),
            "fr": (
                r" · signature et \1 fichiers vérifiés",
                r"\1 fichiers de contenu sur \2 diffèrent.",
                r"Paquet de contenu \1 vérifié.",
                " Sélectionné : ",
                " Installé : ",
                " installé et vérifié.",
            ),
            "ru": (
                r" · подпись и все файлы (\1) проверены",
                r"Отличаются файлы контента: \1 из \2.",
                r"Пакет контента \1 проверен.",
                " Выбрано: ",
                " Установлено: ",
                " установлен и проверен.",
            ),
        }[language]
        text = re.sub(r" · signature and all (\d+) files verified", patterns[0], text)
        text = re.sub(r"(\d+) of (\d+) content files differ\.", patterns[1], text)
        text = re.sub(r"^Verified (KKS .*) content package\.$", patterns[2], text)
        return (
            text.replace(" Selected: ", patterns[3])
            .replace(" Installed: ", patterns[4])
            .replace(" installed and verified.", patterns[5])
        )
    text = re.sub(
        r" · signature and all (\d+) files verified",
        r" · Signatur und alle \1 Dateien geprüft",
        text,
    )
    text = re.sub(
        r"(\d+) of (\d+) content files differ\.",
        r"\1 von \2 Inhaltsdateien unterscheiden sich.",
        text,
    )
    text = re.sub(r"^Verified (KKS .*) content package\.$", r"Inhaltspaket \1 geprüft.", text)
    text = text.replace(" Selected: ", " Ausgewählt: ").replace(" Installed: ", " Installiert: ")
    text = text.replace(" installed and verified.", " installiert und geprüft.")
    return text


def preference_path():
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "KKS/installer-language.json"


def load_language():
    try:
        p = preference_path()
        if p.stat().st_size <= 1024:
            value = json.loads(p.read_text("utf8")).get("language")
            if value in LANGUAGE_NAMES:
                return value
    except (OSError, ValueError, AttributeError):
        pass
    try:
        if os.name == "nt":
            primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
            return {7: "de", 12: "fr", 25: "ru", 22: "ptbr"}.get(primary, "en")
    except (AttributeError, OSError):
        pass
    return "en"


def save_language(language):
    if language not in LANGUAGE_NAMES:
        return False
    try:
        p = preference_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + "." + uuid.uuid4().hex + ".tmp")
        tmp.write_text(json.dumps({"language": language}) + "\n", "utf8")
        os.replace(tmp, p)
        return True
    except OSError:
        return False
