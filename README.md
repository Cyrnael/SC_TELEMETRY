# SecondVisor

**Français** · [English](README.en.md)

![SecondVisor, un second écran pour Star Citizen, à pied et en cockpit](docs/banniere.jpg)

Ta quête, ta santé, tes boucliers, ton carburant et le temps restant avant l'arrivée, en grand sur un second écran. Le programme lit la télémétrie officielle que Star Citizen fournit sur ton PC et l'affiche dans une fenêtre.

[![Télécharger pour Windows, gratuit](docs/telecharger.svg)](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/raw/main/telechargement/SecondVisor.zip)

**[Télécharger SecondVisor 1.3.2 pour Windows](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/raw/main/telechargement/SecondVisor.zip)**

**Projet non officiel et indépendant. Il n'est ni approuvé ni soutenu par Roberts Space Industries ou Cloud Imperium Games.**

## En images

Ces images viennent de la démo intégrée : les valeurs, les lieux et les quêtes sont simulés.

### En cockpit

![En vol : quête, boucliers par côté, armes et carburants](docs/en-vol.jpg)

Les boucliers de chaque côté, les armes prêtes, les leurres, les deux carburants et les systèmes en panne.

| Atterrissage | Prêt à décoller |
|---|---|
| ![Atterrissage : hauteur au-dessus du sol, train et VTOL](docs/atterrissage.jpg) | ![Vaisseau posé : liste des points à vérifier avant le décollage](docs/pret-a-decoller.jpg) |
| La hauteur au-dessus du sol, la vitesse de descente, le train et le VTOL. | Une fois posé, tout ce qu'il faut vérifier avant de repartir. |

### Saut quantique

![Saut quantique : calibrage, charge, puis compte à rebours jusqu'à l'arrivée](docs/saut-quantique.gif)

Le calibrage et la charge du moteur, puis le compte à rebours jusqu'à l'arrivée.

### À pied et en alerte

| À pied | Oxygène bas | Alerte missile |
|---|---|---|
| ![À pied : quête, situation, santé, nourriture, eau et oxygène](docs/a-pied.jpg) | ![Sortie dans l'espace avec une alerte d'oxygène bas](docs/eva.jpg) | ![Alerte missile en plein écran](docs/missile.jpg) |
| Santé, nourriture, eau, oxygène, radiation et températures. | L'alerte s'affiche dès que l'oxygène devient bas. | En plein écran, avec une voix. |

### En français ou en anglais

![Le panneau Paramètres : choix de la langue, voix et sons](docs/reglages.jpg)

Le bouton en haut à droite ouvre les paramètres : la langue de l'écran et de la voix, et le son. Les noms de quêtes et de lieux viennent du jeu et restent dans sa langue.

## Installer

1. [Télécharge le programme](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/raw/main/telechargement/SecondVisor.zip), fais un clic droit sur le fichier, puis **Extraire tout**.
2. Ouvre le dossier et double-clique sur **SecondVisor.exe**. Il n'est pas signé, donc Windows peut afficher un avertissement au premier lancement.
3. Dans Star Citizen, ouvre **Options > Comms, FOIP, VR & Head Tracking**, tout en bas, et règle :

| Option du jeu | Valeur |
|---|---|
| Game Telemetry | Yes |
| Game Telemetry Debug Info | Yes |
| Game Telemetry Actions | No |
| Local Services Access | Local Only |

4. Clique sur **Game Telemetry Passphrase** pour copier le code, puis colle-le dans la fenêtre du programme. Ce n'est à faire qu'une fois.

Le détail, avec le son et la désinstallation, est dans [LISEZMOI.txt](LISEZMOI.txt). Une question ou un problème ? [Écris-le ici](https://github.com/Cyrnael/SC_TELEMETRY_SecondVisor/issues).

## Tes données et le jeu

- **Lecture seule :** aucune action n'est envoyée au jeu et aucun fichier du jeu n'est modifié.
- **Tout reste sur ton PC :** le programme n'envoie rien sur Internet. Le code d'accès du jeu est chiffré par Windows dans `%LocalAppData%\SecondVisor`. Ne le partage jamais, y compris ici.
- **Usage :** gratuit et non commercial.
- **Limites :** une valeur que le jeu ne transmet pas n'est pas affichée. Le jeu ne donne ni la zone blessée du personnage, ni l'armure du vaisseau séparément de son état général.

## Soutenir le projet

Le programme est gratuit. Si tu l'aimes, tu peux m'offrir un café avec PayPal :

[![Offrez-moi un café](docs/cafe.svg)](https://paypal.me/cyrnael)

Le don est libre et va à Cyrnael, pour développer et entretenir ce programme. Il ne donne aucun avantage. Roberts Space Industries ne collecte pas ces dons et ne les approuve pas.

<details>
<summary><b>Tout ce que le programme affiche</b></summary>

- Quête suivie : titre, donneur, objectif en cours, sa progression et l'heure de fin.
- À pied : situation (juridiction, zone d'armistice, CrimeStat, argent), santé, nourriture, eau, oxygène, radiation, intoxication, températures et air respirable, avec une alerte si l'oxygène est bas.
- En cockpit : boucliers par côté, armes prêtes, leurres et brouilleurs, train d'atterrissage animé quand il est sorti ou en mouvement, VTOL quand il est actif, systèmes en panne, état du vaisseau, carburant et carburant quantique.
- Dans l'atmosphère, et près du sol s'il n'y en a pas : hauteur au-dessus du sol, en kilomètres puis en mètres, et vitesse verticale.
- Vaisseau posé : liste « Prêt à décoller » (état, carburants, boucliers, systèmes, nourriture et eau), leurres et brouilleurs restants.
- Saut quantique : calibrage et charge du moteur pendant la préparation, puis temps restant avant l'arrivée.
- Alertes : missile, avec une voix, et train d'atterrissage sorti en vol.
- Toujours : FPS à l'écran, FPS du serveur, ping et heure du PC.

Une valeur que le jeu ne transmet pas n'est pas affichée. Le vaisseau en points est une création originale, la même pour tous les vaisseaux : seul le nom affiché vient du jeu. La voix est celle installée dans Windows pour la langue choisie, sans Internet. Sans voix de femme dans cette langue, trois bips la remplacent.

</details>

## Construire le programme

Avec Go 1.26 ou plus récent :

```sh
GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-s -w -H windowsgui" -o "SecondVisor.exe" .
```

L'écran se trouve dans `ecran/`. Il est intégré au programme, mais un dossier `ecran` placé à côté de l'exe est utilisé en priorité : pour changer l'affichage, il suffit de remplacer ce dossier. Ouvrir `ecran/index.html` dans un navigateur lance la démo avec des données simulées. Les textes sont écrits en français dans cette page, et la liste `EN` au début du script en donne la traduction anglaise.

L'icône de l'exe vient de `icone_windows_amd64.syso`, que Go ajoute tout seul. Pour la refaire à partir du logo :

```sh
node outils/logo/icone.js
go run github.com/akavel/rsrc@v0.10.2 -ico outils/logo/secondvisor.ico -arch amd64 -o icone_windows_amd64.syso
```

## Dossiers

| Dossier | Contenu |
|---|---|
| `ecran/` | Interface, images et polices |
| `proto/`, `telemetry/` | Format de télémétrie de RSI et code Go généré à partir de ce format |
| `fauxjeu/` | Faux serveur de jeu pour les tests (code de test : `Bon-Code_42`) |
| `outils/trames.js` | Enregistre les trames simulées `frames.json` lues par le faux serveur |
| `outils/decors/` | Scripts Blender qui calculent les images |
| `outils/logo/` | Logo en SVG et icône Windows (`icone.js` la dessine) |
| `telechargement/` | Programme prêt à installer |
| `docs/` | Images de cette page, en anglais dans `docs/en/` |
| `licences/` | Licences des composants |

## Licences

Le contenu de `proto/` vient sans modification du [Star Citizen SDK](https://github.com/cig-oss/starcitizen-sdk), et `telemetry/` en est généré. Les deux sont soumis aux « Star Citizen Developer Terms and Licence », dans `licences/`. Les images sont des créations originales de ce projet. La police Saira est sous licence OFL.
