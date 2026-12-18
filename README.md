# Les Caillasses – Club d'escalade du Diois

Site web statique HTML/CSS/JS du club d'escalade « Les Caillasses » (Die, Drôme).

Le site est conçu pour être hébergé gratuitement sur **GitHub Pages** et mis à jour facilement par les bénévoles via de **simples fichiers texte Markdown** et un **fichier de configuration JSON**, sans aucune dépendance logicielle externe.

---

## 📁 Structure du projet

```text
topo-caillasses/
├── content/                     # 📝 TEXTES ET CONFIGURATION À MODIFIER
│   ├── config.json              # Paramètres globaux (saison, liens, email, annonce)
│   ├── accueil.md               # Page d'accueil (titre, intro, cartes)
│   ├── les-cours.md             # Horaires, cours enfants/adultes, tarifs cours
│   ├── la-salle.md              # Règlement, tarifs salle, horaires, plan
│   ├── info-falaises.md         # Réglementation falaises, zones gypaètes, carte
│   └── le-club.md               # Présentation du club, historique, activités, contact
│
├── assets/                      # Ressources du site (CSS, JS, images optimisées)
│   ├── css/style.css            # Feuille de style CSS
│   ├── js/main.js               # Menu responsive mobile et interactions
│   └── images/                  # Photos, plan d'accès et logo du club
│
├── templates/
│   └── base.html                # Gabarit HTML partagé (en-tête, navigation, pied de page)
│
├── build.py                     # Script Python autonome (stdlib uniquement)
├── dist/                        # 📦 Dossier généré automatiquement (ignoré par Git)
│                                # Contient les pages HTML, redirections, sitemap.xml et assets/
└── .github/workflows/deploy.yml # Déploiement automatique de dist/ sur GitHub Pages
```

---

## ⚙️ Modifier la saison, les liens ou afficher une annonce (`content/config.json`)

Pour les changements annuels (nouvelle saison, nouveau lien HelloAsso, mise à jour de l'autorisation parentale, ou bandeau d'information temporaire), il suffit de modifier **`content/config.json`** :

- `season` : année sportive affichée sur le site (ex. `"2026 - 2027"`)
- `helloasso_url` : lien vers la campagne d'adhésion HelloAsso de la saison
- `ffcam_url` / `ffcam_tarifs_url` : liens FFCAM
- `autorisation_url` : lien vers le formulaire d'autorisation parentale
- `topo_url` : lien vers le topo numérique des falaises du Diois
- `contact_user` / `contact_domain` : adresse e-mail de contact pour la page « Les cours » séparée (ex. `"contact"` et `"exemple.org"`, assemblée uniquement au clic en JavaScript pour éviter la lecture par les robots)
- `club_contact_user` / `club_contact_domain` : adresse e-mail de contact de la page « Le club » et du pied de page (même format séparé)
- `announcement` : message affiché en bandeau en haut du contenu sur toutes les pages (laisser vide `""` pour ne pas afficher de bandeau)
- `site_url` : URL publique du site (utilisée pour les balises canoniques et `sitemap.xml`)

Les fichiers Markdown et le gabarit utilisent ces valeurs automatiquement via `{{ config.season }}`, `{{ config.helloasso_url }}`, etc.

---

## ✏️ Comment modifier le contenu d'une page ?

Pour changer le texte d'une page, modifiez le fichier correspondant dans **`content/`** :

- **Page d'accueil** : [`content/accueil.md`](content/accueil.md)
- **Les cours** : [`content/les-cours.md`](content/les-cours.md)
- **La salle** : [`content/la-salle.md`](content/la-salle.md)
- **Info Falaises** : [`content/info-falaises.md`](content/info-falaises.md)
- **Le club** : [`content/le-club.md`](content/le-club.md)

Vous pouvez y écrire en Markdown simple : titres (`##`, `###`), listes (`-`), tableaux (`| Colonne 1 | Colonne 2 |`), images (`![description](assets/images/...)`), séparateurs (`---`), gras (`**texte**`) et liens (`[texte](url)`).

### Depuis l'interface web de GitHub (le plus simple) :
1. Naviguez jusqu'au fichier désiré dans `content/` (par exemple `content/config.json` ou `content/les-cours.md`).
2. Cliquez sur l'icône de crayon (✏️ *Edit this file*).
3. Modifiez le texte et cliquez sur **Commit changes**.
4. Le workflow GitHub Actions reconstruit automatiquement le dossier `dist/` et met le site en ligne !

### En local sur votre ordinateur :
1. Modifiez `content/config.json` ou un fichier `content/*.md`.
2. Ouvrez un terminal à la racine du dépôt et lancez :
   ```bash
   python build.py
   ```
   *(ou `python3 build.py` sous Linux/macOS)*
3. Le site complet est généré dans le dossier `dist/` (avec les pages HTML, les redirections `autres-activites.html` et `historique.html` vers `le-club.html`, `sitemap.xml` et `assets/`).

---

## 💻 Tester le site en local

Aucune installation complexe n'est nécessaire. Après avoir lancé `python build.py`, démarrez un serveur local pointant sur `dist/` :

```bash
python -m http.server 8000 --directory dist
```

Puis ouvrez dans votre navigateur : `http://localhost:8000`

---

## 🚀 Mise en ligne sur GitHub Pages

1. Poussez vos modifications sur la branche `site-statique` :
   ```bash
   git push origin site-statique
   ```
2. Dans **Settings > Pages** sur GitHub, vérifiez que **Source** est réglé sur **GitHub Actions**.
3. Le workflow `.github/workflows/deploy.yml` exécute `python3 build.py` et déploie automatiquement le contenu du dossier `dist/`.

---

## 📄 Licence & Crédits
- Association Les Caillasses (Die, Drôme).
- Photos et logo issus du club Les Caillasses.
