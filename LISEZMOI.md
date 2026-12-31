<p align="center">
  <img src="assets/logo.png" alt="saggio" width="120">
</p>

# saggio

🇫🇷 Français · [🇬🇧 README.md](README.md)

**Combien coûte l'exécution de votre code ?** L'argent, le temps, l'énergie, le
carbone, l'eau et toute autre dimension que vous décidez de suivre, par unité de
travail, chaque chiffre disant jusqu'où on peut lui faire confiance.

## Ce que vous obtenez

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme-report.fr.dark.png">
  <img src="assets/readme-report.fr.png" alt="Le rapport web que saggio écrit pour l'un de ses propres exemples. Un bandeau dit que le modèle ne vaut que son chiffre le plus faible, qui est TODO. Une barre compte les chiffres : 4 mesurés, 10 estimés, 15 encore ouverts. Dessous, le graphe des dérivations : le temps d'exécution et la puissance appelée, mesurés, donnent l'énergie de la machine ; l'énergie, le carbone et l'argent sont estimés ; l'eau et le carbone de fabrication restent à TODO." width="900">
</picture>

L'image montre le rapport web de l'un des exemples livrés avec le paquet.
Chaque chiffre y indique s'il a été **mesuré** par un compteur, **estimé** à
partir d'une source ou s'il reste ouvert (`TODO`). Le graphe relie chaque
chiffre à ceux dont il est tiré. Changez le pays, le fournisseur ou la
machine : la page recalcule dans votre navigateur.

Une exécution vous donne :

- **un modèle en YAML** (YAML Ain't Markup Language), versionné à côté du code
  et relu dans une pull request comme n'importe quel fichier ;
- **des rapports qui en sortent** : cette page HTML (HyperText Markup
  Language), du Markdown pour une pull request et un document Word ou PDF
  (Portable Document Format) pour qui n'ouvrira jamais un terminal ;
- **un garde-fou pour le build** : `saggio diff` échoue quand un coût dérive
  ou qu'un chiffre perd son fondement.

Aucun d'eux n'a le droit d'avancer un chiffre sans dire d'où il vient.

## L'essayer

```bash
pip install saggio

saggio audit . --country FR --run -o cost_of_running.yaml
saggio render cost_of_running.yaml -f html -o cost_of_running.html
```

`audit` lit votre dépôt ; avec `--run`, il chronomètre aussi une tranche
plafonnée de votre code, une fois que vous avez donné votre accord. `render`
écrit la page ci-dessus.

**Sur cette page :** [l'idée](#lidée) ·
[ce que l'outil fait](#ce-que-loutil-fait) · [installation](#installation) ·
[s'en servir](#sen-servir) ·
[ce que l'outil ne fait jamais](#ce-que-loutil-ne-fait-jamais) ·
[d'où viennent les chiffres](#doù-viennent-les-chiffres) ·
[cinq façons de l'atteindre](#cinq-façons-de-latteindre)

## L'idée

Chaque chiffre porte un **statut** :

| Statut | Ce que ça veut dire |
|---|---|
| `measured` | Un compteur de la machine l'a dit. |
| `estimated` | Une formule sourcée ou un chiffre publié l'a dit. |
| `placeholder` | Le champ est tenu ouvert. Ce n'est pas un nombre. |
| `TODO` | Quelqu'un doit le remplir avant qu'on puisse faire confiance au modèle. |

Les chiffres dérivés nomment aussi ceux dont ils sont tirés :

```yaml
costs:
  carbon:
    value: 0.0014
    unit: "gCO2e"
    status: "estimated"
    derived_from: ["scenarios[0].costs.energy", "assumptions.grid_carbon_intensity"]
```

De là découle la **règle du maillon faible**, que le validateur fait respecter :
une valeur dérivée ne peut jamais prétendre être mieux fondée que la pire de ses
entrées. Mesurez la durée et la puissance : l'énergie de la machine devient
mesurée toute seule, tandis que celle du bâtiment reste estimée tant que son
efficacité énergétique est un chiffre publié. Laissez le pays non renseigné et
le chiffre carbone reste ouvert, parce que personne ne le connaît encore.
[`CONFIANCE.md`](CONFIANCE.md) donne pour chaque champ son statut de départ, ce
qui le fait monter et jusqu'où.

<p align="center">
  <img src="assets/readme-weakest-link.fr.svg" alt="Une chaîne de dérivation pour une inférence : la durée et la puissance, toutes deux mesurées, donnent l'énergie de la machine ; multipliée par une efficacité énergétique du site estimée, elle donne l'énergie du bâtiment, qui n'est donc qu'estimée ; multipliée par une intensité carbone estimée, elle donne le chiffre du carbone. La branche de l'eau finit en TODO, faute d'efficacité d'usage de l'eau publiée pour une salle exploitée en propre." width="900">
</p>

Les chiffres sont ceux qu'écrit `saggio init --template annotated`. Les deux
cases `measured` sont ce qu'une exécution remplit quand les compteurs de la
machine répondent ; sans eux, la chaîne est la même, d'un statut plus faible
partout.

La dérivation est **vérifiée, pas seulement déclarée**. Le validateur décompose
chaque unité en dimensions de base (un watt *est* un joule par seconde) puis
recalcule la valeur depuis les apports nommés. Il les multiplie et, là où le
produit n'atteint pas l'unité déclarée, il divise. Amortir une empreinte de
fabrication sur une durée de vie est une division : le modèle nomme donc cette
durée parmi ses apports, comme les autres. Une valeur à plus d'un pour cent de
ce que donnent ses apports est une erreur. Plusieurs lectures atteignent parfois
l'unité sans que les unités disent laquelle était visée. Une valeur qui ne
correspond à aucune reste alors une erreur, puisqu'elle est fausse sous toutes
les lectures. Si aucun agencement des apports ne produit l'unité déclarée,
l'erreur se voit sans calcul. Ces contrôles ferment l'erreur qui a la plus belle
allure. Un nombre faux de plusieurs ordres de grandeur, accompagné de la liste
parfaitement exacte des apports dont il est censé venir, paraît mieux fondé que
tout le reste de la page. Quand une unité en jeu est inconnue du paquet, par
exemple une dimension que vous avez enregistrée ce matin, le validateur se tait
au lieu d'inventer une règle.

Trois propriétés en découlent. Ce sont elles qui justifient le dessin :

- **Rien ne peut se cacher.** Le validateur parcourt tout le fichier. Un nombre
  hors d'une quantité est une erreur, où qu'il soit et dans quel bloc que ce soit,
  donc un bloc supplémentaire ne peut pas faire passer un chiffre sous la règle.
- **La règle est générale.** Puisque la dérivation est une donnée et non du code,
  une dimension que vous avez inventée ce matin est vérifiée aussi soigneusement
  que le carbone.
- **Rien n'est inventé.** Un pays non résolu donne un `TODO`, pas un zéro. Un
  hébergeur qui ne publie aucun chiffre d'eau donne un `TODO`, pas un chiffre
  plausible. Une exécution qui a échoué ne se projette sur rien du tout.

## Ce que l'outil fait

<p align="center">
  <img src="assets/readme-pipeline.fr.svg" alt="Trois sources de faits écrivent un seul modèle YAML versionné : lire le dépôt, en exécuter une tranche plafonnée une fois l'accord donné, puiser dans les catalogues sourcés. Le validateur le vérifie. Le rapport Markdown, la page web autonome, les documents Word et PDF, le tableau de bord d'équipe et le garde-fou de dérive en sont tous rendus." width="900">
</p>

Lisez ce schéma depuis le milieu : tout ce qui est à gauche écrit ce seul
fichier et tout ce qui est à droite en est rendu.

**Il lit votre dépôt.** Langages, forme de la charge de travail, frameworks,
quantité de travail d'une exécution complète, quelles API (interface de programmation applicative) payantes vous appelez et
à quelle ligne. Tout est déterministe, tout cite sa preuve.

**Il en exécute une tranche, si vous l'autorisez.** Avec `--run`, une fois votre
accord donné, il lance une tranche plafonnée de votre vrai point d'entrée, la
chronomètre, lit les compteurs d'énergie que la machine publie à un utilisateur
ordinaire et profile où le temps est passé. Sous Linux, il lit l'arborescence
powercap (zone mémoire comprise) et le capteur du pilote graphique. Sur un Mac
Apple Silicon, il lit les compteurs de la puce elle-même, sans mot de passe.
Avec une carte NVIDIA, c'est le pilote qui répond. `saggio power` dit lesquels
répondent ici et affiche ce qu'il faudrait pour ouvrir les autres, sans jamais
les ouvrir lui-même. La part du travail que couvre la tranche est lue dans votre
propre configuration : projeter sur une exécution complète relève donc de
l'arithmétique, pas de la devinette.

**Il cherche plutôt que de supposer.** Ce que consomme un GPU (graphics processing unit), ce qu'émet un
kilowattheure en Pologne, ce qu'ajoute un datacenter, où une API publie ses tarifs :
des catalogues YAML sourcés, chaque ligne portant l'URL (Uniform Resource Locator) d'où elle vient et la date
à laquelle quelqu'un l'a lue, chacune périmant selon un délai adapté à la vitesse
à laquelle ce genre de fait bouge vraiment.

**Il projette en disant ce qu'il a supposé ou en mesurant l'hypothèse.** D'une
tranche mesurée à une exécution complète. D'un accélérateur à un autre, puis
jusqu'à l'argent et au carbone au lieu de s'arrêter à une durée. La première
projection repose sur l'uniformité du travail. `--scaling-steps 3` remplace
cette hypothèse par un nombre : trois tranches de tailles différentes, un
exposant ajusté et un refus net de projeter quand l'ajustement montre que les
tranches ne mesurent pas un comportement cohérent. Cette seconde projection
donne un encadrement, pas un nombre. Une charge est limitée par le débit
arithmétique ou par la bande passante mémoire. Les deux rapports diffèrent de
plus du double entre une A100 et une H100. Ne retenir que le rapport de calcul
sous-estimerait la facture d'un tiers. Il refuse net quand le catalogue n'a
aucun chiffre de débit pour la précision dans laquelle le travail tourne.

**Il compte le matériel, pas seulement l'électricité.** Fabriquer une carte mère
HGX H100 émet 1 312 kgCO2e avant qu'elle ne calcule quoi que ce soit. Un modèle
limité à l'énergie revient à affirmer que ce chiffre est zéro. La dimension
`embodied_carbon` amortit une empreinte carbone produit publiée sur la part de
vie du matériel qu'une unité de travail a réservée. Elle complète ainsi les
quatre termes de la norme Software Carbon Intensity, publiée conjointement par
l'Organisation internationale de normalisation et la Commission électrotechnique
internationale sous la référence [ISO/IEC
21031:2024](https://greensoftware.foundation/standards/sci/). Ce paquet avait
déjà la forme de cette norme.

L'arithmétique est complète ; **le catalogue ne l'est pas et ne fera pas
semblant.** Neuf empreintes de pièces sont livrées (cinq accélérateurs sur 25
lignes, quatre processeurs sur 12) avec 48 machines entières : 33 Mac à puce
Apple et 15 serveurs et stations de travail Dell, chacun reconnu à l'identifiant
exact que donne son firmware. Les machines sont plus nombreuses que les pièces
parce que la plupart des fabricants publient l'empreinte du produit qu'ils
vendent, pas celle de la puce qu'il contient. Tout le reste rapporte `TODO`, ce
qui ne veut pas dire que sa fabrication a été gratuite. La note qui l'accompagne
écrit en entier la commande qui comble ce manque. La seule base ouverte couvrant
les processeurs répond à propos d'une puce qu'elle n'a pas en lui substituant la
plus proche qu'elle a. Interrogée sur une Apple M4 Max, elle renvoie une Apple
M1 Max, quatre générations plus tôt, sans avertissement. Ces réponses-là sont
refusées nommément au lieu d'être importées. [`NORMES.md`](NORMES.md) dit quelle
part est satisfaite et quelle part reste la vôtre à fournir.

**Il écrit des rapports qui se lisent.** Du Markdown pour une pull request. Une
page HTML (HyperText Markup Language) autonome pour tous les autres : hors
ligne, clair et sombre, anglais et français. Elle contient un panneau qui
recalcule le modèle pour un autre pays dans le navigateur et un graphique de ce
que le réseau électrique ferait au carbone ailleurs. Word et PDF via `md2star`
quand on attend un document. Leur bloc de titre nomme ce qui les a produits et
la date de production. Le bloc précise que cette date n'est pas celle de la
dernière modification du modèle. Chaque chiffre de carbone connu est aussi
restitué en termes qu'un lecteur ressent (des mois-arbre de séquestration, des
kilomètres en voiture moyenne, une fraction d'un vol Paris–Londres) avec les
coefficients de [Green Algorithms](https://doi.org/10.1002/advs.202100707). Le
chiffre n'y gagne aucune confiance. Un chiffre ouvert reste ouvert. Un chiffre
mesuré se lit `estimated`, parce que l'arbre est un arbre moyen.

**Il montre l'équipe, pas seulement le projet.** `saggio dashboard` rend tous les
modèles de coût commités sur une seule page. Elle ouvre sur la seule comparaison
honnête entre projets — la part de chaque modèle qui est mesurée, estimée, ou
encore ouverte — et dit clairement que les lignes de coûts, chacune par unité de
travail propre à son projet, ne se comparent pas entre elles.

**Il fait échouer votre build quand un coût dérive.** `diff` compare deux
modèles et échoue sur un coût qui a empiré au-delà d'un seuil, sur un statut qui
s'est affaibli, sur une quantité qui a discrètement disparu.

## Installation

```bash
pip install saggio
```

**Linux et macOS.** Windows est hors périmètre, délibérément et définitivement :
il ne publie aucun compteur d'énergie processeur indépendant du fabricant à un
processus sans privilèges, aucun total de temps processeur machine que ce paquet
puisse lire, aucune comptabilité POSIX (Portable Operating System Interface) des
ressources d'un enfant. Un outil dont toute la proposition est qu'un nombre dise
jusqu'où lui faire confiance ne devrait pas prétendre supporter une plateforme
où il ne pourrait qu'estimer : `import saggio` y lève une erreur au lieu de
fonctionner à moitié.

Cinq dépendances d'exécution, à dessein. [`os-helper`](https://pypi.org/project/os-helper/)
répond à toutes les questions sur la machine et le système, sur les deux. PyYAML
lit les modèles et les catalogues. `platformdirs` trouve le répertoire de
configuration de l'utilisateur. Babel porte la base du consortium Unicode qui
dit comment chaque langue écrit un nombre, ordonne une liste et nomme un pays :
on la lit au lieu de la supposer. click déclare la ligne de commande. Tout le
reste, ce paquet le fait lui-même.

Word et PDF demandent une chose de plus, seulement si vous les voulez :

```bash
pip install "saggio[office]"
```

Pour conda :

```bash
conda env create -f environment.yaml
conda activate env-for-saggio
```

### Complétion

La ligne de commande complète ses verbes, ses sous-verbes et les valeurs de
chaque choix (les quatre formats de rapport, les deux langues, les six sortes
de catalogue). Cette complétion vient de click et non d'un code écrit ici. Elle
reste éteinte jusqu'à ce qu'un interpréteur sache où la prendre :

```bash
eval "$(_SAGGIO_COMPLETE=bash_source saggio)"      # bash, dans ~/.bashrc
eval "$(_SAGGIO_COMPLETE=zsh_source saggio)"       # zsh, dans ~/.zshrc
_SAGGIO_COMPLETE=fish_source saggio | source       # fish
```

## S'en servir

```bash
# Partir d'un exemple travaillé, ou d'un squelette où tout est laissé ouvert.
saggio init --template annotated -o cost_of_running.yaml

# Le confronter au schéma et aux règles d'honnêteté.
saggio validate cost_of_running.yaml

# Lire un dépôt et en écrire le modèle.
saggio audit . --country FR -o cost_of_running.yaml

# Le lire puis exécuter une tranche plafonnée pour mesurer ce qu'il coûte vraiment.
saggio audit . --country FR --run -o cost_of_running.yaml

# Ça coûterait quoi sur un H100, à partir d'une mesure prise sur un 4090 ?
saggio audit . --country FR --run \
    --source-accelerator RTX-4090 --target-accelerator H100

# Mesurer une commande à vous.
saggio measure -- python train.py --steps 100

# Cette machine, c'est quoi ? Le catalogue connaît-il ses composants ?
saggio machine

# Transformer le modèle en quelque chose qui se lit.
saggio render cost_of_running.yaml -f html -o report.html

# Faire échouer le build quand un coût a dérivé.
saggio diff main.yaml branche.yaml --threshold 10
```

La bibliothèque fait la même chose sans l'affichage :

```python
import saggio

resultat = saggio.audit(".", options=saggio.AuditOptions(country="FR"))
print(resultat.report.summary())
print(saggio.render_markdown(resultat.model))
```

[`EXEMPLES.md`](EXEMPLES.md) est le livre de recettes,
[`MESURER.md`](MESURER.md) dit quels compteurs cette machine vous laissera lire
et ce que chacun couvre, [`GALERIE.md`](GALERIE.md) montre ce qu'il dit de
nanoGPT, Whisper, DINOv2, FastAPI et Airflow, fichiers commités à l'appui,
[`docs/api.md`](docs/api.md) liste tout ce que `import saggio` donne,
[`docs/`](docs/LISEZMOI.md) est la carte du reste.

[`ANALYSE.md`](ANALYSE.md) est l'enquête derrière cette division du travail : ce
que l'analyse statique et l'analyse dynamique ont réellement démontré pour la
complexité et pour la consommation, ce qui de tout cela a sa place ici, ce qui
est refusé, avec les raisons.

## Exécuter votre code : ce que ça implique

Mesurer ce que coûte l'exécution d'un code, c'est l'exécuter. Il n'y a pas de bac
à sable ici et on n'en fait pas semblant : le dépôt étudié s'exécute sous votre
identité, avec vos permissions et votre accès réseau.

L'accord est donc explicite, demandé une seule fois, enregistré là où vous
pouvez le retrouver et le révoquer :

```bash
saggio consent grant
saggio consent revoke
```

Sans lui, `--run` ne fait rien et l'audit se poursuit sur la seule lecture. Une
session sans terminal est refusée plutôt que traitée par défaut : un serveur
d'intégration ne peut jamais accepter à votre place.

Cet accord devient une décision plutôt qu'une formalité grâce à trois garanties.
Les conditions sont **affichées avant tout enregistrement**, par `consent grant`
autant que par la question de l'audit (un oui à des conditions que personne n'a
montrées n'est pas un oui). Elles sont affichées **dans votre langue**, parce
que quelqu'un qui ne peut pas les lire n'a pas été interrogé. L'enregistrement
dit **à quelles conditions** on a consenti et dans quelle langue elles ont été
lues. Si la formulation change un jour, la question est posée à nouveau, avec
une ligne qui dit pourquoi.

## Ce que l'outil ne fait jamais

Il ne met jamais dans un fichier un chiffre que personne n'a choisi. Le pays est
indiqué par une personne, ou déduit du fuseau horaire de la machine et étiqueté
comme déduction ; il n'est jamais lu dans une locale puis écrit comme un fait.

Il n'analyse jamais une page de tarification et ne demande pas à un modèle ce
que contient une page. Avec `--fetch-prices`, il lit des tarifs dans des sources
publiées *en tant que données*, note quel modèle le code nomme et à quelle
ligne, puis estampille chaque tarif de l'endroit et de la date de lecture. Un
tarif venu de l'API de prix du vendeur et un tarif venu de la transcription d'un
tiers sont tous deux `estimated`. Chacun reçoit en plus un `source_kind` qui dit
lequel. La porte de dérive échoue quand ce type de source s'affaiblit. Sans le
drapeau, rien ne touche le réseau et le tarif reste ouvert, pointant la page où
vit le chiffre du jour.

Il ne laisse jamais un modèle de langue fournir un chiffre. Un modèle local,
quand vous en avez un qui tourne, se voit demander quelle forme de travail fait
votre dépôt, rien d'autre. Sa réponse est étiquetée du nom du modèle et marquée
de confiance faible. Chaque chiffre vient d'un fichier qu'on peut ouvrir ou d'un
compteur qu'on peut lire.

Il parle votre langue ; il dit aussi où cela s'arrête. `--language fr` est sur
chaque verbe et sur chaque route HTTP (HyperText Transfer Protocol) qui répond
par de la prose : les constats du validateur, le raisonnement d'un placement
d'inventaire, les titres d'un rapport, les notes qu'un audit écrit et la
question qu'il pose avant d'exécuter votre code reviennent donc dedans. Les
chiffres sont écrits comme la langue les écrit : `17.4 W` en anglais, `17,4 W`
en français. Quatre cents phrases vivent dans des fichiers de traduction ;
ajouter une langue, c'est ces fichiers et pas une ligne de code.

La traduction a deux limites, mesurées au lieu d'être sous-entendues. Un modèle
contient les phrases avec lesquelles il a été écrit : audité en anglais, il se
rend en anglais quoi que vous demandiez (**51 % du texte d'un rapport statique**
vient du fichier lui-même). Sur une page HTML, le bouton de langue change
l'ossature de la page, soit **6,8 %**, parce que le reste est de la prose que le
moteur a composée côté serveur. Si vous demandez d'emblée le rapport dans une
langue, **30,0 %** en sortent en français, une part qui grandit avec le
catalogue. Les trois chiffres sont recalculés par des tests de contrat depuis le
rapport qu'ils décrivent, parce qu'un nombre dans une phrase se périme sans
mentir.

Ce qu'il ne sait pas compter, il ne le compte jamais. La fabrication du
matériel, les gens, les bureaux : tout cela est listé comme exclu dans le
rapport, parce qu'une empreinte qui laisse discrètement de côté le plus gros
terme est pire qu'aucune empreinte.

La capacité au repos est celle qui a changé de réponse. Quand la puissance est
une plaque signalétique, elle est réellement exclue, comme le dit le rapport.
Quand la puissance a été lue sur les compteurs de cette machine, elle est
**dedans** — un compteur mesure du matériel, pas des processus, donc tout ce que
la machine faisait par ailleurs y est — et le rapport dit *cela* à la place,
avec la consommation de repos que la machine tirait à côté. Une liste d'exclusions identique
dans les deux cas serait fausse dans l'un des deux.

Il ne surveille jamais en continu. Chaque valeur ici est *par unité de travail*.
Un démon n'a pas d'unité de travail. Il devrait répartir un flux entre ce qui se
trouvait tourner, soit l'attribution que ce paquet a mesurée comme la moins
reproductible des trois (une étendue de 67 % à 190 % sur cinq exécutions, contre
8 % à 49 % pour le total au compteur). Sans borne sur son écart, une valeur ne
dit plus jusqu'où lui faire confiance. C'est pourtant l'unique raison d'être de
chaque chiffre d'ici. `saggio measure` exécute une tranche que vous avez choisie
et s'arrête.

Il lit l'empreinte produit publiée par un constructeur, mais jamais votre
facture cloud : la même règle répond oui à l'une et non à l'autre. Un PCF énonce
une valeur **et dit de quoi elle est l'empreinte**. Une facture énonce un total
et laisse la répartition à qui en veut une. `saggio catalog read-pcf <url>` lit
le document, montre la phrase dont il tire la valeur et la ligne dont il tire le
diviseur, imprime un brouillon de ligne puis s'arrête. Il n'écrit rien. Quand le
document donne une valeur pour une carte de base sans jamais dire combien
d'accélérateurs elle compte, il **refuse** au lieu de diviser par un nombre que
personne n'a écrit. Une ligne de catalogue est l'affirmation de quelqu'un. Celui
qui l'affirme est celui à qui l'on peut demander pourquoi.

Il ne lit jamais votre facture cloud. Une facture énonce de l'argent pour un
compte sur un mois ; la répartir entre des unités de travail demande une clé que
personne ne publie, qu'un importateur devrait donc inventer. Ce que vous pouvez
faire, c'est lire la valeur vous-même et l'enregistrer : une quantité porte
`source_kind: stated` exactement pour cela. Une valeur qu'un humain a relevée
sur la facture du fournisseur a une **meilleure** provenance que le tarif
`aggregator` que le catalogue utiliserait sinon.

## D'où viennent les chiffres

La méthode est celle de [Green Algorithms](https://doi.org/10.1002/advs.202100707)
(Lannelongue, Grealey et Inouye, 2021) : la puissance multipliée par le temps
donne l'énergie, l'énergie multipliée par une intensité carbone donne le carbone,
l'énergie multipliée par un tarif donne l'argent, l'énergie multipliée par un
rendement d'usage de l'eau donne l'eau.

Une distinction est tenue ici, qui se perd facilement. La machine consomme une
quantité ; le bâtiment consomme cette quantité multipliée par son rendement
énergétique. Le carbone et l'argent suivent le bâtiment, parce que c'est ce que
compte le compteur. L'eau suit la machine, parce que le rendement d'usage de
l'eau se définit par kilowattheure de charge informatique et qu'utiliser le
chiffre du bâtiment compterait le refroidissement deux fois.

Consommations matérielles, intensités carbone, tarifs et rendements de
datacenter vivent dans [`saggio/data/`](saggio/data/), une ligne chacun avec sa
source et sa date. Une ligne manquante est une issue normale ; l'outil vous dit
laquelle par son nom :

```bash
saggio catalog list gpu
saggio catalog add gpu H300 \
    --source-url https://www.nvidia.com/... --retrieved-date 2026-09-12 \
    --field tdp_w=800 --field peak_bf16_tflops=2400
saggio catalog freshness   # sort en 1 quand un chiffre a vieilli
```

Une ligne ne peut pas être ajoutée sans source ni date. C'est cette règle qui rend
les catalogues dignes de confiance.

## Comment c'est agencé

```
model/      Ce qu'un modèle de coût veut dire : la taxonomie, la quantité, les
            dimensions, le schéma, la validation. Aucune E/S, aucun réseau,
            aucun sous-processus.
catalog/    Des faits sourcés sur le monde, avec la règle qu'une ligne sans
            provenance n'entre pas.
estimate/   Des faits et des mesures vers des chiffres : la machine, le
            déploiement, la chaîne Green Algorithms, les projections.
analyze/    Ce qu'est un dépôt : le lire, en exécuter une tranche puis interroger
            un modèle local sur sa forme (jamais sur ses chiffres).
auditor.py  Tout le travail, dans une fonction.
diff.py     Ce qui a changé entre deux modèles et si cela fait échouer le seuil.
templates.py  Les modèles de départ que le paquet livre.
report/     Markdown, HTML, Word, PDF.
cli/        L'analyse des arguments et l'affichage. Rien d'autre.
```

Les dépendances ne pointent que dans un sens, si bien que la ligne de commande ne
peut rien faire qu'un appelant de la bibliothèque ne puisse faire.

Les pièces du rapport HTML s'écrivent hors du paquet, dans
[`reporting/`](reporting/) : la coquille du document avec les jetons que le
rendu remplit, la feuille de style, le script, les traductions. La feuille de
style et le script y sont des fichiers à part entière au lieu de chaînes
citées dans du Python. `reporting/sync.py` les recopie dans le paquet qui les
livre. Un test fait échouer le build si les deux copies divergent. Copiez ce
trio pour produire des rapports d'une autre forme.

## Cinq façons de l'atteindre

Un seul moteur, cinq surfaces, parce que la personne qui produit un chiffre est
rarement celle qui doit le déclarer ; et parce que la plupart des lecteurs
n'installeront jamais un paquet Python.

| Surface | Pour | Comment |
|---|---|---|
| Bibliothèque | Un script, un notebook, un autre paquet | `import saggio` |
| Ligne de commande | Un terminal et l'intégration continue | `saggio audit .` |
| API HTTP | Un navigateur, un service interne, une chaîne de reporting | `pip install "saggio[api]"`, puis `uvicorn saggio.api.app:app` |
| Protocole d'agent | Poser la question avec ses mots, dans sa langue | `uvicorn saggio.api.mcp:app`, outils sur `/mcp` |
| Skill | Claude et tout agent qui lit les Agent Skills | [`skills/saggio/`](https://github.com/warith-harchaoui/saggio/blob/master/skills/saggio/SKILL.md) |

<p align="center">
  <img src="assets/readme-surfaces.fr.svg" alt="Cinq surfaces (une bibliothèque Python, la ligne de commande, une API HTTP, un protocole d'agent et une Agent Skill) appellent toutes les mêmes fonctions publiques, si bien que chacune rend le même modèle, les mêmes règles et le même rapport. Aucune ne fait ce que la bibliothèque ne fait pas. La surface HTTP n'exécute le code de personne." width="900">
</p>

Tout ce qui est dans la colonne de gauche finit sur le même appel. C'est la
règle et pas un état des lieux : une surface capable de ce que la bibliothèque
ne sait pas faire ferait échouer un test.

Chacune est un adaptateur au-dessus des mêmes fonctions publiques — une règle
que des tests imposent plutôt qu'une habitude : une surface capable de ce que la
bibliothèque ne sait pas faire serait une capacité interdite à tous les autres
appelants. La surface HTTP n'exécute le code de personne, parce qu'à travers un
réseau il n'y a personne à qui demander un consentement ; elle ne clone un dépôt
que là où l'exploitant l'a permis.

[`UTILISER.md`](https://github.com/warith-harchaoui/saggio/blob/master/UTILISER.md) dit tout : à quoi sert chaque surface,
ce qu'aucune n'a le droit de faire, comment en ajouter une sixième.

## Contribuer

[`CONTRIBUER.md`](CONTRIBUER.md) donne les détails. En bref : ajoutez une
ligne de catalogue avec sa source et sa date, ou un test qui fige un comportement
qui compte pour vous. [`CODING.md`](CODING.md) décrit le style de ce dépôt.

```bash
pip install -e ".[dev]"
pytest          # plus de 1000 vérifications, dont chaque exemple de chaque docstring
ruff check .
ruff format --check .
```

## Pour qui doit déclarer le chiffre

Un modèle de coût répond à ce que coûte une unité de travail. Un bilan GES (gaz
à effet de serre) demande à qui est l'émission et sous quel scope elle se
déclare. La réponse tient à un seul fait que le modèle énonce déjà : qui
exploite la machine. `saggio scopes` l'imprime et chaque rapport le mentionne.
[`INVENTAIRE.md`](INVENTAIRE.md) expose ce que cela donne à un vérificateur, ce
que le chiffre de scope 2 est et n'est pas, ainsi que les six choses qu'il ne
couvre pas.

## Travaux voisins

[`PAYSAGE.md`](PAYSAGE.md) situe cet outil à côté de CodeCarbon, Green
Algorithms, Scaphandre, PowerAPI, Cloud Carbon Footprint et le reste du domaine,
en disant honnêtement là où chacun d'eux est le meilleur choix — plus les outils
qu'une équipe RSE (responsabilité sociétale des entreprises) a déjà, qui
répondent à une tout autre question.

## Le nom

*Saggio*, en italien, c'est l'essai d'un métal : on prélève un échantillon, on
en détermine le titre, le résultat est poinçonné avec le nom de qui l'a
déterminé et la date. Le mot désigne aussi l'essai qu'on écrit. Comme adjectif,
il veut dire avisé. Les trois sens sont le propos. Cet outil prélève une
tranche plafonnée d'une vraie exécution, dit à quel point chaque chiffre est
fondé, note d'où vient chaque valeur et à quelle date quelqu'un l'a lue.

## Citer saggio

Le bouton « Cite this repository » de GitHub lit [`CITATION.cff`](CITATION.cff).
Pour LaTeX, [`CITATION.bib`](CITATION.bib) donne la même référence :

```bibtex
@software{harchaoui_saggio_2026,
  author  = {Harchaoui, Warith},
  title   = {saggio: what it costs to run your code, per unit of work},
  year    = {2026},
  version = {1.7.0},
  license = {BSD-3-Clause},
  url     = {https://github.com/warith-harchaoui/saggio},
  note    = {Python package, \url{https://pypi.org/project/saggio/}}
}
```

## Licence

[BSD 3-Clause](LICENSE) — Berkeley Software Distribution. Warith Harchaoui, Ph.D.
