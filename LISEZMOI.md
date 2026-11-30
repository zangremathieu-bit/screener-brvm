# Screener BRVM

Page web de classement des actions de la BRVM (rendement, PER, liquidité, momentum),
avec mise à jour automatique des cours **chaque lundi matin**.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `index.html` | La page (s'ouvre sur téléphone ou ordinateur) |
| `data/cours.json` | Derniers cours et volumes, lus par la page à chaque ouverture |
| `data/historique.csv` | Historique des cours, complété chaque semaine |
| `scripts/maj_cours.py` | Récupère les cours sur brvm.org |
| `.github/workflows/maj-cours.yml` | Lance le script chaque lundi à 06h00 (heure de Ouagadougou) |

## Installation (une seule fois)

1. Créez un dépôt sur GitHub (ex. `screener-brvm`).
2. Déposez **tout le contenu du dossier**, y compris le dossier caché `.github`
   (le plus simple : glisser-déposer le dossier dans « Add file › Upload files »).
3. **Settings › Pages** : Source = branche `main`, dossier `/ (root)`, puis Save.
4. **Settings › Actions › General** : en bas, « Workflow permissions » = **Read and write permissions**, puis Save.
5. Onglet **Actions** : si GitHub le demande, cliquez « I understand my workflows, enable them ».
6. Test : Actions › « Mise à jour des cours BRVM » › **Run workflow**. Au bout d'une minute, une coche verte apparaît
   et `data/cours.json` est mis à jour.

La page est ensuite à l'adresse `https://<votre-compte>.github.io/screener-brvm/`.

## Chaque lundi matin

- Ouvrez la page. **Bandeau vert** : les cours de vendredi sont chargés, rien à faire.
- **Bandeau jaune** : la mise à jour automatique n'a pas fonctionné. Cliquez « Mettre à jour » et choisissez :
  - **A. Coller** le tableau copié sur brvm.org (Marchés › Cours des actions) ;
  - **B. Importer** le modèle CSV rempli dans Excel (bouton « Télécharger le modèle CSV ») ;
  - **C. Saisir** cours et volume à la main dans le tableau.
- Vous pouvez aussi relancer la mise à jour automatique : Actions › Run workflow.

## Bon à savoir

- GitHub peut lancer la tâche avec quelques minutes à une heure de retard.
- GitHub désactive les tâches planifiées d'un dépôt sans activité depuis 60 jours. Les mises à jour
  automatiques comptent comme activité ; en cas d'arrêt, réactivez-la dans l'onglet Actions.
- Si brvm.org change la présentation de sa page, le script affichera une erreur (croix rouge dans Actions) :
  utilisez la saisie manuelle en attendant la correction du script.
- Dividendes et PER restent à mettre à jour une fois par an dans l'onglet Données.
- Un dépôt public est visible par tous : n'y mettez pas d'informations personnelles.

Outil d'aide à la décision, pas un conseil en investissement.
