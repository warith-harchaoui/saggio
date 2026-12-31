# Jusqu'où chaque chiffre est fondé

[🇬🇧 TRUST.md](TRUST.md) · 🇫🇷 Français

Chaque nombre d'un modèle saggio a l'un de quatre statuts, `measured`,
`estimated`, `placeholder` ou `TODO`, définis dans
[LISEZMOI.md](LISEZMOI.md#lidée). Les tableaux qui suivent prennent les champs
un à un. Pour chacun, ils donnent le statut qu'il a quand `saggio audit` vient
de lire un dépôt. Ils donnent aussi l'étape qui le fait monter et le statut le
plus haut qu'une commande saggio lui donne. Certains champs s'arrêtent pour de
bon à `estimated`, pour la raison donnée en dernière colonne.

Un chiffre dérivé n'est jamais mieux fondé que la plus faible de ses entrées.
Le validateur fait respecter cette règle, si bien que le second tableau découle
du premier.

## Les hypothèses

| Champ | Après `saggio audit` | Ce qui le fait monter | Le plus haut qu'une commande atteint | Pourquoi il s'arrête là |
|---|---|---|---|---|
| `scenarios[0].runtime` | `TODO`, toujours | `saggio audit --run`, ou `saggio measure --into` | `measured` | Lire un dépôt ne dit rien de sa durée d'exécution, donc aucune estimation n'est proposée. |
| `power_draw` | `estimated` d'après les lignes du catalogue pour la machine, ou `TODO` quand ses pièces n'y sont pas | Une exécution dont les compteurs de puissance répondent ; `saggio power` dit lesquels répondent ici | `measured` | Rien ne le plafonne. Sans compteur lisible, il reste un chiffre de fiche technique. |
| `pue` | `estimated` d'après la ligne du fournisseur, ou `TODO` | `--provider`, ou une ligne de fournisseur au catalogue | `estimated` | Une exécution mesure la machine, jamais le bâtiment autour. |
| `electricity_price` | `estimated` d'après le fournisseur ou le tarif du pays, ou `TODO` | `--country`, le catalogue, `saggio catalog refresh` | `estimated` | Une exécution n'observe pas une monnaie. |
| `grid_carbon_intensity` | `estimated` d'après le catalogue des réseaux, ou `TODO` quand le pays est inconnu | `--country` | `estimated` | Le facteur est une moyenne annuelle du pays, pas une lecture de l'heure où le code a tourné. |
| `grid_loss_ratio` | `estimated` d'après le catalogue des réseaux, ou `TODO` | `--country` | `estimated` | Un chiffre publié pour le réseau du pays. |
| `market_carbon_intensity` | `TODO`, écrit seulement quand vous exploitez la machine vous-même | Vous seul, d'après votre contrat d'électricité ou le mix résiduel | `estimated` | Il dépend d'un contrat, pas d'un pays, si bien qu'aucun catalogue ne le tient. |
| `water_usage_effectiveness` | `estimated` quand le fournisseur en publie un, sinon `TODO` | Une ligne de fournisseur, ou vous | `estimated` | saggio n'en invente jamais ; pour une salle exploitée en Europe, le `TODO` désigne la ligne `on-prem-eu` sans la prendre. |
| `generation_water_intensity` | `estimated` d'après le catalogue des réseaux, ou `TODO` | `--country` | `estimated` | Les centrales d'un pays, jamais plus fort que le pays. |
| `hardware_embodied_carbon` | `estimated` quand une ligne du catalogue porte l'empreinte du fabricant, sinon `TODO` avec la commande qui le ferme | `saggio catalog add`, `saggio catalog read-pcf` | `estimated` | C'est une empreinte publiée, du berceau à la sortie d'usine. Aucun compteur ne lit la fabrication d'une puce. |
| `hardware_lifetime` | `TODO`, toujours | Vous seul | `estimated` | La durée de service d'une carte est un fait de votre parc, laissé ouvert exprès. |
| `machine_energy` | Dérivé : durée fois puissance | Mesurer les deux | `measured` | Il suit le plus faible des deux. |

Vous pouvez toujours modifier un modèle à la main. Le validateur demande alors
à une valeur `measured` une note qui dit ce qui l'a mesurée, comme il demande sa
source à une hypothèse `estimated`. Le compteur d'un bâtiment, relevé par son
exploitant, peut ainsi rendre `pue` mesuré. Aucune commande saggio ne le fait
d'elle-même.

## Les coûts

Chaque coût de `scenarios[0].costs` se calcule à partir des hypothèses du
premier tableau. Son statut est donc le plus faible de ses entrées.

| Coût | Calculé à partir de | Le plus haut qu'il atteint |
|---|---|---|
| `time` | la durée | `measured` |
| `energy` | énergie de la machine × `pue` | `estimated` tant que `pue` est un chiffre publié |
| `money` | énergie × `electricity_price` | `estimated` |
| `carbon` | énergie × `grid_carbon_intensity` | `estimated` |
| `carbon_grid_losses` | énergie × `grid_loss_ratio` × `grid_carbon_intensity` | `estimated` |
| `carbon_market_based` | énergie × `market_carbon_intensity` | `estimated` |
| `embodied_carbon` | `hardware_embodied_carbon` ÷ `hardware_lifetime` × durée | `estimated` |
| `water` | énergie de la machine × `water_usage_effectiveness` | `estimated` |
| `water_generation` | énergie × `generation_water_intensity` | `estimated` |

Après un audit statique, la durée vaut `TODO`. Chaque coût part donc aussi de
`TODO` : c'est une exécution qui les ouvre.

## Les autres blocs

| Champ | Après `saggio audit` | Ce qui le fait monter | Le plus haut qu'il atteint |
|---|---|---|---|
| `unit_of_work` | `placeholder` quand la forme du dépôt suggère une unité, sinon `TODO` | Vous seul pouvez nommer l'unité | `estimated`, ou `measured` quand vous l'avez comptée |
| `external_services[].price_per_unit` | `TODO`, toujours | Vous, d'après la grille tarifaire du jour | `estimated` |
| `models_called[].rates` | `TODO`, ou `estimated` avec `--fetch-prices` | `--fetch-prices` | `estimated` |
| `models_called[].units_per_unit_of_work` | `TODO`, toujours | Vous, d'après un appel que vous avez mesuré | `measured` |
| `projections` | `estimated` au mieux | Une exécution mesurée d'où projeter | `estimated` |

Une projection transporte un chiffre vers une machine ou une exécution qu'on
n'a pas mesurée. Elle ne prétend jamais à plus qu'une estimation. Son
exposant d'échelle est `measured`, sur la plage de tailles réellement
exécutée.

## Ce qu'une exécution change

`saggio audit --run` exécute une tranche plafonnée du code, une fois que vous
l'avez accepté. `saggio measure --into MODEL` intègre une mesure à un modèle
qui existe déjà. L'une comme l'autre écrit la durée, plus la puissance quand
les compteurs de cette machine répondent. Tous les coûts du tableau des coûts
sont alors recalculés : aucun `TODO` fermé par l'exécution ne reste ouvert en
aval. Les facteurs de l'eau, du carbone et de l'argent gardent leur propre
statut, parce qu'une exécution mesure la machine, pas le réseau qui l'alimente.

[MESURER.md](MESURER.md) explique comment une exécution lit la puissance.
[FRONTIERES.md](FRONTIERES.md) dit ce que saggio refuse de modéliser.
