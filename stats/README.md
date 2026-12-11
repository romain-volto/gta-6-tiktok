# Suivi post par post

`posts-vues.csv` : une ligne par post publié, avec le design utilisé, pour comparer les designs et les créneaux.

- Colonnes : date ; heure ; dossier du post ; format (secret, meme, soir, look, astuce, avis) ; design (hud, meme, look, A-natif, B-choc, C-quiz, D-recherche) ; vues ; j'aime ; commentaires ; partages ; date du relevé.
- Source : Metricool, getAnalyticsDataByMetrics avec TKPO02 (date et heure, en UTC : ajouter 1 h), TKPO07 (vues), TKPO08 (j'aime), TKPO09 (commentaires), TKPO10 (partages). Metricool a quelques heures de retard sur TikTok.
- Mise à jour : chaque matin par la tâche du matin (ajouter les posts de la veille, rafraîchir les chiffres des 7 derniers jours et la date du relevé).
- Lecture : un post « décolle » au-dessus de 3 fois la médiane de la semaine. On compare les designs sur le nombre de posts qui décollent et sur la médiane, pas sur un seul carton.
