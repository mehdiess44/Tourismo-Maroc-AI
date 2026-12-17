# Points à transmettre à Mehdi

Base testée le 16 décembre 2026, révision 950838c. Les demandes concernent le service et les données. Le client reste compatible avec le pilote.

1. **Reconnaissance.** Sur la photographie de Bab Mansour du manifeste commons-152724069, le pilote local a répondu candidate avec deux résultats. Le client affiche le doute sans présenter de nom. Renvoyer exactement un candidat de rang 1 après validation du seuil et de l’écart. Vider candidates pour uncertain et unavailable. Préserver model_version. Rejouer les cas de doute et de panne avant intégration.
2. **Promenade.** Ajouter meters au total et reason aux visites en cas de succès. Le client omet ces informations quand elles manquent. Si possible, distinguer la limite de calcul de la recherche sans résultat par un code stable. La version actuelle utilise le message français de no_solution.
3. **Fiches.** Compléter les liens réciproques et les preuves crafts avec id, type et source. Une relation seule reste un lien de navigation. Fournir les champs history, architecture, summary et visit_minutes selon les preuves disponibles. Confirmer les horaires et les accès à Agdal, Qara et Héri es-Souani.
4. **Taille des fichiers.** Le pilote renvoie 422 pour un fichier de 5 Mio plus un octet et 413 pour un envoi de 5 400 000 octets. Uniformiser le dépassement en 413 si possible. Le client contrôle la taille avant envoi et interprète aussi le détail du 422 du pilote.

La photo du manifeste sert à vérifier les échanges techniques. Elle ne permet pas de mesurer la précision du modèle.

