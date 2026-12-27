# SC_TELEMETRY

Télémétrie pilote : un second écran pour Star Citizen, à pied et en cockpit. Le programme Windows lit la télémétrie officielle que le jeu fournit sur le PC et l'affiche dans une fenêtre.

**Projet non officiel et indépendant. Il n'est ni approuvé ni soutenu par Roberts Space Industries ou Cloud Imperium Games.**

## Télécharger

### [Télécharger Télémétrie pilote 1.1.0 pour Windows](https://github.com/Cyrnael/SC_TELEMETRY/raw/main/telechargement/Telemetrie-pilote.zip)

1. Fais un clic droit sur le fichier téléchargé, puis **Extraire tout**.
2. Ouvre le dossier et double-clique sur **Telemetrie pilote.exe**. Le réglage à faire dans le jeu s'affiche à l'écran.

Le programme n'est pas signé, donc Windows peut afficher un avertissement au premier lancement.

## Ce qu'il affiche

- À pied : santé, nourriture, eau, température, air, pression, gravité et radiation.
- En cockpit : état général du vaisseau, boucliers par côté, carburant, carburant quantique, systèmes en panne, altimètre vertical près du sol et alerte missile.
- En saut quantique : temps restant avant l'arrivée.
- Toujours : quête suivie, FPS à l'écran, FPS du serveur, ping et heure du PC.

Une valeur que le jeu ne transmet pas n'est pas affichée. Le jeu ne transmet ni la zone blessée du personnage, ni l'armure du vaisseau séparément de son état général.

## Règles suivies

- Lecture seule : aucune action n'est envoyée au jeu et aucun fichier du jeu n'est modifié.
- Tout reste sur le PC. Le code d'accès du jeu est chiffré par Windows dans `%LocalAppData%\TelemetriePilote`. Il ne doit jamais être déposé ici.
- Usage gratuit et non commercial.

L'installation dans le jeu est expliquée dans [LISEZMOI.txt](LISEZMOI.txt).

## Construire le programme

Avec Go 1.26 ou plus récent :

```sh
GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-s -w -H windowsgui" -o "Telemetrie pilote.exe" .
```

L'écran se trouve dans `ecran/`. Il est intégré au programme, mais un dossier `ecran` placé à côté de l'exe est utilisé en priorité : pour changer l'affichage, il suffit de remplacer ce dossier. Ouvrir `ecran/index.html` dans un navigateur lance la démo avec des données simulées.

## Dossiers

| Dossier | Contenu |
|---|---|
| `ecran/` | Interface, images et polices |
| `proto/`, `telemetry/` | Format de télémétrie de RSI et code Go généré à partir de ce format |
| `fauxjeu/` | Faux serveur de jeu pour les tests (code de test : `Bon-Code_42`) |
| `outils/trames.js` | Enregistre les trames simulées `frames.json` lues par le faux serveur |
| `outils/decors/` | Scripts Blender qui calculent les images |
| `telechargement/` | Programme prêt à installer |
| `licences/` | Licences des composants |

## Licences

Le contenu de `proto/` vient sans modification du [Star Citizen SDK](https://github.com/cig-oss/starcitizen-sdk), et `telemetry/` en est généré. Les deux sont soumis aux « Star Citizen Developer Terms and Licence », dans `licences/`. Les images sont des créations originales de ce projet. La police Saira est sous licence OFL.
