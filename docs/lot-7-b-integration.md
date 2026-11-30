# Lot 7 — intégration du membre B

## Révision et données

- Branche locale : `lot-7`, créée depuis `origin/lot-7` au SHA `cc894423b8127391de6e98dd7a7c193879f0cee6`. Cette révision contient le Lot 6 jusqu’à `e635187` et le catalogue candidat du Lot 5 à `bfa403a`.
- API utilisée : `tourismo.api`, catalogue JSON local, réseau pilote local, modèle visuel ONNX du Lot 4. Aucun changement du solveur, du modèle, du catalogue ou du réseau.
- Les empreintes SHA-256 de `data/catalog.json`, `data/network.json` et `data/lot-6/scenarios.json` correspondent à celles consignées par A dans `docs/lot-7-interfaces.md`. Le catalogue compte 12 fiches et `/places` contient 8 lieux.
- La branche Lot 5 utilisée reste **candidate**. Le gel documentaire et l’arbitrage des accès piétons à Agdal, Qara et Héri es-Souani restent à confirmer.

## Réalisation B

**React.** Le formulaire envoie `kind` et `photo` à `POST /recognitions`. Il annonce la couverture du modèle pilote, désactive l’envoi pendant l’analyse, signale l’attente et les erreurs et permet un nouvel essai. Changer le fichier, le type ou la vue annule l’ancienne requête et invalide sa réponse éventuelle. Les candidats conservent l’ordre de l’API et possèdent une action de confirmation. La correction manuelle et la recherche par nom ou alias donnent accès au catalogue. La fiche choisie est relue par `GET /entities/{id}` ; faits, passages, liens, dates de consultation disponibles et horaires publiés sont affichés. Le lien `zellige → dar-jamai` permet d’ouvrir le musée, puis de choisir ce lieu comme départ de la promenade React de A.

**Streamlit.** Le formulaire B reprend l’identifiant transmis depuis une fiche à chaque changement de révision, efface l’ancien parcours et charge les choix par `GET /places`. Il fournit départ, arrivée, date et heure locales, budget 1 à 6 h, vitesse 3 à 5 km/h, intérêts et visites obligatoires. Il envoie uniquement les champs du contrat `POST /itineraries`. Pour un parcours accepté, il affiche les étapes et les minutes de marche, d’attente, de visite et du total. Les ouvertures inconnues restent des avertissements. Les réserves d’accès sont séparées. Un refus ou une erreur efface l’ancien résultat et affiche son motif.

## Vérification locale

Depuis la racine du dépôt, avec le venv Python commun `C:\Projet_init_TourismoAi\Tourismo-Maroc-AI\.venv` :

```powershell
& 'C:\Projet_init_TourismoAi\Tourismo-Maroc-AI\.venv\Scripts\python.exe' -m pytest -q
npm --prefix frontend test
npm --prefix frontend run build
```

Résultats du 30 novembre 2026 : **47 tests Python réussis**, dont 4 nouveaux tests du formulaire B ; **5 tests React réussis** ; compilation TypeScript et Vite réussie. Les tests React simulent l’API et vérifient la recherche, le chargement de fiche, le réessai, l’incertitude, le modèle absent, la réponse tardive et l’accès au clavier. Les tests Streamlit simulent le client HTTP et vérifient le contrat de demande, les durées, l’ouverture inconnue, le refus et la panne. La suite existante teste aussi l’API réelle avec une image valide et les parcours du pilote. `npm audit` ne signale aucune vulnérabilité.

## Reprise avec A

Le parcours croisé dans les deux clients, les contrôles visuels React sur écran étroit et bureau, la comparaison carte/liste/durées ainsi que les trois témoins de la page 3 du cahier des charges restent à consigner **au même SHA d’intégration** sur les deux PC. Relire les fiches après gel du Lot 5 ; rejouer les trajets concernés après l’arbitrage du Lot 6. Les tests automatisés ci-dessus ne valent pas validation de la recette finale par Mehdi.
