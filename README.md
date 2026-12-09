# Audio Docker

Application locale Docker pour télécharger et convertir en audio/vidéo des contenus dont le téléchargement est autorisé.

## Démarrage

```bash
docker compose up -d --build
```

Ouvrir http://localhost:8086, sur la machine qui exécute Docker.

Le service est lié à `127.0.0.1:8086`, et les fichiers téléchargés sont conservés dans le volume Docker `downloads`.

## Gestion

```bash
docker compose ps
docker compose logs -f
docker compose stop
docker compose up -d
docker compose build --no-cache
docker compose up -d
```

## Sur un VPS

Ne pas exposer directement le service sur Internet : il n'a pas d'authentification. Depuis son propre ordinateur, établir par exemple un tunnel SSH :

```bash
ssh -L 8086:127.0.0.1:8086 utilisateur@serveur
```

Puis ouvrir http://localhost:8086 localement.

## Limites du prototype V1.0

- Un téléchargement simultané ; playlist limitée à 50 entrées.
- Suivi des tâches en mémoire, perdu lors du redémarrage du conteneur ; fichiers conservés.
- Pas d'authentification, de quotas disque, ni de nettoyage automatique.
- Compatibilité YouTube susceptible de varier avec les changements du site et de yt-dlp.
- Ne télécharger que les contenus pour lesquels vous disposez des droits ou d'une autorisation.
