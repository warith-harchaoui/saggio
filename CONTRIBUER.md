# Contribuer

🇫🇷 Français · [🇬🇧 CONTRIBUTING.md](CONTRIBUTING.md)

Merci de regarder. Les contributions les plus utiles à ce projet sont petites et
précises. Trois d'entre elles ne demandent pas une ligne de Python.

## Les trois contributions les plus faciles et les plus précieuses

### Une ligne de catalogue

Le paquet ne peut pas connaître tous les accélérateurs, tous les réseaux
électriques nationaux, toutes les API (interface de programmation applicative) payantes. Quand il en croise un qu'il ne
connaît pas, il le dit, par son nom :

```
GPU 'NVIDIA H300' is not in the catalogue; add it with
`saggio catalog add gpu` once you have a datasheet TDP
```

L'ajouter, c'est une commande et une pull request :

```bash
saggio catalog add gpu H300 \
    --source-url "https://example.invalid/nvidia-h300-datasheet" \
    --retrieved-date 2026-09-13 \
    --field tdp_w=800 \
    --field peak_bf16_tflops=2400
```

Cela l'écrit dans votre propre surcouche, où elle fonctionne immédiatement. Pour
la proposer en amont, lancez depuis un clone de votre fork de saggio :

```bash
saggio catalog offer gpu H300
```

La commande insère la ligne dans le fichier correspondant sous `saggio/data/`
sans toucher à ses commentaires. Elle la commite ensuite sur une branche nommée
`catalog/gpu-h300`, sous votre propre identité git. Vous la poussez puis ouvrez
vous-même la pull request. Avec `--submit`, la commande pousse la branche et
ouvre la pull request avec `gh`.

**Une ligne sans source ni date ne sera pas fusionnée.** Non par formalisme,
mais parce qu'un catalogue de chiffres non sourcés est du folklore, ce dont ce
paquet existe pour être l'inverse. Mettez le lien : la fiche technique du
constructeur, la page du régulateur, le rapport de durabilité de l'hébergeur. «
Tout le monde sait qu'un A100 fait 400 watts » n'est pas une source.

**Une empreinte de fabrication demande une chose de plus : ce dont elle est
l'empreinte.** C'est le champ qu'on attend d'un outil et celui qu'aucun outil ne
sait remplir. Les fiches PCF (empreinte carbone produit) de NVIDIA énoncent,
dans une prose qu'un analyseur trouverait du premier coup, que l'empreinte du
berceau à la sortie d'usine d'une carte de base HGX H100 est de 1 312 kgCO2e
(2 274 pour une HGX B200). L'unité de ce catalogue est **un accélérateur**.
Le diviseur est sur une autre page, dans un tableau de spécifications qui dit
*« Form Factor: 8x NVIDIA H100 SXM »*. Savoir qu'il faut diviser vient du
schéma, pas du document.

Une ligne avec `embodied_kgco2e: 1312` sous la clé `H100` serait fausse d'un
facteur huit et paraîtrait impeccable : une vraie URL (Uniform Resource Locator)
constructeur, une vraie date, un nombre imprimé tel quel dans le document. C'est
la pire sortie que ce paquet puisse produire. Ce risque explique que **`saggio
catalog read-pcf` rédige une ligne et s'arrête**. Elle montre la phrase d'où
vient le nombre et n'écrit rien. Quand le document ne dit pas combien
d'accélérateurs porte la carte, elle refuse au lieu de diviser. Lire le nombre
est la moitié facile. L'autre moitié, savoir ce qu'est une unité de destination et
écrire qu'on a divisé, revient à quelqu'un à qui l'on peut demander pourquoi.

`embodied_scope` est donc obligatoire. Il doit commencer par nommer une unité,
comme *« One SXM 40GB card… »* ou *« One of the eight GPUs on an HGX H100
baseboard: 1312 kgCO2e… divided by eight »*. Un test de contrat refuse une
empreinte sans ce champ.

### Un chiffre qui est faux

Si une valeur de `saggio/data/` est fausse ou a vieilli, dites-le, avec ce
qu'elle devrait être et où vous l'avez lu. Les corrections sont ce qu'il y a de
plus précieux ici, bienvenues même sans correctif.

### Une langue

La troisième contribution qui ne demande pas de Python. Deux fichiers, un code
de premier niveau dans chacun :

- `reporting/i18n.yaml` — toutes les étiquettes du rapport HTML (HyperText Markup Language). Formulez-les
  comme elles se lisent le mieux ; ce sont des humains qui les lisent.
- `saggio/data/prompts.yaml` — la phrase qui demande à un modèle local d'écrire
  dans votre langue son unique phrase de prose. Celle-ci n'est pas du texte
  libre : elle doit continuer de nommer `dominant_operation`, `reasoning` et
  `workload_kind` exactement tels quels, car la réponse est comparée à ces noms
  littéralement et une clé traduite est une réponse que ce paquet jette.

Puis `python3 reporting/sync.py`, pour que la copie empaquetée des ressources du
rapport corresponde à celle d'origine, puis les tests. Des tests de contrat
refusent une langue présente dans un seul des deux fichiers. Ils refusent aussi
une langue à laquelle manque une clé de la table anglaise. Rien d'autre ne
change : le bouton de langue du rapport, `saggio audit --language`, le champ
HTTP (HyperText Transfer Protocol) et l'outil d'agent sont tous construits
depuis ce que ces fichiers contiennent.

## Modifier le code

```bash
git clone https://github.com/warith-harchaoui/saggio
cd saggio
pip install -e ".[dev]"

pytest                   # toute la suite, y compris chaque exemple de docstring
ruff check .
ruff format --check .
```

Les trois doivent passer. La suite de tests exécute les doctests en plus des
tests : un exemple de docstring qui cesse d'être vrai fait échouer le build, ce
qui est précisément pourquoi on les écrit.

Avant un push, `ci/local.sh` rejoue toute la CI (intégration continue) du dépôt
sur une copie propre du commit, sous Python 3.10. Il enchaîne ces trois
commandes, mypy, `saggio power` puis la fraîcheur des catalogues, qui échoue dès
qu'une ligne arrive à moins de trois semaines de son échéance. Pour un tag, il
construit aussi le wheel, le contrôle avec twine et l'installe dans un
environnement vide. GitHub ne lance plus les workflows de `.github/workflows/`,
qui restent la définition des étapes. Le crochet `.githooks/pre-push` refuse un
push tant que cette CI est rouge ; on l'active une fois par clone avec
`git config core.hooksPath .githooks`. Il faut `uv`. Une fois la CI verte, le
crochet publie par `gh` un statut de commit nommé `local CI / checks` (ou
`local CI / release` pour un tag). La coche verte à côté d'un commit sur GitHub
vient de lui.

### Ce qu'une modification doit apporter

**Un test qui échoue sans elle.** Pour un bug, un test qui le reproduit. Pour une
fonctionnalité, un test qui fige le comportement voulu. Une pull request sans test
est une affirmation que personne ne pourra vérifier plus tard.

**Des docstrings dans le style du fichier que vous modifiez.** Chaque fonction,
privées comprises, porte une docstring au format NumPy avec un exemple exécutable.
[`CODING.md`](CODING.md) dit pourquoi et en montre la forme.

**Un commentaire qui dit pourquoi, là où le pourquoi n'est pas évident.** Le code
de ce dépôt explique son raisonnement là où ce raisonnement n'était pas forcé.
Gardez cette habitude ; un commentaire qui redit ce que fait la ligne suivante est
pire que pas de commentaire.

**Rien qui devine.** C'est la seule règle qui fera renvoyer une pull request quelle
que soit la qualité du reste. Si un chiffre ne peut pas être établi, la réponse est
un `TODO` avec une phrase disant ce qui le résoudrait — jamais une valeur par
défaut plausible, jamais un zéro. « Il faut bien mettre quelque chose » est
exactement le raisonnement que ce paquet est bâti pour refuser.

## Où vivent les choses

```
model/       Ce qu'un modèle de coût veut dire. Aucune E/S, aucun réseau, aucun
             sous-processus. Une modification ici est une modification du schéma ;
             dites-le dans la pull request.
catalog/     Les faits sourcés et la règle de provenance.
estimate/    Des faits et des mesures vers des chiffres.
analyze/     Lire un dépôt, en exécuter une tranche, interroger un modèle local.
auditor.py   Tout le travail.
report/      Markdown, HTML, Word, PDF. Il assemble ; il n'écrit pas.
cli/         L'analyse des arguments et l'affichage. Rien d'autre.
reporting/   Ce dont le rapport HTML est fait : la coquille du document avec les
             jetons que le rendu remplit, la feuille de style, le script, les
             traductions. Des fichiers de leur propre nature, pas des chaînes
             Python.
```

Les dépendances ne pointent que dans un sens : `cli` peut importer `report` et
`report` peut importer `model`. Le code de `model` n'importe rien de ce qui se
trouve au-dessus de lui. Une modification qui demande une exception à cela est
une modification qui demande d'abord une conversation.

`reporting/` est hors du paquet parce que ses fichiers s'éditent comme une
feuille de style, un script et une coquille HTML, pas comme du Python. Le rendu
les lit via `importlib.resources`, qui n'atteint que l'intérieur du paquet. Une
copie vit donc dans `saggio/data/report/`. La roue livre cette copie. Modifiez
les originaux, puis :

```bash
python reporting/sync.py
```

Un test de contrat lance `python reporting/sync.py --check` : une modification
faite dans la copie empaquetée fait échouer le build au lieu d'être livrée.

`docs/api.md` fonctionne pareil, dans l'autre sens : il est écrit *à partir* des
docstrings plutôt qu'à côté d'elles. Changez une signature publique ou la première
ligne d'une docstring publique, puis :

```bash
python docs/sync_api.py
```

Un test de contrat lance `python docs/sync_api.py --check` : une référence qui a
dérivé du paquet fait échouer le build au lieu d'induire un lecteur en erreur.

`docs/check_links.py` est le troisième et le seul qui touche le réseau. À
lancer avant une publication :

```bash
python docs/check_links.py
```

Il suit chaque lien que le dépôt demande à un lecteur de suivre, dans les pages
comme dans les lignes de catalogue, à côté des nombres dont ces lignes
répondent. Les réponses sont ensuite triées au lieu d'être réduites à un succès
ou un échec. Un 403 de Legifrance ou de ResearchGate signale un filtre
anti-robot, pas un document mort. Déclarer le document mort serait le pire
mensonge. Seul un serveur affirmant qu'il n'a aucun document de ce nom fait
échouer la vérification.

Deux de ses catégories méritent d'être lues même quand le code de sortie est
zéro : **redirigé** veut dire que le document a bougé et que la citation ne l'a
pas suivi — c'est ainsi que la ligne de tarification Gemini a été trouvée
pointant vers une page que Google avait retirée — et **aucune réponse** désigne
un hôte peut-être simplement lent aujourd'hui.

Un lien qui *illustre une commande* plutôt que de répondre d'un nombre doit
vivre sur un domaine réservé à la documentation (`example.invalid` et le reste
de la Request for Comments (RFC) 2606), que le vérificateur saute par règle. Ce
n'est pas un confort : une source inventée sur le domaine d'un vrai constructeur
est indiscernable d'une source périmée, ce qui est le pire qu'une citation
puisse être. Quatre pages portaient `nvidia.com/en-us/data-center/h300/` pour
une carte graphique qui n'existe pas.

## Modifier le schéma

Le schéma du modèle de coût est versionné séparément du paquet. Dans une même
ligne majeure il ne fait que grandir : un modèle écrit l'an dernier continue de
valider.

- Ajouter un champ facultatif : très bien, incrémentez le mineur.
- Ajouter un champ obligatoire, en renommer un, ou changer ce qu'une valeur veut
  dire : c'est un incrément majeur, qui demande une raison valant de casser tous
  les modèles déjà versionnés.

Si vous ajoutez un champ, ajoutez-le aussi au gabarit annoté, pour qu'un lecteur le
rencontre avec une phrase disant à quoi il sert.

## Signaler quelque chose

Une issue est surtout utile avec le modèle qui montre le problème.
`cost_of_running.yaml` est du YAML (YAML Ain't Markup Language) simple et sans risque à coller ; vérifiez
d'abord que le vôtre ne porte rien de confidentiel, car un modèle peut nommer des
services internes et des chemins de dépôt.

Pour tout ce qui a une dimension de sécurité, écrivez à l'adresse indiquée dans
`pyproject.toml` plutôt que d'ouvrir une issue publique.

## Licence

En contribuant, vous acceptez que votre contribution soit publiée sous la licence
[BSD 3-Clause](LICENSE) — Berkeley Software Distribution —, la même que le
reste du projet.
