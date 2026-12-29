"""Localized text shared by installer dialogs and offline agreement reports."""

AGREEMENT = {
    "en": (
        "KKSInstaller needs Microsoft code to run on Windows. These terms cover only that code, "
        "including the parts built into Python.\n\n"
        "Using the installer\n\n"
        "Use these files only on authorized Microsoft platforms. Keep all copyright, trademark "
        "and patent notices intact. Don’t include the files in software that’s malicious, deceptive or illegal.\n\n"
        "Sharing KKSInstaller\n\n"
        "The easiest way to share KKSInstaller is to send the official download link.\n\n"
        "To distribute a copy yourself, you need permission. Keep the Microsoft files unchanged "
        "and bundled with KKSInstaller. Everyone who receives a copy must agree to terms that "
        "protect the code at least as much as Microsoft’s do.\n\n"
        "If you build an app, don’t use Microsoft trademarks in its name or suggest that "
        "Microsoft made or endorsed it.\n\n"
        "The MIT license covers KKSInstaller’s own code."
    ),
    "de": (
        "KKSInstaller braucht Microsoft-Code, um unter Windows zu laufen. Diese Bedingungen "
        "gelten nur für diesen Code, auch für die in Python enthaltenen Teile.\n\n"
        "Das Installationsprogramm verwenden\n\n"
        "Nutze diese Dateien nur auf zugelassenen Microsoft-Plattformen. Lass alle Urheberrechts-, "
        "Marken- und Patenthinweise unverändert. Binde die Dateien nicht in schädliche, "
        "irreführende oder rechtswidrige Software ein.\n\n"
        "KKSInstaller weitergeben\n\n"
        "Am einfachsten schickst du den offiziellen Downloadlink für KKSInstaller.\n\n"
        "Um selbst eine Kopie weiterzugeben, brauchst du die Erlaubnis dazu. Gib die Microsoft-Dateien "
        "unverändert und nur zusammen mit KKSInstaller weiter. Wer eine Kopie erhält, muss Bedingungen "
        "zustimmen, die den Code mindestens so gut schützen wie die von Microsoft.\n\n"
        "Wenn du eine App entwickelst, verwende keine Microsoft-Marken im Namen und erwecke nicht "
        "den Eindruck, Microsoft habe die App entwickelt oder empfohlen.\n\n"
        "Für den eigenen Code von KKSInstaller gilt die MIT-Lizenz."
    ),
    "fr": (
        "KKSInstaller utilise du code Microsoft pour fonctionner sous Windows. Ces conditions concernent "
        "uniquement ce code, y compris les parties intégrées à Python.\n\n"
        "Utiliser le programme d’installation\n\n"
        "Utilisez ces fichiers uniquement sur les plateformes Microsoft autorisées. Conservez toutes les "
        "mentions de droits d’auteur, de marques et de brevets. N’intégrez pas ces fichiers à des logiciels "
        "malveillants, trompeurs ou illicites.\n\n"
        "Partager KKSInstaller\n\n"
        "Le plus simple est d’envoyer le lien de téléchargement officiel de KKSInstaller.\n\n"
        "Pour distribuer vous-même une copie, vous devez en avoir l’autorisation. Distribuez les fichiers "
        "Microsoft sans les modifier et uniquement avec KKSInstaller. Toute personne qui reçoit une copie "
        "doit accepter des conditions qui protègent le code au moins autant que celles de Microsoft.\n\n"
        "Si vous créez une application, n’utilisez aucune marque Microsoft dans son nom et ne laissez pas "
        "entendre que Microsoft l’a créée ou approuvée.\n\n"
        "La licence MIT couvre le code propre à KKSInstaller."
    ),
    "ru": (
        "Для работы в Windows установщику KKSInstaller нужен код Microsoft. Эти условия касаются "
        "только этого кода, включая его части, встроенные в Python.\n\n"
        "Использование установщика\n\n"
        "Используйте эти файлы только на разрешённых платформах Microsoft. Сохраняйте без изменений "
        "все уведомления об авторских правах, товарных знаках и патентах. Не включайте файлы во "
        "вредоносные программы или программы, которые вводят в заблуждение либо нарушают закон.\n\n"
        "Как поделиться KKSInstaller\n\n"
        "Проще всего отправить ссылку на официальный сайт для скачивания KKSInstaller.\n\n"
        "Для самостоятельного распространения копии нужно разрешение. Передавайте файлы Microsoft "
        "без изменений и только в составе KKSInstaller. Каждый получатель копии должен принять условия, "
        "которые защищают код как минимум в той же мере, что и условия Microsoft.\n\n"
        "Если вы создаёте приложение, не используйте товарные знаки Microsoft в его названии и не "
        "создавайте впечатления, что Microsoft разработала или одобрила его.\n\n"
        "На собственный код KKSInstaller распространяется лицензия MIT."
    ),
    "ptbr": (
        "O KKSInstaller precisa de código da Microsoft para funcionar no Windows. Estes termos se aplicam "
        "apenas a esse código, inclusive às partes integradas ao Python.\n\n"
        "Usar o instalador\n\n"
        "Use esses arquivos apenas em plataformas autorizadas da Microsoft. Mantenha intactos todos os "
        "avisos de direitos autorais, marcas e patentes. Não inclua os arquivos em programas maliciosos, "
        "enganosos ou ilegais.\n\n"
        "Compartilhar o KKSInstaller\n\n"
        "A maneira mais fácil de compartilhar o KKSInstaller é enviar o link oficial de download.\n\n"
        "Para distribuir uma cópia por conta própria, você precisa de autorização. Mantenha os arquivos "
        "da Microsoft intactos e junto com o KKSInstaller. Quem receber uma cópia deve aceitar termos que "
        "protejam o código pelo menos tanto quanto os da Microsoft.\n\n"
        "Se criar um aplicativo, não use marcas da Microsoft no nome dele nem dê a entender que a "
        "Microsoft o criou ou aprovou.\n\n"
        "A licença MIT cobre o código próprio do KKSInstaller."
    ),
}

DISCLOSURE = {
    "en": ("Full terms and conditions", "Back to summary", "Summary", "Full terms"),
    "de": ("Vollständige Bedingungen", "Zurück zur Übersicht", "Übersicht", "Volltext"),
    "fr": ("Conditions générales complètes", "Revenir au résumé", "Résumé", "Texte intégral"),
    "ptbr": ("Termos e condições completos", "Voltar ao resumo", "Resumo", "Texto integral"),
    "ru": ("Полный текст условий", "Вернуться к обзору", "Обзор", "Полный текст"),
}

LABELS = {
    "en": (
        "Microsoft runtime terms", "I agree", "Decline",
        "“I agree” covers the full terms. We’ll remember your choice on this PC until the terms change.",
        "KKS couldn’t save your choice, so nothing started. Check that you can save files in your Windows profile, then try again.",
    ),
    "de": (
        "Microsoft-Laufzeitbedingungen", "Ich stimme zu", "Ablehnen",
        "Deine Zustimmung gilt für die vollständigen Bedingungen. Wir speichern sie auf diesem PC, bis sich die Bedingungen ändern.",
        "KKS konnte deine Auswahl nicht speichern. Es wurde nichts gestartet. Prüfe, ob du in deinem Windows-Profil Dateien speichern kannst, und versuche es erneut.",
    ),
    "fr": (
        "Conditions des composants Microsoft", "J’accepte", "Refuser",
        "Votre accord porte sur les conditions complètes. Il reste sur ce PC jusqu’à leur modification.",
        "KKS n’a pas pu enregistrer votre choix. Aucune opération n’a démarré. Vérifiez que vous pouvez enregistrer des fichiers dans votre profil Windows, puis réessayez.",
    ),
    "ru": (
        "Условия для компонентов Microsoft", "Принимаю", "Отклонить",
        "Вы соглашаетесь со всеми условиями. Ваше согласие сохраняется на этом ПК до их изменения.",
        "KKS не удалось сохранить ваш выбор. Операция не начата. Проверьте, можно ли сохранять файлы в вашем профиле Windows, и повторите попытку.",
    ),
    "ptbr": (
        "Termos dos componentes Microsoft", "Concordo", "Recusar",
        "O aceite se aplica aos termos completos. Ele fica salvo neste PC até os termos mudarem.",
        "O KKS não conseguiu salvar sua escolha. Nenhuma ação foi iniciada. Confira se você consegue salvar arquivos no seu perfil do Windows e tente de novo.",
    ),
}

COMPATIBILITY = {
    "en": (
        "Use Compatibility Mode?",
        "First, check Nexus for a matching KKS package.",
        "If Fallout 76 has updated, you can try an older signed KKS package in Compatibility Mode. "
        "The required game files still have to pass verification.",
        "Some updates won’t work. New items may be missing KKS names or sorting icons.",
        "Use Compatibility Mode",
    ),
    "de": (
        "Kompatibilitätsmodus nutzen?",
        "Sieh zuerst auf Nexus nach, ob es ein passendes KKS-Paket gibt.",
        "Nach einem Update von Fallout 76 kannst du ein älteres signiertes KKS-Paket im "
        "Kompatibilitätsmodus ausprobieren. Die benötigten Spieldateien müssen die Prüfung weiterhin bestehen.",
        "Das klappt nicht bei jedem Update. Bei neuen Gegenständen können KKS-Namen oder Sortiersymbole fehlen.",
        "Kompatibilitätsmodus nutzen",
    ),
    "fr": (
        "Utiliser le mode de compatibilité ?",
        "Vérifiez d’abord si un paquet KKS adapté est disponible sur Nexus.",
        "Après une mise à jour de Fallout 76, vous pouvez essayer un ancien paquet KKS signé en "
        "mode de compatibilité. Les fichiers du jeu requis doivent toujours réussir la vérification.",
        "Certaines mises à jour sont incompatibles. Les nouveaux objets peuvent manquer de noms KKS ou d’icônes de tri.",
        "Activer le mode de compatibilité",
    ),
    "ru": (
        "Включить режим совместимости?",
        "Сначала проверьте, есть ли на Nexus подходящий пакет KKS.",
        "После обновления Fallout 76 можно попробовать более ранний подписанный пакет KKS в режиме "
        "совместимости. Нужные файлы игры по-прежнему должны пройти проверку.",
        "Режим работает не со всеми обновлениями. У новых предметов могут отсутствовать названия KKS или значки сортировки.",
        "Включить режим совместимости",
    ),
    "ptbr": (
        "Usar o modo de compatibilidade?",
        "Primeiro, veja se há um pacote do KKS para a sua versão no Nexus.",
        "Se o Fallout 76 foi atualizado, você pode testar um pacote assinado mais antigo do KKS no "
        "modo de compatibilidade. Os arquivos necessários do jogo ainda precisam passar pela verificação.",
        "Algumas atualizações são incompatíveis. Itens novos podem ficar sem nomes do KKS ou ícones de classificação.",
        "Usar o modo de compatibilidade",
    ),
}

CAPTIONS = {
    "en": {
        "license": "LICENSE", "update": "GAME UPDATE", "conflict": "EXISTING MODS",
        "package": "CONTENT PACKAGE", "working": "IN PROGRESS", "error": "ERROR",
        "close": "Close", "cancel": "Cancel",
    },
    "de": {
        "license": "LIZENZ", "update": "SPIELUPDATE", "conflict": "VORHANDENE MODS",
        "package": "INHALTSPAKET", "working": "IN ARBEIT", "error": "FEHLER",
        "close": "Schließen", "cancel": "Abbrechen",
    },
    "fr": {
        "license": "LICENCE", "update": "MISE À JOUR DU JEU", "conflict": "MODS EXISTANTS",
        "package": "PAQUET DE CONTENU", "working": "EN COURS", "error": "ERREUR",
        "close": "Fermer", "cancel": "Annuler",
    },
    "ru": {
        "license": "ЛИЦЕНЗИЯ", "update": "ОБНОВЛЕНИЕ ИГРЫ", "conflict": "УСТАНОВЛЕННЫЕ МОДЫ",
        "package": "ПАКЕТ КОНТЕНТА", "working": "ИДЁТ РАБОТА", "error": "ОШИБКА",
        "close": "Закрыть", "cancel": "Отмена",
    },
    "ptbr": {
        "license": "LICENÇA", "update": "ATUALIZAÇÃO DO JOGO", "conflict": "MODS EXISTENTES",
        "package": "PACOTE DE CONTEÚDO", "working": "EM ANDAMENTO", "error": "ERRO",
        "close": "Fechar", "cancel": "Cancelar",
    },
}

MODIFICATIONS = {
    "en": (
        "Replace modified files?",
        "Some files KKS needs to update have already changed. Another interface, sorting or icon mod may use them.",
        "KKS will back up their current state before replacing them. Use Restore Baseline to bring them back later.",
        "Review the affected files before you continue.",
        "Replace files and install",
    ),
    "de": (
        "Geänderte Dateien ersetzen?",
        "Einige Dateien, die KKS aktualisieren muss, wurden bereits geändert. Vielleicht nutzt sie eine "
        "andere Mod für die Oberfläche, Sortierung oder Symbole.",
        "KKS sichert die Dateien, bevor es sie ersetzt. Mit „Ausgangszustand wiederherstellen“ kannst du "
        "sie später zurückholen.",
        "Prüfe die betroffenen Dateien, bevor du fortfährst.",
        "Ersetzen und installieren",
    ),
    "fr": (
        "Remplacer les fichiers modifiés ?",
        "Certains fichiers à mettre à jour ont déjà été modifiés. Un autre mod d’interface, de tri ou "
        "d’icônes peut les utiliser.",
        "KKS sauvegardera ces fichiers avant de les remplacer. Utilisez « Restaurer l’état initial » "
        "pour les récupérer plus tard.",
        "Vérifiez les fichiers concernés avant de continuer.",
        "Remplacer et installer",
    ),
    "ru": (
        "Заменить изменённые файлы?",
        "Некоторые файлы, которые KKS нужно обновить, уже изменены. Их может использовать другой мод "
        "интерфейса, сортировки или значков.",
        "Перед заменой KKS сохранит копии этих файлов. Чтобы вернуть их позже, нажмите «Восстановить "
        "исходное состояние».",
        "Проверьте список файлов перед продолжением.",
        "Заменить и установить",
    ),
    "ptbr": (
        "Substituir arquivos modificados?",
        "Alguns arquivos que o KKS precisa atualizar já foram alterados. Outro mod de interface, "
        "classificação ou ícones pode usá-los.",
        "O KKS salvará uma cópia dos arquivos antes de substituí-los. Use “Restaurar estado inicial” "
        "para recuperá-los depois.",
        "Confira os arquivos afetados antes de continuar.",
        "Substituir e instalar",
    ),
}


# Keep the player instructions separate from the optional command-line syntax.
MISSING_PACKAGE = {
    "en": (
        "Choose a KKS package to check",
        "KKS didn’t receive a ZIP file to check.\n\n"
        "Open KKSInstaller and select your Fallout 76 folder. Drag the KKS content ZIP onto the window "
        "or click “Choose package…”. Don’t extract the ZIP first.",
        "Using the command line? Add --package followed by the path to your ZIP file.",
    ),
    "de": (
        "KKS-Paket zum Prüfen wählen",
        "KKS hat keine ZIP-Datei zum Prüfen erhalten.\n\n"
        "Öffne KKSInstaller und wähle deinen Fallout-76-Ordner. Ziehe die KKS-Inhalts-ZIP ins Fenster "
        "oder klicke auf „Paket auswählen…“. Entpacke die ZIP-Datei nicht.",
        "Über die Befehlszeile? Gib nach --package den Pfad zur ZIP-Datei an.",
    ),
    "fr": (
        "Choisissez le paquet KKS à vérifier",
        "KKS n’a reçu aucun fichier ZIP à vérifier.\n\n"
        "Ouvrez KKSInstaller et sélectionnez le dossier de Fallout 76. Glissez le ZIP de contenu KKS "
        "dans la fenêtre ou cliquez sur « Choisir un paquet… ». Ne décompressez pas le ZIP.",
        "En ligne de commande, ajoutez --package suivi du chemin du fichier ZIP.",
    ),
    "ru": (
        "Выберите пакет KKS для проверки",
        "KKS не получил ZIP-архив для проверки.\n\n"
        "Откройте KKSInstaller и выберите папку Fallout 76. Перетащите ZIP-архив с содержимым KKS "
        "в окно или нажмите «Выбрать пакет…». Не распаковывайте архив.",
        "В командной строке добавьте --package и укажите путь к ZIP-архиву.",
    ),
    "ptbr": (
        "Escolha um pacote KKS para verificar",
        "O KKS não recebeu um arquivo ZIP para verificar.\n\n"
        "Abra o KKSInstaller e selecione a pasta do Fallout 76. Arraste o ZIP de conteúdo do KKS "
        "para a janela ou clique em “Escolher pacote…”. Não extraia o ZIP.",
        "Na linha de comando, adicione --package seguido do caminho do arquivo ZIP.",
    ),
}

MISSING_GAME = {
    "en": (
        "Choose your Fallout 76 folder",
        "KKS needs to know where Fallout 76 is installed.\n\nOpen KKSInstaller and click “Browse…”. "
        "Select the Fallout 76 folder for Steam or the game’s Content folder for Xbox PC.",
        "Using the command line? Add --game followed by the path to that folder.",
    ),
    "de": (
        "Fallout-76-Ordner wählen",
        "KKS braucht den Installationsort von Fallout 76.\n\nÖffne KKSInstaller und klicke auf „Durchsuchen…“. "
        "Wähle bei Steam den Fallout-76-Ordner und bei Xbox PC den Ordner „Content“ des Spiels.",
        "Über die Befehlszeile? Gib nach --game den Pfad zu diesem Ordner an.",
    ),
    "fr": (
        "Choisissez le dossier de Fallout 76",
        "KKS doit savoir où Fallout 76 est installé.\n\nOuvrez KKSInstaller et cliquez sur « Parcourir… ». "
        "Choisissez le dossier de Fallout 76 pour Steam ou le dossier Content du jeu pour Xbox PC.",
        "En ligne de commande, ajoutez --game suivi du chemin de ce dossier.",
    ),
    "ru": (
        "Выберите папку Fallout 76",
        "Укажите, где установлена Fallout 76.\n\nОткройте KKSInstaller и нажмите «Обзор…». "
        "Для Steam выберите папку Fallout 76, а для Xbox PC — папку Content игры.",
        "В командной строке добавьте --game и укажите путь к этой папке.",
    ),
    "ptbr": (
        "Escolha a pasta do Fallout 76",
        "O KKS precisa saber onde o Fallout 76 está instalado.\n\nAbra o KKSInstaller e clique em “Procurar…”. "
        "Selecione a pasta do Fallout 76 para Steam ou a pasta Content do jogo para Xbox PC.",
        "Na linha de comando, adicione --game seguido do caminho dessa pasta.",
    ),
}


# Preserve diagnostics in Activity and CLI reports. Never suggest overriding a failed check.
_NEW_ZIP = {
    "en": "Download a fresh KKS content ZIP for your language from Nexus Mods. Select it without extracting it.",
    "de": "Lade die KKS-Inhalts-ZIP für deine Sprache erneut von Nexus Mods herunter. Wähle sie ungeöffnet aus.",
    "fr": "Téléchargez à nouveau le ZIP de contenu KKS dans votre langue sur Nexus Mods. Sélectionnez-le sans le décompresser.",
    "ru": "Заново скачайте ZIP-архив KKS для вашего языка с Nexus Mods. Выберите его, не распаковывая.",
    "ptbr": "Baixe outro ZIP de conteúdo do KKS no seu idioma no Nexus Mods. Selecione o arquivo sem extraí-lo.",
}
_WAIT = {
    "en": "Wait for the other KKS operation to finish, then try again.",
    "de": "Warte, bis der andere KKS-Vorgang beendet ist, und versuche es erneut.",
    "fr": "Attendez la fin de l’autre opération KKS, puis réessayez.",
    "ru": "Дождитесь завершения другой операции KKS и повторите попытку.",
    "ptbr": "Aguarde a outra operação do KKS terminar e tente novamente.",
}
_UPDATE = {
    "en": "Download the latest KKSInstaller from the KKS GitHub releases page, then reopen your ZIP with it.",
    "de": "Lade die neueste Version von KKSInstaller aus den KKS-Releases auf GitHub herunter und öffne damit deine ZIP-Datei.",
    "fr": "Téléchargez la dernière version de KKSInstaller sur la page des versions de KKS sur GitHub, puis ouvrez votre ZIP avec elle.",
    "ru": "Скачайте последнюю версию KKSInstaller со страницы выпусков KKS на GitHub и откройте в ней ZIP-архив.",
    "ptbr": "Baixe o KKSInstaller mais recente na página de versões do KKS no GitHub e abra o ZIP com ele.",
}
_SUPPORT = {
    "en": "Keep your backups. Note this message and ask for help on the KKS page on Nexus Mods.",
    "de": "Behalte deine Sicherungen. Notiere diese Meldung und bitte auf der KKS-Seite bei Nexus Mods um Hilfe.",
    "fr": "Gardez vos sauvegardes. Notez ce message et demandez de l’aide sur la page KKS de Nexus Mods.",
    "ru": "Сохраните резервные копии. Запишите это сообщение и обратитесь за помощью на странице KKS на Nexus Mods.",
    "ptbr": "Mantenha os backups. Anote a mensagem e peça ajuda na página do KKS no Nexus Mods.",
}


def error_description(message, language):
    """Add a safe next step to blocked actions, keeping existing instructions intact."""
    from .i18n import translate

    reason = translate(message, language)
    if message == "Another KKS operation is already running":
        return _WAIT[language]
    if message == "This content package needs a newer KKS Installer":
        step = _UPDATE
    elif message in {
        "The KKS package signature is invalid",
        "This package is not signed by a trusted KKS publisher",
        "ZIP files do not match the signed asset profile",
        "Unexpected, duplicate or unsafe ZIP path",
        "Content ZIP is incomplete or exceeds the supported size",
        "Incomplete or oversized content package",
        "Unsupported, multipart, ZIP64, or malformed ZIP directory",
    } or message.startswith("Could not verify this content ZIP: "):
        step = _NEW_ZIP
    elif message.startswith(("Choose ", "Select ", "Review ", "Use --", "Close ", "Restore vanilla before ",
                             "Recover the interrupted ", "A cached payload is missing or damaged.")) or any(
        phrase in message for phrase in (". Check ", ". Select ", ". Close ", ". Open ", ". Keep the backups")
    ):
        return reason
    else:
        step = _SUPPORT
    if not reason.strip():
        return step[language]
    return reason.rstrip() + (" " if reason.rstrip().endswith((".", "!", "?")) else ". ") + step[language]
