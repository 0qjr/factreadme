# factreadme

[English](README.md)

factreadme écrit un README de départ à partir des fichiers trouvés dans un dépôt, et vérifie qu'un README existant correspond toujours au projet.

![Terminal montrant les différences trouvées par factreadme](docs/check.png)

## Installation

Il faut Python 3.11 ou plus récent et [pipx](https://pipx.pypa.io).

```
pipx install git+https://github.com/0qjr/factreadme
```

## Utilisation

### Prévisualiser un README

`factreadme [chemin]` affiche le résultat et n'écrit rien. Pour une petite ressource FiveM, `factreadme garage --lang fr` donne :

````markdown
# Garage

Player's garage with vehicle storage

Langages : Lua, HTML.

## Installation

Placez le dossier `garage` dans le dossier `resources` du serveur, puis ajoutez cette ligne à `server.cfg` :

```
ensure garage
```

## Dépendances

* `/server:7290`
* `oxmysql`
* `ox_lib`

## Structure

```
├── client/
│   └── main.lua
├── html/
│   └── index.html
├── server/
│   └── main.lua
├── config.lua
└── fxmanifest.lua
```
````

### L'écrire

```
$ factreadme photo-wall --write
README écrit : photo-wall/README.md

$ factreadme photo-wall --write
photo-wall/README.md existe déjà. Ajoutez --force pour le remplacer.
```

Si la description est introuvable, le README contient une phrase marquée « À compléter ». Toute autre information absente ne donne aucune section.

### Vérifier un README existant

```
$ factreadme photo-wall --check
README.md:29  Le script « build » n'existe pas dans package.json.
README.md:41  Le fichier ou dossier « public/style.css » n'existe pas.
```

La vérification porte sur `README.md` et ses traductions comme `README.fr.md`. Elle signale :

* les scripts, fichiers et dossiers qui n'existent plus ;
* un gestionnaire de paquets différent de celui du fichier de verrouillage ;
* les variables citées mais inconnues, et celles de `.env.example` qui ne sont pas mentionnées ;
* les commandes fournies par un paquet Python ou Node qui ne sont pas mentionnées ;
* une licence différente du fichier de licence, ou non mentionnée.

Codes de sortie : 0 si rien n'est signalé, 1 s'il y a des différences, 2 en cas d'erreur.

## Ce qui est lu

| Fichier | Informations |
| --- | --- |
| `package.json` et son fichier de verrouillage | nom, description, scripts, commandes, dépendances, version de Node.js, gestionnaire de paquets |
| `pyproject.toml`, `requirements.txt` | nom, description, commandes, dépendances, version de Python |
| `fxmanifest.lua` | nom, description, dépendances |
| `Dockerfile` | ports exposés |
| `LICENSE` | licence |
| `.env.example` | noms des variables, jamais leurs valeurs |

Les fichiers ignorés par git sont laissés de côté. Le code du projet n'est jamais exécuté, `.env` n'est jamais lu et aucune requête réseau n'est faite.

## Configuration

Il n'y a pas de fichier de configuration. La langue des messages et du README suit celle du système. `--lang en` ou `--lang fr` la change.

## Limites connues

* Seuls les manifestes à la racine du dossier sont lus. Les paquets d'un monorepo ne sont pas décrits.
* `setup.py` n'est pas lu, car ses valeurs peuvent dépendre de code.
* Dans `fxmanifest.lua`, les valeurs calculées par du code sont ignorées.
* La vérification ne juge pas le texte libre. Elle lit les commandes, chemins, liens et variables, et ignore les blocs de code marqués `markdown`.
* Les langages sont reconnus par l'extension des fichiers.

## Licence

[MIT](LICENSE)
