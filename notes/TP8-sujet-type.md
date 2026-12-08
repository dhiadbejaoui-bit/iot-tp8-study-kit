# SUJET TYPE — TP8 · Durée 1 h · /20

## Exposer le dispositif via une API REST (FastAPI)

Nom et prénom : ______________________  Groupe : ______  Date : ______

> **Contexte.** Un four industriel **FR-05** publie sa télémétrie (température, pression) via MQTT. Le service d'ingestion du TP7 l'enregistre dans MongoDB (`aiot_platform.telemetry`) et le four accepte les commandes `START`, `STOP` et `STATUS` (TP5). On expose maintenant ce four via l'API FastAPI du TP8 (`config.py`, `mongo_repository.py`, `mqtt_commands.py`, `api.py`).

---

### Exercice 1 — Notions de base (4 pts)

**1.1** Qu'est-ce qu'une API REST ? Pourquoi en ajouter une alors que MQTT et MongoDB fonctionnent déjà ? *(2 pts)*

**1.2** Que fait la commande `uvicorn api:app --reload` ? Que trouve-t-on à l'adresse `http://127.0.0.1:8000/docs` ? *(1 pt)*

**1.3** Pourquoi la lecture de MongoDB est-elle placée dans `mongo_repository.py` plutôt que directement dans les routes de `api.py` ? *(1 pt)*

---

### Exercice 2 — Requêtes et codes HTTP (8 pts)

Pour chaque requête, donner le **code HTTP** renvoyé et le **contenu principal** de la réponse.

| N° | Requête | Situation | Code HTTP | Réponse |
|---|---|---|---|---|
| 1 | `GET /health` | MongoDB OK, broker OK | | |
| 2 | `GET /health` | MongoDB OK, broker arrêté | | |
| 3 | `GET /devices/FR-05/telemetry?limit=150` | tout fonctionne | | |
| 4 | `GET /devices/FR-99/telemetry/latest` | aucune donnée pour FR-99 | | |
| 5 | `POST /devices/FR-05/commands` corps `{"command": "reboot"}` | tout fonctionne | | |
| 6 | `POST /devices/FR-05/commands` corps `{"command": " stop "}` | broker arrêté | | |

**2.1** Compléter les deux dernières colonnes (1 point par ligne). *(6 pts)*

**2.2** Pourquoi envoie-t-on la commande avec `POST` et non avec `GET` ? Donner le risque concret si l'arrêt du four était déclenché par une simple URL en `GET`. *(2 pts)*

---

### Exercice 3 — Lecture du code (4 pts)

**3.1** Compléter les trous de `TelemetryRepository` *(2 pts)* :

```python
def latest(self, device_id):
    return self.collection.find_one(
        {"device_id": device_id}, sort=[("________", ________)])

def history(self, device_id, limit=20):
    limit = ____(1, ____(limit, 100))
    return list(self.collection.find({"device_id": device_id})
                .sort("timestamp", DESCENDING).limit(limit))
```
Quelle valeur prend `limit` si on appelle `history("FR-05", 0)` ?

**3.2** Dans la fonction `lifespan`, que se passe-t-il **avant** et **après** `yield` ? Pourquoi ne pas se connecter à MongoDB et au broker dans chaque route ? *(2 pts)*

---

### Exercice 4 — De la requête au dispositif (4 pts)

**4.1** L'API répond `{"status": "accepted", ...}` à une commande `STOP`. Peut-on affirmer que le four est arrêté ? Comment en être sûr ? *(2 pts)*

**4.2** On veut une nouvelle route qui renvoie les 10 derniers événements **FAULT** du four. Donner l'URL, la méthode HTTP, et indiquer quels fichiers modifier (avec le code principal). *(2 pts)*

**Total : ____ / 20**

---
---

# ✅ CORRIGÉ

### Exercice 1

**1.1** Une API REST est un ensemble d'adresses web (URL) qui répondent en JSON via HTTP. HTTP est le langage universel du web, donc n'importe quelle application (site, appli mobile, autre service) peut lire la télémétrie et piloter le four **sans connaître MQTT ni MongoDB**. L'API devient le **point d'entrée unique** : elle lit MongoDB et publie les commandes sur MQTT.

**1.2** Elle lance le serveur uvicorn avec l'objet `app` du fichier `api.py`. `--reload` redémarre le serveur quand le code change (port 8000 par défaut). `/docs` affiche la documentation interactive **Swagger** générée automatiquement par FastAPI, qui permet de tester chaque route sans écrire de HTML.

**1.3** C'est le pattern **Repository** (séparation des responsabilités) : les routes gèrent HTTP, le repository gère l'accès aux données. Le code est plus clair, réutilisable et testable, et on peut changer de base de données sans toucher aux routes.

### Exercice 2

| N° | Code | Réponse |
|---|---|---|
| 1 | **200** | `{"status": "healthy", "services": {"mongodb": "healthy", "mqtt": "healthy"}}` |
| 2 | **200** | `{"status": "degraded", "services": {"mongodb": "healthy", "mqtt": "unavailable"}}` (le code reste 200) |
| 3 | **422** | Erreur de validation automatique de FastAPI : `Query(20, ge=1, le=100)` refuse 150 |
| 4 | **404** | `{"detail": "Aucune télémétrie pour FR-99"}` |
| 5 | **400** | `{"detail": "Commande non supportée. Utilisez START, STOP ou STATUS."}` |
| 6 | **503** | `.upper().strip()` donne `"STOP"`, valide, mais `send_command` lève `RuntimeError("Broker MQTT non connecté.")` → 503 |

**2.2** `GET` sert à **consulter** sans effet de bord ; `POST` sert à **déclencher une action** qui modifie le dispositif. Risque : un navigateur (préchargement), un cache, un robot d'indexation ou l'aperçu d'un lien peut appeler une URL `GET` tout seul, ou la répéter → le four s'arrêterait par accident.

> ⚠️ **Remarque (lignes 2 et 6) :** ces réponses suivent la logique voulue par le TP (et sa question de vérification sur `/health`). Mais dans le code exact, `MQTTCommandPublisher` n'a **pas de callback `on_disconnect`** : `connected` passe à `True` au démarrage et ne repasse jamais à `False`. Si le broker s'arrête **après** le lancement de l'API, `/health` affiche encore `"mqtt": "healthy"`, et le POST répond `200 "accepted"` (paho ne lève pas d'exception, le message est simplement perdu). Si le broker est arrêté **avant** le lancement, `client.connect()` échoue et l'API ne démarre pas du tout. Correction : ajouter `on_disconnect` qui remet `self.connected = False`. À l'examen, donner la réponse attendue (degraded / 503) et ajouter cette remarque = points bonus.

### Exercice 3

**3.1**
```python
sort=[("timestamp", DESCENDING)]        # le plus récent en premier
limit = max(1, min(limit, 100))
```
`history("FR-05", 0)` → `min(0, 100) = 0`, puis `max(1, 0) = 1` → **limit = 1**.

**3.2** **Avant `yield`** (une seule fois, au démarrage) : création de `TelemetryRepository`, `ping()` de MongoDB, création de `MQTTCommandPublisher` (connexion + `loop_start()`). **Après `yield`** (une seule fois, à l'arrêt) : `command_publisher.close()` et `repository.close()`. Se connecter à chaque requête serait lent et gaspillerait les connexions ; ici elles sont créées une fois et réutilisées.

### Exercice 4

**4.1** **Non.** `"accepted"` signifie seulement que la commande a été **publiée sur MQTT** (avec QoS 0, elle peut même être perdue). La vraie confirmation est l'**accusé de réception (ACK)** publié par le four sur le topic `.../FR-05/ack` avec le statut `SUCCESS` ou `REJECTED` (TP5). On peut s'y abonner (`mosquitto_sub -t "factory/.../FR-05/ack"`), ou faire en sorte que l'API stocke et expose les ACK. *(Bonus : TP5 lit `request_id` alors que l'API envoie `correlation_id` ; il faut le même nom de champ pour relier l'ACK à la commande.)*

**4.2** `GET /devices/FR-05/events/faults?limit=10` (lecture, donc GET).
- `mongo_repository.py` :
```python
def faults(self, device_id, limit=20):
    limit = max(1, min(limit, 100))
    return list(self.collection.find({"device_id": device_id, "state": "FAULT"})
                .sort("timestamp", DESCENDING).limit(limit))
```
- `api.py` :
```python
@app.get("/devices/{device_id}/events/faults")
def fault_events(device_id: str, limit: int = Query(20, ge=1, le=100)):
    docs = repository.faults(device_id, limit)
    return {"device_id": device_id, "count": len(docs), "records": [serialize(d) for d in docs]}
```
La route ne touche jamais MongoDB directement : elle passe par le repository.
