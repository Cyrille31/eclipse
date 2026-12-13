# Calcul des éclipses de 1000 av. J.-C. à l'an 999

Scripts qui ont produit les 1 464 éclipses totales et hybrides ajoutées à l'atlas en version 3.1
(les données de l'an 1000 à l'an 3000 n'ont pas été modifiées). Ils ne servent pas au
fonctionnement de l'application : ils sont conservés pour pouvoir refaire ou vérifier le calcul.

## Méthode
- **Éphéméride** : JPL DE406 (positions géocentriques apparentes du Soleil et de la Lune,
  précession IAU 2006, nutation abrégée), comme le *Canon des éclipses de cinq millénaires*
  d'Espenak et Meeus.
- **ΔT** : table de Morrison et Stephenson (2004), parabole −20 + 32 u² avant −500, corrigée
  de l'accélération séculaire de la Lune de DE406 (−0,000012932 (année − 1955)²).
- **Éléments de Besse** ajustés en polynômes cubiques autour de la plus grande éclipse ; ligne
  centrale, durées et limites nord/sud (enveloppe balayée) calculées à partir de ces éléments,
  avec les mêmes formules que l'application (`besCirc`).
- **Contrôle** : recalcul du XIe siècle — mêmes éclipses, mêmes durées et largeurs (± 1–2),
  lignes centrales à environ 20 km de celles de l'atlas. Éclipse de Babylone du 15 avril
  136 av. J.-C. : totale à Babylone.

## Utilisation
```
python -m venv venv && . venv/bin/activate
pip install numpy pymeeus de406      # de406 : ~180 Mo, coefficients DE406 au format .npy
export DE406_DIR=$(python -c "import de406,os;print(os.path.dirname(de406.__file__))")
python search.py -37100 -12360 parts/part_1.json   # numéros de lunaison (Meeus) ; ~2 h sur 1 cœur
python merge.py ../../index.html parts            # insère les part_*.json avant l'an 1000
```
`merge.py` insère le résultat dans `index.html` ; `patch_app.py` contient les modifications
d'interface de la version 3.1 (déjà appliquées).
