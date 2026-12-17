# Tourismo-Maroc AI · Meknès

Tourismo-Maroc AI est une démonstration universitaire de découverte de Meknès. Une photo permet de demander l'identification d'un monument. La version V3 propose **une seule fiche** quand sa décision est suffisamment certaine ; sinon elle s'abstient et invite à reprendre une photo. Le catalogue reste consultable sans reconnaissance.

## Périmètre de la démonstration

V3 reconnaît huit monuments : Bab Mansour, la médersa Bou Inania, le mausolée Moulay Ismaïl, Héri es-Souani, Dar Jamaï, le bassin Agdal, la prison Qara et Bab El Khemis. Le catalogue contient ces huit fiches et quatre familles artisanales. Les fiches réunissent des faits sourcés, des éléments historiques et des liens avec l'artisanat.

Après la fiche, le visiteur choisit une durée, une date, une heure, une vitesse de marche, des intérêts et éventuellement des lieux obligatoires. Le calcul utilise un réseau piéton dérivé d'OpenStreetMap pour proposer une promenade. Les temps de visite et de marche sont estimatifs ; l'accès et les horaires restent à vérifier sur place.

## Parcours de lecture

1. Comprendre l'[architecture](architecture.md) et le trajet d'une requête entre React, FastAPI et PostGIS.
2. [Démarrer l'application depuis un clone neuf](demarrage.md), puis [suivre la démonstration](demo-photos.md) avec deux photos créditées.
3. Étudier la [reconnaissance V3](reconnaissance.md), les [données et l'entraînement](donnees-entrainement.md), le [catalogue](catalogue.md) et la [planification](planification.md).
4. Consulter le [frontend](frontend.md), le [contrat API](api-v1.md), l'[infrastructure](infrastructure.md) et les [résultats et limites](resultats.md).

La construction de ce site documentaire requiert uniquement Python et les [dépendances de documentation](requirements.txt). Elle n'utilise ni Docker, ni PostGIS, ni modèle ONNX, ni objets Git LFS.
